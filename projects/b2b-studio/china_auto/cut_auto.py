#!/usr/bin/env python3
"""Concept films for Chinese vehicle makers (owner 2026-11-29: "like the Foton Tunland", outreach wave 1).
One 16:9 film per brand from 4 AI clips (MAGI-2 / Seedance, animated from the maker's official images): 0.5 s crossfades,
an "AI concept" disclosure from frame 1 (same rule as foton_v2/cut_v2.py), a studio music bed (ACE-Step, owned outright) with fades,
and an end card: model, "Concept film · not commissioned by <brand>", BIG DOGMA · AI STUDIO | MK.
  cut_auto.py <out.mp4> <music.wav> "<model>" "<brand>" clip1.mp4[@seconds] clip2.mp4 [...]   (@3.0 = use only the first 3 s: cut before late shape drift)
"""
import os, sys, subprocess, tempfile
OUT, MUS, MODEL, BRAND, CLIPS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
HERE = os.path.dirname(os.path.abspath(__file__)); F = f"{HERE}/../brand/fonts"
FH, FR = f"{F}/Oswald-700.ttf", f"{F}/Oswald-400.ttf"
W, H, XF, CARD = (1080, 1920, 0.5, 3.5) if os.environ.get("VERTICAL") else (1920, 1080, 0.5, 3.5)   # VERTICAL=1: native 9:16 Reel
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def esc(t): return t.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%").replace(",", "\\,")
T = tempfile.mkdtemp(dir="/dev/shm")
# end card
lines = [(FH, MODEL, 76 if W > H else 84, "white", H // 2 - 70, .15), (FR, f"Concept film · not commissioned by {BRAND}", 30 if W > H else 34, "0xbdbdbd", H // 2 + 30, .35),
         (FR, "BIG DOGMA · AI STUDIO | MK", 34, "0xf2c14e", H // 2 + 95, .55)]
vf = ",".join(f"drawtext=fontfile={f}:text='{esc(t)}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for f, t, s, c, y, a in lines)
run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={CARD}", "-vf",
     f"drawbox=x=(iw-180)/2:y={H // 2 - 110}:w=180:h=5:color=0xf2c14e:t=fill,{vf}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", f"{T}/card.mp4"])
parts = [f"{T}/c{i}.mp4" for i in range(len(CLIPS))]
for c, p in zip(CLIPS, parts):   # normalise: 1920x1080 cover, 24 fps, no audio; optional trim
    c, _, cut = c.partition("@")
    run(["ffmpeg", "-v", "error", "-y", "-i", c] + (["-t", cut] if cut else []) + ["-an", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=24,setsar=1",
         "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", p])
parts.append(f"{T}/card.mp4"); ds = [dur(p) for p in parts]
ins = sum([["-i", p] for p in parts], []); fc = []; last = "[0:v]"; off = 0
for i in range(1, len(parts)):
    off += ds[i - 1] - XF; o = f"[x{i}]"; fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{o}"); last = o
total = sum(ds) - XF * (len(parts) - 1)
fc.append(f"{last}drawtext=fontfile={FR}:text='{esc('AI concept · generated with AI')}':fontsize=20:fontcolor=white@0.85:x=28:y=h-46:"
          f"enable='lt(t,{total - CARD:.2f})'[v]")
n = len(parts)
fc.append(f"[{n}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.8,afade=t=out:st={total - 2.5:.3f}:d=2.5,loudnorm=I=-14:TP=-1.5[a]")
run(["ffmpeg", "-v", "error", "-y"] + ins + ["-i", MUS, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
     "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT])
print(OUT, f"{total:.2f}s")
