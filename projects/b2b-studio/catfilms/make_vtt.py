# Subtitles (WebVTT) for the language films: Macedonian + English, timed exactly like the audio tracks built by sector_ml.py.
#   python3 make_vtt.py <subs out dir> new|old [ids...]      new = plan_more films (timing from the plan); old = plan + plan_regen films (card start detected in the live mp4)
import os, sys, re, json, glob, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); S = "/tmp/claude-0/-home-user-3p4e/50442171-da10-52d9-9948-b5cc07f6bc8a/scratchpad"; W0 = f"{S}/work"
OUT, MODE, ONLY = sys.argv[1], sys.argv[2], set(sys.argv[3:]); os.makedirs(OUT, exist_ok=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def layout(durs, main):
    starts, t = [], 0.6
    for i, d in enumerate(durs): t = max(t, 0.6 + i * main / max(1, len(durs))); starts.append(t); t += d + 0.35
    return starts, t
def ts(x): return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{x % 60:06.3f}"
def card_start(path, total):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-vf", "blackdetect=d=1.2:pix_th=0.16:pic_th=0.93", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    segs = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]
    segs = [x for x in segs if x[1] >= total - 0.15 and x[0] > total * 0.45]; return segs[0][0] if segs else None
def write(fid, lg, texts, starts, durs, total):
    open(f"{OUT}/{fid}.{lg}.vtt", "w", encoding="utf-8").write("WEBVTT\n\n" + "".join(f"{i + 1}\n{ts(s0)} --> {ts(min(total, s0 + d + 0.3))}\n{x}\n\n" for i, (s0, d, x) in enumerate(zip(starts, durs, texts))))
if MODE == "new":
    films = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(f"{HERE}/plan_more/cf_*.json"))]; VOMK, VOEN = f"{W0}/vo_more", f"{W0}/vo_en"; EN = json.load(open(f"{W0}/vo_en.json"))
else:
    FM, REG = {}, set()
    for d in ("plan", "plan_regen"):
        for p in sorted(glob.glob(f"{HERE}/{d}/*.json")):
            j = json.load(open(p, encoding="utf-8"))
            for x in (j if isinstance(j, list) else j.get("films", [j])):
                if isinstance(x, dict) and "vo_mk" in x: FM[x["id"]] = x; (REG.add(x["id"]) if d == "plan_regen" else None)
    films = [FM[k] for k in sorted(FM)]; VOEN = f"{W0}/vo_en_old"; EN = json.load(open(f"{W0}/vo_en_old.json"))
n_ok = 0
for f in films:
    fid = f["id"]
    if ONLY and fid not in ONLY: continue
    if os.path.exists(f"{OUT}/{fid}.mk.vtt") and os.path.exists(f"{OUT}/{fid}.en.vtt"): continue
    n = len(f["vo_mk"]); en = [f"{VOEN}/{fid}_l{i}.wav" for i in range(1, n + 1)]
    if fid not in EN or not all(os.path.exists(x) for x in en): print("skip (no english voice)", fid); continue
    if MODE == "new":
        k = len(f["shots"]); v = f["type"] == "social"; X = 0.04 if v else 0.5; main = k * 5.0 - (k - 1) * X
        mkl = [f"{VOMK}/{fid}_l{i}.wav" for i in range(1, n + 1)]
        if not all(os.path.exists(x) for x in mkl): print("skip (no mk voice)", fid); continue
        ms, mt = layout([dur(x) for x in mkl], main); total = main + max(3.0, mt - main + 0.8) - 0.5
    else:
        path = f"{W0}/vtt_tmp.mp4"
        try: urllib.request.urlretrieve(f"https://bigdogma.tech/films/{fid}.mp4", path)
        except Exception as e: print("skip (download)", fid); continue
        total = dur(path); cs = card_start(path, total); os.remove(path)
        if cs is None: print("skip (no card)", fid); continue
        main = cs + 0.5
        d = "vo_regen" if fid in REG else "vo"; mkl = [f"{S}/catfilms/{d}/{fid}_l{i}.wav" for i in range(1, n + 1)]
        if all(os.path.exists(x) for x in mkl): ms, _ = layout([dur(x) for x in mkl], main)
        else: mkl = None
    ed = [dur(x) for x in en]; es, te = layout(ed, main); tempo = 1.0
    if te - 0.35 > total - 0.3: tempo = min(1.25, (te - 0.35 - 0.6) / max(1.0, total - 0.3 - 0.6)); ed = [x / tempo for x in ed]; es, te = layout(ed, main)
    write(fid, "en", EN[fid], es, ed, total)
    if mkl: write(fid, "mk", f["vo_mk"], ms, [dur(x) for x in mkl], total)
    n_ok += 1
print("vtt written for", n_ok, "films")
