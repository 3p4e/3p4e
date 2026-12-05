#!/usr/bin/env python3
"""Keyframe comparison sheet: one row per shot, one column per model (same seed), labelled. Also a 100 % crop row to judge fine detail.
usage: kf_sheet.py <kf root> <seed> <out.jpg>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
R, SEED, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SHOTS = ["sec_yacht_s1_h", "sec_perfume_s1_h", "sec_evcharge_s2_h"]
MODELS = [("base", "NOW: Qwen-Image fp8, 8 steps"), ("qwen", "Qwen-Image-2512 bf16, 50 steps"), ("flux3", "FLUX 3 Klein bf16"),
          ("hidream", "HiDream-O1-Image, 50 steps"), ("ming", "Ming-Image-0.2-Design")]
W, H = 560, 315
try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
except Exception: F = ImageFont.load_default()
rows = []
for s in SHOTS:
    for crop in (False, True):
        row = Image.new("RGB", (W * len(MODELS), H + 22), "black"); d = ImageDraw.Draw(row)
        for i, (m, lab) in enumerate(MODELS):
            p = f"{R}/{m}/{s}.png" if m == "base" else f"{R}/{m}/{s}_{SEED}.png"
            if not os.path.exists(p): d.text((i * W + 6, 30), "missing", fill="red", font=F); continue
            im = Image.open(p).convert("RGB")
            if crop:   # centre crop at 1:1 pixels of a 1920-wide version
                im = im.resize((1920, round(1920 * im.height / im.width)), Image.LANCZOS)
                cx, cy = im.width // 2, im.height // 2; im = im.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2))
            else: im = im.resize((W, H), Image.LANCZOS)
            row.paste(im, (i * W, 22)); d.text((i * W + 6, 3), f"{lab}{'  (detail @1920)' if crop else ''}  {im.width}x{im.height if not crop else ''}", fill="yellow", font=F)
        rows.append(row)
sheet = Image.new("RGB", (W * len(MODELS), sum(r.height for r in rows)), "black"); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(OUT, quality=88); print(OUT, sheet.size)
