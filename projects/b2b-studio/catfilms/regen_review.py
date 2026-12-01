#!/usr/bin/env python3
"""Slop regeneration review at the defect seconds (GPU box or Mumbai). One row per shot: original at t-0.6 / t / t+0.6 | candidate
at the same moments (t = each defect second of the shot, mapped into the clip). 4 shots per image, labelled, so a page can be judged
at a glance. Writes <out>/rev_<cand>_<nn>.jpg and <out>/rev_<cand>_index.json (image -> shot keys in row order).
  regen_review.py <regen_jobs.json> <clips dir> <out dir> <cand A|B|AB (orig|A|B at the defect second, 400 px)> [--films DIR] [--hls URL] [--only keys.txt]
Base film: DIR/<film>.mp4, else the live HLS master (env HLS or --hls, e.g. https://bigdogma.tech/films/hls).
"""
import json, os, sys, subprocess
a = sys.argv[1:]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
R = json.load(open(a[0]))["shots"]; CL, OUT, C = a[1], a[2], a[3]
FILMS = opt("--films", "/workspace/films"); HLS = opt("--hls", os.environ.get("HLS", "https://bigdogma.tech/films/hls"))
only = set(open(opt("--only")).read().split()) if opt("--only") else None
SKIP = set(open(opt("--skip")).read().split()) if opt("--skip") else set()   # e.g. shots that failed regen_match.py
os.makedirs(OUT, exist_ok=True)
def run(x): subprocess.run(x, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def base(fid): p = f"{FILMS}/{fid}.mp4"; return p if os.path.exists(p) else f"{HLS}/{fid}/master.m3u8"
def frame(src, t, w, out): run(["ffmpeg", "-nostdin", "-y", "-ss", f"{max(0, t):.2f}", "-i", src, "-frames:v", "1", "-vf", f"scale={w}:{w * 9 // 16 if w == 200 else 200}", out])
CS = ["A", "B"] if C == "AB" else [C]
keys = [k for k in sorted(R) if any(os.path.exists(f"{CL}/{k}_{c}.mp4") for c in CS) and (only is None or k in only)]
PER = 3 if C == "AB" else 4
rows, idx = [], {}
for k in keys:
    s = R[k]; W = (400 if C == "AB" else 200) if not s["social"] else (160 if C == "AB" else 112); tmp = f"{OUT}/_r_{k}"; parts = []
    d = s["defects"][0]; t = max(d["t"], s["start"] + 0.6); tc = min(4.9, max(0.1, t - s["start"]))   # first defect, after the incoming crossfade
    if k in SKIP: continue
    try:
        if C == "AB":   # original | A | B at the defect second
            frame(base(s["film"]), t, W, f"{tmp}_o.png"); parts.append(f"{tmp}_o.png")
            for c in CS:
                if os.path.exists(f"{CL}/{k}_{c}.mp4"): frame(f"{CL}/{k}_{c}.mp4", tc, W, f"{tmp}_{c}.png"); parts.append(f"{tmp}_{c}.png")
            lab = f"{k} t{t:g} sev{d['sev']} | orig | " + " | ".join(c for c in CS if os.path.exists(f"{CL}/{k}_{c}.mp4"))
        else:
            for i, dt in enumerate((-0.6, 0, 0.6)): frame(base(s["film"]), t + dt, W, f"{tmp}_o{i}.png"); parts.append(f"{tmp}_o{i}.png")
            for i, dt in enumerate((-0.6, 0, 0.6)): frame(f"{CL}/{k}_{C}.mp4", min(4.95, max(0, tc + dt)), W, f"{tmp}_c{i}.png"); parts.append(f"{tmp}_c{i}.png")
            lab = f"{k} t{t:g} sev{d['sev']}  | orig x3 | {C} x3"
        n = len(parts)
        run(["ffmpeg", "-nostdin", "-y"] + sum([["-i", p] for p in parts], []) + ["-filter_complex",
             "".join(f"[{i}]" for i in range(n)) + f"hstack={n},pad=iw:ih+22:0:22:black,drawtext=text='{lab}':x=4:y=3:fontsize=16:fontcolor=yellow", f"{tmp}.png"])
        rows.append((k, f"{tmp}.png"))
    except subprocess.CalledProcessError: print("skip", k)
    for p in parts:
        if os.path.exists(p): os.remove(p)
for n in range(0, len(rows), PER):
    grp = rows[n:n + PER]; name = f"rev_{C}_{n // PER:02d}.jpg"
    # rows can differ in width (social vs 16:9): pad to the widest
    run(["ffmpeg", "-nostdin", "-y"] + sum([["-i", p] for _, p in grp], []) + ["-filter_complex",
         "".join(f"[{i}]pad=1200:ih:0:0:black[p{i}];" for i in range(len(grp))) + "".join(f"[p{i}]" for i in range(len(grp))) + f"vstack={len(grp)}" if len(grp) > 1 else "[0]pad=1200:ih:0:0:black",
         "-q:v", "4", f"{OUT}/{name}"])
    idx[name] = [k for k, _ in grp]
    for _, p in grp: os.remove(p)
json.dump(idx, open(f"{OUT}/rev_{C}_index.json", "w"), indent=1); print(len(rows), "shots,", len(idx), "pages ->", OUT)
