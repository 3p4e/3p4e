# First picture of the sunset landing: the Emperor in flight (frame 112 of his own take-off clip) placed small above the empty hero tower. Arguments: hero folder, tower picture, size, x, y
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
H = sys.argv[1].rstrip("/") + "/"; im = Image.open(H + "f112.png").convert("RGB"); a = np.asarray(im, float)
sky = nd.gaussian_filter(np.where(a.mean(2)[..., None] > 135, a, np.nan_to_num(np.median(a[:, :60], axis=1))[:, None, :]), (25, 25, 0)); d = np.abs(a - sky).max(2)
m = d > 42; l, n = nd.label(m); s = nd.sum(m, l, range(1, n + 1)); m = l == (1 + np.argmax(s)); m = nd.binary_erosion(nd.binary_fill_holes(nd.binary_closing(m, iterations=2)))
yy, xx = np.mgrid[0:704, 0:1280]
for y in range(600, 704):
    r = np.nonzero(m[y])[0]
    if len(r): c = r.mean(); w = (r.max() - r.min()) / 2 * (704 - y) / 104; m[y] &= np.abs(xx[y] - c) < w
cut = im.convert("RGBA"); cut.putalpha(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2)))
k, x, y = float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); p = Image.open(sys.argv[2]).convert("RGBA").crop((0, 0, 1280, 704))
p.alpha_composite(cut.resize((int(1280 * k), int(704 * k)), Image.LANCZOS), (x, y)); p.convert("RGB").save(H + "sunset_first.png")
