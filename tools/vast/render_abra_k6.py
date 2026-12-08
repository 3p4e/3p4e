#!/usr/bin/env python3
"""Abracadabra K6 render — Kandinsky-6.0-Lite-distill-5s via diffusers directly (no ComfyUI).

Locked recipe from doc 43 §124:
  kandinskylab/Kandinsky-6.0-Lite-distill-5s-Diffusers, TI2VA, 832x480, 121 frames @24fps,
  16 steps, guidance_scale 1.0 (distilled), start keyframe only.

K6 native resolution is 480p: 832x480 landscape or 480x832 portrait. Do NOT ask for
1280x736 — that is the LTX-2.5 spec and K6 will not honour it.

Usage: render_abra_k6.py <jobfile.json> <n>
Job: {"n": 0, "kf": "/workspace/kf/kf_00.png", "prompt": "...", "seed": 830000, "frames": 121}
"""
import json, os, sys, time, traceback

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
MODELS = os.environ.get("K6_MODELS", "/workspace/models/k6lite")
OUT = os.environ.get("K6_OUT", "/workspace/out_k6")
W = int(os.environ.get("K6_W", "832"))
H = int(os.environ.get("K6_H", "480"))
STEPS = int(os.environ.get("K6_STEPS", "16"))
CFG = float(os.environ.get("K6_CFG", "1.0"))

def main():
    jobfile = sys.argv[1]
    n = int(sys.argv[2])
    jobs = {str(j["n"]): j for j in json.load(open(jobfile))}
    j = jobs[str(n)]
    print(f"[K6] job {n} kf={j.get('kf')} {W}x{H} steps={STEPS} cfg={CFG}", flush=True)

    import torch
    from diffusers import Kandinsky6TI2VAPipeline
    from diffusers.utils import load_image, export_to_video

    t0 = time.time()
    pipe = Kandinsky6TI2VAPipeline.from_pretrained(MODELS, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    print(f"[K6] loaded in {time.time()-t0:.0f}s", flush=True)

    torch.manual_seed(int(j.get("seed", 830000)))
    kw = dict(prompt=j["prompt"], height=H, width=W,
              num_frames=int(j.get("frames", 121)),
              num_inference_steps=STEPS, guidance_scale=CFG)
    if j.get("kf") and os.path.exists(j["kf"]):
        kw["image"] = load_image(j["kf"])

    t = time.time()
    out = pipe(**kw)
    gen_s = time.time() - t

    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, f"abra_k6_{n:02d}.mp4")
    frames = out.frames[0] if hasattr(out, "frames") else out.frames
    export_to_video(frames, dst, fps=24)
    print(f"[K6] DONE job {n} gen_s={gen_s:.0f} bytes={os.path.getsize(dst)} -> {dst}", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
