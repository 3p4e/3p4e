#!/usr/bin/env python3
"""AZ identity on first frames (owner 30 Nov: "the face is not AZ"): Qwen-Image-Edit-2509 with AZ reference photos (env REFS).
Qwen-Image-Edit-2509 with three images: 1 = the first frame, 2 and 3 = AZ's own tattoo photos (right upper arm).
The edited frame then conditions the LTX final pass, which carries the tattoo through the shot.
usage: kf_tattoo.py <jobs.json [{"src": ".../kf/12_h.png", "dst": ".../kf_tat/12_h.png", "prompt": "..."}]>"""
import json, os, sys, time, shutil, urllib.request
BASE = "http://127.0.0.1:8188"; C = "/workspace/ComfyUI"; TAT = os.environ.get("REFS", "/workspace/ds4/img/16.png").split(",")
UNET = "qwen_image_edit_2509_fp8_e4m3fn.safetensors"; TE = "qwen_2.5_vl_7b_fp8_scaled.safetensors"; VAE = "qwen_image_vae.safetensors"
LORA = "Qwen-Image-Edit-2509-Lightning-8steps-V1.0-bf16.safetensors"
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
for e in json.load(open(sys.argv[1])):
    if os.path.exists(e["dst"]): continue
    nm = os.path.basename(os.path.dirname(e["src"]))+"_"+os.path.basename(e["src"]); shutil.copy(e["src"], f"{C}/input/{nm}")
    from PIL import Image; w, h = Image.open(e["src"]).size
    for k, t in enumerate(TAT): shutil.copy(t, f"{C}/input/tat{k}.png")
    g = {"1": {"class_type": "LoadImage", "inputs": {"image": nm}},
     "20": {"class_type": "LoadImage", "inputs": {"image": "tat0.png"}},
     **({"21": {"class_type": "LoadImage", "inputs": {"image": "tat1.png"}}} if len(TAT) > 1 else {}),
     "2": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
     "3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": LORA, "strength_model": 1.0}},
     "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["3", 0], "shift": 3.0}},
     "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "qwen_image"}},
     "6": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
     "7": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": e["prompt"], "vae": ["6", 0], "image1": ["1", 0], **({"image2": ["20", 0]} if len(TAT) > 0 else {}), **({"image3": ["21", 0]} if len(TAT) > 1 else {})}},
     "8": {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "prompt": "", "vae": ["6", 0], "image1": ["1", 0]}},
     "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["1", 0], "vae": ["6", 0]}},
     "10": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": e.get("seed", 7),
            "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
     "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}},
     "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
     "13": {"class_type": "SaveImage", "inputs": {"images": ["12", 0], "filename_prefix": "kf_" + os.path.splitext(nm)[0]}}}
    t0 = time.time()
    try: pid = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": g}).encode(), headers={"Content-Type": "application/json"}), timeout=120))["prompt_id"]
    except urllib.error.HTTPError as x: log("SUBMIT_ERR", nm, x.read().decode()[:800]); continue
    done = None
    while time.time() - t0 < 900:
        time.sleep(3)
        try: hh = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
        except Exception: continue
        if pid in hh and (hh[pid].get("status", {}).get("completed") or hh[pid].get("status", {}).get("status_str") == "error"): done = hh[pid]; break
    imgs = [i for o in (done or {}).get("outputs", {}).values() for i in o.get("images", [])]
    if not imgs: log("FAIL", nm, json.dumps((done or {}).get("status", {}))[:600]); continue
    os.makedirs(os.path.dirname(e["dst"]), exist_ok=True)
    Image.open(os.path.join(C, "output", imgs[0].get("subfolder", ""), imgs[0]["filename"])).convert("RGB").save(e["dst"]); log("OK", e["dst"], round(time.time() - t0, 1), "s")
log("KF_DONE")
