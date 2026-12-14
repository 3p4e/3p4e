#!/usr/bin/env python3
"""Showcase keyframes on the box (v2, 5 Dec 2026, after the model bake-off; docs/METHOD_model_judging_2026-12-05.md).
t2i  : HiDream-O1-Image (MIT, full model, 50 steps, 2048x1152 / 1152x2048) through its official CLI in /workspace/venv_img;
       per keyframe "model": "ming" uses Ming-Image-0.2-Design (MIT, 2560x1440) for clean product hero shots, "qwen" uses
       Qwen-Image-2512 bf16 (50 steps, CFG 4) in ComfyUI.
edit : Qwen-Image-Edit-2511 bf16 at full quality (40 steps, CFG 4, no Lightning LoRA), image 1 = the official product photo
       (refs/<film>/<key>.png, staged on the box from the official page listed in kf_prompts.json).
Every keyframe is resized and centre-cropped to the job size. SHOWCASE_LEGACY=1 restores the old fp8 + 8-step Lightning setup.
usage: kf_showcase.py <film dir> <kf out dir> <refs dir>      resume-safe; a missing reference skips that keyframe (logged REF_MISSING)"""
import json, os, sys, time, shutil, urllib.request
BASE = "http://127.0.0.1:8188"; C = "/workspace/ComfyUI"
FD, KO, RD = sys.argv[1:4]; os.makedirs(KO, exist_ok=True)
SPEC = json.load(open(f"{FD}/keyframes/kf_prompts.json"))
import subprocess, glob
LEGACY = os.environ.get("SHOWCASE_LEGACY") == "1"
if LEGACY:
    T2I = "qwen_image_fp8_e4m3fn.safetensors"; T2I_L = "Qwen-Image-Lightning-8steps-V1.0.safetensors"
    EDIT = "qwen_image_edit_2509_fp8_e4m3fn.safetensors"; EDIT_L = "Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors"
    TE = "qwen_2.5_vl_7b_fp8_scaled.safetensors"; STEPS, CFG = 8, 1.0
else:
    T2I = "qwen_image_2512_bf16.safetensors"; T2I_L = None
    EDIT = "qwen_image_edit_2511_bf16.safetensors"; EDIT_L = None
    TE = "qwen_2.5_vl_7b.safetensors"; STEPS, CFG = 40, 4.0
VAE = "qwen_image_vae.safetensors"
PYI = "/workspace/venv_img/bin/python"; HD_REPO = "/workspace/HiDream-O1-Image"; HD = "/workspace/hf/hidream"
MING_REPO = "/workspace/Ming-Image"; MING = "/workspace/hf/ming"
KEEP = ("Keep the product from image 1 exactly as it is: its shape, proportions, colours, materials and details. "
        "Remove any text or logo from its surfaces. Place it in this new scene: {p}")
KEEP_BRAND = ("Keep the product from image 1 exactly as it is: its shape, proportions, colours, materials, details, "
              "printed text, logos and brand marks. Do not remove, redesign, misspell or replace any branding. "
              "Place it in this new scene: {p}")
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def gen_size(w, h): return (1664, 928) if w > h else (928, 1664)        # Qwen-Image native 16:9 / 9:16, scaled to the job size after
def graph(k, img=None):
    gw, gh = gen_size(k["w"], k["h"]); edit = img is not None
    g = {"2": {"class_type": "UNETLoader", "inputs": {"unet_name": EDIT if edit else T2I, "weight_dtype": "default"}},
         **({"3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": EDIT_L if edit else T2I_L, "strength_model": 1.0}}} if LEGACY else {}),
         "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["3", 0] if LEGACY else ["2", 0], "shift": 3.0 if LEGACY else 3.1}},
         "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "qwen_image"}},
         "6": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
         "9": {"class_type": "EmptySD3LatentImage", "inputs": {"width": gw, "height": gh, "batch_size": 1}},
         "10": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": k.get("seed", 7),
                "steps": STEPS, "cfg": CFG, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
         "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}},
         "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "lanczos", "width": k["w"], "height": k["h"], "crop": "center"}},
         "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "sc_" + os.path.splitext(k["file"])[0]}}}
    if edit:
        g["1"] = {"class_type": "LoadImage", "inputs": {"image": img}}
        g["7"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": (KEEP_BRAND if k.get("preserve_brand") else KEEP).format(p=k["prompt"]), "vae": ["6", 0], "image1": ["1", 0]}}
        g["8"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": "", "vae": ["6", 0], "image1": ["1", 0]}}
    else:
        g["7"] = {"class_type": "CLIPTextEncode", "inputs": {"text": k["prompt"], "clip": ["5", 0]}}
        g["8"] = {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["5", 0]}}
    return g
def fit(src, dst, w, h):
    from PIL import Image
    im = Image.open(src).convert("RGB"); r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2; im.crop((l, t, l + w, t + h)).save(dst)
def cli(k, dst):
    """HiDream-O1-Image (default) or Ming-Image-0.2-Design keyframe through the official CLI; True when the file was written."""
    land = k["w"] > k["h"]; t0 = time.time(); seed = str(k.get("seed", 7)); m = k.get("model", "hidream")
    tmpd = f"/workspace/kf_tmp/{os.path.splitext(k['file'])[0]}"; os.makedirs(tmpd, exist_ok=True); out = f"{tmpd}/{m}.png"
    if m == "ming":
        w, h = (2560, 1440) if land else (1440, 2560)
        cmd = [PYI, "infer.py", "--model", MING, "--task", "text-to-image", "--prompt", k["prompt"], "--width", str(w), "--height", str(h),
               "--seed", seed, "--output-dir", tmpd, "--local-files-only"]; cwd = MING_REPO
    else:
        w, h = (2048, 1152) if land else (1152, 2048)
        cmd = [PYI, "inference.py", "--model_path", HD, "--prompt", k["prompt"], "--output_image", out, "--height", str(h), "--width", str(w),
               "--model_type", "full", "--seed", seed]; cwd = HD_REPO
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if m == "ming":
        c = sorted(glob.glob(f"{tmpd}/**/*.png", recursive=True), key=os.path.getmtime); out = c[-1] if c else out
    if not os.path.exists(out): log("CLI_FAIL", m, k["file"], (r.stderr or r.stdout)[-600:]); return False
    fit(out, dst, k["w"], k["h"]); log("OK", k["file"], m, f"{time.time() - t0:.1f}s"); return True
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120)); checked = set()
for k in SPEC["keyframes"]:
    dst = f"{KO}/{k['file']}"
    if os.path.exists(dst): continue
    img = None
    if k["mode"] == "edit":
        ref = f"{RD}/{k['ref']}.png"
        if not os.path.exists(ref): log("REF_MISSING", k["file"], ref); continue
        img = f"ref_{SPEC['film']}_{k['ref']}.png"; shutil.copy(ref, f"{C}/input/{img}")
    if not LEGACY and k["mode"] != "edit" and k.get("model", "hidream") in ("hidream", "ming"):
        if cli(k, dst): continue
        log("CLI_FALLBACK_QWEN", k["file"])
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
