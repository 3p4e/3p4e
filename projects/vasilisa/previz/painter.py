"""python3 painter.py [vangogh|rembrandt|leonardo ...] : paints out/paint/<who>_<view>_{beauty,normal,ids}.png stroke by stroke.
Each stroke is a bundle of bristles that follows the form (surface normals), carries one loaded colour, and leaves paint thickness that is lit at the end.
Needs opencv-python-headless and numpy. Same input and seed give the same picture."""
import sys, pathlib, cv2, numpy as np
D = pathlib.Path(__file__).parent / 'out/paint'
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def hsv(c, dh=0, ds=1, dv=1):
    h = cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_BGR2HSV).astype(np.float32).reshape(-1, 3)
    h[:, 0] = (h[:, 0] + dh) % 180; h[:, 1] = np.clip(h[:, 1] * ds, 0, 255); h[:, 2] = np.clip(h[:, 2] * dv, 0, 255)
    return cv2.cvtColor(h.astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_HSV2BGR).reshape(-1, 3).astype(np.float32)
bgr = lambda x: np.array([int(x[5:7], 16), int(x[3:5], 16), int(x[1:3], 16)], np.float32)
def field(img, nrm, ids, extra=None):
    """direction as double-angle vectors: along the form, along image edges, plus a painter's own field for sky and ground"""
    n = nrm.astype(np.float32) / 127.5 - 1; nx, ny = n[..., 2], -n[..., 1]; m = np.hypot(nx, ny); a = np.arctan2(ny, nx) + np.pi / 2; w = np.where(ids > 0, m ** 1.5, 0)
    c, s = np.cos(2 * a) * w, np.sin(2 * a) * w; g = G(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32), 2); gx, gy = cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1)
    J = [G(v, 5) for v in (gx * gx, gy * gy, gx * gy)]; t = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2; e = np.sqrt((J[0] - J[1]) ** 2 + 4 * J[2] ** 2); e = np.clip(e / 1500, 0, .9)
    c += np.cos(2 * t) * e; s += np.sin(2 * t) * e
    if extra is not None: th, k = extra; c = c * (1 - k) + np.cos(2 * th) * k; s = s * (1 - k) + np.sin(2 * th) * k
    return .5 * np.arctan2(G(s, 4), G(c, 4) + 1e-6)
def trace(P, th, ids, tgt, step, n, tol, flip=None):
    h, w = ids.shape; N = len(P); X = np.zeros((N, 2 * n + 1, 2), np.float32); X[:, n] = P; i0 = ids[P[:, 1].astype(int), P[:, 0].astype(int)]; c0 = tgt[P[:, 1].astype(int), P[:, 0].astype(int)]
    for sg in (1, -1):
        p = P.copy(); d = None; live = np.ones(N, bool)
        for k in range(1, n + 1):
            x, y = np.clip(p[:, 0], 0, w - 1).astype(int), np.clip(p[:, 1], 0, h - 1).astype(int); a = th[y, x]; v = np.stack([np.cos(a), np.sin(a)], 1) * sg
            if d is not None: v *= np.where((v * d).sum(1) < 0, -1, 1)[:, None]; v = v * .65 + d * .35; v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-6
            q = p + v * step; x, y = np.clip(q[:, 0], 0, w - 1).astype(int), np.clip(q[:, 1], 0, h - 1).astype(int); live &= (ids[y, x] == i0) & (np.abs(tgt[y, x] - c0).sum(1) < tol); p = np.where(live[:, None], q, p); d = v; X[:, n + sg * k] = p
    return X
def lay(cv, ht, X, col, R, rng, load=1., bristles=6, var=9, alpha=None):
    """draw strokes: every bristle is one thin line, tapered at the ends"""
    N, K, _ = X.shape; T = np.gradient(X, axis=1); L = np.linalg.norm(T, axis=2, keepdims=True); Nn = np.stack([-T[..., 1], T[..., 0]], 2) / (L + 1e-6); tp = np.sin(np.linspace(.22, np.pi - .12, K)) ** .6
    off = np.linspace(-1, 1, bristles); wd = max(1, int(round(2.6 * R / bristles))); H = rng.uniform(70, 190, (N, bristles)) * load; V = rng.normal(0, var, (N, bristles, 1)) + col[:, None]; V = np.clip(V, 0, 255); Q = X[:, :, None] + Nn[:, :, None] * (off[None, None, :, None] * R * tp[None, :, None, None]); Q = np.round(Q * 8).astype(np.int32)
    edge = 1 - .45 * np.abs(off); keep = L[..., 0].sum(1) > .5
    for i in np.flatnonzero(keep):
        for j in rng.permutation(bristles): pts = [np.ascontiguousarray(Q[i, :, j])]; cv2.polylines(cv, pts, False, V[i, j].tolist(), wd, cv2.LINE_AA, 3); cv2.polylines(ht, pts, False, float(H[i, j] * edge[j]), wd, cv2.LINE_AA, 3)
def light(cv, ht, k, spec=.0, s=.7):
    h = G(ht.astype(np.float32), s); g = cv2.Sobel(h, 5, 1, 0) * .55 + cv2.Sobel(h, 5, 0, 1) * .83; o = cv.astype(np.float32) * (1 + np.clip(g * k / 255, -.42, .5))[..., None]; return o + (np.clip(g / 255 - .35, 0, 1) * spec * 255)[..., None]
def pts(rng, h, w, st, mask=None):
    y, x = np.mgrid[st / 2:h:st, st / 2:w:st]; P = np.stack([x.ravel(), y.ravel()], 1).astype(np.float32) + rng.uniform(-st * .55, st * .55, (x.size, 2)).astype(np.float32); P[:, 0] = P[:, 0].clip(0, w - 1); P[:, 1] = P[:, 1].clip(0, h - 1)
    return P if mask is None else P[mask[P[:, 1].astype(int), P[:, 0].astype(int)]]
at = lambda a, P: a[P[:, 1].astype(int), P[:, 0].astype(int)]
def load(who, v):
    r = lambda m: cv2.imread(str(D / f'{who}_{v}_{m}.png')); ids = (r('ids')[..., 0].astype(int) + 16) // 32; return r('beauty'), r('normal'), ids
def edges(ids, nrm, P=1.):
    e = np.zeros(ids.shape, np.uint8); e[:, 1:] |= ids[:, 1:] != ids[:, :-1]; e[1:] |= ids[1:] != ids[:-1]; n = nrm.astype(np.float32); d = np.abs(cv2.Sobel(n, 5, 1, 0)).sum(2) + np.abs(cv2.Sobel(n, 5, 0, 1)).sum(2); return e.astype(bool), d

def vangogh(v):
    img, nrm, ids = load('vangogh', v); h, w = ids.shape; rng = np.random.default_rng(7); y, x = np.mgrid[0:h, 0:w].astype(np.float32); sky = ids == 0; k = 1 if v == 'wide' else 1.35
    # the night is one field of eddies: big rolling wave, a moon, stars that turn the paint around them
    st = [(1235, 235, 118, 1), (190, 95, 34, -1), (505, 70, 30, 1), (800, 118, 42, -1), (1010, 60, 24, 1), (1500, 70, 30, -1), (1690, 190, 38, 1), (1850, 70, 26, -1), (640, 250, 26, 1), (330, 250, 24, 1)] if v == 'wide' else [(260, 150, 50, 1), (820, 90, 34, -1), (1560, 170, 60, 1)]
    ed = [(690, 210, 190, 1), (930, 330, 130, -1), (420, 330, 140, -1), (1560, 330, 150, 1)] if v == 'wide' else [(560, 260, 180, 1), (1250, 260, 200, -1)]
    fx = np.ones_like(x) * 1.; fy = .42 * np.cos(x / 170 + y / 90); val = .5 + .5 * np.sin(y / 34 + 2.2 * np.sin(x / 210) + .9 * np.sin(x / 83 + y / 60)); 
    for cx, cy, r, s in [(a, b, c * 2.3, d) for a, b, c, d in st] + ed:
        dx, dy = x - cx, y - cy; q = np.hypot(dx, dy) + 1; g = np.exp(-(q / r) ** 2 * .9) * 4.5; fx += -dy / q * g * s; fy += dx / q * g * s; val = val * (1 - np.minimum(1, g / 3)) + (.5 + .5 * np.sin(q / 9 + np.arctan2(dy, dx) * 1. * s)) * np.minimum(1, g / 3)
    pal = [bgr(c) for c in ('#16296e', '#1f49a4', '#3f7cc9', '#8dbbe0', '#cfdcc0')]; u = np.clip(val * .82 + .14 * (y / h) * 1.6, 0, .999) * 4; i = u.astype(int); f = (u - i)[..., None]; pa = np.array(pal); S = pa[i] * (1 - f) + pa[i + 1] * f
    for cx, cy, r, s in st:
        q = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); ring = .5 + .5 * np.sin(q / (r * .16)); H = bgr('#f3d23a') * ring[..., None] + bgr('#a9c98a') * (1 - ring[..., None]); m = np.clip(1.5 - q / (r * 1.25), 0, 1)[..., None]; S = S * (1 - m) + H * m; m = np.clip((r * .55 - q) / 5, 0, 1)[..., None]; S = S * (1 - m) + bgr('#fff3a0' if r < 100 else '#ffc51e') * m
    tgt = img.astype(np.float32); hs = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); hs[..., 1] = np.clip(hs[..., 1] * 1.35 + 14, 0, 255); tgt = cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32); lum = (tgt @ np.array([.11, .59, .3], np.float32))[..., None] / 255
    snow = (ids == 1); wv = .5 + .5 * np.sin(y / (15 * k) + 2.4 * np.sin(x / 190 + y / 130) + 1.1 * np.sin(x / 71)); band = np.array([bgr('#3f63b8'), bgr('#7fa6dc'), bgr('#c9dbea'), bgr('#fbf2c4')]); uu = np.clip(wv * .55 + (lum[..., 0] - .45) * 1.1, 0, .999) * 3; ii = uu.astype(int); ff = (uu - ii)[..., None]; tgt = np.where(snow[..., None], band[ii] * (1 - ff) + band[ii + 1] * ff, tgt)
    dark = ~snow & (ids > 0); tgt = np.where(dark[..., None], tgt * np.clip(.62 + .75 * lum, 0, 1.12) + bgr('#2a2f8a') * np.clip(.34 - lum, 0, .34) * 1.1, tgt); tgt = np.where(sky[..., None], S, tgt)
    gth = np.arctan2(.5 * np.cos(x / 190 + y / 130) + .15, 1.); K = np.where(sky, 1., np.where(snow, .85, 0.)).astype(np.float32); th = field(img, nrm, ids, (np.where(sky, np.arctan2(fy, fx), gth).astype(np.float32), K)); T = G(tgt, 1.6)
    cv = np.zeros((h, w, 3), np.uint8); cv[:] = bgr('#6a5a34'); ht = np.zeros((h, w), np.uint8); fine = np.isin(ids, (4, 5, 6)); face = np.isin(ids, (5, 6))
    def go(mask, R, st, n, tol, dv, load, br, dh=5):
        P = pts(rng, h, w, st, mask); rng.shuffle(P); X = trace(P, th, ids, T, R * .9, n, tol); N = len(P); lay(cv, ht, X, hsv(at(T, P), rng.normal(0, dh, N), rng.uniform(.9, 1.25, N), rng.normal(1.02, dv, N)), R, rng, load, br, 7)
    go(None if v == 'x' else np.ones_like(sky), 11 * k, 11 * k, 4, 999, .10, .8, 6); go(~fine, 7 * k, 9 * k, 6, 210, .15, 1.15, 6)
    go(np.isin(ids, (2, 3, 7)), 4.2 * k, 6.5 * k, 4, 150, .14, 1.1, 5); go(fine & ~face, 5 * k, 5.6 * k, 5, 150, .13, 1.1, 5); go(face, 3.0 * k if v == 'close' else 2, 3.0 * k if v == 'close' else 2, 5 if v == 'close' else 2, 70, .055, .8, 5, 3)
    if v == 'close': P = pts(rng, h, w, 3, face); d = np.abs(at(cv.astype(np.float32), P) - at(tgt, P)).sum(1); P = P[d > 42]; lay(cv, ht, trace(P, th, ids, tgt, 2.4, 3, 60), at(tgt, P), 2.1, rng, .7, 3, 3)
    # contour in Prussian blue, broken and re-stated
    e, d = edges(ids, nrm); ex = field(img, nrm, ids); g = G(e.astype(np.float32) * 255, 3); gx, gy = cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1); J = [G(q, 4) for q in (gx * gx, gy * gy, gx * gy)]; et = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2
    yy, xx = np.nonzero(e); s = rng.permutation(len(yy))[:int(len(yy) * (.075 if v == 'wide' else .06))]; P = np.stack([xx[s], yy[s]], 1).astype(np.float32); near = np.zeros_like(ids); X = trace(P, et, near, T, 4 * k, 4, 9999); lay(cv, ht, X, hsv(np.tile(bgr('#1b2560'), (len(P), 1)), rng.normal(0, 5, len(P)), 1, rng.uniform(.7, 1.3, len(P))), 2.2 * k if v == 'close' else 1.6, rng, 1.1, 3, 6)
    return light(cv, ht, 1.05, .10, .8)

def rembrandt(v):
    img, nrm, ids = load('rembrandt', v); h, w = ids.shape; rng = np.random.default_rng(11); y, x = np.mgrid[0:h, 0:w].astype(np.float32); T0 = img.astype(np.float32); lum = (T0 @ np.array([.11, .59, .3], np.float32)) / 255
    # brown underpainting, lost edges in the dark, thick lead white only where the light lands
    um = np.array([bgr('#0b0704'), bgr('#2a170b'), bgr('#7a4a22'), bgr('#d9a866'), bgr('#fbe6b8')]); u = np.clip(lum ** .82, 0, .999) * 4; i = u.astype(int); f = (u - i)[..., None]; tone = um[i] * (1 - f) + um[i + 1] * f; sat = np.clip(lum * 2.3, .16, .74)[..., None]; T = tone * (1 - sat) + T0 * sat; soft = G(T, 9); m = np.clip((.30 - lum) / .24, 0, 1)[..., None]; T = T * (1 - m) + soft * m; T = np.clip(T, 0, 255)
    th = field(img, nrm, ids, ((np.sin(x / 300) * .5 + np.cos(y / 210) * .6 - .5).astype(np.float32), np.where(ids <= 1, .8, 0).astype(np.float32))); cv = np.zeros((h, w, 3), np.uint8); cv[:] = bgr('#1a0f07'); ht = np.zeros((h, w), np.uint8); k = 1 if v == 'wide' else 1.3; face = np.isin(ids, (5, 6))
    def go(mask, R, st, n, tol, dv, ld, br, tg=T): P = pts(rng, h, w, st, mask); rng.shuffle(P); N = len(P); lay(cv, ht, trace(P, th, ids, tg, R, n, tol), hsv(at(tg, P), rng.normal(0, 2, N), 1, rng.normal(1, dv, N)), R, rng, ld, br, 3.5)
    go(np.ones_like(face), 14, 13, 4, 999, .10, .25, 6, G(T, 5)); go(lum > .06, 6 * k, 7, 4, 110, .07, .4, 5); go(lum > .10, 3.2, 4.4, 4, 80, .06, .5, 4); go(np.isin(ids, (3, 4)) & (lum > .08), 2, 3.2, 3, 60, .05, .5, 3); go(face, 2, 2.2, 3, 45, .02, .35, 3)
    base = cv.astype(np.float32); a = np.where(face, .62, np.where(np.isin(ids, (3, 4)), .34, .12))[..., None]; base = base * (1 - a) + G(T, .8) * a; cv = np.clip(base, 0, 255).astype(np.uint8)
    hi = (lum > .50) & ~face; go(hi, 3.6 * k, 5.5, 3, 90, .06, 1.35, 5, np.clip(T * 1.10, 0, 255)); hf = face & (lum > .62)
    if hf.any() and v == 'close': go(hf, 3.4, 7, 3, 45, .02, .75, 4, np.clip(T * 1.04, 0, 255))
    o = light(cv, ht, .55, .05, 1.0); wv = (np.sin(x * 1.9) * np.sin(y * 1.9)) * 2.2 * (1 - np.clip(lum * 1.6, 0, 1)); o += wv[..., None]; r = np.hypot((x / w - .42) / .75, (y / h - .52) / .78) if v == 'wide' else np.hypot((x / w - .5) / .72, (y / h - .45) / .75); return o * (1 - .62 * np.clip(r - .45, 0, 1))[..., None] * np.array([.90, .985, 1.05])

def leonardo(v):
    img, nrm, ids = load('leonardo', v); h, w = ids.shape; rng = np.random.default_rng(3); y, x = np.mgrid[0:h, 0:w].astype(np.float32); T = img.astype(np.float32); near = np.isin(ids, (4, 5, 6)); face = np.isin(ids, (5, 6))
    # sfumato: no contour survives; softness grows with distance from the figure
    q = T.copy()
    for _ in range(3): q = cv2.bilateralFilter(q, 0, 26, 7)
    a, b, c = G(q, 1.7 if v == 'wide' else 2.0), G(q, 4), G(q, 8); ds = cv2.distanceTransform((~near).astype(np.uint8), 2, 5); m1 = np.clip(ds / 60, 0, 1)[..., None]; far = np.where(np.isin(ids, (0, 1, 7)), 1., .35); m1 = m1 * G(far.astype(np.float32), 6)[..., None]; T = a * (1 - m1) + b * m1; m2 = (np.clip((ds - 160) / 420, 0, 1) * (ids == 0))[..., None]; T = T * (1 - m2) + c * m2
    gl = T @ np.array([.11, .59, .3], np.float32) / 255; g2 = G(gl, 30); T *= (1 + .55 * (gl - g2))[..., None]
    um = np.array([bgr('#1d140a'), bgr('#58401f'), bgr('#a3864a'), bgr('#dcc487'), bgr('#f6e8bd')]); u = np.clip(gl, 0, .999) * 4; i = u.astype(int); f = (u - i)[..., None]; T = T * .60 + (um[i] * (1 - f) + um[i + 1] * f) * .40
    th = field(img, nrm, ids, (np.zeros_like(x), np.where(ids <= 1, .7, 0).astype(np.float32))); cv = np.clip(T, 0, 255).astype(np.uint8); ht = np.zeros((h, w), np.uint8)
    for R, st, br, ld in ((5, 6, 6, .16), (2.2, 3.2, 3, .13)): P = pts(rng, h, w, st); rng.shuffle(P); N = len(P); lay(cv, ht, trace(P, th, ids, T, R, 3, 45), hsv(at(T, P), rng.normal(0, 1, N), 1, rng.normal(1, .022, N)), R, rng, ld, br, 1.6)
    o = cv.astype(np.float32) * .35 + T * .65; o = light(np.clip(o, 0, 255).astype(np.uint8), ht, .5, 0, .8)
    # old varnish and fine age cracks on the poplar panel
    nP = 5200; C = np.stack([rng.uniform(0, w, nP), rng.uniform(0, h, nP) ], 1); lab = np.ones((h, w), np.uint8); lab[C[:, 1].astype(int), C[:, 0].astype(int)] = 0; wx, wy = G(rng.normal(0, 1, (h, w)).astype(np.float32), 5) * 45, G(rng.normal(0, 1, (h, w)).astype(np.float32), 5) * 45
    _, L = cv2.distanceTransformWithLabels(lab, 2, 5, labelType=cv2.DIST_LABEL_PIXEL); L = cv2.remap(L.astype(np.float32), x + wx, y * .55 + wy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT); cr = np.zeros((h, w), np.float32); cr[:, 1:] += L[:, 1:] != L[:, :-1]; cr[1:] += L[1:] != L[:-1]; keep = np.clip(G(rng.normal(0, 1, (h, w)).astype(np.float32), 26) * 26 + .25, 0, 1); cr = G(np.minimum(cr, 1), .6) * keep; o *= (1 - cr * np.where(face, .06, .16))[..., None]
    r = np.hypot((x / w - .5) / .8, (y / h - .5) / .8); return o * (1 - .30 * np.clip(r - .35, 0, 1))[..., None] * np.array([.86, .985, 1.03])

if __name__ == '__main__':
    F = dict(vangogh=vangogh, rembrandt=rembrandt, leonardo=leonardo)
    for a in sys.argv[1:] or list(F): n, _, v = a.partition(':'); [cv2.imwrite(str(D / f'{n}_{q}.png'), np.clip(F[n](q), 0, 255).astype(np.uint8)) for q in ([v] if v else ['wide', 'close'])]; print(n, v or 'both', 'painted')
