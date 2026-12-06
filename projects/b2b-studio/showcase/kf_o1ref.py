#!/usr/bin/env python3
"""HiDream-O1-Image keyframes from a spec, with official reference photos where given (car-maker films, 6 Dec 2026).
  no refs   : text-to-image, full model, 2048x1152 / 1152x2048
  refs (1)  : instruction editing on the reference ("--ref_images r")          REFMODE=edit (default for one photo)
  refs (2+) : subject-driven personalization, the subject from all references ("--ref_images r1 r2 ...", --shift 1 as in the README)
  REFMODE=dup sends a single reference twice to get the personalization path (the A/B test decides which mode is used).
Every image is resized and centre-cropped to the spec size. Resume-safe; raw outputs are kept in <out>/_raw.
usage: kf_o1ref.py <spec.json> <out dir> [file ...]"""
import json, os, subprocess, sys, time
from PIL import Image
SPEC, OUT = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[3:])
PY, HD, REPO = "/workspace/venv_img/bin/python", "/workspace/hf/hidream", "/workspace/HiDream-O1-Image"
REFMODE = os.environ.get("REFMODE", "edit")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def fit(src, dst, w, h):
    im = Image.open(src).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; im.crop((l, t, l + w, t + h)).save(dst)
for k in json.load(open(SPEC))["keyframes"]:
    if ONLY and k["file"] not in ONLY: continue
    d = os.path.join(OUT, k["film"]); os.makedirs(f"{d}/_raw", exist_ok=True); dst = f"{d}/{k['file']}"
    if os.path.exists(dst): continue
    land = k["w"] > k["h"]; gw, gh = (2048, 1152) if land else (1152, 2048); raw = f"{d}/_raw/{k['file']}"
    refs = list(k.get("refs") or [])
    if any(not os.path.exists(r) for r in refs): log("SKIP (reference missing)", k["file"]); continue   # e.g. a paint ref being redone
    if len(refs) == 1 and REFMODE == "dup": refs = refs * 2
    cmd = [PY, "inference.py", "--model_path", HD, "--prompt", k["prompt"], "--output_image", raw, "--height", str(gh), "--width", str(gw),
           "--model_type", "full", "--seed", str(k.get("seed", 7))]
    if refs: cmd += ["--ref_images"] + refs + (["--shift", "1"] if len(refs) > 1 else [])
    t0 = time.time(); r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if not os.path.exists(raw): log("FAIL", k["file"], r.returncode, (r.stderr or r.stdout)[-800:]); continue
    fit(raw, dst, k["w"], k["h"]); log("OK", k["file"], f"refs={len(refs)}", f"{time.time() - t0:.1f}s")
log("O1REF_END", SPEC)
