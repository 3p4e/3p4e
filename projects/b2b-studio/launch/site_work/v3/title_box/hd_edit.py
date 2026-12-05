#!/usr/bin/env python3
"""Cinematic title keyframes with HiDream-O1-Image (MIT, 8B, full model, 50 steps), 5 Dec 2026.
Loads the model once and edits every title frame in edits_cine.json; resume-safe (skips existing dst).
usage (box, HiDream venv): hd_edit.py <edits.json> <kf dir> <model dir>"""
import json, os, sys, time, torch
sys.path.insert(0, "/workspace/hdo1")
from PIL import Image
from transformers import AutoProcessor
from models.qwen3_vl_transformers import Qwen3VLForConditionalGeneration
import models.pipeline as P
from models.pipeline import generate_image
# the pipeline snaps every size to its ~4 MP preset list (2048x864 -> 3104x1312, ~6 min/frame); keep the requested 2048x864 (1.8 MP)
P.find_closest_resolution = lambda w, h: (w, h)
EDITS, KF, MP = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
proc = AutoProcessor.from_pretrained(MP)
model = Qwen3VLForConditionalGeneration.from_pretrained(MP, torch_dtype=torch.bfloat16, device_map="cuda").eval()
tok = proc.tokenizer
for k, v in dict(boi_token="<|boi_token|>", bor_token="<|bor_token|>", eor_token="<|eor_token|>", bot_token="<|bot_token|>", tms_token="<|tms_token|>").items(): setattr(tok, k, v)
os.makedirs("/workspace/hd_tmp", exist_ok=True)
for i, e in enumerate(EDITS):
    dst = os.path.join(KF, e["dst"])
    if os.path.exists(dst): continue
    src = Image.open(os.path.join(KF, e["src"])).convert("RGB"); w, h = src.size
    ref = f"/workspace/hd_tmp/{e['src']}"
    if not os.path.exists(ref): src.resize((2048, 864), Image.LANCZOS).save(ref)   # same 2.35:1 frame, at the model's native size
    t0 = time.time()
    try:
        im = generate_image(model=model, processor=proc, prompt=e["prompt"], ref_image_paths=[ref], height=864, width=2048,
                            num_inference_steps=50, guidance_scale=5.0, shift=3.0, timesteps_list=None, scheduler_name="default",
                            seed=4100 + i, keep_original_aspect=False, layout_bboxes=None)
    except Exception as x: log("FAIL", e["dst"], repr(x)[:400]); continue
    im.convert("RGB").resize((w, h), Image.LANCZOS).save(dst); log("OK", e["dst"], im.size, round(time.time() - t0, 1), "s")
log("HD_DONE")
