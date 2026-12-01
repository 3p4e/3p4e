# Slop regeneration, step 1 (owner 2026-11-29): severity >= 2 defects -> the shots that contain them -> their render jobs.
#   python3 regen_shots.py <defects_all.json> <dir with job lists *.json> <out regen_jobs.json>
# Shot k of a film covers [k*(SH-XE), k*(SH-XE)+SH] (cut.py: SH 5 s, crossfade 0.5 s for 16:9, 0.04 s for social). A defect second
# inside a crossfade belongs to the shot that owns most of that second. Job lookup: the film's live plan (plan_regen over plan) gives
# the motion text, and the job whose prompt starts with it is the one that was used; newer films (no plan in the repo) take the
# latest bundle that has the job id. Output per shot: job (prompt, size, seed, keyframes), the defects in it, the shot window.
import json, glob, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(sys.argv[1])); JD = sys.argv[2]; OUT = sys.argv[3]
SH = 5.0
PLANS = {}                                           # film -> [plan, plan_regen]; the one whose shot count fits the live duration wins
for d in ("plan", "plan_regen"):
    for p in sorted(glob.glob(f"{HERE}/{d}/*.json")):
        j = json.load(open(p, encoding="utf-8"))
        for x in (j if isinstance(j, list) else j.get("films", [j])):
            if isinstance(x, dict) and "shots" in x: PLANS.setdefault(x["id"], []).append(x)
DUR = {f["id"]: f["d"] for f in D}
def fits(fid, n):
    social = fid.split("_")[-1] == "social"; exp = 4.96 * n + 2.48 if social else 4.5 * n + 3.0
    return abs(exp - DUR.get(fid, 0)) < 0.6
PLAN = {}
for fid, c in PLANS.items():
    ok = [x for x in c if fits(fid, len(x["shots"]))]
    PLAN[fid] = ok[0] if ok else c[0]
JOBS = {}                                            # id -> [(bundle, job)], newest bundle first
for p in sorted(glob.glob(f"{JD}/*.json"), reverse=True):
    j = json.load(open(p)); b = os.path.basename(p)[:-5]
    for x in (j["jobs"] if isinstance(j, dict) else j): JOBS.setdefault(x["id"], []).append((b, x))
def n_from_dur(fid):
    social = fid.split("_")[-1] == "social"; XE = 0.04 if social else 0.5
    return int((DUR[fid] - 2.5 + XE) / (SH - XE) + 0.05)
def bundles_for(fid):                                # bundle -> number of shots of this film it holds
    c = {}
    for i, lst in JOBS.items():
        if i.startswith(fid + "_s") and i.rsplit("_s", 1)[1].isdigit():
            for b, _ in lst: c[b] = max(c.get(b, 0), int(i.rsplit("_s", 1)[1]))
    return c
def film_n(fid):
    n = n_from_dur(fid); bc = bundles_for(fid)
    if bc and n not in bc.values() and len(set(bc.values())) == 1 and list(bc.values())[0] < n: n = list(bc.values())[0]   # e.g. a trimmed card
    return n
def job_for(fid, k, n):
    c = JOBS.get(f"{fid}_s{k + 1}") or []
    if not c: return None, None, None
    bc = bundles_for(fid); full = [x for x in c if bc.get(x[0]) == n]   # a bundle that rendered the whole film at this length
    newer = [x for x in c if x[0].startswith("e_")]                     # the 4 boxes of 28 Nov held one film's shots spread over them
    b, job = (full or newer or c)[0]
    pl = PLAN.get(fid); kfp = pl["shots"][k].get("kf") if pl and len(pl["shots"]) == n and job["prompt"].startswith((pl["shots"][k].get("motion") or "")[:40]) else None
    return b, job, kfp
shots, skipped = {}, []
for f in D:
    fid = f["id"]; defs = [d for d in f["s"] if d["v"] >= 2]
    if not defs: continue
    if not fid.startswith("cf_"): skipped += [(fid, d["t"], "not a category film") for d in defs]; continue
    social = fid.split("_")[-1] == "social"; XE = 0.04 if social else 0.5
    pl = PLAN.get(fid); n = film_n(fid)
    if not n: skipped += [(fid, d["t"], "no shots found") for d in defs]; continue
    main = n * SH - (n - 1) * XE; card = f["d"] - main
    for d in defs:
        t = float(d["t"])
        if t >= main - 0.25: skipped.append((fid, t, "end card")); continue
        k = min(n - 1, int(math.floor((t + XE / 2) / (SH - XE))))   # owner of the second (crossfade split in the middle)
        key = f"{fid}_s{k + 1}"
        if key not in shots:
            b, job, kfp = job_for(fid, k, n)
            if not job: skipped.append((fid, t, "no job")); continue
            shots[key] = dict(film=fid, k=k, n=n, social=social, start=round(k * (SH - XE), 3), card=round(card, 2), bundle=b, job=job, kf_prompt=kfp,
                              plan="regen" if pl and pl.get("regen") else ("plan" if pl else "-"), defects=[])
        shots[key]["defects"].append(dict(t=t, sev=d["v"], what=d["w"]))
json.dump(dict(shots=shots, skipped=skipped), open(OUT, "w"), ensure_ascii=False, indent=1)
films = {s["film"] for s in shots.values()}
print(len(shots), "shots in", len(films), "films;", sum(len(s["defects"]) for s in shots.values()), "defects mapped;", len(skipped), "skipped")
from collections import Counter
print("bundles", Counter(s["bundle"] for s in shots.values()), "plan", Counter(s["plan"] for s in shots.values()))
print("end frames (transform):", sum(1 for s in shots.values() if s["job"].get("end")))
cards = sorted({(s["film"], s["card"]) for s in shots.values()}, key=lambda x: x[1]); print("card range", cards[:2], cards[-2:])
for x in skipped: print("skip", x)
