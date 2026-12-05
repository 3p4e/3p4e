#!/usr/bin/env python3
"""Bake-off video through ComfyUI: LTX-2.5 dev at full precision (bf16 transformer + bf16 Gemma text encoder).
usage: ltx_bake.py <jobs.json>   jobs = [{id, start (abs path), w, h, steps, cfg, prompt, seed, frames}] -> /workspace/bake/vid/<id>.mp4"""
import json, os, shutil, sys, time, urllib.request, glob
BASE = "http://127.0.0.1:8188"; T = json.load(open("/workspace/bake/tests.json")); OUT = "/workspace/bake/vid"; os.makedirs(OUT, exist_ok=True)
jobs = json.load(open(sys.argv[1]))
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120))
sk = list(info["LTXVScheduler"]["input"]["required"].keys()); sh = [k for k in sk if "shift" in k.lower()]
MAXK = "max_shift" if "max_shift" in sk else sh[0]; BASEK = [k for k in sh if k != MAXK][0]
UNET = "ltx-2.5-22b-dev-transformer-bf16.safetensors"; TE = "gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"; VVAE = "ltx-2.5-video-vae-bf16.safetensors"
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def graph(j):
    im = os.path.basename(j["start"]); shutil.copy(j["start"], f"/workspace/ComfyUI/input/{im}")
    return {
     "1": {"class_type": "LoadImage", "inputs": {"image": im}},
     "2": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
     "3": {"class_type": "VAELoader", "inputs": {"vae_name": VVAE}},
     "4": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "ltxv"}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"text": j["prompt"], "clip": ["4", 0]}},
     "6": {"class_type": "CLIPTextEncode", "inputs": {"text": T["negative"], "clip": ["4", 0]}},
     "7": {"class_type": "LTXVConditioning", "inputs": {"positive": ["5", 0], "negative": ["6", 0], "frame_rate": T["fps"]}},
     "8": {"class_type": "LTXVScheduler", "inputs": {"steps": j["steps"], MAXK: 2.05, BASEK: 0.95, "stretch": True, "terminal": 0.1}},
     "9": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
     "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": j["seed"]}},
     "11": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["2", 0], "positive": ["7", 0], "negative": ["7", 1], "video_cfg": j["cfg"], "audio_cfg": 1.0}},
     "12": {"class_type": "LTXVBaseSampler", "inputs": {"model": ["2", 0], "vae": ["3", 0], "width": j["w"], "height": j["h"], "num_frames": j["frames"],
            "guider": ["11", 0], "sampler": ["9", 0], "sigmas": ["8", 0], "noise": ["10", 0], "optional_cond_images": ["1", 0], "optional_cond_indices": "0",
            "strength": T["strength"]}},
     "13": {"class_type": "LTXVSpatioTemporalTiledVAEDecode", "inputs": {"vae": ["3", 0], "latents": ["12", 0], "spatial_tiles": 4, "spatial_overlap": 1,
            "temporal_tile_length": 16, "temporal_overlap": 1, "last_frame_fix": False, "working_device": "auto", "working_dtype": "auto"}},
     "14": {"class_type": "CreateVideo", "inputs": {"images": ["13", 0], "fps": T["fps"]}},
     "15": {"class_type": "SaveVideo", "inputs": {"video": ["14", 0], "filename_prefix": "bk_" + j["id"], "format": "auto"}}}
first = True
for j in jobs:
    dst = f"{OUT}/{j['id']}.mp4"
    if os.path.exists(dst) and os.path.getsize(dst) > 100000: continue
    wf = graph(j)
    if first:
        bad = [(n, x["class_type"], k) for n, x in wf.items() for k in x["inputs"]
               if k not in set(info[x["class_type"]]["input"].get("required", {})) | set(info[x["class_type"]]["input"].get("optional", {}))]
        log("VALIDATE", bad or "OK"); first = False
        if bad: sys.exit(2)
    t0 = time.time()
    try: pid = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"}), timeout=120))["prompt_id"]
    except urllib.error.HTTPError as e: log("SUBMIT_ERR", j["id"], e.read().decode()[:1500]); continue
    done = None
    while time.time() - t0 < 3600:
        time.sleep(8)
        try: h = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
        except Exception: continue
        if pid in h and (h[pid].get("status", {}).get("completed") or h[pid].get("status", {}).get("status_str") == "error"): done = h[pid]; break
    if not done or done.get("status", {}).get("status_str") == "error": log("FAIL", j["id"], json.dumps((done or {}).get("status", {}))[:1500]); continue
    c = sorted(glob.glob(f"/workspace/ComfyUI/output/**/bk_{j['id']}*.mp4", recursive=True))
    if not c: log("NOFILE", j["id"]); continue
    shutil.move(c[-1], dst); log("OK", j["id"], f"{time.time() - t0:.0f}s", os.path.getsize(dst))
log("LTX_END")
