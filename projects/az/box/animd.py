#!/usr/bin/env python3
"""AZ: Wan2.2-Animate character replacement with the documented diffusers WanAnimatePipeline (docs: huggingface.co/docs/diffusers,
"Wan-Animate", replace example). Inputs are the official Wan2.2 preprocess outputs (preprocess_data.py --replace_flag):
src_pose.mp4, src_face.mp4, src_bg.mp4, src_mask.mp4; character image = AZ still. Settings: highest-quality values from the docs' own Animate example (owner 1 Dec: heaviest/best):
full bf16, 50 steps, guidance 5.0, prev_segment_conditioning_frames 5, segment 77, mode "replace", 1280x720 area. usage: animd.py <shot> [<shot> ...]   (reads /workspace/wt/pp<shot>, /workspace/wt/in/az*.png)"""
import sys, json, imageio, torch
from diffusers import WanAnimatePipeline, AutoencoderKLWan
from diffusers.utils import load_image, load_video, export_to_video

MID = "/workspace/Wan2.2-Animate-14B-Diffusers"
REF = {"24": "az24.png", "13": "az10.png"}
# owner 1 Dec: shot 24 = heaviest (docs Animate example: 50 steps, CFG 5, 5 overlap frames, ~43 s/step, ~70 min);
# shot 13 = docs replace example (20 steps, CFG 1.0 = one pass per step, 1 overlap frame) -> compare quality vs time
SET = {"24": dict(num_inference_steps=50, guidance_scale=5.0, prev_segment_conditioning_frames=5),
       "13": dict(num_inference_steps=20, guidance_scale=1.0, prev_segment_conditioning_frames=1)}
PROMPT = ("A bald man with light stubble in a grey sleeveless shirt, seamlessly integrated into the sunny park scene with consistent "
          "lighting and environment; the glowing red energy blades light his skin.")
NEG = "blurry, low quality, inconsistent lighting, floating, disconnected from scene, distorted face"

vae = AutoencoderKLWan.from_pretrained(MID, subfolder="vae", torch_dtype=torch.float32)
pipe = WanAnimatePipeline.from_pretrained(MID, vae=vae, torch_dtype=torch.bfloat16).to("cuda")
mod = pipe.vae_scale_factor_spatial * pipe.transformer.config.patch_size[1]
for n in sys.argv[1:]:
    d = f"/workspace/wt/pp{n}"
    pose, face, bg, mask = (load_video(f"{d}/src_{k}.mp4") for k in ("pose", "face", "bg", "mask"))
    w, h = pose[0].size
    W, H = w // mod * mod, h // mod * mod
    if (W, H) != (w, h):
        pose, bg, mask = ([f.resize((W, H)) for f in v] for v in (pose, bg, mask))
    image = load_image(f"/workspace/wt/in/{REF[n]}")
    fps = imageio.get_reader(f"{d}/src_pose.mp4").get_meta_data().get("fps", 24)
    print("RUN", n, "frames", len(pose), "size", W, H, "fps", fps, SET[n], flush=True); import time; t0 = time.time()
    out = pipe(image=image, pose_video=pose, face_video=face, background_video=bg, mask_video=mask, prompt=PROMPT,
               negative_prompt=NEG, height=H, width=W, segment_frame_length=77, **SET[n],
               mode="replace", generator=torch.Generator("cuda").manual_seed(7)).frames[0]
    export_to_video(out, f"/workspace/wt/out/replace_{n}.mp4", fps=fps)
    print("DONE", n, "seconds", round(time.time() - t0), flush=True)
