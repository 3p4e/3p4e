#!/usr/bin/env python3
"""Open-source keyframe fixes for the slop regeneration (owner 2026-11-29): Qwen-Image-Edit-2509 (Apache-2.0, fp8) + the 8-step
Lightning LoRA in ComfyUI. Each keyframe is edited with an instruction built from the audit's defect text, keeping the people,
products, composition and light, so the re-rendered shot stays the same shot.
usage (on the GPU box): qwen_edit.py <edits.json [{"src": "x.jpg", "dst": "x_q.jpg", "fix": "..."}]> <kf dir>   resume-safe
"""
import json, os, sys, time, shutil, urllib.request
BASE = "http://127.0.0.1:8188"; C = "/workspace/ComfyUI"
EDITS, KF = json.load(open(sys.argv[1])), sys.argv[2]
UNET = "qwen_image_edit_2509_fp8_e4m3fn.safetensors"; TE = "qwen_2.5_vl_7b_fp8_scaled.safetensors"; VAE = "qwen_image_vae.safetensors"
LORA = "Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors"
KEEP = ("Very light professional retouch of this portrait photo. Keep the same person exactly: identical face shape, facial features, eye colour, skin tone, real skin texture, expression, head pose, clothing, tattoo, background and framing. "
        "Correct the wide-angle selfie lens distortion so the face and head have natural proportions, as if photographed with an 85mm portrait lens from two metres away. {fix} "
        "Reduce sensor noise. Do not beautify, do not smooth the skin, do not change age, no makeup, no text.")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def graph(e, w, h):
    return {
     "1": {"class_type": "LoadImage", "inputs": {"image": e["src"]}},
     "2": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
     "3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": LORA, "strength_model": 1.0}},
     "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["3", 0], "shift": 3.0}},
     "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "qwen_image"}},
     "6": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
     "7": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": KEEP.format(fix=e["fix"]), "vae": ["6", 0], "image1": ["1", 0]}},
     "8": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": "", "vae": ["6", 0], "image1": ["1", 0]}},
     "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["1", 0], "vae": ["6", 0]}},
     "10": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": 1234,
            "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
     "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}},
     "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
     "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "q_" + os.path.splitext(e["dst"])[0]}}}
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120))
from PIL import Image
first = True
for e in EDITS:
    dst = os.path.join(KF, e["dst"])
    if os.path.exists(dst): continue
    shutil.copy(os.path.join(KF, e["src"]), f"{C}/input/{e['src']}")
    w, h = Image.open(os.path.join(KF, e["src"])).size
    wf = graph(e, w, h)
    if first:
        bad = [(n, x["class_type"]) for n, x in wf.items() if x["class_type"] not in info] + \
              [(n, x["class_type"], k) for n, x in wf.items() if x["class_type"] in info for k in x["inputs"]
               if k not in set(info[x["class_type"]]["input"].get("required", {})) | set(info[x["class_type"]]["input"].get("optional", {}))]
        log("VALIDATE", bad or "OK"); first = False
        if bad: sys.exit(2)
    t0 = time.time()
    try: pid = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"}), timeout=120))["prompt_id"]
    except urllib.error.HTTPError as x: log("SUBMIT_ERR", e["dst"], x.read().decode()[:800]); continue
    done = None
    while time.time() - t0 < 900:
        time.sleep(3)
        try: hh = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
        except Exception: continue
        if pid in hh and (hh[pid].get("status", {}).get("completed") or hh[pid].get("status", {}).get("status_str") == "error"): done = hh[pid]; break
    imgs = [i for o in (done or {}).get("outputs", {}).values() for i in o.get("images", [])]
    if not imgs: log("FAIL", e["dst"], json.dumps((done or {}).get("status", {}))[:600]); continue
    src = os.path.join(C, "output", imgs[0].get("subfolder", ""), imgs[0]["filename"])
    Image.open(src).convert("RGB").save(dst, quality=94); log("OK", e["dst"], round(time.time() - t0, 1), "s")
log("QWEN_DONE")
