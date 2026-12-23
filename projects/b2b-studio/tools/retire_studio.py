#!/usr/bin/env python3
"""Take films off every bigdogma.tech studio surface (owner 2026-12-23: slop films leave the studio pages and the pitch pages).
Surfaces: v5 homepage (v5/data/catalog.json: films[] + cats[].n), v3.html (v3/home.js RETIRED map + script cache key),
classic.html and motion.html (hide_films.py: cards, chip counts, script objects). Video files, posters and HLS stay (Slop Hunt, old links).
  retire_studio.py [--dry] ids.json      ids.json = ["film_id", ...]
Backups: /opt/bd_work/backup_retire_20261223/studio/<file>."""
import json, os, re, shutil, subprocess, sys
DRY = "--dry" in sys.argv; ids = json.load(open([a for a in sys.argv[1:] if not a.startswith("--")][0])); S = "/opt/stacks/bigdogma-site/site"; BK = "/opt/bd_work/backup_retire_20261223/studio"
os.makedirs(BK, exist_ok=True)
def bak(p):
    b = f"{BK}/{p.replace('/', '__')}"
    if not os.path.exists(b) and not DRY: shutil.copy2(f"{S}/{p}", b)
# 1. homepage catalogue
raw = open(f"{S}/v5/data/catalog.json", encoding="utf-8").read(); d = json.loads(raw)
gone = [f for f in d["films"] if f["id"] in ids]; d["films"] = [f for f in d["films"] if f["id"] not in ids]
dec = {}
for f in gone: dec[f["c"]] = dec.get(f["c"], 0) + 1
empty = []
for c in d["cats"]:
    c["n"] = max(0, c["n"] - dec.get(c["k"], 0))
    if not any(f["c"] == c["k"] for f in d["films"]): empty.append(c["k"])
print(f"catalog.json: removed {len(gone)} films; categories now without films: {empty or 'none'}")
if not DRY:
    bak("v5/data/catalog.json"); ind = 2 if "\n  " in raw[:200] else None
    open(f"{S}/v5/data/catalog.json.new", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind else (",", ":"))); os.replace(f"{S}/v5/data/catalog.json.new", f"{S}/v5/data/catalog.json")
# 2. v3 home.js
js = open(f"{S}/v3/home.js", encoding="utf-8").read(); m = re.search(r"var RETIRED = \{([^}]*)\}", js)
have = set(re.findall(r"([A-Za-z0-9_]+)\s*:\s*1", m.group(1))); new = sorted(have | set(ids))
js2 = js[:m.start()] + "var RETIRED = { " + ", ".join(f"{i}: 1" for i in new) + " }" + js[m.end():]
print(f"home.js RETIRED: {len(have)} -> {len(new)}")
if not DRY:
    bak("v3/home.js"); bak("v3.html"); open(f"{S}/v3/home.js", "w", encoding="utf-8").write(js2)
    h = open(f"{S}/v3.html", encoding="utf-8").read(); h2 = re.sub(r"v3/home\.js\?v=\w+", "v3/home.js?v=20261223b", h); open(f"{S}/v3.html", "w", encoding="utf-8").write(h2)
# 3. classic / motion
for page in ("classic.html", "motion.html"):
    out = f"/tmp/{page}.new"; r = subprocess.run(["python3", "/opt/bd_work/vqa/hide_films.py", f"{S}/{page}", out] + ids, capture_output=True, text=True)
    tail = "\n".join(r.stdout.strip().splitlines()[-2:]); print(f"{page}: exit {r.returncode}\n  {tail}")
    if r.returncode == 0 and not DRY: bak(page); shutil.copy2(out, f"{S}/{page}")
print("DRY RUN" if DRY else "DONE")
