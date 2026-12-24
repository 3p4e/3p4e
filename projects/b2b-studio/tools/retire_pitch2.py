#!/usr/bin/env python3
"""Take films off the pitch pages by name + duration (owner 2026-12-23: slop films leave the studio site AND the pitch pages).
Successor of the 6 Dec retire_pitch.py (which matched by md5 of the QA-flagged file and so missed trimmed/re-encoded copies).
A page's copy is removed only if its bytes are IDENTICAL (size + sha256) to the file that was reviewed (the path recorded for that key in
live_inventory.json). A same-named file with other bytes (another film, another encode) is unreviewed and stays; those pages are listed as KEPT.
  retire_pitch2.py [--dry] <targets.json>     targets.json = ["stem|dur", ...] (the keys of live_inventory.json)
Per page: the grid card / 9:16 row <li> whose href/data-play/data-src is the film, its 9:16 alternative attributes (data-v / data-vp),
its name in script playlists, and the "<n> films" heading. Backup of each changed page: /opt/bd_work/backup_retire_20261223/<page>/index.html.
Video files stay on disk. Prints pages that have no film left after the removal."""
import glob, json, os, re, shutil, subprocess, sys
DRY = "--dry" in sys.argv; args = [a for a in sys.argv[1:] if not a.startswith("--")]
import hashlib
T = {}; REF = {}
INV = {i["key"]: i for i in json.load(open("/opt/bd_work/live_inventory.json"))}
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
for k in json.load(open(args[0])):
    s, d = k.rsplit("|", 1); T.setdefault(s, []).append(float(d))
    rp = INV[k]["path"]; REF.setdefault(s, set()).add((os.path.getsize(rp), sha(rp)))
_h = {}; KEPT = []
def same(f, p):
    i = os.stat(p).st_ino
    if i not in _h: _h[i] = (os.path.getsize(p), None)
    sz, hh = _h[i]
    if sz not in {a for a, _ in REF[f]}: return False
    if hh is None: hh = sha(p); _h[i] = (sz, hh)
    return (sz, hh) in REF[f]
SITE = "/opt/stacks/ai-studio-pitch/site"; BK = "/opt/bd_work/backup_retire_20261223"
_d = {}
def dur(p):
    i = os.stat(p).st_ino
    if i not in _d:
        try: _d[i] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], timeout=30).decode().strip())
        except Exception: _d[i] = None
    return _d[i]
def drop_li(h, i):
    a = h.rfind("<li", 0, i); e = h.find("</li>", i)
    return h[:a] + h[e + 5:], h[a:h.find(">", a) + 1]
tot = {}; left = []; touched = []; empty = []
for idx in sorted(glob.glob(f"{SITE}/*/index.html")):
    h0 = h = open(idx, encoding="utf-8").read(); d = os.path.dirname(idx); grid_removed = 0
    for f, durs in T.items():
        mp4 = f + ".mp4"
        if mp4 not in h: continue
        p = f"{d}/{mp4}"
        if not os.path.exists(p): continue
        if not same(f, p):
            KEPT.append((os.path.basename(d), f)); continue
        t = tot.setdefault(f, [0, 0, 0, 0])
        while True:
            m = re.search(r'(href|data-play|data-src)="' + re.escape(mp4) + r'"', h)
            if not m: break
            h, tag = drop_li(h, m.start()); t[0] += 1
            if "fc" in tag: grid_removed += 1
        n = len(re.findall(r'\s+data-vp?="' + re.escape(f) + r'\.(?:mp4|jpg)"', h)); h = re.sub(r'\s+data-vp?="' + re.escape(f) + r'\.(?:mp4|jpg)"', "", h); t[1] += n
        for pat in (f'"{mp4}", ', f', "{mp4}"', f'"{mp4}"'):
            k = h.count(pat); h = h.replace(pat, ""); t[2] += k
        if mp4 in h: left.append((os.path.basename(d), f, h.count(mp4)))
        t[3] += 1
    if grid_removed: h = re.sub(r'(<h2 class="sh rv">)(\d+)( films\b)', lambda m: m.group(1) + str(int(m.group(2)) - grid_removed) + m.group(3), h, count=1)
    if h != h0:
        touched.append(os.path.basename(d))
        if not re.search(r'\.mp4', h): empty.append(os.path.basename(d))
        if not DRY:
            b = f"{BK}/{os.path.basename(d)}"; os.makedirs(b, exist_ok=True)
            if not os.path.exists(f"{b}/index.html"): shutil.copy2(idx, f"{b}/index.html")
            open(idx + ".new", "w", encoding="utf-8").write(h); os.replace(idx + ".new", idx)
for f, (li, dv, js, pg) in sorted(tot.items()): print(f"{f}: pages {pg}, items {li}, 9:16 alts {dv}, playlist entries {js}")
print("KEPT (same name, different bytes, unreviewed):", len(KEPT), sorted({f for _, f in KEPT}))
json.dump(KEPT, open("/opt/bd_work/retire_kept.json", "w"))
print("pages changed:", len(touched)); print("pages with NO .mp4 left:", empty or "none"); print("name still referenced on a changed page:", left or "none")
json.dump({"touched": touched, "empty": empty}, open("/opt/bd_work/retire_result.json", "w")); print("DRY RUN" if DRY else "DONE")
