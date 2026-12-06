# Targets for "retire all severity 2 now" (owner 6 Dec 12:05): F-grade films with a confirmed severity >= 2 defect that were not trimmed
# and not already removed/retired; split by where they live. Writes /opt/bd_work/vqa/sev2_targets.json
import json, hashlib, os, collections
R = json.load(open("/opt/bd_work/vqa/report.json")); M = {m["vid"]: m for m in json.load(open("/opt/bd_work/vqa/meta.json")).values()}
HIDDEN = set(open("/opt/bd_work/backup_qa_hide_20261206/ids.txt").read().split())
RETIRED = {"sec_spa_film_9x16", "clonakilty_c_film_9x16", "swissarabian_film_9x16", "timelapse_developer_film", "andermatt_a_film", "alliance_film_b",
           "zito_commercial", "autonesi_discovery_9x16", "chargego_a_film_9x16", "speeex_recruitment_film", "led_yestech_show", "led_yestech_maker"}
def worst(r): s = [d.get("sev_final") or 0 for d in r.get("defects") or []]; return max(s) if s else 0
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
out = {"studio": [], "pitch": {}, "excerpt": [], "skip": []}
for r in R:
    if r.get("grade") != "F" or r.get("trim") or worst(r) < 2: continue
    p = M[r["vid"]]["path"]
    if r["kind"] == "studio":
        if r["id"] in HIDDEN: continue
        if "/media/" in p or r["id"].startswith("showreel") or r["id"] == "howto": out["skip"].append((r["id"], p)); continue
        out["studio"].append(r["id"])
    elif r["kind"] == "pitch":
        if r["id"] in RETIRED: continue
        out["pitch"].setdefault(r["id"], []).append(md5(p))
    else: out["excerpt"].append({"id": r["id"], "path": p, "md5": md5(p), "w": worst(r)})
out["studio"] = sorted(set(out["studio"]))
json.dump(out, open("/opt/bd_work/vqa/sev2_targets.json", "w"), indent=1)
print("studio", len(out["studio"]), "pitch ids", len(out["pitch"]), "files", sum(len(v) for v in out["pitch"].values()), "excerpts", len(out["excerpt"]), "skipped", out["skip"])
print("studio sample", out["studio"][:8]); print("pitch sample", list(out["pitch"])[:8])
print("excerpt names", collections.Counter(os.path.basename(e["path"]) for e in out["excerpt"]))
