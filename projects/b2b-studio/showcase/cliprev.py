#!/usr/bin/env python3
"""Clip review sheet: one row per clip of a film, 6 frames across the 5 s (0.2 1.0 2.0 3.0 4.0 4.9), labelled.
usage: cliprev.py <film> <out.jpg> [h|v]"""
import sys, glob, os, re, subprocess, tempfile
from PIL import Image, ImageDraw
f, out = sys.argv[1], sys.argv[2]; asp = sys.argv[3] if len(sys.argv) > 3 else "h"
clips = sorted(c for c in glob.glob(f"/workspace/showcase/out/{f}/*.mp4") if re.search(rf"_s\d+_{asp}(_c\d+)?\.mp4$", os.path.basename(c)))
T = [0.2, 1.0, 2.0, 3.0, 4.0, 4.9]; W = 300 if asp == "h" else 150
rows = []
for c in clips:
    ims = []
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(T):
            p = f"{d}/{i}.png"; subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", c, "-frames:v", "1", p])
            if os.path.exists(p):
                im = Image.open(p).convert("RGB"); ims.append(im.resize((W, round(W * im.height / im.width))))
    if not ims: continue
    h = ims[0].height; row = Image.new("RGB", (len(ims) * (W + 4), h + 18), "black")
    for i, im in enumerate(ims): row.paste(im, (i * (W + 4), 18))
    ImageDraw.Draw(row).text((4, 3), os.path.basename(c) + "   t = " + "  ".join(map(str, T)), fill="yellow"); rows.append(row)
S = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), "black"); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(out, quality=84); print(out, S.size, len(rows))
