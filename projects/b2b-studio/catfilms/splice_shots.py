#!/usr/bin/env python3
"""Slop regeneration, step 4 (runs on the Mumbai server): put regenerated shots into a published film, picture only.
The film is rebuilt exactly like catfilms/cut.py (shot i = 5 s from i*(5-XE), crossfade XE = 0.5 s / 0.04 s social, 0.5 s into the card):
unchanged shots are cut from the film itself (identical frames), replaced shots come from the new clips, then the neutral brand card.
The MK/EN audio tracks are taken unchanged from the live HLS; catfilms/pack_sector_ml.py packs the new HLS.
  splice_shots.py <film id> <n shots> <duration> <out dir> <k>=<clip.mp4> [<k>=<clip.mp4> ...]      (k = 0-based shot index)
  -> <out>/<id>_xx.mp4, <id>_mk.m4a, <id>_en.m4a (if the live film has it)
"""
import os, sys, subprocess
FID, N, DUR, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
REP = {int(a.split("=")[0]): a.split("=", 1)[1] for a in sys.argv[5:]}
SITE = os.environ.get("SITE", "/opt/stacks/bigdogma-site/site/films"); MAST = os.environ.get("MAST", "/opt/bd_masters/catfilms_v3")
FONTS = os.environ.get("FONTS", "/opt/bd_work/regen/fonts"); HLS = os.environ.get("HLS", SITE + "/hls")   # on the GPU box: HLS=https://bigdogma.tech/films/hls
social = FID.split("_")[-1] == "social"; W, H = (720, 1280) if social else (1280, 720); XE = 0.04 if social else 0.5; SH = 5.0
main = N * SH - (N - 1) * XE; cs = main - 0.5; cd = DUR - cs
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24"]
def run(a): subprocess.run(a, check=True)
os.makedirs(OUT, exist_ok=True); T = f"{OUT}/t_{FID}"; os.makedirs(T, exist_ok=True)
base = f"{MAST}/{FID}.mp4" if os.path.exists(f"{MAST}/{FID}.mp4") else f"{SITE}/{FID}.mp4"
# neutral brand card (same as catfilms/sector_ml.neutral_card)
cy = H // 2 - (30 if social else 20); FH, FR = f"{FONTS}/Oswald-600.ttf", f"{FONTS}/Oswald-400.ttf"
L = [(FH, "BIG DOGMA", 84 if social else 72, "white", cy, .15), (FR, "AI STUDIO | MK", 40 if social else 32, "0xf2c14e", cy + (110 if social else 88), .5),
     (FR, "AI-generated video", 26 if social else 20, "0x9a9a9a", H - (120 if social else 40), .3)]
vf = ",".join(f"drawtext=fontfile={ft}:text='{t}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for ft, t, s, c, y, a in L)
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={cd:.3f}", "-vf",
     f"drawbox=x=(iw-160)/2:y={cy - 34}:w=160:h=4:color=0xf2c14e:t=fill,{vf}", "-an"] + ENC + [f"{T}/card.mp4"])
ins, fc = [], []
for i in range(N):
    if i in REP: ins += ["-i", REP[i]]; fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=24,trim=0:{SH},setpts=PTS-STARTPTS[v{i}]")
    else: ins += ["-ss", f"{i * (SH - XE):.3f}", "-t", f"{SH:.3f}", "-i", base]; fc.append(f"[{i}:v]scale={W}:{H},setsar=1,fps=24,trim=0:{SH},setpts=PTS-STARTPTS[v{i}]")
ins += ["-i", f"{T}/card.mp4"]; fc.append(f"[{N}:v]setsar=1,fps=24,setpts=PTS-STARTPTS[v{N}]")
cur = "v0"
for i in range(1, N + 1):
    d_ = XE if i < N else 0.5; off = i * (SH - XE) if i < N else main - 0.5
    fc.append(f"[{cur}][v{i}]xfade=transition=fade:duration={d_}:offset={off:.3f}[x{i}]"); cur = f"x{i}"
run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", f"[{cur}]", "-an", "-t", f"{DUR:.3f}"] + ENC + [f"{OUT}/{FID}_xx.mp4"])
for lg in ("mk", "en"):
    m = f"{HLS}/{FID}/a_{lg}/index.m3u8"
    if (m.startswith("http") and subprocess.run(["curl", "-sfI", m], stdout=subprocess.DEVNULL).returncode == 0) or os.path.exists(m): run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", m, "-c", "copy", f"{OUT}/{FID}_{lg}.m4a"])
    elif lg == "mk": run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{SITE}/{FID}.mp4", "-vn", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{FID}_mk.m4a"])
for f in os.listdir(T): os.remove(f"{T}/{f}")
os.rmdir(T)
print(FID, "spliced shots", sorted(REP), "base", os.path.basename(os.path.dirname(base)), "dur", DUR)
