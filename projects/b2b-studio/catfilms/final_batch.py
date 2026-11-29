#!/usr/bin/env python3
"""Final slop + end-card batch on the GPU box (/workspace/rg), owner 2026-11-29.
Builds every film that still needs a new version, exactly once:
  - films with A/B picks (picks.json: shot -> "A" | "B" | "keep") that are not live yet (swapped.txt = already swapped),
  - films whose end card still says "... · Скопје" (skopje.txt), not swapped yet: card line fixed to "BIG DOGMA · AI STUDIO | MK".
The film's own Macedonian tagline is kept on the card (CARD_LINE from lines_mk.json) whenever it is known.
Base = /workspace/films/<id>.mp4 (downloaded from the live site if missing). Shot count n from regen_jobs.json, else from the
duration (16:9: D = 4.5n + 0.5 + 2.5, social: D = 4.96n + 0.04 + 2.5); films whose duration does not fit are skipped and reported.
Output: spl/, hls_new/<id>/, mp4_new/<id>.mp4, and final_ok.txt (one id per line) for the swap.
  final_batch.py [--only id,id] [--jobs 6]
"""
import json, os, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
R = json.load(open("regen_jobs.json"))["shots"]; P = json.load(open("picks.json")); LINES = json.load(open("lines_mk.json"))
SW = set(open("swapped.txt").read().split()); SK = set(open("skopje.txt").read().split())
os.environ.update(SITE="/workspace/films", MAST="/none", HLS="https://bigdogma.tech/films/hls", FONTS="/workspace/rg/fonts")
for d in ("spl", "hls_new", "mp4_new"): os.makedirs(d, exist_ok=True)
def sh(x, env=None): return subprocess.run(x, capture_output=True, text=True, env=env)
def probe(f, e): return sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", e, "-of", "csv=p=0", f]).stdout.strip()
def dur(f): return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())
picked = {R[k]["film"] for k, v in P.items() if v in ("A", "B") and k in R}
DONE = set(open("final_ok.txt").read().split()) if os.path.exists("final_ok.txt") else set()
films = sorted((picked | SK) - SW - DONE)
if opt("--only"): films = [f for f in films if f in opt("--only").split(",")]
print(len(films), "films", flush=True)
def one(fid):
    live = f"/workspace/films/{fid}.mp4"
    if not os.path.exists(live):
        r = sh(["curl", "-sfL", "-A", "Mozilla/5.0 (X11; Linux x86_64) bigdogma-batch", "-o", live + ".part", f"https://bigdogma.tech/films/{fid}.mp4"])
        if r.returncode: return f"DL FAIL {fid} curl {r.returncode}"
        os.rename(live + ".part", live)
    D = dur(live); w, h = map(int, probe(live, "stream=width,height").split(",")[:2]); social = h > w
    ks = [k for k in R if R[k]["film"] == fid]
    if ks: n = R[ks[0]]["n"]
    else:
        x = (D - 2.5 - (0.04 if social else 0.5)) / (4.96 if social else 4.5); n = round(x)
        if abs(x - n) > 0.03 or n < 2: return f"SKIP {fid} duration {D:.2f} does not fit a shot count ({x:.2f})"
    # card start: formula (shots of 5 s) unless the film's own dark end card starts elsewhere (explainers): blackdetect on the last 12 s
    cs_f = n * 5.0 - (n - 1) * (0.04 if social else 0.5) - 0.5
    bd = sh(["ffmpeg", "-nostdin", "-ss", f"{max(0, D - 12):.2f}", "-i", live, "-vf", "blackdetect=d=0.8:pic_th=0.90:pix_th=0.12", "-an", "-f", "null", "-"]).stderr
    import re; st = [max(0, D - 12) + float(x) for x in re.findall(r"black_start:([0-9.]+)", bd)]
    cs_d = st[-1] - 0.5 if st else None
    if cs_d is None and not (1.0 < D - cs_f < 7): return f"SKIP {fid} no card found"
    use_cs = cs_d if (cs_d is not None and abs(cs_d - cs_f) > 0.15) else None
    if use_cs is not None and any(R[k]["k"] * (5.0 - (0.04 if social else 0.5)) + 5.0 > use_cs + 0.01 for k in ks if P.get(k) in ("A", "B")):
        return f"SKIP {fid} card at {use_cs:.2f} overlaps a replaced shot (shot plan off)"
    rep = [f"{R[k]['k']}=/workspace/out/{k}_{P[k]}.mp4" for k in ks if P.get(k) in ("A", "B")]
    env = dict(os.environ, CARD_LINE=LINES.get(fid, "")) if (fid in SK or fid in LINES) else dict(os.environ)
    if use_cs is not None: env["CS"] = f"{use_cs:.3f}"
    if not os.path.exists(f"spl/{fid}_xx.mp4"):
        r = sh(["python3", "splice_shots.py", fid, str(n), f"{D:.3f}", "spl"] + rep, env)
        if r.returncode: return f"SPLICE FAIL {fid} {r.stderr[-300:]}"
    langs = [L for L in ("mk", "en") if os.path.exists(f"spl/{fid}_{L}.m4a")]
    r = sh(["python3", "pack_sector_ml.py", "spl", "hls_new", ",".join(langs), fid])
    if r.returncode: return f"PACK FAIL {fid} {r.stderr[-300:]}"
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"spl/{fid}_xx.mp4", "-i", live, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "21",
        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", f"mp4_new/{fid}.mp4"])
    dx = dur(f"spl/{fid}_xx.mp4"); d2 = dur(f"mp4_new/{fid}.mp4")
    if abs(dx - D) > 0.05: return f"DUR MISMATCH {fid} live {D:.2f} new {dx:.2f}"
    with open("final_ok.txt", "a") as fo: fo.write(fid + "\n")
    return f"OK {fid} cs {'det ' + env['CS'] if 'CS' in env else 'formula'} shots {[x.split('=')[0] + x[-5] for x in rep]} card {'line' if 'CARD_LINE' in env and env['CARD_LINE'] else 'neutral'} langs {langs} live {D:.2f} new {dx:.2f} mp4 {d2:.2f}"
with ThreadPoolExecutor(int(opt("--jobs", 6))) as ex:
    for m in ex.map(one, films): print(m, flush=True)
