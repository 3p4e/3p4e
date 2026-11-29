#!/usr/bin/env python3
"""Vertical "AI could never… → AI could." edit (social_trend/AI_COULD_PROMPTS.md). 3 chained LTX shots (hold, spin, catch) joined with
straight cuts (each shot starts on the previous shot's last frame), caption "AI could never…" over the hold and "AI could." from the spin,
an "AI-generated" label from frame 1 (studio rule), studio music bed, end card BIG DOGMA · AI STUDIO | MK. 1080x1920, -14 LUFS.
  cut_trend.py <out.mp4> <music.wav> s1.mp4 s2.mp4 s3.mp4 [s4.mp4 ...]"""
import os, sys, subprocess, tempfile
OUT, MUS, S = sys.argv[1], sys.argv[2], sys.argv[3:]   # 3 shots (hold, spin, catch) or more (AZ stunt: hold, spin, flourish, pose)
F = f"{os.path.dirname(os.path.abspath(__file__))}/../brand/fonts"; FH, FR = f"{F}/Oswald-700.ttf", f"{F}/Oswald-400.ttf"
W, H, CARD = 1080, 1920, 2.5
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
T = tempfile.mkdtemp(dir="/dev/shm")
lines = [(FH, "AI could.", 96, "white", H // 2 - 120, .1), (FR, "BIG DOGMA · AI STUDIO | MK", 44, "0xf2c14e", H // 2 + 10, .4),
         (FR, "Every frame generated with AI", 30, "0x9a9a9a", H // 2 + 80, .6)]
vf = ",".join(f"drawtext=fontfile={f}:text='{t}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for f, t, s, c, y, a in lines)
run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={CARD}", "-vf",
     f"drawbox=x=(iw-200)/2:y={H // 2 - 170}:w=200:h=6:color=0xf2c14e:t=fill,{vf}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"{T}/card.mp4"])
parts = []
for i, s in enumerate(S):
    p = f"{T}/s{i}.mp4"; parts.append(p)
    run(["ffmpeg", "-v", "error", "-y", "-i", s, "-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=24,setsar=1",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", p])
d0 = dur(parts[0]); body = sum(dur(p) for p in parts); total = body + CARD
open(f"{T}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts + [f"{T}/card.mp4"]))
cap = lambda t, a, b: (f"drawtext=fontfile={FH}:text='{t}':fontsize=64:fontcolor=white:borderw=4:bordercolor=black@0.55:x=(w-tw)/2:y=210:"
                       f"enable='between(t,{a:.2f},{b:.2f})'")
vfx = ",".join([cap("AI could never…", 0.3, d0), cap("AI could.", d0, body),
                f"drawtext=fontfile={FR}:text='AI-generated':fontsize=28:fontcolor=white@0.85:box=1:boxcolor=black@0.35:boxborderw=8:x=w-tw-40:y=90:enable='lt(t,{body:.2f})'"])
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/list.txt", "-i", MUS, "-filter_complex",
     f"[0:v]{vfx}[v];[1:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st={total - 2:.3f}:d=2,loudnorm=I=-14:TP=-1.5[a]",
     "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
     "-movflags", "+faststart", OUT])
print(OUT, f"{total:.2f}s")
