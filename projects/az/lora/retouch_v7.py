#!/usr/bin/env python3
"""AZ photo retouch approved by the owner on 1 Dec (all photos except 15 and 30, which stay original).
Same global adjustments on every photo; face geometry untouched:
 1 white balance from the plain wall (60 % strength, skin keeps its warmth)
 2 exposure +10 % and a light mid-tone lift
 3 colour-noise cleanup on the a/b channels only (luminance texture, pores and stubble stay)
 4 gentle detail sharpening
usage: retouch_v7.py <in.jpg> <out.png>   (works at 1536x2048)"""
import sys, cv2, numpy as np
def retouch(img):
    f = img.astype(np.float32) / 255
    h, w = f.shape[:2]
    wall = np.concatenate([f[int(h*.03):int(h*.18), int(w*.03):int(w*.2)].reshape(-1, 3), f[int(h*.03):int(h*.18), int(w*.8):int(w*.97)].reshape(-1, 3)])
    g = np.median(wall, 0); gain = 1 + 0.6 * (g.mean() / g - 1); f = np.clip(f * gain, 0, 1)
    L = cv2.cvtColor(f, cv2.COLOR_BGR2Lab); l = L[..., 0] / 100.0
    l = np.clip(l * 1.10, 0, 1); l = 1 - (1 - l) ** 1.04; L[..., 0] = l * 100
    for c in (1, 2): L[..., c] = cv2.bilateralFilter(L[..., c], 9, 5, 5)
    L[..., 1:] *= 1.04
    f = cv2.cvtColor(L, cv2.COLOR_Lab2BGR)
    bl = cv2.GaussianBlur(f, (0, 0), 1.0); f = np.clip(f + 0.2 * (f - bl), 0, 1)
    return (f * 255).astype(np.uint8)
if __name__ == "__main__":
    im = cv2.resize(cv2.imread(sys.argv[1]), (1536, 2048), interpolation=cv2.INTER_AREA)
    cv2.imwrite(sys.argv[2], retouch(im))
