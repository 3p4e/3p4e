#!/usr/bin/env python3
"""Server side of the deduplicated page upload. Reads a manifest of '<md5> <size> <relative path>' lines (paths relative to the site
root). For each file that is not yet at its path: if a file with the same content already exists anywhere in the site (looked up by size,
then md5), hard-link it into place; otherwise print the path as missing so the client uploads it. Idempotent.
  link_or_list.py <site root> <manifest>"""
import os, sys, hashlib, collections
root, man = sys.argv[1], sys.argv[2]
want = [l.split(" ", 2) for l in open(man).read().splitlines() if l.strip()]
sizes = {int(s) for _, s, _ in want}
by = collections.defaultdict(list)
for d, _, fs in os.walk(root):
    for f in fs:
        p = os.path.join(d, f)
        try: st = os.lstat(p)
        except OSError: continue
        if st.st_size in sizes and not os.path.islink(p): by[st.st_size].append(p)
cache = {}
def md5(p):
    if p not in cache: cache[p] = hashlib.md5(open(p, "rb").read()).hexdigest()
    return cache[p]
linked = missing = present = 0
for h, s, rel in want:
    dst = os.path.join(root, rel); s = int(s)
    if os.path.exists(dst) and os.path.getsize(dst) == s and md5(dst) == h: present += 1; continue
    src = next((p for p in by.get(s, []) if p != dst and md5(p) == h), None)
    if src:
        os.makedirs(os.path.dirname(dst), exist_ok=True); t = dst + ".lnk"; os.link(src, t); os.replace(t, dst); linked += 1
    else: print("MISSING", rel); missing += 1
sys.stdout.flush(); print(f"\nSUMMARY present {present} linked {linked} missing {missing}", flush=True)
