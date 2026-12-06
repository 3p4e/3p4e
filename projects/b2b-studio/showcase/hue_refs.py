#!/usr/bin/env python3
"""V9 paint references by hue rotation of the official red photo (6 Dec 2026, after O1 editing gave two-tone green / purple pickups).
Only the saturated red body pixels change hue (and brightness for the darker metallic paints); the black grille, flares, wheels, glass
and the white studio background stay as photographed.   hue_refs.py <refs/foton dir>"""
import sys, numpy as np
from PIL import Image
D = sys.argv[1]; src = Image.open(f"{D}/v9_fire-red.png").convert("RGB")
hsv = np.array(src.convert("HSV")).astype(float); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]   # PIL HSV: 0-255
red = ((h < 20) | (h > 232)) & (s > 30) & (v > 30)   # 30: the pale pink highlights on the doors too
# target: (hue 0-255, saturation scale, value scale)   Aurora Green = rich dark metallic green, Lightning Purple = deep metallic violet
for slug, (th, ss, vs) in {"green": (100, 0.85, 0.62), "purple": (196, 0.80, 0.70)}.items():
    o = hsv.copy(); o[..., 0] = np.where(red, th, h); o[..., 1] = np.where(red, np.clip(s * ss, 0, 255), s); o[..., 2] = np.where(red, v * vs, v)
    Image.fromarray(o.astype(np.uint8), "HSV").convert("RGB").save(f"{D}/v9_{slug}.png"); print(slug, int(red.sum()), "pixels recoloured")
