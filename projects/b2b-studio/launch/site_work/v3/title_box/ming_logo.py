#!/usr/bin/env python3
"""Logo style keyframes with Ming-Image-0.2-Design image-edit (owner 6 Dec), from the real mark (logo_src.png). 'real' = the mark itself."""
import json, os, glob, shutil, subprocess, time
from PIL import Image, ImageFilter, ImageChops
K = "/workspace/logo/kf"; os.makedirs(K, exist_ok=True); SRC = "/workspace/logo_src.png"; shutil.copy(SRC, f"{K}/lg_real.png")
for e in json.load(open("/workspace/logo_kf.json")):
    dst = f"{K}/{e['dst']}"
    if os.path.exists(dst): continue
    tmp = f"/workspace/logo/tmp_{e['dst'][:-4]}"; os.makedirs(tmp, exist_ok=True); t0 = time.time()
    r = subprocess.run(["/workspace/venv_img/bin/python", "infer.py", "--model", "/workspace/hf/ming", "--task", "image-edit", "--input-image", SRC,
                        "--prompt", e["prompt"], "--seed", "7", "--output-dir", tmp, "--local-files-only"], cwd="/workspace/Ming-Image", capture_output=True, text=True)
    o = sorted(glob.glob(f"{tmp}/**/*.png", recursive=True), key=os.path.getmtime)
    if o:
        # likeness lock (owner 6 Dec): every style keeps the exact strokes of the real mark, so the morphs stay natural.
        # The style is kept only on the original strokes plus a soft glow halo; everything else goes back to pure black.
        src = Image.open(SRC).convert("L"); st = Image.open(o[-1]).convert("RGB").resize(src.size, Image.LANCZOS)
        core = src.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(9))
        halo = core.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .55))
        m = ImageChops.lighter(core.filter(ImageFilter.GaussianBlur(2)), halo)
        Image.composite(st, Image.new("RGB", src.size), m).save(dst); print("OK", e["dst"], round(time.time() - t0), flush=True)
    else: print("FAIL", e["dst"], r.returncode, (r.stderr or r.stdout)[-1500:], flush=True)
