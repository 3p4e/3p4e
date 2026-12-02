#!/usr/bin/env python3
"""AZ face on first frames, crop method (owner 1 Dec, after draft 3: the whole-frame Qwen edit barely touched small faces).
  prep  <src_dir> <work_dir>          find the head (RT-DETR + ViTPose), cut a square around it, enlarge to 1024 px, write
                                      work/crops/<name>.png + work/boxes.json + work/jobs.json (for kf_face.py)
  paste <src_dir> <work_dir> <out_dir> scale each edited crop back and blend it in with a soft oval mask; frames without a
                                      detected head (or a failed edit) are copied unchanged
Run prep/paste with the LTX venv python (transformers + cv2); run kf_face.py on work/jobs.json in between (ComfyUI up)."""
import sys, os, json, glob, shutil
import cv2, numpy as np
sys.path.insert(0, "/workspace/clay")
mode, src, work = sys.argv[1:4]
os.makedirs(f"{work}/crops", exist_ok=True); os.makedirs(f"{work}/edited", exist_ok=True)
PROMPT = ("Give the man in image 1 the face and head of the man in images 2 and 3: a bald man with a smooth closely shaved head and "
          "light dark stubble, his eyes, nose, mouth, jaw and ears. Keep the head angle, the gaze direction, the expression, the light "
          "and shadows, the neck, collar and background of image 1 exactly as they are. Realistic photograph, natural skin texture.")
S = 1024
if mode == "prep":
    import head_kp
    boxes, jobs = {}, []
    for f in sorted(glob.glob(f"{src}/*.png")):
        n = os.path.basename(f); im = cv2.imread(f); H, W = im.shape[:2]
        h = head_kp.heads([im])[0]
        if not h: continue
        cx, cy, r = h; side = int(max(4.2 * r, 160)); side = min(side, H, W)
        x0 = int(np.clip(cx - side / 2, 0, W - side)); y0 = int(np.clip(cy - side * 0.45, 0, H - side))
        crop = cv2.resize(im[y0:y0 + side, x0:x0 + side], (S, S), interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(f"{work}/crops/{n}", crop)
        boxes[n] = [x0, y0, side, float(cx - x0), float(cy - y0), float(r)]
        jobs.append({"src": f"{work}/crops/{n}", "dst": f"{work}/edited/{n}", "prompt": PROMPT, "seed": 17})
    json.dump(boxes, open(f"{work}/boxes.json", "w")); json.dump(jobs, open(f"{work}/jobs.json", "w"))
    print("PREP", len(jobs), "faces of", len(glob.glob(f"{src}/*.png")))
elif mode == "paste":
    out = sys.argv[4]; os.makedirs(out, exist_ok=True)
    boxes = json.load(open(f"{work}/boxes.json")); done = 0
    for f in sorted(glob.glob(f"{src}/*.png")):
        n = os.path.basename(f); im = cv2.imread(f); e = f"{work}/edited/{n}"
        if n not in boxes or not os.path.exists(e): shutil.copy(f, f"{out}/{n}"); continue
        x0, y0, side, hx, hy, r = boxes[n]
        ed = cv2.resize(cv2.imread(e), (side, side), interpolation=cv2.INTER_AREA)
        m = np.zeros((side, side), np.float32)
        cv2.ellipse(m, (int(hx), int(hy)), (int(r * 1.25), int(r * 1.55)), 0, 0, 360, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), max(2.0, r * 0.3))[..., None]
        reg = im[y0:y0 + side, x0:x0 + side].astype(np.float32)
        # match the edited face's colour to the frame around it (mean/std per channel inside the mask)
        w = m[..., 0] > 0.5
        if w.sum() > 50:
            for c in range(3):
                a, b = ed[..., c][w].astype(np.float32), reg[..., c][w]
                ed = ed.astype(np.float32); ed[..., c] = (ed[..., c] - a.mean()) / (a.std() + 1e-3) * b.std() + b.mean()
        im[y0:y0 + side, x0:x0 + side] = np.clip(reg * (1 - m) + ed.astype(np.float32) * m, 0, 255).astype(np.uint8)
        cv2.imwrite(f"{out}/{n}", im); done += 1
    print("PASTE", done, "faces pasted into", len(glob.glob(f"{src}/*.png")), "frames")
