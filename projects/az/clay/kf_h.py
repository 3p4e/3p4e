#!/usr/bin/env python3
"""16:9 first frames built from the 9:16 ones (same pose and look in both formats).
prep:  place the coloured 9:16 frame where its crop sits in the 16:9 frame (grey frame around it) and write Qwen jobs
merge: paste the original centre back over Qwen's extended frame with a soft seam
usage: kf_h.py prep|merge <out_dir> <clay_dir> <ids comma-separated>"""
import sys, os, json, cv2, numpy as np
mode, O, CO, ids = sys.argv[1], sys.argv[2], sys.argv[3], [x for x in sys.argv[4].split(",") if x]
KH = ("Make the blurred left and right parts of this photograph sharp and detailed: a sunny park with tall dark-green trees, blue sky, grass and the pale "
      "gravel path, continuing the centre naturally with the same light and perspective. The man and everything in the sharp centre stay exactly as they are.")
def place(sid):
    mp = json.load(open(f"{CO}/c{sid}_map.json")); rw, rh = mp["ref"]; sh = mp["h"]["s"]
    cw = 704 / mp["v"]["s"]; x = int(round(mp["h"]["ox"] + mp["v"]["x0"][0] * sh)); w = int(round(cw * sh)); h = int(round(rh * sh)); y = int(round(mp["h"]["oy"]))
    return x, y, w, h
os.makedirs(f"{O}/kf_canvas", exist_ok=True); os.makedirs(f"{O}/kf_raw", exist_ok=True)
if mode == "prep":
    jobs = []
    for sid in ids:
        if not os.path.exists(f"{O}/kf/{sid}_v.png") or os.path.exists(f"{O}/kf/{sid}_h.png"): continue
        x, y, w, h = place(sid); base = cv2.imread(f"{O}/kf_in/{sid}_h.png"); H, W = base.shape[:2]
        v = cv2.resize(cv2.imread(f"{O}/kf/{sid}_v.png"), (w, h), interpolation=cv2.INTER_AREA)
        # sides = blurred mirror of the 9:16 frame's own edges (scene colours and light, no flat grey for Qwen to keep)
        ext = cv2.copyMakeBorder(v, max(0, y), max(0, H - y - h), max(0, x), max(0, W - x - w), cv2.BORDER_REFLECT)[:H, :W]
        can = cv2.GaussianBlur(ext, (0, 0), 18); can[y:y + h, x:x + w] = v
        cv2.imwrite(f"{O}/kf_canvas/{sid}_h.png", can)
        jobs.append({"src": f"{O}/kf_canvas/{sid}_h.png", "dst": f"{O}/kf_raw/{sid}_h.png", "prompt": KH})
    json.dump(jobs, open(f"{O}/kf_jobs_h.json", "w"))
else:
    for sid in ids:
        if not os.path.exists(f"{O}/kf_raw/{sid}_h.png") or os.path.exists(f"{O}/kf/{sid}_h.png"): continue
        x, y, w, h = place(sid); f = 24
        out = cv2.imread(f"{O}/kf_raw/{sid}_h.png").astype(np.float32); can = cv2.imread(f"{O}/kf_canvas/{sid}_h.png").astype(np.float32)
        m = np.zeros(out.shape[:2], np.float32); m[y:y + h, x + f:x + w - f] = 1; m = cv2.GaussianBlur(m, (0, 0), f / 2)[..., None]
        cv2.imwrite(f"{O}/kf/{sid}_h.png", (can * m + out * (1 - m)).clip(0, 255).astype(np.uint8))
