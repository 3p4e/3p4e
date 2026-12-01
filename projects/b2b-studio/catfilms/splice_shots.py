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
main = N * SH - (N - 1) * XE; cs = main - 0.5
if os.environ.get("CS"): cs = float(os.environ["CS"])   # card start detected from the film (explainers have other shot timing)
cd = DUR - cs
ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24"]
def run(a): subprocess.run(a, check=True)
os.makedirs(OUT, exist_ok=True); T = f"{OUT}/t_{FID}"; os.makedirs(T, exist_ok=True)
base = f"{MAST}/{FID}.mp4" if os.path.exists(f"{MAST}/{FID}.mp4") else f"{SITE}/{FID}.mp4"
# neutral brand card (same as catfilms/sector_ml.neutral_card)
cy = H // 2 - (30 if social else 20); FH, FR = f"{FONTS}/Oswald-600.ttf", f"{FONTS}/Oswald-400.ttf"
L = [(FH, "BIG DOGMA", 84 if social else 72, "white", cy, .15), (FR, "AI STUDIO | MK", 40 if social else 32, "0xf2c14e", cy + (110 if social else 88), .5),
     (FR, "AI-generated video", 26 if social else 20, "0x9a9a9a", H - (120 if social else 40), .3)]
TOP = cy
CARD_LINE = os.environ.get("CARD_LINE", "")   # owner 2026-11-29: keep the film's own Macedonian tagline card, fix only the studio line
if CARD_LINE:   # same layout as catfilms/cut.card (tagline + "BIG DOGMA · AI STUDIO | MK" + demo note)
    def esc(t): return t.replace("\\", "\\\\").replace("'", "’").replace(":", "\\:").replace("%", "\\%").replace(",", "\\,")
    v = social; cy = H // 2 - (60 if v else 40); t = CARD_LINE; fs = 66 if v else 64; L = []; TOP = cy; maxw = W - 80
    if len(t) * 0.55 * fs > maxw and not v:
        fs = max(40, int(maxw / (0.55 * len(t))))
        if len(t) * 0.55 * fs > maxw:
            sp = [i for i, ch in enumerate(t) if ch == " "]; k = min(sp, key=lambda i: abs(i - len(t) / 2)) if sp else len(t)
            L.append((FH, t[:k], 48, "white", cy - 56, .15)); t = t[k + 1:]; fs = 48; TOP = cy - 56
    if v and len(t) > 15:
        sp = [i for i, ch in enumerate(t) if ch == " "]; k = min(sp, key=lambda i: abs(i - len(t) / 2)) if sp else len(t)
        L.append((FH, t[:k], 56, "white", cy - 70, .15)); t = t[k + 1:]; fs = 56; TOP = cy - 70
    L += [(FH, t, fs, "white", cy, .15), (FR, "BIG DOGMA · AI STUDIO | MK", 34 if v else 30, "0xf2c14e", cy + (100 if v else 80), .5),
          (FR, "Демо филм. Сите кадри се генерирани со AI.", 24 if v else 19, "0x9a9a9a", H - (120 if v else 40), .3)]
    L = [(ft, esc(x), s_, c, y, a) for ft, x, s_, c, y, a in L]
vf = ",".join(f"drawtext=fontfile={ft}:text='{t}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for ft, t, s, c, y, a in L)
run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={cd:.3f}", "-vf",
     f"drawbox=x=(iw-160)/2:y={TOP - 34}:w=160:h=4:color=0xf2c14e:t=fill,{vf}", "-an"] + ENC + [f"{T}/card.mp4"])
# Overlay method (2026-11-29): the live film is the base; each new shot is laid over its own window [k*(5-XE), +5 s] with a 0.5 s
# alpha fade in and out (same length as the film's own crossfades), the neutral card over the old card from cs. Every other frame
# stays the live frame (cutting unchanged shots out of the live MP4 and re-chaining them drifted by 2 frames on some films).
FD = min(0.5, XE if XE > 0.1 else 0.25)
ins = ["-i", base]; fc = [f"[0:v]setpts=PTS-STARTPTS,scale={W}:{H},setsar=1,fps=24,format=yuv420p[b0]"]; cur = "b0"; j = 0
for i in sorted(REP):
    j += 1; st = i * (SH - XE); ins += ["-i", REP[i]]
    fc.append(f"[{j}:v]setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=24,trim=0:{SH},setpts=PTS-STARTPTS,"
              f"format=yuva420p,fade=t=in:st=0:d={FD}:alpha=1{'' if i == N - 1 else f',fade=t=out:st={SH - FD}:d={FD}:alpha=1'},setpts=PTS+{st:.4f}/TB[c{j}]")
    fc.append(f"[{cur}][c{j}]overlay=eof_action=pass:format=auto[o{j}]"); cur = f"o{j}"
j += 1; ins += ["-i", f"{T}/card.mp4"]
fc.append(f"[{j}:v]setpts=PTS-STARTPTS,setsar=1,fps=24,format=yuva420p,fade=t=in:st=0:d=0.5:alpha=1,setpts=PTS+{cs:.4f}/TB[c{j}]")
fc.append(f"[{cur}][c{j}]overlay=eof_action=pass:format=auto,format=yuv420p[out]"); cur = "out"
run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[out]", "-an", "-t", f"{DUR:.3f}"] + ENC + [f"{OUT}/{FID}_xx.mp4"])
for lg in ("mk", "en"):
    m = f"{HLS}/{FID}/a_{lg}/index.m3u8"
    if (m.startswith("http") and subprocess.run(["curl", "-sfI", m], stdout=subprocess.DEVNULL).returncode == 0) or os.path.exists(m): run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", m, "-c", "copy", f"{OUT}/{FID}_{lg}.m4a"])
    elif lg == "mk": run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{SITE}/{FID}.mp4", "-vn", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{FID}_mk.m4a"])
for f in os.listdir(T): os.remove(f"{T}/{f}")
os.rmdir(T)
print(FID, "spliced shots", sorted(REP), "base", os.path.basename(os.path.dirname(base)), "dur", DUR)
