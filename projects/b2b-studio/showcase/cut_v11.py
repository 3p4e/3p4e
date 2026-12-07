#!/usr/bin/env python3
"""Final cuts of the 22 v11 sector films (owner 7 Dec 2026), same look as cut_showcase.py: hard cuts between shots, 0.4 s fade into the studio end
card, AI label from frame 1, ACE-Step bed (fade in/out, -14 LUFS). EDL is built from what exists in <clip dir>/<film>/: shot k = s<k>_h_c1 else s<k>_h,
shots listed in <rejects file> (QA review: scene jumps, lookalike grilles, invented lettering) are dropped. 9:16 only for the '_a' films (lean plan).
usage: cut_v11.py <clip dir> <music dir (<film>_t<n>.wav)> <rejects file> <out dir> [films]   (VIDEO_ONLY=1: picture without music)"""
import os, sys, subprocess
CL, MU, RJ, OUT = sys.argv[1:5]; ONLY = set(sys.argv[5:]); T = f"{OUT}/tmp"; os.makedirs(T, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.environ.get("FONTS", f"{HERE}/fonts")
F = lambda w: f"{FONT}/Oswald-{w}.ttf"
XF, SEG = 0.4, 4.6
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "24"]
REJ = {l.split()[0] for l in open(RJ) if l.strip()}
FILMS = ["sec_furniture_a", "sec_furniture_b", "sec_autodealer_a", "sec_autodealer_b", "sec_hospital_a", "sec_hospital_b", "sec_university_a", "sec_university_b",
         "sec_pharma_a", "sec_pharma_b", "sec_food_a", "sec_food_b", "sec_industry_a", "sec_industry_b", "sec_construction_a", "sec_construction_b",
         "sec_realestate_a", "sec_realestate_b", "sec_retail_a", "sec_retail_b", "sec_alpine_a", "sec_alpine_b"]
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def clip(fid, k, ar):
    for suf in ((f"s{k}_h_c1", f"s{k}_h") if ar == "h" else (f"s{k}_v",)):
        if os.path.exists(f"{CL}/{fid}/{fid}_{suf}.mp4") and f"{fid}_s{k}_{ar}" not in REJ: return f"{CL}/{fid}/{fid}_{suf}.mp4"
def card(W, H, out, d=3.0):
    v = H > W; s = 1.5 if v else 1.0
    lk = f"{HERE}/lockup_card_{'v' if v else 'h'}.png"; lw = 600 if v else 1000; ly = int(H * 0.30)
    t = "AI-generated video"
    vf = f"drawtext=fontfile={F(400)}:text='{t}':fontsize={int(24*s)}:fontcolor=0x9a9a9a:x=(w-tw)/2:y={H-int(90*s)}:alpha='min(1,max(0,(t-0.4)/0.35))'"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={d}", "-loop", "1", "-t", str(d), "-i", lk,
         "-filter_complex", f"[1:v]scale={lw}:-1:flags=lanczos,format=rgba,fade=t=in:st=0.15:d=0.6:alpha=1[lk];[0:v][lk]overlay=(W-w)/2:{ly}:shortest=1,{vf},fade=t=in:st=0:d=0.3",
         "-an", "-t", str(d)] + ENC + [out])
for fid in FILMS:
    if ONLY and fid not in ONLY: continue
    for ar, (W, H) in (("h", (1920, 1080)), ("v", (1080, 1920))):
        if ar == "v" and not fid.endswith("_a"): continue
        fin = f"{OUT}/{fid}_{'16x9' if ar == 'h' else '9x16'}.mp4"; silent = f"{T}/{fid}_{ar}_v.mp4"
        if os.path.exists(fin): continue
        shots = [c for c in (clip(fid, k, ar) for k in range(1, 6)) if c]
        if len(shots) < 2: print("SKIP", fid, ar, "shots", len(shots), flush=True); continue
        geo = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
        parts, lens = [], []
        for k, src in enumerate(shots):
            p = f"{T}/{fid}_{ar}_{k}.mp4"; run(["ffmpeg", "-v", "error", "-y", "-t", str(SEG), "-i", src, "-vf", geo, "-an"] + ENC + [p]); parts.append(p); lens.append(dur(p))
        c = f"{T}/{fid}_{ar}_card.mp4"; card(W, H, c); parts.append(c); lens.append(dur(c))
        ins = sum([["-i", p] for p in parts], []); n = len(parts) - 1; off = sum(lens[:-1]) - XF
        fc = "".join(f"[{k}:v]" for k in range(n)) + f"concat=n={n}:v=1:a=0,fps=24,settb=1/24[body];[{n}:v]fps=24,settb=1/24[card];[body][card]xfade=transition=fade:duration={XF}:offset={off:.3f}[xc];"
        s = 1.5 if H > W else 1.0
        lab = f"drawtext=fontfile={F(400)}:text='AI-generated':fontsize={int(22*s)}:fontcolor=white@0.75:x={int(28*s)}:y={int(24*s)}:enable='lt(t,{off:.2f})'"
        run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", fc + f"[xc]{lab}[o]", "-map", "[o]", "-an"] + ENC + [silent])
        if os.environ.get("VIDEO_ONLY"): print("PICTURE", fid, ar, len(shots), "shots", f"{dur(silent):.1f}s", flush=True); continue
        tot = dur(silent); mus = f"{MU}/{fid}_t1.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", mus, "-filter_complex",
             f"[1:a]atrim=0:{tot:.3f},afade=t=in:st=0:d=0.6,afade=t=out:st={tot-2.2:.3f}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", fin])
        print("OK", fin, f"{tot:.1f}s", flush=True)
