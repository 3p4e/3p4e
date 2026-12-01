# Slop regeneration, step 2: the GPU-box bundle from regen_jobs.json (regen_shots.py).
#   python3 regen_bundle.py <regen_jobs.json> <out dir> [A|B] [rejected edits file]
#   A -> jobs.json: every shot again from its ORIGINAL keyframe with a new seed (id <film>_s<k>_A), plus edits.json for qwen_edit.py
#   B -> jobs.json: the same shots from the Qwen-edited keyframes (<name>_q.jpg) with another seed (id ..._B), minus rejected edits
#   S -> jobs.json: the same shots from the ORIGINAL keyframes with a second new seed (id ..._B). Used on 29 Nov: the Qwen edits were
#        instructed with the defect text and drew the defect instead of removing it (teddy bear, metal nozzle, blob bees), so none was used.
import json, os, sys
R = json.load(open(sys.argv[1]))["shots"]; OUT = sys.argv[2]; MODE = sys.argv[3] if len(sys.argv) > 3 else "A"
REJ = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 and os.path.exists(sys.argv[4]) else set()
os.makedirs(OUT, exist_ok=True)
NEG = ("blurry, warped faces, deformed hands, fused fingers, extra fingers, extra limbs, morphing objects, melting objects, faces on objects, "
       "text, letters, logo, subtitles, watermark, flicker, jitter, low quality, cartoon")
def q(name): b, e = os.path.splitext(name); return f"{b}_q{e}"
jobs, edits = [], []
for key, s in sorted(R.items()):
    j = dict(s["job"]); seed = int(j.get("seed", 1))
    fix = " ".join(d["what"] for d in s["defects"])[:420]
    if MODE == "A":
        jobs.append(dict(j, id=f"{key}_A", seed=(seed + 7919) % 100000))
        for k in ("start", "end"):
            if j.get(k): edits.append(dict(src=j[k], dst=q(j[k]), fix=fix))
    elif MODE == "S":
        jobs.append(dict(j, id=f"{key}_B", seed=(seed + 15485) % 100000))
    else:
        if j["start"] in REJ: continue
        b = dict(j, id=f"{key}_B", seed=(seed + 15485) % 100000, start=q(j["start"]))
        if j.get("end"): b["end"] = j["end"] if j["end"] in REJ else q(j["end"])
        jobs.append(b)
json.dump({"fps": 24, "steps": 8, "cfg": 1.0, "strength": 0.85, "negative": NEG, "jobs": jobs}, open(f"{OUT}/jobs.json", "w"), indent=1)
if MODE == "A": json.dump(edits, open(f"{OUT}/edits.json", "w"), ensure_ascii=False, indent=1)
print(MODE, len(jobs), "jobs,", len(edits), "keyframe edits")
