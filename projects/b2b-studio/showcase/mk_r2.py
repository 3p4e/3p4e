#!/usr/bin/env python3
# Build films/fix_<film>/jobs.json for the clips listed for this box: same job, seed + 7919, id + "_r2". Owner rule: an _r2 clip
# replaces the original only if it is clearly better (reviewed on strips). usage: mk_r2.py <box letter> <list file>
import json, sys, os, collections
box, lst = sys.argv[1], sys.argv[2]; want = collections.defaultdict(list)
for l in open(lst):
    p = l.split()
    if len(p) == 2 and p[0] == box: f = p[1].split("_s")[0]; want[f].append(p[1])
for f, ids in want.items():
    J = json.load(open(f"films/{f}/jobs.json")); jobs = []
    for j in J["jobs"]:
        if any(j["id"] == i or j["id"].startswith(i + "_c") for i in ids):
            if any(x["id"].startswith(j["id"].rsplit("_c", 1)[0]) for x in jobs): continue   # one candidate per shot
            jobs.append(dict(j, id=j["id"] + "_r2", seed=j["seed"] + 7919))
    os.makedirs(f"films/fix_{f}", exist_ok=True); J["jobs"] = jobs; json.dump(J, open(f"films/fix_{f}/jobs.json", "w"), indent=1)
    print(f, len(jobs), [j["id"] for j in jobs])
