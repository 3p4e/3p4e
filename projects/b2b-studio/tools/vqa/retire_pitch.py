#!/usr/bin/env python3
"""Retire films with a visible severity-3 defect from the pitch pages (owner 6 Dec 2026: "videos with visible severity should be
retired", heroes kept until re-rendered). Per page (ai-studio-pitch/site/<id>/index.html) and film:
  - the grid card / 9:16 row item <li ...> whose link, data-play or data-src is the film
  - the 9:16 alternative on a 16:9 card (data-v / data-vp attributes): the card then plays the 16:9 film in both modes
  - the film's name in script lists (background/intro playlists)
  - a "<n> films" heading over the grid goes down by the number of grid cards removed
The video files stay (old links, Slop Hunt). Backup of every changed page in /opt/bd_work/backup_qa_retire_pitch_20261206/<id>/.
  retire_pitch.py [--dry] film_id ..."""
import glob, hashlib, json, os, re, shutil, sys
DRY = "--dry" in sys.argv; FILMS = [a for a in sys.argv[1:] if not a.startswith("--")]
SITE = "/opt/stacks/ai-studio-pitch/site"; BK = "/opt/bd_work/backup_qa_retire_pitch_20261206"
# only the exact file the QA flagged: a page whose copy of the same name is another encode (other content) keeps it
_md5 = {}
def md5(p):
    k = os.stat(p).st_ino
    if k not in _md5: _md5[k] = hashlib.md5(open(p, "rb").read()).hexdigest()
    return _md5[k]
R = json.load(open("/opt/bd_work/vqa/report.json")); M = {m["vid"]: m for m in json.load(open("/opt/bd_work/vqa/meta.json")).values()}
FLAG = {f: {md5(M[r["vid"]]["path"]) for r in R if r["id"] == f and r.get("grade") == "F"} for f in FILMS}
def drop_li(h, i):
    a = h.rfind("<li", 0, i); e = h.find("</li>", i)
    return h[:a] + h[e + 5:], h[a:h.find(">", a) + 1]
tot = {f: [0, 0, 0, 0, 0] for f in FILMS}; left = []
for idx in sorted(glob.glob(f"{SITE}/*/index.html")):
    h0 = h = open(idx, encoding="utf-8").read()
    if not any(f + ".mp4" in h for f in FILMS): continue
    grid_removed = 0
    d = os.path.dirname(idx)
    for f in FILMS:
        mp4 = f + ".mp4"
        if mp4 not in h: continue
        if not os.path.exists(f"{d}/{mp4}") or md5(f"{d}/{mp4}") not in FLAG[f]: tot[f][4] += 1; continue
        while True:
            m = re.search(r'(href|data-play|data-src)="' + re.escape(mp4) + r'"', h)
            if not m: break
            h, tag = drop_li(h, m.start()); tot[f][0] += 1
            if "fc" in tag: grid_removed += 1
        n = len(re.findall(r'\s+data-vp?="' + re.escape(f) + r'\.(?:mp4|jpg)"', h)); h = re.sub(r'\s+data-vp?="' + re.escape(f) + r'\.(?:mp4|jpg)"', "", h); tot[f][1] += n
        for pat in (f'"{mp4}", ', f', "{mp4}"', f'"{mp4}"'):
            k = h.count(pat); h = h.replace(pat, ""); tot[f][2] += k
        if mp4 in h: left.append((idx, f, h.count(mp4)))
        else: tot[f][3] += 1
    if grid_removed:
        h = re.sub(r'(<h2 class="sh rv">)(\d+)( films\b)', lambda m: m.group(1) + str(int(m.group(2)) - grid_removed) + m.group(3), h, count=1)
    if h != h0 and not DRY:
        b = f"{BK}/{os.path.basename(os.path.dirname(idx))}"; os.makedirs(b, exist_ok=True)
        if not os.path.exists(f"{b}/index.html"): shutil.copy2(idx, f"{b}/index.html")
        open(idx + ".new", "w", encoding="utf-8").write(h); os.replace(idx + ".new", idx)
for f, (li, dv, js, pages, kept) in tot.items(): print(f"{f}: flagged files {len(FLAG[f])}, pages {pages}, items removed {li}, 9:16 alternatives removed {dv}, playlist entries {js}, pages kept (other content) {kept}")
print("still referenced:", left or "none"); print("DRY RUN" if DRY else "DONE")
