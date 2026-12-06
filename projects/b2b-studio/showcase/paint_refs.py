#!/usr/bin/env python3
"""Paint references for the Foton Tunland V9 (6 Dec 2026). Most V9 films are painted in colours with no official photo (Phantom Black,
Aurora Green, ...). With the red + white photos O1 picked one of the two (a "Phantom Black" pickup came out white) or mixed them; one
photo sent twice keeps its colour. So each paint gets its own reference: O1 instruction editing repaints the official red studio photo
(plate already blank), everything else kept. The results are reviewed, then used as the film's reference (sent twice).
  paint_refs.py <out dir> [slug ...]"""
import os, subprocess, sys, time
from PIL import Image
OUT = os.path.abspath(sys.argv[1]); ONLY = set(sys.argv[2:]); os.makedirs(f"{OUT}/_raw", exist_ok=True)
PY, HD, REPO = "/workspace/venv_img/bin/python", "/workspace/hf/hidream", "/workspace/HiDream-O1-Image"
SRC = "/workspace/carkf/refs/foton/v9_fire-red.png"
PAINTS = {"black": "Phantom Black, a deep glossy metallic black", "green": "Aurora Green, a rich dark metallic green",
          "grey": "Titanium Grey, a dark metallic gunmetal grey", "blue": "Diamond Blue, a vivid metallic blue",
          "purple": "Lightning Purple, a deep metallic violet", "silver": "Galaxy Silver, a bright metallic silver"}
for slug, paint in PAINTS.items():
    if ONLY and slug not in ONLY: continue
    dst = f"{OUT}/v9_{slug}.png"; raw = f"{OUT}/_raw/v9_{slug}.png"
    if os.path.exists(dst): continue
    p = (f"Repaint the entire body of this pickup in {paint}, the bonnet, doors, front bumper and load bed all in the same colour. Keep the "
         "pickup's shape, grille, FOTON lettering, LED lights, black wheel-arch flares, black wheels, slim roof rails and black sports bar, "
         "the bare roof, the blank dark plate, the plain white studio background and the camera angle exactly the same; the grille, "
         "flares and wheels stay black.")
    t0 = time.time(); r = subprocess.run([PY, "inference.py", "--model_path", HD, "--prompt", p, "--output_image", raw, "--height", "1152",
        "--width", "2048", "--model_type", "full", "--seed", os.environ.get("SEED", "7"), "--ref_images", SRC], cwd=REPO, capture_output=True, text=True)
    if not os.path.exists(raw): print("FAIL", slug, (r.stderr or r.stdout)[-400:], flush=True); continue
    im = Image.open(raw).convert("RGB"); im.save(dst); print("OK", slug, f"{time.time() - t0:.0f}s", im.size, flush=True)
