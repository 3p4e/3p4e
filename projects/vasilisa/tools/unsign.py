#!/usr/bin/env python3
"""Paint out the signatures the image model invents: clone clean canvas from beside each one. Boxes are x0,y0,x1,y1 inside the bottom-right 370x105 corner.  unsign.py -> work/cand/kf_clean/"""
import glob, os, cv2, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../work/cand")
B = {"S08_3208": (245, 52, 358, 86), "S09_3209": (250, 60, 368, 98), "S11_3211": (268, 64, 335, 103), "S12_3212": (218, 60, 365, 102), "S23_3723": (243, 60, 337, 96), "S24_3224": (308, 76, 354, 103), "S27_3227": (232, 58, 352, 96), "S32_3932": (275, 72, 366, 103),
     "S40_3740": (258, 66, 348, 100), "S42_3242": (276, 74, 346, 103), "S43_3243": (252, 58, 340, 100), "S45_3245": (262, 62, 352, 102), "S48_3248": (236, 50, 358, 92), "S49_3249": (314, 86, 368, 103)}
os.makedirs(f"{R}/kf_clean", exist_ok=True); rows = []
for k, (x0, y0, x1, y1) in B.items():
    m = cv2.imread(f"{R}/kf/{k}.png"); H, W = m.shape[:2]; ox, oy = W - 370, H - 105; w, h = x1 - x0, y1 - y0; X, Y = ox + x0, oy + y0
    best = None
    for dx, dy in ((-w - 6, 0), (-w - 40, 0), (0, -h - 6), (-w // 2, -h - 8), (-w - 6, -h // 2)):   # the neighbour whose rim fits best
        s = m[Y + dy:Y + dy + h, X + dx:X + dx + w].astype(float); t = m[Y:Y + h, X:X + w].astype(float)
        rim = np.ones((h, w), bool); rim[5:-5, 5:-5] = False; d = (t - s)[rim]; off = d.mean(0); e = np.abs(d - off).mean()
        if best is None or e < best[0]: best = (e, s + off)
    a = np.zeros((h, w)); a[6:-4, 6:-6] = 1; a = cv2.GaussianBlur(a, (0, 0), 3)[..., None]; o = m.copy()
    o[Y:Y + h, X:X + w] = np.clip(best[1] * a + m[Y:Y + h, X:X + w] * (1 - a), 0, 255).astype(np.uint8); cv2.imwrite(f"{R}/kf_clean/{k}.png", o)
    c = np.hstack([m[oy:, ox:], o[oy:, ox:]]); rows.append(np.clip(c.astype(float) * 2, 0, 255).astype(np.uint8))
while len(rows) % 2: rows.append(rows[-1] * 0)
cv2.imwrite(f"{R}/unsign_check.jpg", np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]))
