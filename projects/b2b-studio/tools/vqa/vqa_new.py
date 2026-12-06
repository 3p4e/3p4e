#!/usr/bin/env python3
"""QA of the 6 new sector films (12 cuts) with the same vqa.py passes and grading.
  vqa_new.py [<showcase dir> <work dir>]   default: the 5 Dec cuts -> /opt/bd_work/vqa_new
  6 Dec O1 re-render: vqa_new.py /opt/bd_masters/showcase_o1_20261206 /opt/bd_work/vqa_o1"""
import sys, os, json, hashlib, time
sys.path.insert(0, "/opt/bd_work/vqa"); import vqa
R = sys.argv[1] if len(sys.argv) > 2 else "/opt/bd_masters/showcase_20261205/showcase"
vqa.W = sys.argv[2] if len(sys.argv) > 2 else "/opt/bd_work/vqa_new"; os.makedirs(f"{vqa.W}/res", exist_ok=True); vqa.KEY = vqa.key()
OLD = R.endswith("showcase_20261205/showcase")   # the 5 Dec 9:16 whisky cut had no shot 1
FILMS = {"sec_yacht": ("Open Water", "yacht charter and marine"), "sec_whisky": ("Patience", "whisky and spirits"), "sec_evcharge": ("Charged", "EV charging"),
         "sec_hotel": ("Stay", "hotels and resorts"), "sec_perfume": ("Essence", "perfume and fragrance"), "sec_insurance": ("Covered", "insurance")}
meta = []
for f, (title, sector) in FILMS.items():
    J = json.load(open(f"{R}/films/{f}/jobs.json")); K = {k["file"]: k["prompt"] for k in json.load(open(f"{R}/films/{f}/keyframes/kf_prompts.json"))["keyframes"]}
    for asp, tag in (("16:9", "h"), ("9:16", "v")):
        p = f"{R}/cut/{f}_{'16x9' if tag == 'h' else '9x16'}.mp4"
        shots = []
        for i in range(1, 6):
            if OLD and f == "sec_whisky" and tag == "v" and i == 1: continue
            j = [x for x in J["jobs"] if x["id"].startswith(f"{f}_s{i}_{tag}")][0]
            shots.append(f"Keyframe: {K.get(j['start'], '')} | Motion: {j['prompt']}")
        meta.append({"vid": hashlib.sha1(p.encode()).hexdigest()[:12], "path": p, "probe": vqa.probe(p), "aspect": asp, "site": [], "pitch_names": [], "n_pages": 0,
                     "title": title, "sector": sector, "desc": f"New studio film for the {sector} sector, with original music.", "shots": shots, "kind": "studio",
                     "id": os.path.basename(p)[:-4]})
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: list(ex.map(vqa.run_one, meta))
out = []
for m in meta:
    r = json.load(open(f"{vqa.W}/res/{m['vid']}.json")); st, trim, bad = vqa.status(m, r); g = vqa.grade(st, trim, r); c = r.get("critique", {}) or {}
    conf = [{"t": d["t"], "sev": d.get("sev_final"), "what": d.get("what")} for d in r.get("defects", []) if d.get("confirmed")]
    out.append({"id": m["id"], "grade": g, "status": st, "overall": c.get("overall"), "verdict": c.get("verdict"), "bad_shots": bad, "trim": trim, "confirmed": conf})
    print(m["id"], g, st, c.get("overall"), bad, [(d["t"], d["sev"], (d["what"] or "")[:90]) for d in conf], flush=True)
json.dump(out, open(f"{vqa.W}/report_new.json", "w"), ensure_ascii=False, indent=1); print("VQA_NEW_DONE")
