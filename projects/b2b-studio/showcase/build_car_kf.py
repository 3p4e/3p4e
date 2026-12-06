#!/usr/bin/env python3
"""Car-maker keyframes with HiDream-O1 (owner 6 Dec 2026: "regenerate the car manufacturers keyframes with O1").
Builds the keyframe specs for kf_o1ref.py from the existing film definitions, in positive wording only (house rule):
  dongfeng  11 films (showcase/films/dongfeng_a..k), 110 keyframes, 1536x864 + 864x1536; real-car shots use the official photo of
            the model (dongfeng.mk / dongfeng-pv.com, saved on Mumbai in /opt/bd_masters/showcase_20261204/*/showcase/refs/)
  foton     15 Tunland films (foton_v2/films.py), 79 keyframes, 1536x864; official photos from foton.mk (two per model)
usage: build_car_kf.py <out dir>      -> <out>/spec_dongfeng.json, <out>/spec_foton.json (paths are the render box's)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BOX = "/workspace/carkf"
SZ = {True: (1536, 864), False: (864, 1536)}

def positive_df(p):
    p = p.replace("from image 1", "from the reference image").replace("image 1", "the reference image")
    p = re.sub(r",? ?no other cars, no people", ", the only car in a deserted scene", p)
    p = re.sub(r",? ?no other cars", ", the only car in the scene", p)
    p = re.sub(r",? ?no people", ", a deserted scene", p)
    p = p.replace(" Plain surfaces with no signs, no lettering, no logos, no text anywhere.", ". Clean plain surroundings: smooth, unmarked walls and surfaces.")
    p = re.sub(r",? ?no text\b", ", clean unmarked surfaces", p)
    return p

def dongfeng():
    kfs = []
    for f in "abcdefghijk":
        d = json.load(open(f"{HERE}/films/dongfeng_{f}/keyframes/kf_prompts.json"))
        for k in d["keyframes"]:
            w, h = SZ[k["w"] > k["h"]]
            e = dict(film=d["film"], file=k["file"], w=w, h=h, prompt=positive_df(k["prompt"]), seed=k.get("seed", 7))
            if k["mode"] == "edit":
                e["refs"] = [f"{BOX}/refs/dongfeng/{d['film']}_{k['ref']}.png"]; e["ref_key"] = k["ref"]
                if NOPLATE.search(e["prompt"]):   # side view / from above: the plate is out of sight, so no plate wording at all
                    e["prompt"] = e["prompt"].replace(", blank number plate", "").replace(" blank number plate,", "")
                    if e["h"] > e["w"] and "side view" in e["prompt"]: e["prompt"] = e["prompt"].replace("side view", "side view, the whole car visible in the frame,", 1)
                    e["prompt"] += DF_MATCH
                else: e["prompt"] += DF_MATCH + ("" if INTERIOR.search(e["prompt"]) else PLATE)
            kfs.append(e)
    return kfs

# A/B test 6 Dec 06:31: one photo sent twice (REFMODE=dup, subject personalization) kept the car's colour and body; the plates came
# out with stray characters and the pickups gained roof racks, hence the plate and exact-match wording below
PLATE = " The licence plates are smooth, clean blank white plates."
DF_MATCH = " The car matches the reference photo exactly: same paint colour, body shape, wheels and badges."
# 08:30: with plate wording, side views (the official photo of e007/e008/Shine is a side profile) got a plate stuck on the door or a
# giant blank plate on the ground, and a tall full side view cut the car in half
NOPLATE = re.compile(r"side view|from (high )?above", re.I)
INTERIOR = re.compile(r"\b(interior|cabin|dashboard|steering|seat|screen|console)\b", re.I)
FOTON_FIX = [("(on the road, not on the pedestrian Stone Bridge)", "(on the riverside road)"),
             ("Interior macro only, no exterior visible:", "Interior macro, entirely inside the cabin:"),
             ("no readable screen text", "a dark, softly glowing blank screen"), ("no readable text", "smooth unmarked surfaces"),
             ("no hands", "an empty cabin"), ("no other car visible", "the only vehicle in sight"),
             ("signs without readable text", "plain, unlit shopfronts"),
             ("(no statue in frame, no text anywhere on buildings or monuments)", "(plain facades, open paving in front)")]
FOTON_STYLE = (" Photorealistic premium automotive commercial still, cinematic colour grade, the pickup composed near the centre of the "
               "frame, the only vehicle in the scene, clean plain surroundings with smooth unmarked surfaces. The pickup matches the reference "
               "photos exactly: same body, wheels and FOTON badges, the roof clean and empty apart from two thin silver rails along its edges, the black sports bar behind the "
               "cab, the whole body painted in one uniform colour.")
# 09:25 review of fv01: from a red and a white V9 photo O1 painted one pickup half red, half white, and it added a roof rack / a
# lettered roof light bar. Each keyframe now gets the photo of the paint its brief names ("painted Fire Red ..."), sent twice; a paint
# with no photo (Aurora Green, Titanium Grey, ...) keeps both photos, so the colour reads as free, with the uniform-colour wording.
def foton_refs(model, prompt):
    t = prompt.lower()
    if model == "V9" and "painted fire red" in t: return ["v9_fire-red.png"] * 2
    if model == "V9" and "painted flare white" in t: return ["v9_flare-white.png"] * 2
    # 09:45: a paint with no official photo came out in a photo's colour (Phantom Black -> white); paint_refs.py makes one per paint
    for name, slug in V9_PAINTS.items():
        if model == "V9" and f"painted {name}" in t: return [f"v9_{slug}.png"] * 2
    if model == "V7" and re.search(r"\bteal\b", t): return ["v7_aurora-green.png"] * 2
    return FOTON_REFS[model]
V9_PAINTS = {"phantom black": "black", "aurora green": "green", "titanium grey": "grey", "diamond blue": "blue",
             "lightning purple": "purple", "galaxy silver": "silver"}
FOTON_REFS = {"V9": ["v9_fire-red.png", "v9_flare-white.png"], "V7": ["v7_aurora-green.png", "v7_fire-red.png"],
              "G7": ["g7_blue-studio.png", "g7_blue-mountain.png"]}

def foton():
    sys.path.insert(0, os.path.join(HERE, "..", "foton_v2")); import films as F
    kfs = []
    for f in F.FILMS:
        for i, d in enumerate(f["shot_defs"]):
            refs = foton_refs(f["model"], d["kf"])
            p = d["kf"]
            for a, b in FOTON_FIX: p = p.replace(a, b)
            p += FOTON_STYLE + ("" if INTERIOR.search(p) or NOPLATE.search(p) else PLATE)
            kfs.append(dict(film=f["id"], file=f"{d['id']}.png", w=1536, h=864, prompt=p, seed=101 + i,
                            refs=[f"{BOX}/refs/foton/{r}" for r in refs], ref_key=f["model"]))
    return kfs

for name, kfs in (("dongfeng", dongfeng()), ("foton", foton())):
    bad = [k["file"] for k in kfs if re.search(r"\b(no|not|without|never)\b", k["prompt"], re.I)]
    json.dump({"set": name, "keyframes": kfs}, open(f"{OUT}/spec_{name}.json", "w"), indent=1, ensure_ascii=False)
    print(name, len(kfs), "keyframes,", sum(1 for k in kfs if k.get("refs")), "with official reference photos; negations left:", bad)
