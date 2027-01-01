# The Pearl King's own flying frame cut out and placed by hand in front of our own portal picture (hero folder as first argument).
import sys, numpy as np, cv2
from scipy import ndimage as nd
H = sys.argv[1].rstrip("/") + "/"; im = cv2.imread(H + "pf_102.png"); h, w = im.shape[:2]; s = w / 960
m = np.full((h, w), cv2.GC_BGD, np.uint8); P = lambda *p: (np.array(p) * s).astype(np.int32)
wide = [P((105,85),(180,65),(262,95),(255,45),(320,45),(325,95),(350,50),(400,65),(395,125),(365,160),(410,195),(440,80),(500,30),(620,5),(765,5),(765,30),(690,75),(690,125),(600,195),(500,225),(440,275),(560,350),(565,420),(530,475),(430,450),(395,445),(395,385),(280,390),(275,320),(300,260),(250,215),(240,190),(175,160),(150,105))]
cv2.fillPoly(m, wide, cv2.GC_PR_BGD)
for p in (P((270,190),(320,160),(345,200),(400,290),(520,340),(545,400),(520,450),(500,360),(440,360),(370,310),(310,260)), P((400,225),(470,85),(560,40),(690,35),(655,95),(585,170),(490,200),(430,255)), P((160,92),(235,105),(250,170),(190,145))): cv2.fillPoly(m, [p], cv2.GC_PR_FGD)
cv2.fillPoly(m, [P((530,385),(556,395),(556,430),(537,460),(505,474),(468,468),(430,440),(445,434),(475,448),(503,446),(523,425))], cv2.GC_PR_FGD); cv2.polylines(m, [P((525,372),(541,398),(543,422),(531,444),(509,458),(482,458),(455,447))], False, cv2.GC_FGD, int(7 * s))
for p in (P((268,192),(290,172),(318,160),(345,172),(350,195),(325,205),(285,208)), P((325,220),(385,260),(440,320),(400,330),(345,280)), P((480,90),(560,55),(620,60),(570,140),(490,180))): cv2.fillPoly(m, [p], cv2.GC_FGD)
cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
f = nd.binary_opening((m == 1) | (m == 3)); lab, n = nd.label(f); big = nd.sum(f, lab, range(1, n + 1)); f = np.isin(lab, [i + 1 for i, v in enumerate(big) if v > 400]); f = nd.binary_fill_holes(f) if "fill" in sys.argv else f
a = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.2)
np.save(H + "pearl_alpha.npy", a); look = im * a[..., None] + np.array([255, 0, 255]) * (1 - a[..., None]); cv2.imwrite(H + "pearl_cut.jpg", look)
b = cv2.imread(H + "sky_b.png")[92:450, 630:1280]; b = cv2.resize(b, (1280, 704), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(b, (0, 0), 1.0)
def put(k, X, Y, dark, out):
  M = np.float32([[k * 1280 / w, 0, X], [0, k * 704 / h, Y]])
  c = cv2.warpAffine(im, M, (1280, 704), flags=cv2.INTER_AREA).astype(np.float32); al = cv2.warpAffine(a, M, (1280, 704))[..., None]
  c = (c / 255) ** 1.15 * 255 * np.array([.93, .88, .95]) * dark                      # evening light
  rim = np.clip(al[..., 0] - cv2.GaussianBlur(al[..., 0], (0, 0), 10), 0, 1)[..., None] * .4; c = c * (1 - rim) + np.array([190, 170, 215]) * rim
  cv2.imwrite(H + out, np.clip(c * al + b * (1 - al), 0, 255).astype(np.uint8))
  return
put(1.0, -30, 10, 1, 'pk_last.png'); put(.26, 455, 100, .6, 'pk_first.png')
