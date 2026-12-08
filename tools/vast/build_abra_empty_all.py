#!/usr/bin/env python3
"""Build all 70 empty-stage keyframes with jobfile-exact names."""
import json, sys
from pathlib import Path

PROJ = Path("/a0/usr/projects/vast")
sys.path.insert(0, str(PROJ / "tools"))
import build_abra_keyframes_empty as B

JOBS = json.load(open(PROJ / "tools/vast/jobfiles/abra_k6_materialise_batch.json"))
outdir = PROJ / "media/abracadabra_render/kf_empty_all"
outdir.mkdir(parents=True, exist_ok=True)

wands = {"day": B.load_wand("day"), "night": B.load_wand("night")}
count = 0
for j in JOBS:
    n = int(j["n"])
    v = j["variant"]
    kf = B.build(wands[v], night=(v == "night"))
    dst = outdir / f"k6kf_empty_{v}_{n:02d}.png"
    kf.save(dst)
    count += 1
print(f"built {count} keyframes -> {outdir}")
