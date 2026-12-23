#!/usr/bin/env python3
"""QA (vqa.py passes A-E, same grading) of the winery films that are in stock but not on bigdogma.tech (owner 23 Dec 2026: "run the QA on the stock wine films").
No shot prompts exist for these, so vqa.py judges them from title and context in 5 s windows. Read-only on the films; writes /opt/bd_work/vqa_wine only.
  vqa_wine.py   ->  /opt/bd_work/vqa_wine/report_wine.json"""
import sys, os, json, hashlib
sys.path.insert(0, "/opt/bd_work/vqa"); import vqa
vqa.W = "/opt/bd_work/vqa_wine"; os.makedirs(f"{vqa.W}/res", exist_ok=True); vqa.KEY = vqa.key()
FILES = [("/opt/h3/BIG_DOGMA_H3_part1/films_16x9/sector_wine_H3.mp4", "16:9", "H3 sector film for wineries"),
         ("/opt/h3/BIG_DOGMA_H3_part1/films_9x16/sector_wine_H3_9x16.mp4", "9:16", "H3 sector film for wineries"),
         ("/opt/bd_masters/catfilms_v3/cf_wine_3_commercial.mp4", "16:9", "wine commercial (master of the site's cf_wine_3)"),
         ("/opt/bd_masters/catfilms_v3/cf_wine_4_commercial.mp4", "16:9", "wine commercial (master of the site's cf_wine_4)"),
         ("/opt/h3/web_hold/_site/sector_wine.mp4", "16:9", "older sector wine film (web_hold)"),
         ("/opt/stacks/ai-studio-pitch/site/lQJvR6-OjLuI8AXl/sector_wine_film.mp4", "16:9", "per-prospect sector wine film")]
meta = []
for p, asp, d in FILES:
    if not os.path.exists(p): print("missing", p); continue
    meta.append({"vid": hashlib.sha1(p.encode()).hexdigest()[:12], "path": p, "probe": vqa.probe(p), "aspect": asp, "site": [], "pitch_names": [], "n_pages": 0,
                 "title": os.path.basename(p)[:-4], "sector": "wine and wineries", "desc": f"Studio film for the wine and winery sector: {d}.", "shots": [], "kind": "studio", "id": os.path.basename(p)[:-4] + "@" + p.split("/")[2]})
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(vqa.run_one, meta))
out = []
for m in meta:
    r = json.load(open(f"{vqa.W}/res/{m['vid']}.json")); st, trim, bad = vqa.status(m, r); g = vqa.grade(st, trim, r); c = r.get("critique", {}) or {}
    conf = [{"t": d["t"], "sev": d.get("sev_final"), "type": d.get("type"), "what": d.get("what")} for d in r.get("defects", []) if d.get("confirmed")]
    out.append({"id": m["id"], "path": m["path"], "grade": g, "status": st, "overall": c.get("overall"), "verdict": c.get("verdict"), "bad_shots": bad, "trim": trim, "confirmed": conf})
    print(m["id"], g, st, c.get("overall"), bad, [(d["t"], d["sev"], (d["what"] or "")[:90]) for d in conf], flush=True)
json.dump(out, open(f"{vqa.W}/report_wine.json", "w"), ensure_ascii=False, indent=1); print("VQA_WINE_DONE")
