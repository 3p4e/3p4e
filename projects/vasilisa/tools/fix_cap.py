#!/usr/bin/env python3
"""S47: the servant behind the cloth kept the smooth white head of the stage model. Paint it as a dark brown cloth cap, frame by frame (bright, colourless pixels in the head's box only).
  fix_cap.py in.mp4 out.mp4"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
a, b = sys.argv[1:3]; W, H = 1408, 768; X0, Y0, X1, Y1 = 960, 225, 1130, 312
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy(); cap = np.array([.52, .27, .17]); n = []
for f in v:
    r = f[Y0:Y1, X0:X1].astype(float); lum = r.mean(2); R, G, B = r[..., 0] + 1, r[..., 1], r[..., 2]
    w = np.clip((lum - 48) / 40, 0, 1) * np.clip((G / R - .74) / .06, 0, 1) * np.clip((1.02 - B / R) / .1, 0, 1) * np.clip((B / R - .40) / .08, 0, 1); n.append(int((w > .5).sum()))
    im = Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.3)); s = np.asarray(im, float)[..., None] / 255
    yy = np.arange(Y1 - Y0)[:, None, None]; xx = np.arange(X1 - X0)[None, :, None]; s = s * np.clip(yy / 6, 0, 1) * np.clip((Y1 - Y0 - yy) / 10, 0, 1) * np.clip(xx / 8, 0, 1) * np.clip((X1 - X0 - xx) / 8, 0, 1)
    shade = (lum[..., None] / 255) ** 1.6 * 255 * cap; f[Y0:Y1, X0:X1] = np.clip(r * (1 - s) + shade * s, 0, 255)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", b], input=v.tobytes(), check=True)
print("pixels painted per frame", min(n), max(n))
