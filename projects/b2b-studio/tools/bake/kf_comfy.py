#!/usr/bin/env python3
"""Bake-off keyframes through ComfyUI: Qwen-Image-2512 bf16 at full quality (50 steps, CFG 4) and FLUX 3 Klein bf16 (16 steps, 2560x1440).
usage: kf_comfy.py qwen|flux3   -> /workspace/bake/kf/<model>/<shot>_<seed>.png"""
import json, os, sys, time, shutil, urllib.request, math
BASE = "http://127.0.0.1:8188"; C = "/workspace/ComfyUI"; M = sys.argv[1]
T = json.load(open("/workspace/bake/tests.json")); OUT = f"/workspace/bake/kf/{M}"; os.makedirs(OUT, exist_ok=True)
SEEDS = [7, 1234]
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def qwen(p, seed):
    return {"2": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2512_bf16.safetensors", "weight_dtype": "default"}},
            "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["2", 0], "shift": 3.1}},
            "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_2.5_vl_7b.safetensors", "type": "qwen_image"}},
            "6": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
            "7": {"class_type": "CLIPTextEncode", "inputs": {"text": p, "clip": ["5", 0]}},
            "8": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["5", 0]}},
            "9": {"class_type": "EmptySD3LatentImage", "inputs": {"width": 1664, "height": 928, "batch_size": 1}},
            "10": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": seed,
                   "steps": 50, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
            "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["6", 0]}},
            "13": {"class_type": "SaveImage", "inputs": {"images": ["11", 0], "filename_prefix": "bk_qwen"}}}
def flux3(p, seed, w=2560, h=1440):
    sh = math.log(16.0)
    return {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux3-image-klein-bf16.safetensors", "weight_dtype": "default"}},
            "2": {"class_type": "ModelSamplingFlux", "inputs": {"model": ["1", 0], "max_shift": sh, "base_shift": sh, "width": w, "height": h}},
            "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_4b_bf16.safetensors", "type": "flux3"}},
            "4": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
            "5": {"class_type": "CLIPTextEncode", "inputs": {"text": p, "clip": ["3", 0]}},
            "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["3", 0]}},
            "7": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
            "8": {"class_type": "KSampler", "inputs": {"model": ["2", 0], "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0], "seed": seed,
                  "steps": 16, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
            "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["4", 0]}},
            "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "bk_flux3"}}}
G = {"qwen": qwen, "flux3": flux3}[M]
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120)); checked = False
for s in T["shots"]:
    for seed in SEEDS:
        dst = f"{OUT}/{s['id']}_{seed}.png"
        if os.path.exists(dst): continue
        wf = G(s["kf_prompt"], seed)
        if not checked:
            bad = [(n, x["class_type"], i) for n, x in wf.items() for i in x["inputs"] if x["class_type"] not in info or
                   i not in set(info[x["class_type"]]["input"].get("required", {})) | set(info[x["class_type"]]["input"].get("optional", {}))]
            log("VALIDATE", M, bad or "OK"); checked = True
            if bad: sys.exit(2)
        t0 = time.time()
        try: pid = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"}), timeout=120))["prompt_id"]
        except urllib.error.HTTPError as e: log("SUBMIT_ERR", dst, e.read().decode()[:1500]); continue
        done = None
        while time.time() - t0 < 1500:
            time.sleep(3)
            try: hh = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
            except Exception: continue
            if pid in hh and (hh[pid].get("status", {}).get("completed") or hh[pid].get("status", {}).get("status_str") == "error"): done = hh[pid]; break
        ims = [i for o in (done or {}).get("outputs", {}).values() for i in o.get("images", [])]
        if not ims: log("FAIL", dst, json.dumps((done or {}).get("status", {}))[:1500]); continue
        shutil.copy(os.path.join(C, "output", ims[0].get("subfolder", ""), ims[0]["filename"]), dst); log("OK", M, os.path.basename(dst), f"{time.time() - t0:.1f}s")
log("KF_END", M)
