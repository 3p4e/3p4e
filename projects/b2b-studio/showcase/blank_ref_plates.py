#!/usr/bin/env python3
"""Blank the lettering on the licence plates of the official reference photos (6 Dec 2026). O1 subject personalization copies the
reference's plate (e.g. the black "MAGE PHEV" plate) and renders it as garbled characters; prompt wording alone does not override it.
Each plate's rectangle was read from zoomed crops with pixel ticks ("box"), or is grown from a point inside it ("seed": the dark or
light blob around that point, the lettering merged by a closing). Inside the rectangle (an inset of its frame) every pixel that
differs from the plate's median colour (any channel) is inpainted, so the model sees a plain plate. Grille badges and body lettering stay.
  blank_ref_plates.py <refs dir> <out dir> <sheet.jpg> [file ...]"""
import os, sys, cv2, numpy as np
R, O, SHEET = sys.argv[1:4]; ONLY = set(sys.argv[4:])
P = {"dongfeng/dongfeng_b_mage.png": ("box", 670, 632, 742, 662), "dongfeng/dongfeng_c_huge.png": ("box", 1290, 559, 1415, 608),
     "dongfeng/dongfeng_d_vigo.png": ("box", 1553, 1005, 1696, 1062), "dongfeng/dongfeng_e_box.png": ("box", 1766, 903, 1898, 968), "dongfeng/dongfeng_f_mage.png": ("box", 1135, 623, 1254, 671),
     "dongfeng/dongfeng_k_courage.png": ("box", 1407, 991, 1588, 1056), "foton/g7_blue-mountain.png": ("box", 547, 778, 686, 846),
     "foton/g7_blue-studio.png": ("box", 372, 638, 522, 697), "foton/v7_aurora-green.png": ("box", 115, 228, 170, 253),
     "foton/v7_fire-red.png": ("box", 115, 227, 176, 254), "foton/v9_fire-red.png": ("box", 113, 225, 171, 249),
     "foton/v9_flare-white.png": ("box", 113, 225, 170, 251)}
def seed(im, cx, cy, hw, hh, tone):
    x0, y0 = max(0, cx - 2 * hw), max(0, cy - 2 * hh); win = cv2.cvtColor(im[y0:cy + 2 * hh, x0:cx + 2 * hw], cv2.COLOR_BGR2GRAY)
    m = ((win < 75) if tone == "dark" else (win > 185)).astype(np.uint8) * 255
    k = max(3, hh // 3); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); i = lab[cy - y0, cx - x0]
    if i == 0: return None
    x, y, w, h, _ = st[i]; return x0 + x, y0 + y, x0 + x + w, y0 + y + h
tiles = []
for f, spec in P.items():
    if ONLY and f not in ONLY: continue
    im = cv2.imread(f"{R}/{f}"); box = spec[1:5] if spec[0] == "box" else seed(im, *spec[1:])
    out = im.copy(); note = "NOT FOUND"
    if box:
        x0, y0, x1, y1 = map(int, box); ix, iy = max(2, (x1 - x0) // 20), max(2, (y1 - y0) // 8)
        p = im[y0 + iy:y1 - iy, x0 + ix:x1 - ix]; base = np.median(p.reshape(-1, 3), axis=0)   # colour distance, so red lettering on a dark plate counts too
        txt = (np.abs(p.astype(int) - base).max(axis=2) > 30).astype(np.uint8) * 255; txt = cv2.dilate(txt, np.ones((3, 3), np.uint8), iterations=2)
        out[y0 + iy:y1 - iy, x0 + ix:x1 - ix] = cv2.inpaint(p, txt, 5, cv2.INPAINT_TELEA); note = f"plate {x0},{y0}-{x1},{y1}"
    else: x0, y0, x1, y1 = spec[1] - 2 * spec[3], spec[2] - 2 * spec[4], spec[1] + 2 * spec[3], spec[2] + 2 * spec[4]
    os.makedirs(os.path.dirname(f"{O}/{f}"), exist_ok=True); cv2.imwrite(f"{O}/{f}", out)
    w, h = x1 - x0, y1 - y0; X0, Y0, X1, Y1 = max(0, x0 - w), max(0, y0 - h), x1 + w, y1 + h
    a, b = im[Y0:Y1, X0:X1].copy(), out[Y0:Y1, X0:X1]; cv2.rectangle(a, (x0 - X0, y0 - Y0), (x1 - X0, y1 - Y0), (0, 0, 255), 1); s = 300 / a.shape[1]
    t = np.hstack([cv2.resize(a, None, fx=s, fy=s), np.zeros((round(a.shape[0] * s), 6, 3), np.uint8), cv2.resize(b, None, fx=s, fy=s)])
    t = np.vstack([np.zeros((18, t.shape[1], 3), np.uint8), t]); cv2.putText(t, f"{os.path.basename(f)} {note}", (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    tiles.append(t); print(f, note)
Wt = max(t.shape[1] for t in tiles); Ht = max(t.shape[0] for t in tiles)
tiles = [np.pad(t, ((0, Ht - t.shape[0]), (0, Wt - t.shape[1]), (0, 0))) for t in tiles]
if len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(SHEET, np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]))
