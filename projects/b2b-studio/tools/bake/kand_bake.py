#!/usr/bin/env python3
"""Bake-off video: Kandinsky 6.0 Pro (distilled, MIT) image-to-video, 10 steps, guidance 1.0, video only, then its own x2 super-resolution.
usage: kand_bake.py <jobs.json> [--h 720 --w 1280]   jobs = [{id, start, prompt, seed, frames}] -> /workspace/bake/vid/<id>.mp4 (+ <id>_sr.mp4)"""
import json, os, sys, time, torch
from diffusers import Kandinsky6TI2VAPipeline
from diffusers.utils import load_image, export_to_video
OUT = "/workspace/bake/vid"; os.makedirs(OUT, exist_ok=True)
jobs = json.load(open(sys.argv[1]))
H = int(sys.argv[sys.argv.index("--h") + 1]) if "--h" in sys.argv else 720
W = int(sys.argv[sys.argv.index("--w") + 1]) if "--w" in sys.argv else 1280
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
pipe = Kandinsky6TI2VAPipeline.from_pretrained("/workspace/hf/kand_pro", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
for j in jobs:
    dst = f"{OUT}/{j['id']}.mp4"
    if os.path.exists(dst): continue
    t0 = time.time()
    try:
        o = pipe(prompt=j["prompt"], image=load_image(j["start"]), height=H, width=W, num_frames=j["frames"], num_inference_steps=10,
                 guidance_scale=1.0, sample_audio=False, generator=torch.Generator("cpu").manual_seed(j["seed"]))
    except Exception as e:
        log("FAIL", j["id"], repr(e)[:800]); continue
    export_to_video(o.frames[0], dst, fps=24); log("OK", j["id"], f"{time.time() - t0:.0f}s", H, W)
    torch.save(o.frames[0], f"/workspace/bake/{j['id']}_frames.pt")
del pipe; torch.cuda.empty_cache()
if "--sr" in sys.argv:
    from diffusers import Kandinsky6SRPipeline
    torch._inductor.config.max_autotune = True
    sr = Kandinsky6SRPipeline.from_pretrained("/workspace/hf/kand_sr", torch_dtype=torch.bfloat16)
    sr.transformer.set_attention_backend("flex"); sr.enable_model_cpu_offload()
    for j in jobs:
        p = f"/workspace/bake/{j['id']}_frames.pt"; dst = f"{OUT}/{j['id']}_sr.mp4"
        if not os.path.exists(p) or os.path.exists(dst): continue
        t0 = time.time()
        try: up = sr(video=torch.load(p), resolution_scale=2, num_inference_steps=4).frames[0]
        except Exception as e: log("SR_FAIL", j["id"], repr(e)[:800]); continue
        export_to_video(up, dst, fps=24); log("SR_OK", j["id"], f"{time.time() - t0:.0f}s")
log("KAND_END")
