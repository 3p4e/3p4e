#!/usr/bin/env python3
"""LTX box: render the "AI could" trend chains (social_trend/AI_COULD_PROMPTS.md). Each chain = 3 shots; shot n+1 starts from the last
frame of shot n. Uses a copy of render/ltx_batch.py pointed at /workspace/trend (same ComfyUI, already running). Resume-safe.
  chain.py            (reads /workspace/trend/variants.json; clips -> /workspace/trend_out/<variant>_<seed>_s<n>.mp4)"""
import json, os, subprocess
T = "/workspace/trend"; OUT = "/workspace/trend_out"; os.makedirs(f"{T}/kf", exist_ok=True); os.makedirs(OUT, exist_ok=True)
V = json.load(open(f"{T}/variants.json"))
src = open("/workspace/v3bundle/ltx_batch.py").read().replace('B = "/workspace/v3bundle"', f'B = "{T}"').replace('OUT = "/workspace/out"', f'OUT = "{OUT}"')
open(f"{T}/ltx_batch_t.py", "w").write(src)
BASE = {"negative": "blurry, low detail, deformed, morphing, flicker, jitter, watermark, text, duplicate, cartoon, extra objects, warping, melting geometry, extra limbs, extra fingers, bent staff, two staffs, broken beam, flickering beam",
        "steps": 8, "cfg": 1.0, "fps": 24.0, "strength": 0.9}
import shutil
if V.get("lora"): BASE["lora"] = V["lora"]   # character LoRA for the whole set (e.g. AZ, trigger in the prompts)
for v in V["variants"]:
    if v.get("start"): shutil.copy(f"{T}/{v['start']}", f"{T}/kf/{v['start']}")
    for tag, seed in (("A", v["seed"]), ("B", v["seed"] + 500)):
        prev = v.get("start")   # owner 2026-11-29: AZ (Azulon) chains start from a still made with his trained identity
        for n, tpl in enumerate(V["shots"], 1):
            jid = f"{v['id']}_{tag}_s{n}"; out = f"{OUT}/{jid}.mp4"
            p = tpl.format(who=v["who"], room=v["room"], prop=v["prop"], propname=v["propname"])
            j = {"id": jid, "w": 704, "h": 1280, "frames": 121, "seed": seed + n, "prompt": p}
            if prev: j["start"] = prev
            json.dump(dict(BASE, jobs=[j]), open(f"{T}/jobs.json", "w"))
            if not (os.path.exists(out) and os.path.getsize(out) > 100000):
                subprocess.run(["python3", f"{T}/ltx_batch_t.py"], check=False)
            if not os.path.exists(out): print("FAIL", jid, flush=True); break
            prev = f"{jid}_last.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.08", "-i", out, "-frames:v", "1", f"{T}/kf/{prev}"], check=True)
            print("OK", jid, flush=True)
print("TREND_DONE", flush=True)
