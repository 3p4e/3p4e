#!/usr/bin/env python3
"""S49: the generated shot tilts up and ends on an empty ceiling. Turn the move round: start on the ceiling, come down, slow to a stop on the couple.
The generated petals would then rise, so they are painted out and new ones fall instead.
  wedding_turn.py S49_in.mp4 S49_out.mp4     (needs opencv)"""
import subprocess, sys
import numpy as np, cv2
W, H, N, PAD, CUT, TOP = 1408, 768, 97, 4, 82, 62          # assemble.py uses frames 4..85 of the clip
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy(); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))

for i in range(28, TOP + 6):                               # paint the old petals out, above the ledge under the ceiling
    y1 = int(np.interp(i, [28, 36, 44, 51, 58, 68], [40, 120, 226, 316, 395, 470])); r = v[i][:y1]; g = r.max(2)
    hat = np.maximum(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, K(21)), 0); m = (hat > 13).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros(n, np.uint8); keep[1:] = (st[1:, 4] < 420) & (np.maximum(st[1:, 2], st[1:, 3]) < 44); m = cv2.dilate(keep[lab], K(7)); v[i][:y1] = cv2.inpaint(r, m, 4, cv2.INPAINT_TELEA)

G = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in v[:TOP + 7]]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); fl = {}
def flow(a, b):
    if (a, b) not in fl: fl[a, b] = dis.calc(G[a], G[b], None)
    return fl[a, b]
def at(p):
    """the picture between two frames"""
    a = min(int(p), TOP + 5); t = p - a
    if t < .02: return v[a].astype(np.float32)
    F, B = flow(a, a + 1), flow(a + 1, a); x = cv2.remap(v[a], gx - F[..., 0] * t, gy - F[..., 1] * t, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); y = cv2.remap(v[a + 1], gx - B[..., 0] * (1 - t), gy - B[..., 1] * (1 - t), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return x * (1 - t) + y * t
pos = [TOP * max(0, 1 - max(0, j - PAD) / (CUT - 1)) ** 1.35 + max(0, PAD - j) for j in range(N)]
cam = [0.] + [float(np.median(flow(a, a + 1)[::8, ::8, 1])) for a in range(TOP + 6)]; Y = np.cumsum(cam)          # how far the scene has moved down the picture

R = np.random.default_rng(49); n = 150; z = R.uniform(0, 1, n) ** 1.6; span = H + 120; x0 = R.uniform(-40, W + 40, n); y0 = R.uniform(0, span, n); size = 2.2 + 5.2 * z; fall = 1.5 + 2.4 * z; ph = R.uniform(0, 6.28, (n, 3)); sp = R.uniform(.10, .26, n); tone = R.uniform(.75, 1.1, n); out = []
for j, p in enumerate(pos):
    f = at(p); sc = np.interp(p, np.arange(len(Y)), Y); L = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32); lum = cv2.resize(cv2.GaussianBlur(cv2.resize(f.max(2), (W // 8, H // 8)), (0, 0), 6), (W, H))
    for q in np.argsort(z):
        y = (y0[q] + fall[q] * j + sc * (.85 + .3 * z[q])) % span - 60; x = x0[q] + 14 * np.sin(ph[q, 0] + j * .06) * (.4 + z[q]); 
        if not (0 <= x < W and -20 < y < H + 20): continue
        e = abs(np.cos(ph[q, 1] + j * sp[q])); ax = (size[q], max(.9, size[q] * .62 * e)); ang = np.degrees(ph[q, 2] + .5 * np.sin(j * .07 + ph[q, 0])); b = lum[int(np.clip(y, 0, H - 1)), int(x)]
        c = np.array([214, 168, 74]) * tone[q] * (.62 + .38 * e) * np.clip(.62 + b / 260, .62, 1.05); al = .55 + .4 * z[q]

        poly = cv2.ellipse2Poly((0, 0), (1000, 1000), 0, 0, 360, 24) / 1000 * ax; ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang)); poly = np.int32((np.c_[poly[:, 0] * ca - poly[:, 1] * sa + x, poly[:, 0] * sa + poly[:, 1] * ca + y]) * 16)
        cv2.fillPoly(L, [poly], tuple(float(k * al) for k in c), cv2.LINE_AA, 4); cv2.fillPoly(A, [poly], float(al), cv2.LINE_AA, 4)
    L, A = cv2.GaussianBlur(L, (0, 0), .9), cv2.GaussianBlur(A, (0, 0), .9); out.append(np.clip(f * (1 - A[..., None]) + L, 0, 255).astype(np.uint8))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", sys.argv[2]], input=np.stack(out).tobytes(), check=True)
print("frames", len(out))
