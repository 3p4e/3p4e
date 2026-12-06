#!/usr/bin/env python3
"""Targeted re-rolls of car keyframes (6 Dec 2026) after the review of each film's contact sheet: the keyframe is generated again by
HiDream-O1 with the same official reference photo(s) (one photo sent twice, as in the full run), a new seed and prompt wording aimed
at the detail found (garbled shop signs, invented badges, stray characters). Positive wording only (house rule).
O1's instruction editing (the keyframe as the only reference) was tried first on two frames: it over-sharpened the whole image into
a heavy HDR look and kept the defect, so it is not used.
  fixes.json: [{"film", "file", "seed", "prompt": "<full new prompt>", ["refs": [...]]}]   (size from the spec; refs too unless given,
  e.g. a close-up crop of the reference for a detail shot, or [] for text only)
The fix is written to <kf>/<film>/_fix/<file>; it replaces the keyframe only after review (--apply; the original goes to _orig/).
  kf_o1fix.py <fixes.json> <kf dir> [--apply file ...]"""
import json, os, shutil, subprocess, sys, time
from PIL import Image
FX, KF = sys.argv[1], sys.argv[2]; C = os.path.dirname(os.path.abspath(FX))
PY, HD, REPO = "/workspace/venv_img/bin/python", "/workspace/hf/hidream", "/workspace/HiDream-O1-Image"
SPEC = {k["file"]: k for s in ("spec_dongfeng.json", "spec_foton.json") for k in json.load(open(f"{C}/{s}"))["keyframes"]}
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def fit(src, dst, w, h):
    im = Image.open(src).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; im.crop((l, t, l + w, t + h)).save(dst)
if "--apply" in sys.argv:
    for f in sys.argv[sys.argv.index("--apply") + 1:]:
        d = f"{KF}/{SPEC[f]['film']}"; os.makedirs(f"{d}/_orig", exist_ok=True)
        if not os.path.exists(f"{d}/_orig/{f}"): shutil.copy2(f"{d}/{f}", f"{d}/_orig/{f}")
        shutil.copy2(f"{d}/_fix/{f}", f"{d}/{f}"); log("APPLIED", f)
    sys.exit()
for x in json.load(open(FX)):
    k = SPEC[x["file"]]; d = f"{KF}/{k['film']}"; out = f"{d}/_fix/{x['file']}"
    if os.path.exists(out): continue
    os.makedirs(f"{d}/_fix/_raw", exist_ok=True)
    gw, gh = (2048, 1152) if k["w"] > k["h"] else (1152, 2048); raw = f"{d}/_fix/_raw/{x['file']}"
    refs = list(x["refs"] if "refs" in x else (k.get("refs") or [])); refs = refs * 2 if len(refs) == 1 else refs   # a fix may set its own refs
    cmd = [PY, "inference.py", "--model_path", HD, "--prompt", x["prompt"], "--output_image", raw, "--height", str(gh), "--width", str(gw),
           "--model_type", "full", "--seed", str(x["seed"])] + (["--ref_images"] + refs + ["--shift", "1"] if refs else [])
    t0 = time.time(); r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    if not os.path.exists(raw): log("FAIL", x["file"], r.returncode, (r.stderr or r.stdout)[-600:]); continue
    fit(raw, out, k["w"], k["h"]); log("FIXED", x["file"], f"{time.time() - t0:.1f}s")
log("O1FIX_END", FX)
