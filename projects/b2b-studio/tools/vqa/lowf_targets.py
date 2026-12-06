# The F-graded films with no confirmed defect of severity >= 2 (low overall score, owner 12:40: "retire them too"); same shape as
# sev2_targets.json -> /opt/bd_work/vqa/lowf_targets.json
import json, hashlib, os
R = json.load(open("/opt/bd_work/vqa/report.json")); M = {m["vid"]: m for m in json.load(open("/opt/bd_work/vqa/meta.json")).values()}
def worst(r): s = [d.get("sev_final") or 0 for d in r.get("defects") or []]; return max(s) if s else 0
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
out = {"studio": [], "pitch": {}, "excerpt": [], "skip": []}
for r in R:
    if r.get("grade") != "F" or r.get("trim") or worst(r) >= 2: continue
    p = M[r["vid"]]["path"]
    if r["kind"] == "studio": out["studio"].append(r["id"])
    elif r["kind"] == "pitch": out["pitch"].setdefault(r["id"], []).append(md5(p))
    else: out["excerpt"].append({"id": r["id"], "path": p, "md5": md5(p), "w": worst(r)})
json.dump(out, open("/opt/bd_work/vqa/lowf_targets.json", "w"), indent=1)
print("studio", out["studio"]); print("pitch", list(out["pitch"])); print("excerpts", [(e["id"], e["path"].split("/")[-2]) for e in out["excerpt"]])
