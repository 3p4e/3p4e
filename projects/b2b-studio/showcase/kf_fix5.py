#!/usr/bin/env python3
"""Keyframe review fixes (round 2 below in FIX2) for the eight wave-2 sector films (3 Dec 2026). Rejects: cosmetics s5 a different tall bottle (must be the same amber
dropper bottle); furniture s5 a rustic country kitchen (must match the modern black/oak/stone kitchen of s1); water s3 sand pouring out of a rock;
clinic s1 a reception sign with lettering and a logo, s2 small door signs; heat pump s2 a logo badge on the unit; bank s2 a "Bank" sign with a
logo, s4 lettering on the bakery awning.   kf_fix5.py <films dir>   (prints the keyframe files to delete and regenerate)"""
import json, sys
FD = sys.argv[1]
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
NT = " Plain surfaces with no signs, no lettering, no logos, no text anywhere."
FIX = {
 "sec_cosmetics": {"s5": "Wide still life of a small clear glass dropper bottle with amber serum and a black dropper cap, no label, beside a sprig of green leaves and a folded linen cloth on pale stone in full morning light"},
 "sec_furniture": {"s5": "Wide view of a minimalist modern kitchen with matt black and light oak handleless cabinets and a white veined stone island, a large window, full warm morning light, a bowl of lemons on the island, nobody in the room"},
 "sec_water": {"s3": "Close view of clear spring water bubbling up through pale sand at the bottom of a shallow crystal-clear pool, fine sand grains swirling, sunlight through the water"},
 "sec_clinic": {"s1": "A bright modern clinic reception with a pale wood reception desk, white stone and a large green plant in morning light, glass doors, nobody present" + NT,
                "s2": "A calm modern clinic corridor with soft indirect ceiling light and frosted glass doors, polished floor, nobody present" + NT},
 "sec_heatpump": {"s2": "A sleek plain matte grey outdoor heat pump unit with a round fan grille standing beside a house wall, frost on the ground around it, light snow" + NT},
 "sec_bank": {"s2": "A bright modern bank branch interior with pale wood, a stone floor, soft daylight and empty armchairs, nobody present" + NT,
              "s4": "A small bakery in an old street at sunrise, a plain cream awning, shutters half open, warm light inside, wide view from across the street" + NT},
}
# round 2 (kf_fix5.py films 2): the words "bank" and "reception" make the model paint a sign with a logo; describe the place without naming it
FIX2 = {"sec_clinic": {"s1": "Morning light through tall glass doors into a bright entrance hall with pale wood panelling, a white stone floor and a large green plant, nobody present" + NT,
                       "s2": "A calm corridor of frosted glass walls with soft indirect ceiling light and a polished floor, nobody present" + NT},
        "sec_bank": {"s2": "A bright modern lounge with pale wood panelling, a stone floor, soft beige armchairs and large windows with daylight, nobody present" + NT}}
if sys.argv[2:] == ["2"]: FIX = FIX2
out = []
for film, fx in FIX.items():
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        sh, o = k["file"][len(film) + 1:-4].split("_")[:2]
        if sh in fx:
            k["prompt"] = fx[sh] + (H if o == "h" else V); k["seed"] = 81 if sys.argv[2:] == ["2"] else 71; out.append(f"{film}/{k['file']}")
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
print(" ".join(out))
