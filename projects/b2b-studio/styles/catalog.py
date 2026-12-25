#!/usr/bin/env python3
"""The two mandatory choices for every AI film: SETTING (whose world: culture, place, period) and DRAWING STYLE (whose hand: painter or technique).
catalog.py                                   list both catalogues
catalog.py new <project_dir> <setting> <drawing_style> --approved "<owner's words, date>"   write film_style.json
catalog.py check <project_dir>               exit 0 only if both are chosen, known and approved by the owner; run it before any generation
catalog.py prompt <project_dir>              the two sentences that go into every keyframe and clip prompt
catalog.py world <project_dir>               houses, clothes and ornament of the setting: use them in the text of the shots where they are visible"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); C = json.load(open(f"{H}/catalog.json"))
S = {x["id"]: x for x in C["settings"]}; D = {x["id"]: x for x in C["drawing_styles"]}
def load(p):
    f = os.path.join(p, "film_style.json")
    if not os.path.exists(f): return None, [f"{f} is missing: choose a setting and a drawing style first"]
    try: j = json.load(open(f))
    except ValueError as e: return None, [f"{f} is not valid JSON: {e}"]
    e = []
    if j.get("setting") not in S: e.append(f"setting {j.get('setting')!r} is not in the catalogue")
    if j.get("drawing_style") not in D: e.append(f"drawing style {j.get('drawing_style')!r} is not in the catalogue")
    if not str(j.get("owner_approved") or "").strip(): e.append("the owner's approval of the pair is not recorded")
    return j, e
def prompt(j):   # only the world's name and time: a list of its houses, snow or clothes gets painted into every shot, even a face close-up (tested 25 Dec 2026). Each shot's own text names what is visible, from `catalog.py world`
    s, d = S[j["setting"]], D[j["drawing_style"]]; return f"Setting: {s['name']}, {s['time']}. Drawing style: {d['prompt']}."
def world(j): s = S[j["setting"]]; return "\n".join(f"{k}: {s[k]}" for k in ("place", "clothes", "ornament"))
def main(a):
    if not a:
        for t, m in (("SETTINGS", S), ("DRAWING STYLES", D)): print(f"{t} ({len(m)})"); [print(f"  {k:18} {v['name']}") for k, v in m.items()]
        return 0
    if a[0] == "new":
        if len(a) != 6 or a[4] != "--approved": print(__doc__); return 2
        f = os.path.join(a[1], "film_style.json"); j = {"setting": a[2], "drawing_style": a[3], "owner_approved": a[5]}
        if a[2] not in S or a[3] not in D or not a[5].strip(): print("unknown setting or drawing style, or empty approval"); return 1
        if os.path.exists(f): print(f"{f} exists: back it up and move it first"); return 1
        json.dump(j, open(f, "w"), indent=1, ensure_ascii=False); print("written", f); return 0
    if a[0] in ("check", "prompt", "world") and len(a) == 2:
        j, e = load(a[1])
        if e: print("STYLE BLOCKED: " + "; ".join(e)); return 1
        print(prompt(j) if a[0] == "prompt" else world(j) if a[0] == "world" else f"STYLE OK: {S[j['setting']]['name']} + {D[j['drawing_style']]['name']}"); return 0
    print(__doc__); return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
