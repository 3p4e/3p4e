# Multi-language sector films (owner 2026-11-28): ONE language-neutral picture + one audio track per language.
# Works from the already published Macedonian film (no clips needed):
#   <out>/<id>_xx.mp4   picture only: published film up to the end card, then a neutral card (brand line + AI disclosure, no slogan)
#   <out>/<id>_mk.m4a   the published Macedonian audio (voice + music)
#   <out>/<id>_en.m4a   English: Kokoro voice (work/vo_en) on the same music, same layout rules as cut.py, fitted to the picture length
#   python3 sector_ml.py <published mp4 dir> <out> [film ids...]
import os, sys, re, json, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); S = "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad"; W0 = f"{S}/work"
PUB, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); ONLY = set(sys.argv[3:]); os.makedirs(OUT, exist_ok=True)
OLD = bool(os.environ.get("OLD"))      # the older 166 studio films (plan/ + plan_regen/): music in catfilms/music, English lines in work/vo_en_old, timing taken from the published file
VO = {"mk": f"{W0}/vo_more", "en": f"{W0}/vo_en_old" if OLD else f"{W0}/vo_en"}; MUS = f"{S}/catfilms/music" if OLD else f"{W0}/music"
FH = f"{S}/brand/fonts/Oswald-600.ttf"; FR = f"{S}/brand/fonts/Oswald-400.ttf"
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "24"]
def run(a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def layout(lines, main):
    starts, t = [], 0.6
    for i, l in enumerate(lines): t = max(t, 0.6 + i * main / max(1, len(lines))); starts.append(t); t += dur(l) + 0.35
    return starts, t
def card_start(src, total):
    """Where the dark end card begins in a published film (blackdetect: the card is a near-black frame with a little text); None if not found."""
    for pic in (0.93, 0.85):   # second pass: cards with more text (fewer dark pixels)
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-vf", f"blackdetect=d=1.0:pix_th=0.16:pic_th={pic}", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        segs = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]
        segs = [x for x in segs if x[1] >= total - 0.15 and x[0] > total * 0.45]
        if segs: return segs[0][0]
    return max(total * 0.6, total - 4.0)   # not found: treat the last 4 s as the card
def neutral_card(W, H, d, out):
    v = H > W; cy = H // 2 - (30 if v else 20)
    L = [(FH, "BIG DOGMA", 84 if v else 72, "white", cy, .15), (FR, "AI STUDIO | MK", 40 if v else 32, "0xf2c14e", cy + (110 if v else 88), .5),
         (FR, "AI-generated video", 26 if v else 20, "0x9a9a9a", H - (120 if v else 40), .3)]
    vf = ",".join(f"drawtext=fontfile={ft}:text='{t}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.3))'" for ft, t, s, c, y, a in L)
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b0d:s={W}x{H}:r=24:d={d:.2f}", "-vf", f"drawbox=x=(iw-160)/2:y={cy - 34}:w=160:h=4:color=0xf2c14e:t=fill,{vf}", "-an"] + ENC + [out])
def one(f):
    fid = f["id"]; src = f"{PUB}/{fid}.mp4"
    if not os.path.exists(src): return "no published film"
    if all(os.path.exists(f"{OUT}/{fid}_{x}") for x in ("xx.mp4", "mk.m4a", "en.m4a")): return "exists"
    n = len(f["shots"]); v = f["type"] == "social"; W, H = (720, 1280) if v else (1280, 720); X = 0.04 if v else 0.5; SH = 5.0
    main = n * SH - (n - 1) * X
    mk = [f"{VO['mk']}/{fid}_l{i}.wav" for i in range(1, len(f["vo_mk"]) + 1)]; en = [f"{VO['en']}/{fid}_l{i}.wav" for i in range(1, len(f["vo_mk"]) + 1)]
    if not all(os.path.exists(x) for x in (en if OLD else mk + en)) or not os.path.exists(f"{MUS}/{fid}.wav"): return "no audio yet"
    if OLD:
        total = dur(src); cs = card_start(src, total)
        if cs is None: return "end card not found"
        cd = total - cs; main = cs + 0.5            # head = published film up to the card, so that head + card = total
    else: st, t = layout(mk, main); cd = max(3.0, t - main + 0.8); total = main + cd - 0.5
    T = f"{OUT}/tmp"; os.makedirs(T, exist_ok=True)
    # picture: published film up to where the Macedonian card starts to fade in, then the neutral card
    head = f"{T}/{fid}_h.mp4"; card = f"{T}/{fid}_c.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", f"{main - 0.5:.3f}", "-an"] + ENC + [head]); neutral_card(W, H, cd, card)
    lst = f"{T}/{fid}.txt"; open(lst, "w").write(f"file '{head}'\nfile '{card}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{OUT}/{fid}_xx.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", f"{OUT}/{fid}_mk.m4a"])
    # English: lay the lines out on the same picture; if they run past the end, speed all of them up a little (max +25 %)
    ens, te = layout(en, main); tempo = 1.0
    if te - 0.35 > total - 0.3: tempo = min(1.25, (te - 0.35 - 0.6) / max(1.0, total - 0.3 - 0.6))
    if tempo > 1.0:
        en2 = []
        for i, l in enumerate(en):
            o = f"{T}/{fid}_e{i}.wav"; run(["ffmpeg", "-v", "error", "-y", "-i", l, "-af", f"atempo={tempo:.3f}", o]); en2.append(o)
        en = en2; ens, te = layout(en, main)
    a = ["ffmpeg", "-v", "error", "-y", "-i", f"{MUS}/{fid}.wav"] + sum([["-i", l] for l in en], [])
    fc = [f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(s * 1000)}|{int(s * 1000)},volume=1.6[l{i}]" for i, s in enumerate(ens)]
    fc.append("".join(f"[l{i}]" for i in range(len(en))) + f"amix=inputs={len(en)}:normalize=0,apad=whole_dur={total:.2f}[vo]")
    fc.append("[vo]asplit[vo1][vo2]")
    fc.append(f"[0:a]atrim=0:{total:.2f},asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.3,afade=t=out:st={total - 1.6:.2f}:d=1.6[m]")
    fc.append("[m][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]")
    fc.append(f"[md][vo2]amix=inputs=2:normalize=0,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5:LRA=9[out]")
    run(a + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", f"{OUT}/{fid}_en.m4a"])
    for x in glob.glob(f"{T}/{fid}*"): os.remove(x)
    return f"OK {total:.1f}s tempo {tempo:.2f}"
if OLD:
    FM = {}
    for d in ("plan", "plan_regen"):                    # plan_regen overrides: those films were re-voiced from new text
        for p in sorted(glob.glob(f"{HERE}/{d}/*.json")):
            j = json.load(open(p, encoding="utf-8")); 
            for x in (j if isinstance(j, list) else j.get("films", [j])):
                if isinstance(x, dict) and "vo_mk" in x: FM[x["id"]] = x
    films = [FM[k] for k in sorted(FM)]
else: films = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(f"{HERE}/plan_more/cf_*.json"))]
_DF = os.environ.get("DONEFILE") or f"{os.path.dirname(OUT)}/ml_done.txt"
DONE = set(open(_DF).read().split()) if os.path.exists(_DF) else set()   # already swapped live
for f in films:
    if ONLY and f["id"] not in ONLY: continue
    if f["id"] in DONE: continue
    r = one(f); print(f["id"], r, flush=True)
