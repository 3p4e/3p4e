#!/usr/bin/env python3
"""Reference segment -> grey clay layout, v2 (owner 30 Nov, after draft 1).
Differences from make_clay.py:
 - the energy blades are erased from every reference frame before depth (blade core + glow, inpainted), so the render
   gets only the man and the short hilt in his hands; all blades are drawn later by the light pass, the same in every shot;
 - 9:16 is a full-height crop that follows the subject (depth-weighted centre, smoothed) instead of grey padding;
 - 16:9 keeps the edge padding (the first frame fills it, and the renders came out full frame);
 - the exact mapping reference -> output is written to <out_v>.json so the light pass puts the blades in the same place.
usage: make_clay2.py <ref.mp4> <out_v.mp4> <out_h.mp4>"""
import sys, json, subprocess, os, cv2, numpy as np
sys.path.insert(0, "/workspace"); sys.path.insert(0, "/workspace/clay"); import light_pass as LP
from transformers import pipeline
from PIL import Image
src, ov, oh = sys.argv[1:4]
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
fr, _ = LP.frames(src)
# trim a black letterbox band at the top of the reference (shots 18, 23 have 46/75 px); the map keeps reference coordinates
TOP = max(int(np.argmax(f.mean(axis=(1, 2)) > 12)) for f in fr)
TOP = TOP if 8 < TOP < fr[0].shape[0] // 3 else 0
fr = [f[TOP:] for f in fr]
# v3: a hard cut early in the reference (shot 13 opens on a close-up) -> hold the first frame after the cut over the frames before it
_df = [float(np.abs(fr[i].astype(np.int16) - fr[i - 1].astype(np.int16)).mean()) for i in range(1, len(fr))]
CUT = next((i + 1 for i, v in enumerate(_df) if v > 45 and i + 1 <= 0.3 * len(fr)), 0)
if CUT: fr = [fr[CUT]] * CUT + fr[CUT:]
rh, rw = fr[0].shape[:2]

def erase_blades(f):
    m, rods = LP.blade_mask(f)
    q = m.copy()
    for a, b, w, _ in rods: cv2.line(q, tuple(int(v) for v in a), tuple(int(v) for v in b), 1, int(w) + 4)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv)
    glow = ((((h <= 22) | (h >= 165)) & (s >= 60) & (v >= 180)) | (f.min(2) >= 232)).astype(np.uint8)
    near = cv2.dilate(q, np.ones((15, 15), np.uint8))
    q = cv2.dilate(q, np.ones((7, 7), np.uint8)) | (glow & near)
    # inclusive pass for wide swing smears the light-pass filters reject: any white-hot area wrapped in red glow
    wh = (f.min(2) >= 222).astype(np.uint8); rg = cv2.dilate((((h <= 22) | (h >= 165)) & (s >= 60) & (v >= 170)).astype(np.uint8), np.ones((15, 15), np.uint8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(wh, 8)
    for i in range(1, n_):
        if st[i, 4] < 20 or st[i, 4] > 0.10 * f.shape[0] * f.shape[1]: continue
        c = lab == i
        if rg[c].mean() > 0.5: q[c] = 1
    q = cv2.dilate(q, np.ones((11, 11), np.uint8))          # v3: wider, the glow halo left brown residue in draft 2
    return (cv2.inpaint(f, q * 255, 7, cv2.INPAINT_TELEA) if q.any() else f), q

_er = [erase_blades(f) for f in fr]
clean = [e[0] for e in _er]; BMASK = [e[1] for e in _er]

import head_kp
HEADS = head_kp.smooth(head_kp.heads(clean))      # reference performer's head per frame (keypoints)

def head_mask(i):
    """the reference performer's head: its depth is smoothed so the guide keeps the head's place and turn and the AZ LoRA
    gives the face (owner 1 Dec: the face must be AZ's)"""
    m = np.zeros((rh, rw), np.float32); h = HEADS[i] if i < len(HEADS) else None
    if not h: return m
    cx, cy, r = h; cv2.ellipse(m, (int(cx), int(cy)), (int(r * 0.9), int(r * 1.1)), 0, 0, 360, 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), r * 0.25 + 1)

D = []; prev = None
for fi, f in enumerate(clean):
    d = np.array(pipe(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))["predicted_depth"], np.float32)
    d = cv2.resize(d, (rw, rh)); d = (d - d.min()) / (np.ptp(d) + 1e-6)
    bm = BMASK[fi]
    if bm.any():                                        # v3: the blade's place gets the surrounding depth (no object for the render)
        d = np.clip(cv2.inpaint(d.astype(np.float32), cv2.dilate(bm, np.ones((9, 9), np.uint8)) * 255, 9, cv2.INPAINT_TELEA), 0, 1)
    hm = head_mask(fi)
    if hm.any():                                        # keep the head's outline and depth, smooth away the facial features
        d = d * (1 - hm) + cv2.GaussianBlur(d, (0, 0), max(3.0, rh * 0.02)) * hm
    prev = d if prev is None else 0.85 * d + 0.15 * prev; D.append(prev)   # v3: was 0.6/0.4, ghosted fast spins

def clay(d):
    z = cv2.GaussianBlur(d, (0, 0), 1.2) * 60
    gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3)
    n = np.dstack([-gx, -gy, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.45, -0.55, 0.7]); L /= np.linalg.norm(L)
    s = np.clip((n * L).sum(2), 0, 1) * 0.75 + 0.2 + 0.1 * d
    return (np.clip(s, 0, 1) * 235).astype(np.uint8)

C = [clay(d) for d in D]
n = len(C); k = max(2, -(-(n - 1) // 8)); tgt = 8 * k + 1
C += [C[-1]] * (tgt - n); clean += [clean[-1]] * (tgt - n); D += [D[-1]] * (tgt - n)

# 9:16 crop that follows the subject: centre of the nearest 12 % of depth, smoothed, clamped
Wv, Hv = 704, 1280; sv = Hv / rh; cw = Wv / sv
cx = []
for d in D:
    m = d >= np.percentile(d, 88); ys, xs = np.nonzero(m)
    cx.append(float(np.median(xs)) if len(xs) else rw / 2)
cx = np.convolve(np.pad(cx, 6, mode="edge"), np.ones(13) / 13, mode="valid")
x0 = np.clip(cx - cw / 2, 0, rw - cw)
# 16:9: full-width crop that follows the subject vertically (head kept in the upper third), so the first frame and the
# video fill the whole frame without padding (owner 1 Dec: full screen, no fill-in of empty sides)
Wh, Hh = 1280, 704; sh = Wh / rw; chh = Hh / sh
hy = [h[1] if h else rh / 2 for h in (HEADS + [HEADS[-1]] * (len(C) - len(HEADS)) if HEADS else [None] * len(C))]
hy = np.convolve(np.pad(hy, 6, mode="edge"), np.ones(13) / 13, mode="valid")
y0 = np.clip(hy - 0.30 * chh, 0, rh - chh)

def to_v(img, i):
    M = np.float32([[sv, 0, -x0[i] * sv], [0, sv, 0]])
    return cv2.warpAffine(img, M, (Wv, Hv), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def to_h(img, i):
    M = np.float32([[sh, 0, 0], [0, sh, -y0[i] * sh]])
    return cv2.warpAffine(img, M, (Wh, Hh), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)

for out, W, H, fn in ((ov, Wv, Hv, lambda c, i: to_v(c, i)), (oh, Wh, Hh, lambda c, i: to_h(c, i))):
    vw = cv2.VideoWriter(out + ".tmp.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 24, (W, H))
    for i, c in enumerate(C): vw.write(cv2.cvtColor(fn(c, i), cv2.COLOR_GRAY2BGR))
    vw.release()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".tmp.mp4", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], check=True)
    os.remove(out + ".tmp.mp4")
kin = src.replace("ref/", "kf_in/").replace(".mp4", "")
cv2.imwrite(kin + "_v.png", to_v(clean[0], 0)); cv2.imwrite(kin + "_h.png", to_h(clean[0], 0))
json.dump({"ref": [rw, rh + TOP], "top": TOP, "cut": CUT, "v": {"s": sv, "x0": [float(v) for v in x0], "oy": float(-TOP * sv)},
           "h": {"s": sh, "y0": [float(v) + TOP for v in y0]}},
          open(ov.replace("_v.mp4", "_map.json"), "w"))
print(src, n, "->", tgt)
