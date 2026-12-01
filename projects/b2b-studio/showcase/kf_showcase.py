#!/usr/bin/env python3
"""Showcase keyframes in ComfyUI (box). t2i: Qwen-Image fp8 + 8-step Lightning LoRA. edit: Qwen-Image-Edit-2509 fp8 + 8-step Lightning,
image 1 = the official product photo (refs/<film>/<key>.png, staged on the box from the official page listed in kf_prompts.json).
usage: kf_showcase.py <film dir> <kf out dir> <refs dir>      resume-safe; a missing reference skips that keyframe (logged REF_MISSING)"""
import json, os, sys, time, shutil, urllib.request
BASE = "http://127.0.0.1:8188"; C = "/workspace/ComfyUI"
FD, KO, RD = sys.argv[1:4]; os.makedirs(KO, exist_ok=True)
SPEC = json.load(open(f"{FD}/keyframes/kf_prompts.json"))
T2I = "qwen_image_fp8_e4m3fn.safetensors"; T2I_L = "Qwen-Image-Lightning-8steps-V1.0.safetensors"
EDIT = "qwen_image_edit_2509_fp8_e4m3fn.safetensors"; EDIT_L = "Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors"
TE = "qwen_2.5_vl_7b_fp8_scaled.safetensors"; VAE = "qwen_image_vae.safetensors"
KEEP = ("Keep the product from image 1 exactly as it is: its shape, proportions, colours, materials and details. "
        "Remove any text or logo from its surfaces. Place it in this new scene: {p}")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def gen_size(w, h): return (1664, 928) if w > h else (928, 1664)        # Qwen-Image native 16:9 / 9:16, scaled to the job size after
def graph(k, img=None):
    gw, gh = gen_size(k["w"], k["h"]); edit = img is not None
    g = {"2": {"class_type": "UNETLoader", "inputs": {"unet_name": EDIT if edit else T2I, "weight_dtype": "default"}},
         "3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": EDIT_L if edit else T2I_L, "strength_model": 1.0}},
         "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["3", 0], "shift": 3.0}},
         "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "qwen_image"}},
         "6": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
         "9": {"class_type": "EmptySD3LatentImage", "inputs": {"width": gw, "height": gh, "batch_size": 1}},
         "10": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": k.get("seed", 7),
                "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
         "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}},
         "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "lanczos", "width": k["w"], "height": k["h"], "crop": "center"}},
         "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "sc_" + os.path.splitext(k["file"])[0]}}}
    if edit:
        g["1"] = {"class_type": "LoadImage", "inputs": {"image": img}}
        g["7"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": KEEP.format(p=k["prompt"]), "vae": ["6", 0], "image1": ["1", 0]}}
        g["8"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": "", "vae": ["6", 0], "image1": ["1", 0]}}
    else:
        g["7"] = {"class_type": "CLIPTextEncode", "inputs": {"text": k["prompt"], "clip": ["5", 0]}}
        g["8"] = {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["5", 0]}}
    return g
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120)); checked = set()
for k in SPEC["keyframes"]:
    dst = f"{KO}/{k['file']}"
    if os.path.exists(dst): continue
    img = None
    if k["mode"] == "edit":
        ref = f"{RD}/{k['ref']}.png"
        if not os.path.exists(ref): log("REF_MISSING", k["file"], ref); continue
        img = f"ref_{SPEC['film']}_{k['ref']}.png"; shutil.copy(ref, f"{C}/input/{img}")
    wf = graph(k, img)
    if k["mode"] not in checked:
        bad = [(n, x["class_type"], i) for n, x in wf.items() for i in x["inputs"] if x["class_type"] not in info or
               i not in set(info[x["class_type"]]["input"].get("required", {})) | set(info[x["class_type"]]["input"].get("optional", {}))]
        log("VALIDATE", k["mode"], bad or "OK"); checked.add(k["mode"])
        if bad: sys.exit(2)
    t0 = time.time()
    try: pid = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"}), timeout=120))["prompt_id"]
    except urllib.error.HTTPError as e: log("SUBMIT_ERR", k["file"], e.read().decode()[:800]); continue
    done = None
    while time.time() - t0 < 900:
        time.sleep(3)
        try: hh = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
        except Exception: continue
        if pid in hh and (hh[pid].get("status", {}).get("completed") or hh[pid].get("status", {}).get("status_str") == "error"): done = hh[pid]; break
    ims = [i for o in (done or {}).get("outputs", {}).values() for i in o.get("images", [])]
    if not ims: log("FAIL", k["file"], json.dumps((done or {}).get("status", {}))[:500]); continue
    shutil.copy(os.path.join(C, "output", ims[0].get("subfolder", ""), ims[0]["filename"]), dst); log("OK", k["file"], k["mode"], f"{time.time() - t0:.1f}s")
log("KF_END", SPEC["film"])
