#!/usr/bin/env python3
"""Keyframe review fixes for the 17 new sector films (4 Dec 2026). Rejects: jewellery s3 lettering painted on the watch dial (both
orientations, so h and v stay the same watch); tech s2 a woofer with a garbled brand word on the rim (v), h regenerated to match.
kf_fix6.py <films dir>   (rewrites kf_prompts.json, prints the keyframe files to delete and regenerate)"""
import json, sys
FD = sys.argv[1]
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
NT = " Plain surfaces with no signs, no lettering, no logos, no text anywhere."
FIX = {
 "sec_jewellery": {"s3": "Close-up of a minimalist polished steel wristwatch on dark leather, a completely blank glossy white dial with only two slim steel hands and twelve "
                         "small thin bar markers, sapphire glass catching soft light" + NT},
 "sec_tech": {"s2": "Extreme macro filling the whole frame: dark charcoal woven fabric speaker cloth meeting a brushed aluminium edge with fine machined lines, "
                    "soft side light showing the weave texture" + NT},
}
out = []
for film, fx in FIX.items():
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        sh, o = k["file"][len(film) + 1:-4].split("_")[:2]
        if sh in fx:
            k["prompt"] = fx[sh] + (H if o == "h" else V); k["seed"] = 71; out.append(f"{film}/{k['file']}")
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
print(" ".join(out))
