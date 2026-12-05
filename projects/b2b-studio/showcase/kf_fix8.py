#!/usr/bin/env python3
"""Keyframe review fixes for ORDER10 (5 Dec 2026): evcharge s1_v blocky text-like reflection in the wet asphalt; evcharge s2 car reads as a
real brand (Tesla Model 3 shape): a generic crossover of no recognisable make; insurance s3_v umbrella floating in mid-air.
kf_fix8.py <films dir>   (rewrites kf_prompts.json, prints the keyframe files to delete and regenerate)"""
import json, sys
FD = sys.argv[1]
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
NT = " Plain surfaces with no signs, no lettering, no logos, no text anywhere."
FIX = {
 "sec_evcharge": {"s1_v": "A modern EV charging station canopy at night with glowing white light strips, %s parked under it, dry matte asphalt with soft even reflections, no puddles, no people" % "a generic silver compact electric crossover with an upright rounded body, a smooth closed front panel with a thin light bar, of no recognisable make or brand" + NT,
                  "s2": "%s driving on an empty coastal road at dusk, side tracking view, sea on the left, no people visible" % "a generic silver compact electric crossover with an upright rounded body, a smooth closed front panel with a thin light bar, of no recognisable make or brand" + NT},
 "sec_insurance": {"s3_v": "A sturdy dark umbrella standing open on the wooden floor of a covered porch, its handle resting on the boards, light rain falling beyond the railing, raindrops on the canopy" + NT},
}
# round 2 (kf_fix8.py films 2): s1_h still the old sedan (must match s1_v); s2 the crossover shows a round badge on the nose
CAR2 = "a generic silver compact electric crossover with an upright rounded body and a smooth blank front panel with a thin light bar, with no badge, no emblem and no lettering anywhere on the car"
FIX2 = {"sec_evcharge": {"s1": "A modern EV charging station canopy at night with glowing white light strips, " + CAR2 + " parked under it, dry matte asphalt with soft even reflections, no puddles, no people" + NT,
                         "s2": CAR2[0].upper() + CAR2[1:] + " driving on an empty coastal road at dusk, side tracking view, sea on the left, no people visible" + NT}}
if sys.argv[2:] == ["2"]: FIX = FIX2
out = []
for film, fx in FIX.items():
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        sh, o = k["file"][len(film) + 1:-4].split("_")[:2]
        key = sh if sh in fx else f"{sh}_{o}" if f"{sh}_{o}" in fx else None
        if key:
            k["prompt"] = fx[key] + (H if o == "h" else V); k["seed"] = 93 if sys.argv[2:] == ["2"] else 91; out.append(f"{film}/{k['file']}")
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
print(" ".join(out))
