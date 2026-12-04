#!/usr/bin/env python3
"""Hard-link identical media files under a directory (same content -> one copy on disk). Pages are unchanged.
  dedupe_links.py <dir> [--do]      (without --do: dry run)"""
import os, sys, hashlib, collections
root = sys.argv[1]; dry = "--do" not in sys.argv; by = collections.defaultdict(list)
for d, _, fs in os.walk(root):
    for f in fs:
        if f.endswith((".mp4", ".jpg", ".png", ".ttf", ".pdf", ".ts", ".m4s", ".webp", ".gif")):
            p = os.path.join(d, f); st = os.lstat(p)
            if os.path.islink(p) or st.st_size < 20000: continue
            by[st.st_size].append((p, st.st_ino))
saved = n = 0
for size, L in by.items():
    if len(L) < 2: continue
    h = collections.defaultdict(list)
    for p, ino in L: h[hashlib.md5(open(p, "rb").read()).hexdigest()].append((p, ino))
    for g in h.values():
        keep, kino = g[0]
        for p, ino in g[1:]:
            if ino == kino: continue
            saved += size; n += 1
            if not dry: t = p + ".lnk"; os.link(keep, t); os.replace(t, p)
print("files", n, "MB", saved // 2**20, "dry" if dry else "done")
