#!/usr/bin/env python3
"""Keyframe review fixes for the v2 remakes (2 Dec). quick2: s1 was a rusted wreck, s2 had a readable plate, s3-s5 became a different
modern car with a real third-party badge -> s1/s2 regenerated as one generic unbranded car with a blank plate; s3-s5 are edits of the
approved s2 keyframe (refs/quick2/car_<h|v>.png) so the same car carries through. dyness2 s5_h: garbled lettering on the battery -> new seed.
  kf_fix2.py <films dir> [stage]   stage 1: s1/s2 (+dyness2); stage 2: s3-s5 as edits of the s2 car"""
import json, sys
FD = sys.argv[1]; stage = sys.argv[2] if len(sys.argv) > 2 else "1"
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
CAR = "a compact red hatchback of generic design, smooth grille without any emblem, smooth body panels without badges, clean but slightly dull matte red paint, a blank white number plate"
Q1 = {"s1": dict(seed=37, p="Extreme macro of the round headlight of a red compact hatchback in a dark studio, a single water drop on the clear headlight lens, one soft key light, shallow depth of field, smooth surfaces"),
      "s2": dict(seed=37, p=f"Studio photograph of {CAR}, standing alone in a dark minimalist studio, glossy black floor, one soft overhead light, three-quarter front view")}
Q2 = {"s3": dict(p="The same car from image 1 seen from the side in the same dark studio, a thin vertical line of bright white light standing at its front bumper, black glossy floor, blank plate"),
      "s4": dict(p="The same car from image 1 with deep glossy flawless red paint, driving through a wet city street at night, neon and street-light reflections on the asphalt, low tracking angle, blank plate, no signs with text"),
      "s5": dict(p="The same car from image 1 with deep glossy flawless red paint, parked in a dark studio, rim light tracing its silhouette, polished black floor reflecting it, front three-quarter hero view, blank plate")}
def fix(film, fn):
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        key = k["file"][len(film) + 1:-4]; fn(k, key.split("_")[0], key.split("_")[1])
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
if stage == "1":
    def q(k, s, o):
        if s in Q1: k["prompt"] = Q1[s]["p"] + (H if o == "h" else V); k["seed"] = Q1[s]["seed"]; k["mode"] = "t2i"; k["ref"] = None
    fix("quick2", q)
    def d(k, s, o):
        if s == "s5" and o == "h": k["seed"] = 41; k["prompt"] = k["prompt"].replace("its small status light", "its plain smooth front panel and small status light")
    fix("dyness2", d)
elif stage == "1b":   # s2 itself through the edit model (its instruction removes logos): same car, no grille emblem
    def q(k, s, o):
        if s == "s2": k["prompt"] = f"The same car from image 1 with a smooth grille without any emblem, in the same dark minimalist studio, glossy black floor, one soft overhead light, three-quarter front view, blank plate" + (H if o == "h" else V); k["mode"] = "edit"; k["ref"] = f"car_{o}"; k["seed"] = 37
    fix("quick2", q)
else:
    def q(k, s, o):
        if s in Q2: k["prompt"] = Q2[s]["p"] + (H if o == "h" else V); k["mode"] = "edit"; k["ref"] = f"car_{o}"; k["seed"] = 33
    fix("quick2", q)
print("ok stage", stage)
