#!/usr/bin/env python3
"""Video bake-off jobs. usage: mkjobs.py <pick json: {shot: "model/file.png"}> -> /workspace/bake/jobs_ltx.json, jobs_kand.json
LTX: new keyframe and old keyframe, both at 1920x1088, 30 steps, CFG 3.5, bf16 (the baseline clip was int8 dev at 1280x704 for
yacht/perfume and int8 distilled 8 steps for EV). Kandinsky: new keyframe, 1280x720, 10 steps."""
import json, sys
T = json.load(open("/workspace/bake/tests.json")); P = json.load(open(sys.argv[1]))
ltx, kand = [], []
for s in T["shots"]:
    new = f"/workspace/bake/kf/{P[s['id']]}"; old = f"/workspace/bake/kf/base/{s['id']}.png"
    base = dict(prompt=s["video_prompt"], seed=s["seed"], frames=s["frames"], w=1920, h=1088, steps=30, cfg=3.5)
    ltx.append(dict(base, id=f"ltxmax_newkf_{s['id']}", start=new))
    kand.append(dict(id=f"kand_newkf_{s['id']}", start=new, prompt=s["video_prompt"], seed=s["seed"], frames=s["frames"]))
for s in T["shots"]:
    ltx.append(dict(id=f"ltxmax_oldkf_{s['id']}", start=f"/workspace/bake/kf/base/{s['id']}.png", prompt=s["video_prompt"], seed=s["seed"],
                    frames=s["frames"], w=1920, h=1088, steps=30, cfg=3.5))
json.dump(ltx, open("/workspace/bake/jobs_ltx.json", "w"), indent=1); json.dump(kand, open("/workspace/bake/jobs_kand.json", "w"), indent=1)
print(len(ltx), len(kand))
