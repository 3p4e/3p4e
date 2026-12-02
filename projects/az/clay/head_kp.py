#!/usr/bin/env python3
"""Head position from body keypoints (RT-DETR person box + ViTPose, both Apache-2.0, via transformers).
heads(frames) -> per frame (cx, cy, r) in pixels, or None. Used by make_clay2 to smooth the reference performer's face
out of the depth guide (owner 1 Dec: the face must be AZ's)."""
import numpy as np, torch
from PIL import Image
from transformers import AutoProcessor, RTDetrForObjectDetection, VitPoseForPoseEstimation
_D = None
def _load():
    global _D
    if _D is None:
        dp = AutoProcessor.from_pretrained("PekingU/rtdetr_r50vd_coco_o365"); dm = RTDetrForObjectDetection.from_pretrained("PekingU/rtdetr_r50vd_coco_o365").cuda().eval()
        pp = AutoProcessor.from_pretrained("usyd-community/vitpose-base-simple"); pm = VitPoseForPoseEstimation.from_pretrained("usyd-community/vitpose-base-simple").cuda().eval()
        _D = (dp, dm, pp, pm)
    return _D
@torch.no_grad()
def heads(frames_bgr):
    dp, dm, pp, pm = _load(); out = []
    for f in frames_bgr:
        im = Image.fromarray(f[:, :, ::-1].copy()); W, H = im.size
        r = dp.post_process_object_detection(dm(**dp(images=im, return_tensors="pt").to("cuda")), target_sizes=torch.tensor([(H, W)]), threshold=0.4)[0]
        boxes = [b.tolist() for b, l in zip(r["boxes"], r["labels"]) if int(l) == 0]
        if not boxes: out.append(None); continue
        b = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])); bb = [[b[0], b[1], b[2] - b[0], b[3] - b[1]]]
        kp = pp.post_process_pose_estimation(pm(**pp(im, boxes=[bb], return_tensors="pt").to("cuda")), boxes=[bb])[0][0]
        P = kp["keypoints"].cpu().numpy(); S = kp["scores"].cpu().numpy()
        face = [i for i in range(5) if S[i] > 0.3]                 # nose, eyes, ears
        if not face: out.append(None); continue
        c = P[face].mean(0)
        sh = [i for i in (5, 6) if S[i] > 0.3]
        if len(face) >= 2: size = max(np.ptp(P[face][:, 0]), np.ptp(P[face][:, 1])) * 1.9
        else: size = 0.0
        if len(sh) == 2: size = max(size, 0.55 * np.hypot(*(P[5] - P[6])))
        size = float(np.clip(size, 0.06 * (b[3] - b[1]), 0.20 * (b[3] - b[1])))   # a head is 6-20 % of the body height
        out.append((float(c[0]), float(c[1] - 0.1 * size), float(size * 0.62)))
    return out

def smooth(hs, k=2):
    """median over neighbouring frames; gaps filled from the nearest detected frame"""
    idx = [i for i, h in enumerate(hs) if h]
    if not idx: return hs
    A = np.array([hs[min(idx, key=lambda j: abs(j - i))] for i in range(len(hs))], np.float32)
    return [tuple(np.median(A[max(0, i - k):i + k + 1], axis=0)) for i in range(len(A))]

@torch.no_grad()
def wrists(frames_bgr, every=1):
    """hand position per frame (v3 light pass: blades follow the rendered hands): mean of the visible wrists (COCO 9, 10),
    or None. Frames between samples (every > 1) take the nearest sampled value."""
    dp, dm, pp, pm = _load(); out = []
    for n, f in enumerate(frames_bgr):
        if n % every: out.append(None); continue
        im = Image.fromarray(f[:, :, ::-1].copy()); W, H = im.size
        r = dp.post_process_object_detection(dm(**dp(images=im, return_tensors="pt").to("cuda")), target_sizes=torch.tensor([(H, W)]), threshold=0.4)[0]
        boxes = [b.tolist() for b, l in zip(r["boxes"], r["labels"]) if int(l) == 0]
        if not boxes: out.append(None); continue
        b = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])); bb = [[b[0], b[1], b[2] - b[0], b[3] - b[1]]]
        kp = pp.post_process_pose_estimation(pm(**pp(im, boxes=[bb], return_tensors="pt").to("cuda")), boxes=[bb])[0][0]
        P = kp["keypoints"].cpu().numpy(); S = kp["scores"].cpu().numpy()
        w = [i for i in (9, 10) if S[i] > 0.3]
        out.append(tuple(P[w].mean(0).tolist()) if w else None)
    return out
