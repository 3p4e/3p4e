#!/usr/bin/env python3
"""AZ energy-staff light pass: red energy blades taken frame by frame from the reference segment.
The motion-transfer render keeps the reference geometry (clay = reference padded to the target size), so a blade found in
reference frame i is mapped with the same scale/offset onto render frame i. Blade = bright red/orange glow plus white core,
kept only as elongated components near a white core (drops red clothing). Redrawn as white core + red glow, screen-blended.
Blade states follow the reference itself (one blade, second one ignites in part 2 at ~1.45 s).
usage: light_pass.py <ref.mp4> <render.mp4> <out.mp4> [--debug sheet.jpg]"""
import sys, json, subprocess, cv2, numpy as np

SMEAR_GLOW = "--smear-glow" in sys.argv
HAND_R = 0.14   # v4: a rod's hilt end must be within HAND_R*H of the rendered wrist (else it is dropped)

def blade_mask(f):
    """white-hot blade core (all channels near 255) that has red/orange glow next to it; rods are redrawn clean,
    fast-swing smears keep their (convex) streak shape. The app watermark / sky have no red glow and drop out."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = cv2.split(hsv)
    mn = f.min(2); core = (mn >= 232).astype(np.uint8)
    glow = (((h <= 22) | (h >= 165)) & (s >= 60) & (v >= 180)).astype(np.uint8)
    near = cv2.dilate(glow, np.ones((9, 9), np.uint8))
    # thin bright lines survive a top-hat, large overexposed areas (sky, sunlit ground) do not
    th = cv2.morphologyEx(mn, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    thin = ((th >= 35) & (mn >= 215)).astype(np.uint8)
    nc, lc, sc, _ = cv2.connectedComponentsWithStats(core, 8)
    ok_core = np.isin(lc, [j for j in range(1, nc) if sc[j, 4] <= 4000 and sc[j, 2] < 0.45 * f.shape[1]]).astype(np.uint8)
    m = cv2.morphologyEx(thin | ok_core, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m); rods = []; cand = []; glow_only = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] < 15: continue
        ys, xs = np.nonzero(lab == i)
        x0, y0, bw, bh = st[i, :4]; pad = 6
        sub = (lab[max(0, y0 - pad):y0 + bh + pad, max(0, x0 - pad):x0 + bw + pad] == i).astype(np.uint8)
        edge = (sub - cv2.erode(sub, np.ones((3, 3), np.uint8))) > 0                       # border of the bright shape
        gf = float(near[max(0, y0 - pad):y0 + bh + pad, max(0, x0 - pad):x0 + bw + pad][edge].mean())
        if gf < 0.5: continue                                         # a blade is wrapped in saturated red glow
        pts = np.vstack([xs, ys]).T.astype(np.float32)
        mu = pts.mean(0); ev, evec = np.linalg.eigh(np.cov(pts.T) + np.eye(2) * 1e-3); ax, nx = evec[:, 1], evec[:, 0]
        pr = (pts - mu) @ ax; w = float(np.percentile(np.abs((pts - mu) @ nx), 90)) * 2
        el = ev[1] / ev[0]
        if st[i, 4] < 400 and (el < 25 or w > 7): continue             # small bits must be thin lines (no sun speckles)
        if el < 2.5: continue                                         # round blobs are never blades
        if ev[1] / ev[0] >= 5 and w <= 12:                    # clean blade: a rod with rounded ends
            a = mu + ax * np.percentile(pr, 0.5); b = mu + ax * np.percentile(pr, 99.5); w = min(max(w, 3.0), 7.0)
            if np.hypot(*(b - a)) < 0.05 * f.shape[0]: continue      # short dashes are reflections, not blades
            cand.append((float(np.hypot(*(b - a))) * gf, ("rod", (a, b, w, skin_near(f, a) >= skin_near(f, b)))))
        else:                                                  # motion smear: smooth hull of the streak
            hull = cv2.convexHull(pts.astype(np.int32))
            if cv2.contourArea(hull) > 0.02 * f.shape[0] * f.shape[1] or pr.max() - pr.min() < 0.06 * f.shape[0]: continue
            if len(xs) < 0.35 * cv2.contourArea(hull): continue       # a smear fills its hull; scattered bright bits do not
            cand.append((float(pr.max() - pr.min()) * gf, ("smear", hull)))
    for _, (k, v_) in sorted(cand, key=lambda c: -c[0])[:2]:           # the staff has two blades at most
        if k == "rod": rods.append(v_)
        elif SMEAR_GLOW: pass   # v4: smear hulls read as flat polygons on the render (draft 5): dropped, only clean rods are drawn
        else: cv2.fillConvexPoly(keep, v_, 1, cv2.LINE_AA)
    return (glow_only if SMEAR_GLOW else keep), rods

def skin_near(f, p, r=16):
    x, y = int(p[0]), int(p[1]); y0, x0 = max(0, y - r), max(0, x - r); hsv = cv2.cvtColor(f[y0:y + r, x0:x + r], cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv); return int(((h <= 25) & (s >= 40) & (s <= 170) & (v >= 80) & (v <= 228)).sum())

def snap(img, A, B, hilt_a, H):
    """move the blade onto the AZ render's own pole (straight edges near the blade path, same angle) and stretch the tip
    over the pole's end; falls back to the reference line when no pole is found"""
    d = B - A; L = float(np.hypot(*d))
    if L < 12: return A, B
    d /= L; n = np.array([-d[1], d[0]])
    g = cv2.Canny(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 40, 120)
    cor = np.zeros_like(g); P, Q = A - d * 0.35 * L, B + d * 0.35 * L
    cv2.line(cor, tuple(int(v) for v in P), tuple(int(v) for v in Q), 255, max(8, int(0.05 * H)))
    ls = cv2.HoughLinesP(g & cor, 1, np.pi / 180, 18, minLineLength=max(10, 0.3 * L), maxLineGap=10)
    if ls is None: return A, B
    offs, prj = [], []
    for x1, y1, x2, y2 in np.asarray(ls).reshape(-1, 4):
        u = np.array([x2 - x1, y2 - y1], float); u /= np.hypot(*u) + 1e-6
        if abs(u @ d) < np.cos(np.radians(10)): continue
        for q in ((x1, y1), (x2, y2)):
            q = np.array(q, float) - A; offs.append(q @ n); prj.append(q @ d)
    if not offs: return A, B
    o = float(np.clip(np.median(offs), -0.04 * H, 0.04 * H)); A2, B2 = A + n * o, B + n * o
    if hilt_a: B2 = A2 + d * float(np.clip(max(prj), L, 1.35 * L))
    else:      A2 = B2 - d * float(np.clip(L - min(prj), L, 1.35 * L))
    return A2, B2

def render(img, M, H, G=None):
    """img uint8 BGR, M float mask 0..1 at img size; G = glow-only mask (smear trails: red glow at half strength, no core)"""
    t = max(2.0, H / 360)
    k = max(3, int(t * 1.5)) | 1
    core = cv2.GaussianBlur(cv2.erode((M > 0.5).astype(np.float32), np.ones((k, k))), (0, 0), 0.5 * t)
    g1 = cv2.GaussianBlur(M, (0, 0), 1.6 * t); g2 = cv2.GaussianBlur(M, (0, 0), 5 * t)
    red = np.array([0.16, 0.12, 1.0], np.float32)       # BGR
    L = (np.clip(g1 * 1.6, 0, 1)[..., None] * red * 0.95 + np.clip(g2 * 2.2, 0, 1)[..., None] * red * 0.55
         + np.clip(core * 1.5, 0, 1)[..., None] * np.array([0.88, 0.9, 1.0], np.float32))
    if G is not None and G.any():
        G = cv2.GaussianBlur(G, (0, 0), 2.5 * t); L = L + np.clip(G * 0.9, 0, 0.55)[..., None] * red
    L = np.clip(L, 0, 1); x = img.astype(np.float32) / 255
    return (255 * (1 - (1 - x) * (1 - L))).clip(0, 255).astype(np.uint8)

def frames(p):
    c = cv2.VideoCapture(p); out = []
    while True:
        ok, f = c.read()
        if not ok: return out, c.get(5)
        out.append(f)

def fill_gaps(det, maxgap=6):
    """frames where detection found no blade, between two frames that have the same number of rods, get the rods
    interpolated (motion blur / shade make the reference blade invisible for a few frames)"""
    has = [len(r) > 0 for _, r in det]
    for j in range(len(det)):
        if has[j] or det[j][0].any(): continue
        p_ = next((k for k in range(j - 1, max(-1, j - maxgap - 1), -1) if has[k]), None)
        n_ = next((k for k in range(j + 1, min(len(det), j + maxgap + 1)) if has[k]), None)
        if p_ is None or n_ is None or len(det[p_][1]) != len(det[n_][1]): continue
        t = (j - p_) / (n_ - p_); rods = []
        for ra in det[p_][1]:
            rb = min(det[n_][1], key=lambda r: np.hypot(*((r[0] + r[1]) / 2 - (ra[0] + ra[1]) / 2)))
            # keep the endpoints paired the same way round
            if np.hypot(*(rb[0] - ra[0])) > np.hypot(*(rb[1] - ra[0])): rb = (rb[1], rb[0], rb[2], not rb[3])
            rods.append((ra[0] * (1 - t) + rb[0] * t, ra[1] * (1 - t) + rb[1] * t, ra[2], ra[3]))
        det[j] = (det[j][0], rods)
    return det

def main():
    ref, ren, out = sys.argv[1:4]; dbg = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
    mp = json.load(open(sys.argv[sys.argv.index("--map") + 1])) if "--map" in sys.argv else None
    asp = sys.argv[sys.argv.index("--aspect") + 1] if "--aspect" in sys.argv else None
    R, _ = frames(ref); A, fps = frames(ren)
    if mp and mp.get("cut"): R = [R[mp["cut"]]] * mp["cut"] + R[mp["cut"]:]        # v3: same freeze as the guide
    H, W = A[0].shape[:2]; rh, rw = R[0].shape[:2]
    def T_at(i):
        if mp and asp == "v":
            sv = mp["v"]["s"]; x0 = mp["v"]["x0"][min(i, len(mp["v"]["x0"]) - 1)]
            return np.float32([[sv, 0, -x0 * sv], [0, sv, mp["v"]["oy"]]]), sv
        if mp and asp == "h" and "y0" in mp["h"]:
            sh = mp["h"]["s"]; y0 = mp["h"]["y0"][min(i, len(mp["h"]["y0"]) - 1)]
            return np.float32([[sh, 0, 0], [0, sh, -y0 * sh]]), sh
        if mp and asp == "h":
            return np.float32([[mp["h"]["s"], 0, mp["h"]["ox"]], [0, mp["h"]["s"], mp["h"]["oy"]]]), mp["h"]["s"]
        s_ = min(W / rw, H / rh); return np.float32([[s_, 0, (W - rw * s_) / 2], [0, s_, (H - rh * s_) / 2]]), s_
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    shots = []
    det = [blade_mask(r) for r in R]
    pres = []
    for m, rods in det:                                         # where blades are, per reference frame (dilated)
        q = m.copy()
        for ra, rb, w, _ in rods: cv2.line(q, tuple(int(v) for v in ra), tuple(int(v) for v in rb), 1, 3)
        pres.append(cv2.dilate(q, np.ones((25, 25), np.uint8)))
    def persists(j, q):                                         # a blade must also be near a blade in a neighbouring frame
        nb = [pres[k] for k in (j - 1, j + 1) if 0 <= k < len(pres)]
        return any((q & p).any() for p in nb)
    for j, (m, rods) in enumerate(det):
        n_, lab_, _, _ = cv2.connectedComponentsWithStats(m, 8)
        keep = np.zeros_like(m)
        for c in range(1, n_):
            q = (lab_ == c).astype(np.uint8)
            if persists(j, q): keep |= q
        kept = []
        for r_ in rods:
            q = np.zeros_like(m); cv2.line(q, tuple(int(v) for v in r_[0]), tuple(int(v) for v in r_[1]), 1, 3)
            if persists(j, q): kept.append(r_)
        det[j] = (keep, kept)
    det = fill_gaps(det)
    OFF = [np.zeros(2, np.float32)] * len(A); AW = [None] * len(A)
    if "--anchor" in sys.argv:                                  # v3: blades follow the rendered hands, the reference gives angle/length
        sys.path.insert(0, "/workspace/clay"); import head_kp
        rw_ = head_kp.wrists(R, 2); aw = head_kp.wrists(A, 2)
        AW = [aw[i - i % 2] for i in range(len(A))]
        raw = []
        for i in range(len(A)):
            j = min(i, len(R) - 1); r_ = rw_[j - j % 2] if j - j % 2 < len(rw_) else None; a_ = aw[i - i % 2]
            if r_ is None or a_ is None: raw.append(None); continue
            T0, _ = T_at(i); raw.append(np.array(a_, np.float32) - (T0[:, :2] @ np.array(r_, np.float32) + T0[:, 2]))
        idx = [i for i, v in enumerate(raw) if v is not None]
        if idx:
            F = np.array([raw[min(idx, key=lambda k: abs(k - i))] for i in range(len(A))], np.float32)
            F = np.array([np.median(F[max(0, i - 3):i + 4], axis=0) for i in range(len(F))], np.float32)
            lim = 0.25 * max(W, H); n_ = np.linalg.norm(F, axis=1, keepdims=True)
            OFF = list(np.where(n_ > lim, F * lim / np.maximum(n_, 1e-6), F))
    for i, a in enumerate(A):
        m, rods = det[min(i, len(det) - 1)]
        T, s = T_at(i); T = T.copy(); T[:, 2] += OFF[i]
        Mw = cv2.warpAffine(m.astype(np.float32), T, (W, H), flags=cv2.INTER_LINEAR)
        if SMEAR_GLOW: G, M = Mw, np.zeros_like(Mw)
        else: G, M = None, Mw
        for ra, rb, w, ha in rods:
            A2, B2 = T[:, :2] @ ra + T[:, 2], T[:, :2] @ rb + T[:, 2]
            if SMEAR_GLOW:
                hw = AW[i]
                if hw is None: continue                          # no hand found: no blade (never a floating one)
                hilt = A2 if ha else B2
                if np.hypot(*(np.array(hw, np.float32) - hilt)) > HAND_R * H: continue
            cv2.line(M, tuple(int(round(q * 4)) for q in A2), tuple(int(round(q * 4)) for q in B2), 1.0,
                     max(3, int(round(w * s * 1.15))), cv2.LINE_AA, shift=2)
        o = render(a, M, H, G); p.stdin.write(o.tobytes())
        if dbg and i % max(1, len(A) // 6) == 0 and len(shots) < 6:
            r = cv2.warpAffine(R[min(i, len(R) - 1)], T, (W, H), borderValue=(60, 60, 60))
            shots.append(np.vstack([cv2.resize(r, (W // 3, H // 3)), cv2.resize(o, (W // 3, H // 3))]))
    p.stdin.close(); p.wait()
    if dbg and shots: cv2.imwrite(dbg, np.hstack(shots), [cv2.IMWRITE_JPEG_QUALITY, 85])

if __name__ == "__main__":
    main()
