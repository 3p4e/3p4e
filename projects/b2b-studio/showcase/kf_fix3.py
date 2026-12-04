#!/usr/bin/env python3
"""Keyframe review fixes for the 14 'three films per company' scripts (2 Dec 06:20). Rejects: eldrive_c s3_v garbled lettering;
quick_b s1_h lettering on the paint, s3 a brush instead of a wiper; quick_c s1 a black SUV tyre (not our car); riviera_c s4 the yacht looked
sunk; swissarabian_b s2 a different brand's perfume bottle.   kf_fix3.py <films dir>"""
import json, sys
FD = sys.argv[1]
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
FIX = {  # film: {shot: (orientations, seed, prompt or None, mode, ref)}
 "eldrive_c": {"s3": ("v", 51, None, None, None)},
 "quick_b": {"s1": ("h", 51, "Extreme macro of rain drops beading on smooth glossy red car paint at night, plain painted panel, city lights blurred in the drops", None, None),
             "s3": ("hv", 51, "Rain drops streaking across a car windscreen seen from outside at night, soft city lights blurred behind the glass", "t2i", None)},
 "quick_c": {"s1": ("hv", 51, "Low close-up of the front wheel of the car from image 1 rolling over wet autumn leaves on a quiet road, soft light", "edit", "car")},
 "riviera_c": {"s4": ("hv", 51, "Aerial top-down view of the yacht from image 1 at anchor in a calm turquoise lagoon, its shadow on the white sand below", "edit", "yacht")},
 "swissarabian_b": {"s2": ("hv", 51, "Golden liquid swirling in slow motion inside a clear round glass decanter without a cap, warm light refracting through it, black background", "t2i", None)},
}
for film, fx in FIX.items():
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        sh, o = k["file"][len(film) + 1:-4].split("_")[:2]
        if sh in fx and o in fx[sh][0]:
            _, seed, pr, mode, ref = fx[sh]; k["seed"] = seed
            if pr: k["prompt"] = pr + (H if o == "h" else V)
            if mode: k["mode"], k["ref"] = mode, ref
            print("fixed", k["file"])
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
