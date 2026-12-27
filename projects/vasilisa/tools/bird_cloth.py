#!/usr/bin/env python3
"""S47 and S48: put the golden bird of S45 on the cloth the tsar is shown. Tracks the cloth, removes its small gold pattern, lays the painted bird on it with the folds' shading.
  bird_cloth.py S47 S47_in.mp4 out.mp4 | bird_cloth.py S48 S47_in.mp4 S48_in.mp4 out.mp4     (needs opencv; S45 painting in work/kf)"""
import subprocess, sys, os
import numpy as np, cv2
W, H = 1408, 768; CW, CH = 940, 1500; HERE = os.path.dirname(os.path.abspath(__file__))
QUAD = np.float32([[811, 303], [1047, 297], [1046, 712], [803, 628]])       # cloth above its border, first frame of S47: TL TR BR BL

def read(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).copy()
def write(v, p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", p], input=v.tobytes(), check=True)

def blur(x, s):
    """gaussian blur; wide ones on a quarter-size copy"""
    if s < 8: return cv2.GaussianBlur(x, (0, 0), s)
    h, w = x.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), s / 4), (w, h), interpolation=cv2.INTER_LINEAR)

def smooth(Hs, q0, s=2.5):
    """take the tremble out of the tracking: smooth the four corners over time"""
    q = np.float32(q0)[None]; P = np.array([cv2.perspectiveTransform(q, M)[0] for M in Hs]); n = len(P); t = np.arange(n); out = []
    for i in range(n):
        w = np.exp(-(t - i) ** 2 / (2 * s * s)); X = np.vstack([np.ones(n), t - i]).T; out.append(np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (P.reshape(n, 8) * w[:, None]))[0].reshape(4, 2))   # local straight-line fit
    return [cv2.getPerspectiveTransform(np.float32(q0), np.float32(o)) for o in out]

def bird():
    """bird, leaves and tail from the S45 painting: colour (needle and border left out) and matte, on a flat cloth canvas"""
    k = cv2.cvtColor(cv2.imread(f"{HERE}/../work/kf/S45.png"), cv2.COLOR_BGR2RGB).astype(np.float32)
    a = np.clip((k[..., 0] - k[..., 2] * .95 - 8) / 34, 0, 1)
    m = np.zeros(a.shape, np.uint8); cv2.fillPoly(m, [np.int32([[350, 560], [375, 340], [440, 300], [530, 300], [530, 262], [600, 244], [770, 244], [955, 290], [945, 345], [1010, 385], [1030, 312], [1212, 370], [1205, 420], [1175, 485], [1100, 510], [1085, 575], [700, 578], [600, 520], [500, 670], [380, 700], [350, 640]])], 1)
    n = np.zeros(a.shape, np.uint8); cv2.line(n, (1014, 238), (934, 392), 1, 9); a = a * m * (1 - n)
    x0, y0, x1, y1 = 350, 236, 1210, 700; k, a = k[y0:y1, x0:x1], a[y0:y1, x0:x1]
    w = 850; h = int((y1 - y0) * w / (x1 - x0) * 1.55); k = cv2.resize(k, (w, h), interpolation=cv2.INTER_CUBIC); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
    C = np.zeros((CH, CW, 3), np.float32); A = np.zeros((CH, CW), np.float32); X, Y = (CW - w) // 2, 370
    C[Y:Y + h, X:X + w] = k; A[Y:Y + h, X:X + w] = np.clip(a, 0, 1); C = C * A[..., None]
    return C, A

def track(v, q0, n):
    """homographies first frame -> frame i: points on the cloth followed frame by frame, new points picked when too few are left"""
    g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in v[:n]]; Hs = [np.eye(3)]; p0 = None; base = np.eye(3); low = 999
    def pick(i):
        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.int32(cv2.perspectiveTransform(np.float32(q0)[None], Hs[i])[0]), 255); m[(v[i][..., 0] > v[i][..., 1] * 1.6) & (v[i][..., 0] > 60)] = 0
        return cv2.goodFeaturesToTrack(g[i], 250, .01, 7, mask=cv2.erode(m, np.ones((9, 9), np.uint8)))
    for i in range(1, n):
        if p0 is None or len(p) < 60:
            p0 = pick(i - 1); base = Hs[i - 1]; p = p0
            if p0 is None or len(p0) < 8: break
        q, s, _ = cv2.calcOpticalFlowPyrLK(g[i - 1], g[i], p, None, winSize=(25, 25), maxLevel=3); b, s2, _ = cv2.calcOpticalFlowPyrLK(g[i], g[i - 1], q, None, winSize=(25, 25), maxLevel=3)
        ok = (s[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(b - p).max((1, 2)) < 1) & (q[:, 0, 0] < W - 3) & (q[:, 0, 1] < H - 3); p0, p = p0[ok], q[ok]
        if len(p) < 6: break
        low = min(low, len(p)); M = cv2.findHomography(p0, p, cv2.RANSAC, 2.5)[0] if v.shape[0] == 97 else np.vstack([cv2.estimateAffinePartial2D(p0, p)[0], [0, 0, 1]]); Hs.append(M @ base)
    print("frames", len(Hs), "fewest points", low); return smooth(Hs, q0)

def place(a, b):
    """where S47's cloth is in the first frame of S48 (same painting, closer): matched on its pattern"""
    s = cv2.SIFT_create(4000); m = np.zeros((H, W), np.uint8); m[260:520, 780:1060] = 255; ga, gb = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.cvtColor(b, cv2.COLOR_RGB2GRAY)
    ka, da = s.detectAndCompute(ga, m); kb, db = s.detectAndCompute(gb, None); k = [x for x, y in cv2.BFMatcher().knnMatch(da, db, k=2) if x.distance < .8 * y.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in k]), np.float32([kb[x.trainIdx].pt for x in k]), ransacReprojThreshold=5); print("matches", len(k), "good", int(inl.sum()), "scale", round(float(np.hypot(*M[0, :2])), 3))
    return cv2.transform(QUAD[None], M)[0].astype(np.float32)

def paint(v, q0, Hs, C, A, sc):
    B = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), np.float32(q0)); k = lambda n: int(n * sc) | 1
    for i, M in enumerate(Hs):
        f = v[i].astype(np.float32); T = M @ B; R, G, Bl = f[..., 0], f[..., 1], f[..., 2]
        reg = cv2.warpPerspective(np.full((CH, CW), 1, np.float32), T, (W, H))
        body = cv2.morphologyEx(((Bl > R * 1.15) & (reg > .5)).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k(41), k(41))))
        up = cv2.warpPerspective(np.vstack([np.ones((int(CH * .36), CW), np.float32), np.zeros((CH - int(CH * .36), CW), np.float32)]), T, (W, H), borderMode=cv2.BORDER_CONSTANT)
        ext = np.vstack([body, np.ones((90, W), np.uint8)]); low = cv2.morphologyEx(ext, cv2.MORPH_CLOSE, np.ones((k(85), 1), np.uint8))[:H]; inside = cv2.erode((reg > .5).astype(np.uint8), np.ones((k(9), k(9)), np.uint8), borderValue=1)
        low = low | inside; body = np.where((up > .5) & ((sc > 1) | (i < 30)), body, low)          # whole cloth, except near the tsar's hand
        reg = reg * body; gold = ((R - Bl * .62 > np.where(up > .5, 9, 6)) & (reg > .5)).astype(np.uint8)
        nn, lab, st, _ = cv2.connectedComponentsWithStats(((R > G * 1.32) & (R > 95) & (R > Bl * 1.25)).astype(np.uint8))   # hands: large areas of skin or sleeve
        hand = np.isin(lab, [j for j in range(1, nn) if st[j, 4] > 420 * sc * sc and up[lab == j].any()]).astype(np.uint8); hand = cv2.dilate(hand, np.ones((k(5), k(5)), np.uint8))
        gold = cv2.dilate(gold, np.ones((k(5), k(5)), np.uint8)) * (reg > .5) * (1 - hand)
        blue = ((Bl > R * 1.25) & (reg > .5) & (gold == 0) & (hand == 0)).astype(np.float32); num = np.zeros_like(f); den = np.zeros((H, W), np.float32)
        for s, wt in ((3.5, 1), (8, .05), (20, .002)):
            num += wt * blur(f * blue[..., None], s * sc); den += wt * blur(blue, s * sc)
        fill = num / np.maximum(den, 1e-6)[..., None]; s = cv2.GaussianBlur(gold.astype(np.float32), (0, 0), .8 * sc)[..., None] * (1 - hand[..., None]); f = f * (1 - s) + fill * s
        lum = blur(f.mean(2), 2 * sc); mean = blur(f.mean(2) * (reg > .5), 45 * sc) / np.maximum(blur((reg > .5).astype(np.float32), 45 * sc), .05)
        sh = np.clip(lum / np.maximum(mean, 1), .55, 1.4) ** .8
        ss = max(1, 2 / sc / 1.0); lod = cv2.GaussianBlur(C, (0, 0), ss * .6), cv2.GaussianBlur(A, (0, 0), ss * .6)
        a = np.clip(cv2.warpPerspective(lod[1], T, (W, H), flags=cv2.INTER_AREA), 0, 1) * (1 - cv2.GaussianBlur(hand.astype(np.float32), (0, 0), 1)); c = cv2.warpPerspective(lod[0], T, (W, H), flags=cv2.INTER_AREA) * (1 - cv2.GaussianBlur(hand.astype(np.float32), (0, 0), 1))[..., None]
        f = f * (1 - a[..., None]) + c * sh[..., None] * np.array([.98, .92, .82]); v[i] = np.clip(f, 0, 255).astype(np.uint8)
    return v

if __name__ == "__main__":
    C, A = bird(); v = read(sys.argv[2])
    if sys.argv[1] == "S47": write(paint(v, QUAD, track(v, QUAD, len(v)), C, A, 1), sys.argv[3])
    else: w = read(sys.argv[3]); q = place(v[0], w[0]); write(paint(w, q, track(w, q, 60), C, A, 2), sys.argv[4])
