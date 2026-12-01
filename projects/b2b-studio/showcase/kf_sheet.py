#!/usr/bin/env python3
"""Keyframe review sheet per film: kf_sheet.py <kf root> <film> [...] -> <kf root>/<film>_sheet.jpg (16:9 row and 9:16 row, labelled)."""
import sys, glob, os, cv2, numpy as np
root = sys.argv[1]
for f in sys.argv[2:]:
    rows = []
    for asp, H in (("h", 220), ("v", 360)):
        ims = []
        for p in sorted(glob.glob(f"{root}/{f}/*_{asp}*.png")):
            im = cv2.imread(p); im = cv2.resize(im, (int(im.shape[1] * H / im.shape[0]), H))
            cv2.putText(im, os.path.basename(p)[len(f) + 1:-4], (6, 22), 0, 0.6, (0, 255, 255), 2); ims.append(im)
        if ims: rows.append(np.hstack(ims))
    if rows:
        W = max(r.shape[1] for r in rows)
        cv2.imwrite(f"{root}/{f}_sheet.jpg", np.vstack([np.hstack([r, np.zeros((r.shape[0], W - r.shape[1], 3), np.uint8)]) for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 80])
        print("sheet", f)
