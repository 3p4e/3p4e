# "Find the slop" answer key (owner 2026-11-29): confirmed severity >= 2 defects from the site film audit
# (review/slop_audit.py + manual review, site_review/slop/<film>.json) -> slop_key.json {film: [t, ...]} (seconds).
# Defects closer than MERGE s are one target (one shot). The key is copied to the offer service's DATA dir only:
# it is never served and never committed (it would give the answers away).
#   python3 build_slop_key.py <slop json dir> <out slop_key.json> [--drop film:t ...]   (--drop: a regenerated shot)
import json, glob, os, sys
MERGE = 4.0
src, out = sys.argv[1], sys.argv[2]
drop = {}
for a in sys.argv[3:]:
    if ":" in a: f, t = a.split(":", 1); drop.setdefault(f, []).append(float(t))
key = {}
for p in sorted(glob.glob(os.path.join(src, "*.json"))):
    if os.path.basename(p).startswith("_"): continue
    j = json.load(open(p, encoding="utf-8"))
    ts = sorted(float(x["t"]) for x in j.get("slop", []) if x.get("sev", 0) >= 2 and x.get("ok", True))
    ts = [t for t in ts if not any(abs(t - d) <= MERGE for d in drop.get(j["id"], []))]
    m = []
    for t in ts:
        if m and t - m[-1][-1] <= MERGE: m[-1].append(t)
        else: m.append([t])
    if m: key[j["id"]] = [round(sum(g) / len(g), 1) for g in m]
json.dump(key, open(out, "w"), separators=(",", ":"))
print(len(key), "films,", sum(len(v) for v in key.values()), "targets ->", out)
