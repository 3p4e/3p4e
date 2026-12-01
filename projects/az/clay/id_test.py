#!/usr/bin/env python3
"""Face-identity test (owner 30 Nov, "the face is not AZ"): close-ups rendered with the first frame held less firmly
(strength 0.6 / 0.4) so the AZ LoRA can set the face, plus Qwen first frames with AZ's own photo as identity reference.
Writes /workspace/idtest/*.mp4 and a comparison sheet against AZ's real photo."""
import os, subprocess, time
src = open("/workspace/clay/run_mt2.py").read(); exec(src[:src.index("JOBS=")])      # prompt(), ltx(), nframes(), paths
os.environ.setdefault("AZ_LORA_WIDE", "/workspace/azlora/az_lora_v4_step02500.safetensors"); os.environ.setdefault("AZ_LORA_CLOSE", os.environ["AZ_LORA_WIDE"])
dims = {"v": (704, 1280), "h": (1280, 704)}
os.makedirs("/workspace/idtest", exist_ok=True)
def ltx_s(clay, out, frames, w, h, img, st, p):
    cmd = ["uv", "run", "python", "-m", "ltx_pipelines.ic_lora", "--transformer-path", os.environ.get("TRANSFORMER", f"{H}/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors"),
     "--text-encoder-path", f"{H}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors", "--video-vae-path", f"{H}/vae/ltx-2.5-video-vae-bf16.safetensors",
     "--audio-vae-path", f"{H}/vae/ltx-2.5-audio-vae-bf16.safetensors", "--spatial-upsampler-path", f"{H}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
     "--lora", f"{H}/ic/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors", "1.0", "--lora", os.environ["AZ_LORA_WIDE"], os.environ.get("AZ_STR", "1.0"),
     *(["--lora", os.environ["EXTRA_LORA"], os.environ.get("EXTRA_STR", "1.0")] if os.environ.get("EXTRA_LORA") else []), "--video-conditioning", clay, "1.0", "--stage-2-ic-lora", "--image", img, "-1", str(st), "--prompt", p, "--width", str(w), "--height", str(h),
     "--num-frames", str(frames), "--frame-rate", "24", "--seed", "42", "--output-path", out]
    r = subprocess.run(cmd, cwd=f"{W}/LTX-2", capture_output=True, text=True)
    print(time.strftime("%T"), "ID", out, r.returncode, r.stderr[-300:] if r.returncode else "", flush=True)
for sid, a in [tuple(x.split("_")) for x in os.environ.get("SHOTS", "01_v,26_v,12_h").split(",")]:
    clay = f"{CO}/c{sid}_{a}.mp4"; w, h = dims[a]
    for st in [float(x) for x in os.environ.get("KF_ST", "0.6,0.4").split(",")]:
        out = f"/workspace/idtest/{sid}_{a}_st{st}_l{os.environ.get('AZ_STR', '1.0')}{os.environ.get('TAG', '')}.mp4"
        if not os.path.exists(out): ltx_s(clay, out, nframes(clay), w, h, f"{O}/kf/{sid}_{a}.png", st, prompt(sid))
print("ID_DONE", flush=True)
