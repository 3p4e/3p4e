#!/usr/bin/env python3
"""Dongfeng keyframe review fixes (4 Dec 2026). Rejects:
- dongfeng_a s2_h: a neon sign with lettering behind the Shine GS -> a street of dark glass facades, coloured light without signs
- dongfeng_c s4_v: the Huge turned cream on the autumn pass -> keep it bright white (the 16:9 version is fine and is kept)
- dongfeng_e s4 (both): the charging close-up showed a generic white car -> the lime-green Box from image 1, edited from its photo
kf_fix7.py <films dir>   (rewrites kf_prompts.json, prints the keyframe files to regenerate)"""
import json, sys
FD = sys.argv[1]
H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
NT = " Plain surfaces with no signs, no lettering, no logos, no text anywhere."
NC = ", blank number plate, no other cars, no people"
FIX = {
 "dongfeng_a": {"s2_h": ("The black SUV from image 1 parked on a wet empty city street at night, its orange accent lines and LED headlights glowing, dark glass "
                         "facades behind with soft blue and magenta light reflected on the wet asphalt" + NC + NT, "gs")},
 "dongfeng_c": {"s4_v": ("The bright white SUV from image 1, same pure white paint as in image 1, on a mountain pass road through golden autumn beech forest, "
                         "peaks beyond" + NC, "huge")},
 "dongfeng_e": {"s4": ("Close-up of a charging cable plugged into the side charging port of the lime-green hatchback from image 1, a soft green light glowing "
                       "at the port, city street softly blurred behind, shallow depth of field" + NT, "box")},
}
out = []
for film, fx in FIX.items():
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]:
        sh, o = k["file"][len(film) + 1:-4].split("_")[:2]
        key = f"{sh}_{o}" if f"{sh}_{o}" in fx else sh if sh in fx else None
        if key:
            pr, ref = fx[key]; k.update(prompt=pr + (H if o == "h" else V), seed=91, mode="edit", ref=ref); out.append(f"{film}/{k['file']}")
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
print(" ".join(out))
