#!/usr/bin/env python3
"""Cut the film: trim every clip to its cut length, join, music bed, studio outro, one 720p MP4. Music only (owner rule 3).
  assemble.py --music bed.wav --out film.mp4 [--clips DIR] [--titles mk|en] [--line "English outro line"] [--no-outro]
Missing clips stop the build. --preview replaces them with the grey guide and burns PREVIEW into the picture, so it cannot pass as the film.
Clips are 1408x768 (guides 1280x704); they are scaled to cover 1280x720 (about 1% cropped left and right), without bars. MK and EN .srt files are written next to the film."""
import argparse, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); STU = os.path.realpath(f"{R}/../b2b-studio")
FIT = "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,format=yuv420p"


def run(*c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: sys.exit("FAILED " + " ".join(c)[:200] + "\n" + r.stderr[-1500:])
    return r.stdout


def dur(p): return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p))
def ts(t): m = round(t * 1000); return f"{m // 3600000:02}:{m // 60000 % 60:02}:{m // 1000 % 60:02},{m % 1000:03}"


def srt(J, texts, path):
    t, out = 0, []
    for i, c in enumerate(J["clips"], 1):
        d = round(c["cut"] * J["fps"]) / J["fps"]; out.append(f"{i}\n{ts(t + .1)} --> {ts(t + d - .1)}\n{texts[c['id']]}\n"); t += d
    open(path, "w").write("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--clips", default=f"{R}/work/clips"); ap.add_argument("--music"); ap.add_argument("--out", required=True); ap.add_argument("--titles", choices=["mk", "en"])
    ap.add_argument("--no-outro", action="store_true"); ap.add_argument("--preview", action="store_true"); ap.add_argument("--line", default="An old tale, newly painted."); a = ap.parse_args()
    J = json.load(open(f"{R}/render/jobs.json")); T = json.load(open(f"{R}/render/narration.json")); fps = J["fps"]
    miss = [c["id"] for c in J["clips"] if not os.path.exists(f"{a.clips}/{c['id']}.mp4")]
    if miss and not a.preview: sys.exit(f"{len(miss)} clips missing: {' '.join(miss)}")
    if not a.music and not a.preview: sys.exit("--music is required: every film goes out with a music bed")
    base = os.path.splitext(os.path.abspath(a.out))[0]
    if os.path.exists(a.out): os.replace(a.out, f"{base}.{int(os.path.getmtime(a.out))}.bak.mp4")
    for l in ("mk", "en"): srt(J, T[l], f"{base}.{l}.srt")
    enc = ["-r", str(fps), "-c:v", "libx264", "-crf", "16", "-preset", "fast"]
    with tempfile.TemporaryDirectory() as tmp:
        def trim(c):
            g = c["id"] in miss; src = f"{R}/previz/out/depth/{c['id']}.mp4" if g else f"{a.clips}/{c['id']}.mp4"; n = round(c["cut"] * fps); s = min(4, (c["frames"] - n) // 2); o = f"{tmp}/{c['id']}.mp4"
            tag = ",drawtext=text=PREVIEW:fontsize=44:fontcolor=white:borderw=2:x=40:y=36" if g else ""
            run("ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", f"trim=start_frame={s}:end_frame={s + n},setpts=PTS-STARTPTS,{FIT}{tag}", *enc, o); return o
        with ThreadPoolExecutor(3) as ex: L = list(ex.map(trim, J["clips"]))
        if not a.no_outro:
            run(sys.executable, f"{STU}/tools/make_outro.py", a.line, f"{tmp}/outro0.mp4"); L.append(f"{tmp}/outro.mp4")
            run("ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/outro0.mp4", "-an", "-vf", FIT, *enc, L[-1])
        open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in L)); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/v.mp4")
        D = dur(f"{tmp}/v.mp4"); os.symlink(f"{base}.{a.titles or 'en'}.srt", f"{tmp}/t.srt")
        v = f"subtitles={tmp}/t.srt:force_style='FontSize=18,Outline=1.4,MarginV=22'" if a.titles else "null"
        mus = ["-stream_loop", "-1", "-i", a.music] if a.music else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        af = ("loudnorm=I=-16:TP=-1.5," if a.music else "") + f"aresample=48000,afade=t=in:d=1,afade=t=out:st={D - 2.5}:d=2.5"
        run("ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/v.mp4", *mus, "-filter_complex", f"[0:v]{v}[v];[1:a]{af}[a]", "-map", "[v]", "-map", "[a]", "-t", f"{D:.3f}",
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out)
    print(f"{a.out}: {dur(a.out):.2f} s, {len(miss)} guide stand-ins. Next: projects/b2b-studio/tools/qa_gate.py check {a.out} --id vasilisa_32")
