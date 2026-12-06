#!/usr/bin/env python3
"""Targeted O1 fixes of finished car keyframes (6 Dec 2026), after the review of each film's contact sheet: HiDream-O1 instruction
editing with the keyframe itself as the only reference, so composition, car and light stay and only the named detail changes
(garbled shop signs, invented badges, stray characters). Positive wording only (house rule).
  fixes.json: [{"film": ..., "file": ..., "fix": "<instruction>", "seed": n}]
The original stays as <kf>/<film>/_orig/<file>; the fix is written to <kf>/<film>/_fix/<file> and only replaces the keyframe after review
(kf_o1fix.py <fixes.json> <kf dir> --apply <file> ...). Resume-safe.
  kf_o1fix.py <fixes.json> <kf dir> [--apply file ...]"""
import json, os, shutil, subprocess, sys, time
from PIL import Image
FX, KF = sys.argv[1], sys.argv[2]
PY, HD, REPO = "/workspace/venv_img/bin/python", "/workspace/hf/hidream", "/workspace/HiDream-O1-Image"
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def fit(src, dst, w, h):
    im = Image.open(src).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; im.crop((l, t, l + w, t + h)).save(dst)
if "--apply" in sys.argv:
    for f in sys.argv[sys.argv.index("--apply") + 1:]:
        x = [e for e in json.load(open(FX)) if e["file"] == f][0]; d = f"{KF}/{x['film']}"
        shutil.copy2(f"{d}/_fix/{f}", f"{d}/{f}"); log("APPLIED", f)
    sys.exit()
for x in json.load(open(FX)):
    d = f"{KF}/{x['film']}"; src = f"{d}/{x['file']}"; orig = f"{d}/_orig/{x['file']}"; out = f"{d}/_fix/{x['file']}"
    if os.path.exists(out): continue
    os.makedirs(f"{d}/_orig", exist_ok=True); os.makedirs(f"{d}/_fix/_raw", exist_ok=True)
    if not os.path.exists(orig): shutil.copy2(src, orig)
    w, h = Image.open(orig).size; gw, gh = (2048, 1152) if w > h else (1152, 2048); raw = f"{d}/_fix/_raw/{x['file']}"
    cmd = [PY, "inference.py", "--model_path", HD, "--prompt", x["fix"], "--output_image", raw, "--height", str(gh), "--width", str(gw),
           "--model_type", "full", "--seed", str(x.get("seed", 7)), "--ref_images", orig]
    t0 = time.time(); r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if not os.path.exists(raw): log("FAIL", x["file"], r.returncode, (r.stderr or r.stdout)[-600:]); continue
    fit(raw, out, w, h); log("FIXED", x["file"], f"{time.time() - t0:.1f}s")
log("O1FIX_END", FX)
