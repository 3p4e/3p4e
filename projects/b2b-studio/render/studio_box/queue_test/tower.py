# Bring the empty tower to the size and place it has in the picture with the dragon: sky beside it mirrored inwards, tower scaled and laid back. Argument: hero folder
import sys, numpy as np, cv2
H = sys.argv[1].rstrip("/") + "/"; b = cv2.imread(H + "bare_tower.png")[:704]; h, w = b.shape[:2]; o = b.copy()
L, R, T = 385, 917, 425                                              # box around the large tower
mid = (L + R) // 2; n = mid - L; o[T:, L:mid] = b[T:, L - n:L][:, ::-1]; n = R - mid; o[T:, mid:R] = b[T:, R:R + n][:, ::-1]
lo = b.astype(np.float32); cl = cv2.GaussianBlur(lo, (0, 0), 5); u = np.linspace(0, 1, R - L)[None, :, None]      # the sky part runs smoothly from left to right
row = cl[:, L - 14:L - 13] * (1 - u) + cl[:, R + 13:R + 14] * u; sky = o.astype(np.float32); sky[:, L:R] = row; v = np.zeros((h, w), np.float32); v[T:572, L:R] = 1
v = cv2.GaussianBlur(v, (0, 0), 5); v[T + 12:560, L:R] = 1; v = v[..., None]; low = o.astype(np.float32); low[:T + 10] = lo[:T + 10]; o = low * (1 - v) + (sky + np.random.default_rng(2).normal(0, 1, sky.shape)) * v
g = np.full((h, w), cv2.GC_BGD, np.uint8); g[432:, 388:914] = cv2.GC_PR_FGD; g[535:, 425:880] = cv2.GC_FGD
cv2.grabCut(b, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); a = cv2.GaussianBlur(((g == 1) | (g == 3)).astype(np.float32), (0, 0), 1)
k = 418 / 507; M = np.float32([[k, 0, 635 - k * 653], [0, k, 566 - k * 512]])  # rim of the battlements: 507 px wide here, 418 px there; ledge at y 512 here, 566 there
base = b.copy(); ext = cv2.copyMakeBorder(base[:, :], 0, 200, 0, 0, cv2.BORDER_REFLECT); ax = cv2.copyMakeBorder(a, 0, 200, 0, 0, cv2.BORDER_REFLECT)
t = cv2.warpAffine(ext, M, (w, h), flags=cv2.INTER_AREA); al = cv2.warpAffine(ax, M, (w, h))[..., None]
cv2.imwrite(H + "bare_fit.png", np.clip(t * al + o * (1 - al), 0, 255).astype(np.uint8))
