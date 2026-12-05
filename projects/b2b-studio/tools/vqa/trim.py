#!/usr/bin/env python3
"""Cut defective shots out of a film so it becomes usable again (owner, 5 Dec 2026: "if possible you can cut them in order to be usable
again"). The film is rebuilt from the clean cores of the shots it keeps (each shot without its crossfade halves), joined with short
crossfades; the audio is cut at the same points with matching acrossfades, so the music keeps its own ending under the end card.
  trim.py <in.mp4> <out.mp4> <segments json: [[core_s, core_e], ...] in film order> <drop: comma list of 1-based shot numbers> [xf=0.4]
Keeps resolution, fps and pixel format; x264 CRF 18 + AAC 192k, faststart."""
import sys, json, subprocess


def build(src, out, cores, drop, xf=0.4):
    keep = [c for k, c in enumerate(cores, 1) if k not in drop]
    if len(keep) < 2: raise SystemExit("nothing left to join")
    has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", src],
                                    capture_output=True, text=True).stdout.strip())
    f = []
    for i, (s, e) in enumerate(keep):
        f.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}]")
        if has_audio: f.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}]")
    v, a, t = "v0", "a0", keep[0][1] - keep[0][0]
    for i in range(1, len(keep)):
        d = min(xf, (keep[i][1] - keep[i][0]) / 3, t / 3)
        f.append(f"[{v}][v{i}]xfade=transition=fade:duration={d:.3f}:offset={t - d:.3f}[vx{i}]"); v = f"vx{i}"
        if has_audio: f.append(f"[{a}][a{i}]acrossfade=d={d:.3f}:c1=tri:c2=tri[ax{i}]"); a = f"ax{i}"
        t += keep[i][1] - keep[i][0] - d
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(f), "-map", f"[{v}]"]
    if has_audio: cmd += ["-map", f"[{a}]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return round(t, 2)


if __name__ == "__main__":
    src, out, seg, drop = sys.argv[1:5]; xf = float(sys.argv[5]) if len(sys.argv) > 5 else 0.4
    print("new duration", build(src, out, json.loads(seg), {int(x) for x in drop.split(",") if x}, xf))
