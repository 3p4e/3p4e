#!/usr/bin/env python3
"""Slop regeneration, review sheets (Mumbai server): per shot one image, rows = original (from the film) / A / B, 5 frames each
(0.5, 1.5 … 4.5 s into the shot), so the candidates can be judged against the original at a glance. Also keyframe sheets.
  regen_sheet.py shots <regen_jobs.json> <clips dir> <out dir> [keys...]
  regen_sheet.py kf <regen_jobs.json> <kf dir> <kf_q dir> <out dir>      original keyframe | Qwen edit, 4 pairs per image
"""
import json, os, sys, subprocess
SITE = os.environ.get("SITE", "/opt/stacks/bigdogma-site/site/films"); MAST = os.environ.get("MAST", "/opt/bd_masters/catfilms_v3")
def run(a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
mode = sys.argv[1]; R = json.load(open(sys.argv[2]))["shots"]
if mode == "shots":
    CL, OUT = sys.argv[3], sys.argv[4]; keys = sys.argv[5:] or sorted(R); os.makedirs(OUT, exist_ok=True)
    for key in keys:
        s = R[key]; fid = s["film"]; base = f"{MAST}/{fid}.mp4" if os.path.exists(f"{MAST}/{fid}.mp4") else f"{SITE}/{fid}.mp4"
        rows = [("orig", base, s["start"])] + [(c, f"{CL}/{key}_{c}.mp4", 0.0) for c in ("A", "B") if os.path.exists(f"{CL}/{key}_{c}.mp4")]
        if len(rows) == 1 or os.path.exists(f"{OUT}/{key}.jpg"): continue
        w = 256 if not s["social"] else 144
        parts = []
        for name, src, off in rows:
            p = f"{OUT}/_{key}_{name}.jpg"
            run(["ffmpeg", "-nostdin", "-y", "-ss", f"{off + 0.5:.2f}", "-t", "4.6", "-i", src, "-vf",
                 f"fps=1,scale={w}:-2,tile=5x1:padding=2,drawtext=text='{name}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6", "-frames:v", "1", p]); parts.append(p)
        run(["ffmpeg", "-nostdin", "-y"] + sum([["-i", p] for p in parts], []) + ["-filter_complex", "".join(f"[{i}]" for i in range(len(parts))) + f"vstack={len(parts)}", f"{OUT}/{key}.jpg"])
        for p in parts: os.remove(p)
else:
    KF, KQ, OUT = sys.argv[3], sys.argv[4], sys.argv[5]; os.makedirs(OUT, exist_ok=True)
    pairs = []
    for key, s in sorted(R.items()):
        for k in ("start", "end"):
            f = s["job"].get(k)
            if f and os.path.exists(f"{KQ}/{os.path.splitext(f)[0]}_q.jpg"): pairs.append((f, f"{KF}/{f}", f"{KQ}/{os.path.splitext(f)[0]}_q.jpg"))
    for i in range(0, len(pairs), 4):
        grp = pairs[i:i + 4]; parts = []
        for f, a, b in grp:
            p = f"{OUT}/_{i}_{len(parts)}.jpg"
            run(["ffmpeg", "-nostdin", "-y", "-i", a, "-i", b, "-filter_complex",
                 f"[0]scale=480:-2[a];[1]scale=480:-2[b];[a][b]hstack,drawtext=text='{os.path.splitext(f)[0]}':x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6", p]); parts.append(p)
        run(["ffmpeg", "-nostdin", "-y"] + sum([["-i", p] for p in parts], []) + ["-filter_complex", "".join(f"[{j}]scale=960:-2[s{j}];" for j in range(len(parts))) + "".join(f"[s{j}]" for j in range(len(parts))) + f"vstack={len(parts)}", f"{OUT}/kf_{i // 4:03d}.jpg"])
        for p in parts: os.remove(p)
print("sheets done")
