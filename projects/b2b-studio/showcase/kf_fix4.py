#!/usr/bin/env python3
"""LED keyframe review fixes (2 Dec 07:35): flexled_d s3_h showed shop signs reading like real luxury brands -> no signage; flexled_e s1
formed a letter S / an 8 -> a long low horizontal wave.   kf_fix4.py <films dir>"""
import json, sys
FD = sys.argv[1]; H = " Wide 16:9 composition. Photorealistic, high detail."; V = " Vertical 9:16 composition, subject centred. Photorealistic, high detail."
def fix(film, fn):
    p = f"{FD}/{film}/keyframes/kf_prompts.json"; S = json.load(open(p))
    for k in S["keyframes"]: sh, o = k["file"][len(film) + 1:-4].split("_")[:2]; fn(k, sh, o)
    json.dump(S, open(p, "w"), indent=1, ensure_ascii=False)
def d(k, s, o):
    if s == "s3" and o == "h": k["seed"] = 61; k["prompt"] = ("A tall cylindrical LED column in a modern minimalist atrium of plain white architecture with no shops and no signage, showing deep blue ocean waves wrapping around it, soft daylight, empty atrium" + H)
def e(k, s, o):
    if s == "s1": k["seed"] = 61; k["prompt"] = ("A thin flexible LED panel lying in one long low horizontal wave across a black acrylic plinth in a dark studio, glowing with a warm amber to teal gradient" + (H if o == "h" else V))
fix("flexled_d", d); fix("flexled_e", e); print("ok")
