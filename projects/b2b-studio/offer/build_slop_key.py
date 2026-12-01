# "Find the slop" / Slop Hunt answer key (owner 2026-11-29): every defect of the film audit -> slop_key.json {film: [[t, pct], ...]}.
# Tiers (owner): easy = severity 3 (obvious) 1 %, medium = severity 2 2 %, hard = severity 1 (subtle) 3 %. Defects closer than MERGE s
# are one target and keep the most obvious severity. The key belongs to the Slop Hunt copies (the ORIGINAL, unfixed films, /films/hunt/),
# so the shot regeneration of the main films does not change it. It is copied to the offer service's DATA dir only: never served, never
# committed (it would give the answers away).
#   python3 build_slop_key.py <defects.json | dir of <film>.json> <out slop_key.json> [--min-sev 1]
#   defects.json = the audit list [{"id", "s": [{"t", "v", "w"}]}] (review page format) or per-film {"id", "slop": [{"t", "sev"}]}
import json, glob, os, sys
MERGE = 4.0; PCT = {3: 1, 2: 2, 1: 3}
src, out = sys.argv[1], sys.argv[2]
minsev = int(sys.argv[sys.argv.index("--min-sev") + 1]) if "--min-sev" in sys.argv else 1
films = []
if os.path.isdir(src):
    for p in sorted(glob.glob(os.path.join(src, "*.json"))):
        if os.path.basename(p).startswith("_"): continue
        j = json.load(open(p, encoding="utf-8")); films.append((j["id"], [(float(x["t"]), int(x["sev"])) for x in j.get("slop", []) if x.get("ok", True)]))
else:
    for f in json.load(open(src, encoding="utf-8")): films.append((f["id"], [(float(x["t"]), int(x["v"])) for x in f.get("s", [])]))
key = {}
for fid, ds in films:
    ds = sorted(d for d in ds if d[1] >= minsev)
    groups = []
    for t, v in ds:
        if groups and t - groups[-1][-1][0] <= MERGE: groups[-1].append((t, v))
        else: groups.append([(t, v)])
    if groups: key[fid] = [[round(sum(t for t, _ in g) / len(g), 1), PCT[max(v for _, v in g)]] for g in groups]
json.dump(key, open(out, "w"), separators=(",", ":"))
from collections import Counter
c = Counter(p for v in key.values() for _, p in v)
print(len(key), "films,", sum(c.values()), "targets (1 %:", c[1], " 2 %:", c[2], " 3 %:", c[3], ") ->", out)
