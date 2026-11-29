#!/usr/bin/env python3
"""H3 (MiniMax-H3 FL2VA, local SGLang on the GPU box) jobs for the Chinese vehicle-maker concept films (owner 2026-11-29).
Each brand: 4 clips of 5 s, each starting from one of the maker's own official photos (first frame), with a camera move and
vehicle motion that suits the photo; engine/ambient sound only. Same request shape as foton_action/run_jobs.py.
  h3_jobs.py <leads.json> <images dir (<key>_<n>.jpg, 1280x720 cover crops)> > jobs.json
"""
import json, sys, os
L = json.load(open(sys.argv[1])); D = sys.argv[2]
MOVES = [
    "The {m} drives slowly towards the camera and passes it; the camera tracks alongside at the same speed, wheels turning, light catching the body lines.",
    "Slow cinematic push-in on the {m} as it starts to move forward; dust and small stones lift from the tyres, the suspension works over the uneven ground.",
    "The camera orbits gently around the parked {m}; the headlights switch on and the vehicle pulls away out of frame.",
    "Low tracking shot: the {m} accelerates along the road with confident, stable motion; the background slides past with natural motion blur.",
]
STYLE = " Photorealistic automotive commercial cinematography, the vehicle keeps exactly its real design, badges, proportions and colour, stable shapes, no extra vehicles, no text. Natural engine and ambient sound only, no speech, no music."
jobs = []
for i, c in enumerate(L):
    k = c["key"]
    imgs = sorted(f for f in os.listdir(D) if f.startswith(k + "_") and f.endswith(".jpg"))[:4]
    for n, f in enumerate(imgs):
        jobs.append({"id": f"{k}_{n + 1}", "task": "fl2va", "seed": 7300 + i * 10 + n,
                     "prompt": MOVES[n % 4].format(m=c["model"]) + STYLE,
                     "conds": [{"type": "image", "uri": f"file:///data/minimax-h3/{f}", "role": "keyframe", "frame_index": 0}]})
json.dump(jobs, sys.stdout, indent=1)
print(len(jobs), "jobs", file=sys.stderr)
