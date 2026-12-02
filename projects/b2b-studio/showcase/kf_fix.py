#!/usr/bin/env python3
"""Keyframe review fixes, 1 Dec 2026 (applied after make_showcase.py; keyframes/ is gitignored, so the fixes live here).
Rejects: dyness s2 (generic cylinder cell, not the DL5.0F), riviera s1_e (a different, glittery yacht), clonakilty s5 (garbled
label + extra bottle), smokva s5_v (stray text), swissarabian s5_v (bottle cropped). usage: kf_fix.py [films dir]"""
import json, sys
FD = sys.argv[1] if len(sys.argv) > 1 else "films"
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
FIX = {
 "dyness": {"s2": dict(mode="edit", ref="battery", seed=21, p="The battery from image 1 standing in the middle of a miniature night city of glowing blocks, streets of flowing blue and gold light running out from its base")},
 "riviera": {"s1_e": dict(mode="edit", ref="yacht", seed=21, p="The yacht from image 1 rising from a calm turquoise sea at dawn, its whole hull streaming with clear sparkling water, light refracting through the falling water")},
 "clonakilty": {"s5": dict(mode="edit", ref="bottle", seed=21, p="The bottle from image 1 standing alone on a dark wooden bar beside a crystal tumbler of amber whiskey, warm light, still liquid, the bottle fully in frame")},
 "smokva": {"s5_v": dict(seed=21, p="Night over a calm bay, warm lights twinkling along the shore like fig seeds, clean deep purple sky")},
 "swissarabian": {"s5_v": dict(seed=21, p="The teal perfume bottle with the faceted gold cap standing in the centre of the frame, fully visible from cap to base, on a black reflective surface with a ribbon of smoke curling toward it")},
}
# 2nd review: garbled logo (dyness s2_h), label lost (clonakilty s5_v), light streak (smokva s5_v) -> new seed
RESEED = {"dyness_s2_h": 33, "clonakilty_s5_v": 41, "smokva_s5_v": 41}
# 3rd review: clonakilty s5_v label turned red; smokva s5_v sky kept drawing lettering -> fill the frame with the shoreline
REPROMPT = {"clonakilty_s5_v": "The bottle from image 1 with its deep blue label panel, standing alone on a dark wooden bar beside a crystal tumbler of amber whiskey, warm light, the bottle fully in frame" + V,
            "smokva_s5_v": "Looking along a curving night beach lit by small lanterns among ripe purple figs, the glowing shoreline filling the frame from bottom to top, calm bay water at the side, a thin band of deep purple sky at the top edge" + V}
# render review (21:10): shipbottle s2 end keyframe was a one-mast sloop -> the tall ship morphed in s2 and s3. Rebuild both s2_*_e
# by editing the approved s1 keyframe (refs/shipbottle/ship_h|ship_v.png = kf s1_h|s1_v), so the same three-masted ship carries over.
FIX["shipbottle"] = {"s2_e": dict(mode="edit", ref=None, seed=21, p="The same three-masted sailing ship from image 1, now free of its bottle, sailing on real sea water that spreads across the wooden desk into open ocean, sea spray in warm light")}
for f, fx in FIX.items():
    fn = f"{FD}/{f}/keyframes/kf_prompts.json"; S = json.load(open(fn))
    for k in S["keyframes"]:
        key = k["file"][len(f) + 1:-4]; p = key.split("_"); gen = p[0] + ("_e" if key.endswith("_e") else "")
        d = fx.get(gen) or fx.get(key)
        if not d: continue
        k["prompt"] = d["p"] + (H if p[1] == "h" else V); k["seed"] = d["seed"]
        if "mode" in d: k["mode"], k["ref"] = d["mode"], (d["ref"] or "ship_" + p[1])
        print("fixed", k["file"])
    for k in S["keyframes"]:
        if k["file"][:-4] in RESEED: k["seed"] = RESEED[k["file"][:-4]]
        if k["file"][:-4] in REPROMPT: k["prompt"] = REPROMPT[k["file"][:-4]]
    json.dump(S, open(fn, "w"), indent=1, ensure_ascii=False)
