#!/usr/bin/env python3
"""H3 (MiniMax-H3 FL2VA, local SGLang on the GPU box) jobs for the Chinese vehicle-maker concept films (owner 2026-11-29).
Each brand: 4 clips of 5 s, each starting from one of the maker's own official photos (first frame). Prompts follow
VIDEO_STANDARD_PRACTICE.md §2: camera move + ONE vehicle action + "holds on the final frame" + style + sound; the move is chosen
per photo by its composition (shots.json, written after looking at the photos), the vehicle never leaves the frame, no people.
  h3_jobs.py <leads.json> <shots.json> > jobs.json
shots.json: {"<key>_<n>": {"file": "<key>_<n>.jpg", "comp": "front34|side|rear34|front|wide|hero", "bg_vehicle": false, "terrain": "road|gravel|sand|snow|mud|city|studio", "note": "optional extra"}}
"""
import json, sys
L = {c["key"]: c for c in json.load(open(sys.argv[1]))}; SH = json.load(open(sys.argv[2]))
# one action per composition; the vehicle stays in frame and ends composed (moderate motion: violent action morphs shapes)
MOVE = {
    "front34": "Slow low push-in toward the {m}. The {m} rolls forward a few metres toward the camera at walking pace, wheels turning, light gliding along the bonnet and body lines. The {m} filling the frame in a clean three-quarter view holds on the final frame.",
    "front":   "Slow low dolly back in front of the {m} as it drives steadily toward the camera, headlights on. The {m} centred, head-on and close, holds on the final frame.",
    "side":    "Smooth tracking shot alongside the {m} at the same speed as it drives past the landscape, wheels turning, the background sliding by with gentle motion blur. The {m} in clean side profile, centred, holds on the final frame.",
    "rear34":  "Slow crane rise behind the {m} as it drives away along the {t}, tail lights glowing. The {m} small against the wide landscape, still in frame, holds on the final frame.",
    "hero":    "Slow cinematic arc around the parked {m}, the camera moving a few degrees to the side; the {m} stays still, its headlights switch on and light glides along the body. The {m} in a clean hero view holds on the final frame.",
    "wide":    "Slow aerial glide toward the {m} driving along the {t} through the landscape. The {m} in the centre of the wide view holds on the final frame.",
}
TERR = {"road": "road", "gravel": "gravel track", "sand": "sandy track", "snow": "snowy road", "mud": "dirt track", "city": "city street", "studio": "road"}
SOUND = {"road": "Natural engine and tyre sound", "gravel": "Natural engine and gravel crunch", "sand": "Natural engine and sand sound",
         "snow": "Natural engine and snow crunch", "mud": "Natural engine and mud sound", "city": "Natural engine and quiet city ambience", "studio": "Natural engine sound"}
jobs = []
for i, (sid, s) in enumerate(sorted(SH.items())):
    key = sid.rsplit("_", 1)[0]; c = L[key]; m = c.get("model_short", c["model"]); t = s.get("terrain", "road")
    fid = (f"the {m} exactly as in the first frame: same grille, headlights, badges, body lines, wheels and colour")
    p = (MOVE[s["comp"]].format(m=m, t=TERR[t]) + (" " + s["note"] if s.get("note") else "") +
         f" Keep {fid}; " + ("the other parked vehicle stays still and unchanged; " if s.get("bg_vehicle") else "only one vehicle, ") + "no people, no animals, no added text or captions."
         f" Photorealistic automotive commercial cinematography, crisp detail, calm confident pacing. {SOUND[t]} only, no music, no speech.")
    jobs.append({"id": sid, "task": "fl2va", "seed": 7300 + 10 * list(L).index(key) + int(sid.rsplit("_", 1)[1]),
                 "prompt": p, "conds": [{"type": "image", "uri": f"file:///data/minimax-h3/{s['file']}", "role": "keyframe", "frame_index": 0}]})
json.dump(jobs, sys.stdout, indent=1, ensure_ascii=False)
print(len(jobs), "jobs", file=sys.stderr)
