#!/usr/bin/env python3
"""Slop Hunt catalogue (owner 2026-12-04: "every video and every frame"). Runs on the Mumbai host:
    python3 build_hunt_catalog.py <src dir with catfilms/plan + showcase/films> [--describe]
Writes /opt/stacks/offer/data/hunt_films.json:
    {film: {"src": "hunt"|"live", "dur": s, "title": str, "desc": str, "shots": [[start, end, "intended content"], ...], "auto": bool}}
- src: the ORIGINAL version (films/hunt/<id>.mp4, with its AI mistakes) when there is one, else the live film.
- shots/desc: what each shot is SUPPOSED to show, from our own generation prompts (catfilms plans, showcase jobs), so the AI referee can tell
  "a face appeared on the pot" from "a pot shaped like a face". Films without prompts get a description written by the vision model from a
  contact sheet (--describe; marked auto=true; weaker, because the model describes what it sees, mistakes included)."""
import os, sys, json, glob, re, subprocess
SITE = "/opt/stacks/bigdogma-site/site/films"; OUT = "/opt/stacks/offer/data/hunt_films.json"
src = sys.argv[1]; describe = "--describe" in sys.argv
sys.path.insert(0, "/opt/stacks/offer/app")

def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    try: return round(float(r.stdout.strip()), 2)
    except ValueError: return 0.0

def even(shots, d):
    n = max(1, len(shots)); L = d / n
    return [[round(i * L, 2), round((i + 1) * L, 2), s] for i, s in enumerate(shots)]

old = json.load(open(OUT)) if os.path.exists(OUT) else {}
films = sorted(os.path.basename(p)[:-4] for p in glob.glob(f"{SITE}/*.mp4"))
R2 = {}                                                                  # newer films: render bundles (motion prompt per shot)
for jp in glob.glob(f"{src}/r2/*/*/jobs.json") + glob.glob("/opt/bd_work/hunt/r2/r2/*/*/jobs.json"):
    for j in json.load(open(jp)).get("jobs", []):
        mm = re.match(r"^(.+)_s(\d+)(_[a-z0-9]+)?$", j.get("id", ""))
        if mm: R2.setdefault(mm.group(1), {}).setdefault(int(mm.group(2)), j.get("prompt", ""))
plans = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{src}/catfilms/plan/*.json")}
cat = {}
for f in films:
    hunt = os.path.exists(f"{SITE}/hunt/{f}.mp4"); path = f"{SITE}/hunt/{f}.mp4" if hunt else f"{SITE}/{f}.mp4"
    e = {"src": "hunt" if hunt else "live", "dur": dur(path), "title": f, "desc": "", "shots": [], "auto": False}
    m = re.match(r"^cf_(.+)_(\d+)_([a-z]+)$", f)
    if m and m.group(1) in plans:
        P = plans[m.group(1)]; i = int(m.group(2)) - 1
        if 0 <= i < len(P["films"]):
            F = P["films"][i]; e["title"] = F.get("title_en") or f; e["desc"] = F.get("desc_en", "")
            e["shots"] = even([(s.get("kf", "") + " Motion: " + s.get("motion", "")).strip() for s in F.get("shots", [])], e["dur"])
    else:
        k = f[4:] if f.startswith(("con_", "sec_")) and not os.path.isdir(f"{src}/showcase/films/{f}") else f
        jp = f"{src}/showcase/films/{k}/jobs.json"
        if os.path.exists(jp):
            J = json.load(open(jp)); seen = []
            for j in J.get("jobs", []):
                mm = re.match(r".*_s(\d+)_h(_c\d+)?$", j.get("id", ""))
                if mm and int(mm.group(1)) > len(seen): seen.append(j.get("prompt", ""))
            e["shots"] = even(seen, e["dur"]); e["desc"] = "Studio film. " + " ".join(s.split(".")[0] + "." for s in seen[:5])
    if not e["shots"] and f in R2:
        sh = [R2[f][k].split(" Smooth realistic")[0].split(" The movement stays")[0] for k in sorted(R2[f])]
        e["shots"] = even(sh, e["dur"])
        if not e["desc"]: e["desc"] = " ".join(x.split(";")[0].rstrip(".") + "." for x in sh[:4])
    if not e["shots"] and describe:
        if old.get(f, {}).get("auto") and old[f].get("desc"): e.update(desc=old[f]["desc"], auto=True)
        else:
            try:
                import slop_ai; e["desc"] = slop_ai.describe(path, f); e["auto"] = True
            except Exception as x: print("describe failed", f, x, file=sys.stderr)
    cat[f] = e
json.dump(cat, open(OUT + ".tmp", "w"), ensure_ascii=False); os.replace(OUT + ".tmp", OUT)
st = os.stat(os.path.dirname(OUT)); os.chown(OUT, st.st_uid, st.st_gid); os.chmod(OUT, 0o640)
print("films", len(cat), "hunt", sum(1 for e in cat.values() if e["src"] == "hunt"), "with shots", sum(1 for e in cat.values() if e["shots"]),
      "auto", sum(1 for e in cat.values() if e["auto"]), "none", [f for f, e in cat.items() if not e["shots"] and not e["desc"]][:40])
