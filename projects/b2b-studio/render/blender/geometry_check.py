#!/usr/bin/env python3
"""Did an AI clip keep the exact shape? Compares every frame with the edge and id guides from passes.py.

  geometry_check.py CLIP GUIDES --truth BLENDER_CLIP [--sheet out.jpg]      exit code 1 = failed

found = share of the true part edges that the clip shows in the right place (1.5 pixels at 1280x704), on the object only.
A frame passes at 90 % or more of what the finished Blender film itself reaches in that frame; the clip passes when 98 % of its frames pass.
The report names the parts that fail most. The thresholds are ours: set on one true film, one broken LTX clip and one mistimed clip.
Limits: a clip with the right shape at the wrong moment also fails; it cannot see an ADDED part, so a person still counts the parts on the sheet (clip left, true part map right).
Clip, truth and guides need the same start and frame rate. A 1280x720 clip is cropped to 704 (same camera)."""
import argparse, collections, glob, json, os, sys
import cv2, numpy as np


def frames(p, w, h):
    c = cv2.VideoCapture(p)
    while True:
        ok, f = c.read()
        if not ok: return
        if f.shape[1] != w: f = cv2.resize(f, (w, round(f.shape[0] * w / f.shape[1])), interpolation=cv2.INTER_AREA)
        d = (f.shape[0] - h) // 2
        if d < 0: raise SystemExit(f"{p}: the picture shape does not match the guides")
        yield f[d:d + h]


def score(clip, guides, sheet=None):
    E = sorted(glob.glob(f"{guides}/edges/*.png")); out, tiles = [], []; parts = collections.defaultdict(lambda: [0, 0])
    if not E: raise SystemExit("no edge guides found")
    names = json.load(open(f"{guides}/parts.json")) if os.path.exists(f"{guides}/parts.json") else {}
    pal = np.array([c[::-1] for c in names.values()]); h, w = cv2.imread(E[0], 0).shape
    for k, (e, f) in enumerate(zip(E, frames(clip, w, h))):
        ids = cv2.imread(e.replace("/edges/", "/id/")); on = cv2.dilate((ids.max(2) > 12).astype("uint8"), np.ones((5, 5))) > 0
        g = (cv2.imread(e, 0) > 100) & on; b = cv2.GaussianBlur(f, (0, 0), 1)
        c = np.max([cv2.Canny(b[..., i], 18, 45) for i in range(3)], 0) > 0
        near = cv2.distanceTransform((~c).astype("uint8"), cv2.DIST_L2, 3) <= 1.5
        out.append(float(near[g].mean()) if g.any() else 1.0)
        if names and g.any():                        # which part does each edge pixel belong to?
            px, hit = ids[g].astype(int), near[g]; dist = np.abs(px[:, None] - pal[None]).max(2); who = np.where(dist.min(1) < 5, dist.argmin(1), -1)
            for i, n in enumerate(names): m = who == i; parts[n][0] += int(hit[m].sum()); parts[n][1] += int(m.sum())
        if sheet and k % 20 == 10: tiles.append(np.hstack([cv2.resize(x, (640, h * 640 // w)) for x in (f, ids)]))
    if sheet and tiles: cv2.imwrite(sheet, np.vstack(tiles))
    return np.array(out), {n: a / b for n, (a, b) in parts.items() if b > 2000}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("guides"); ap.add_argument("--truth", required=True); ap.add_argument("--sheet"); a = ap.parse_args()
    s, p = score(a.clip, a.guides, a.sheet); t, q = score(a.truth, a.guides); n = min(len(s), len(t)); r = s[:n] / np.maximum(t[:n], 1e-6)
    good = float((r >= .9).mean()); ok = good >= .98 and len(s) >= n and abs(len(s) - len(t)) <= 1
    print(f"found: clip {np.median(s):.2f}, true film {np.median(t):.2f}; frames that pass: {good:.0%} of {n}")
    worst = sorted((p[k] / q[k], k) for k in p if q.get(k, 0) > .3)[:5]; print("weakest parts:", ", ".join(f"{k} {v:.0%}" for v, k in worst) or "not measured")
    print("SHAPE KEPT, now count the parts by eye" if ok else "FAILED: shape not kept"); sys.exit(0 if ok else 1)
