"""Do all keyframes show the same place from the same camera? python3 keyframe_match.py BASE.jpg OTHER.jpg ...
Few consistent points, or a shift above about 5, means the video model has to bend the walls between the pictures."""
import sys, cv2, numpy as np
def feat(p): return cv2.ORB_create(4000).detectAndCompute(cv2.resize(cv2.imread(p, 0), (1000, 562)), None)
base = feat(sys.argv[1]); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
for p in sys.argv[2:]:
    k, d = feat(p); g = [m[0] for m in bf.knnMatch(d, base[1], k=2) if len(m) == 2 and m[0].distance < .75 * m[1].distance]
    a = np.float32([k[x.queryIdx].pt for x in g]); b = np.float32([base[0][x.trainIdx].pt for x in g])
    H, ok = cv2.findHomography(a, b, cv2.RANSAC, 3) if len(g) >= 8 else (None, None)
    n = 0 if ok is None else int(ok.sum()); s = float(np.median(np.linalg.norm(a - b, axis=1)[ok.ravel() == 1])) if n else 999
    print(f"{'SAME' if n >= 200 and s < 5 else 'DIFFERENT'}  {p}: {n} consistent points, shift {s:.1f}")
