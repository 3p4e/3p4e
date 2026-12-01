#!/usr/bin/env python3
"""First + last keyframe test (owner 1 Dec): Wan2.2-I2V-A14B (Apache 2.0) through diffusers, start and end frame = AZ lit-blade
keyframes; the model invents the motion between. 1280x720, 81 frames at 16 fps (~5 s)."""
import torch
from diffusers import WanImageToVideoPipeline
from diffusers.utils import export_to_video, load_image
W = "/workspace/wt"
pipe = WanImageToVideoPipeline.from_pretrained("/workspace/Wan2.2-I2V-A14B-Diffusers", torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()   # 48 GB card: two 14B experts do not fit at once
NEG = "blurry, deformed hands, extra fingers, extra limbs, melted body, distorted face, flicker, text, watermark"
JOBS = [
    ("flf_10_13", "f10.png", "m13.png",
     "A bald man with light stubble in a grey sleeveless shirt and black trousers swings a double-bladed energy staff with two glowing red "
     "blades in a fast spinning martial-arts move in a sunny park with tall trees; both red blades stay lit, attached to the hilt in his "
     "hands, casting red light on his arms; real-time speed, handheld camera."),
    ("flf_24", "f24.png", "m24.png",
     "Close-up: a bald man with light stubble looks down at the glowing red double-bladed energy staff in his hands, then slowly raises the "
     "staff and lifts his gaze to the camera; the red blade glows behind his head and lights his face red; sunny park, shallow depth of field."),
]
for name, a, b, prompt in JOBS:
    first = load_image(f"{W}/in/{a}").resize((1280, 720)); last = load_image(f"{W}/in/{b}").resize((1280, 720))
    out = pipe(image=first, last_image=last, prompt=prompt, negative_prompt=NEG, height=720, width=1280, num_frames=81,
               guidance_scale=3.5, num_inference_steps=40, generator=torch.Generator("cuda").manual_seed(7)).frames[0]
    export_to_video(out, f"{W}/out/{name}.mp4", fps=16); print("FLF_DONE", name, flush=True)
