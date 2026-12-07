#!/usr/bin/env python3
"""Hard-link identical media files under one or more directories on the same disk (same content -> one copy). Pages are unchanged.
Only for archive folders (masters, work dirs, backups): never link an archive to a live site file, because a later in-place copy
onto the live file (cp onto an existing file keeps its inode) would change the archived copy too.
  dedupe_links.py <dir> [<dir> ...] [--do]      (without --do: dry run)"""
import os, sys, hashlib, collections
roots = [a for a in sys.argv[1:] if not a.startswith("--")]; dry = "--do" not in sys.argv; by = collections.defaultdict(list)
for d, _, fs in (w for r in roots for w in os.walk(r)):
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
