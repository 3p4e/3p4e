#!/usr/bin/env python3
"""Hero title clips (5 Dec 2026): start = mid-style keyframe = end, adapted from showcase/ltx_showcase.py.
Original: Showcase renderer (owner 1 Dec): render/ltx_batch.py with per-job model (dev | distilled), steps and CFG, one film bundle per run.
usage: ltx_showcase.py <film dir> <kf dir> <out dir> [--only id1,id2]; resume-safe; distilled jobs run first, then dev (one model switch)."""
import json, os, shutil, sys, time, urllib.request, glob
BASE = "http://127.0.0.1:8188"; B, KFD, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
cfg = json.load(open(f"{B}/jobs.json")); jobs = sorted(cfg["jobs"], key=lambda j: j.get("model") == "dev")
if "--only" in sys.argv: keep = set(sys.argv[sys.argv.index("--only") + 1].split(",")); jobs = [j for j in jobs if j["id"] in keep]
info = json.load(urllib.request.urlopen(BASE + "/object_info", timeout=120))
sk = list(info["LTXVScheduler"]["input"]["required"].keys()); sh = [k for k in sk if "shift" in k.lower()]
MAXK = "max_shift" if "max_shift" in sk else sh[0]; BASEK = [k for k in sh if k != MAXK][0]
UNETS = {"distilled": "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "dev": "ltx-2.5-22b-dev-transformer-comfy-int8-convrot.safetensors"}
TE = "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"; VVAE = "ltx-2.5-video-vae-bf16.safetensors"
def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def graph(j):
    # optional character LoRA: cfg/job "lora": {"name": "<file in models/loras>", "strength": 0.95}
    L = j.get("lora") or cfg.get("lora"); M = ["2l", 0] if L else ["2", 0]
    for k in ("start", "mid", "end"):
        if j.get(k): shutil.copy(f"{KFD}/{j[k]}", f"/workspace/ComfyUI/input/{j[k]}")
    return {
     **({"1": {"class_type": "LoadImage", "inputs": {"image": j["start"]}}} if j.get("start") else {}),
     # three keyframes: start (title), mid (styled title), end (title again): any clip can follow any other
     "1m": {"class_type": "LoadImage", "inputs": {"image": j["mid"]}},
     **({} if j.get("solo") else {
     "1b": {"class_type": "LoadImage", "inputs": {"image": j["end"]}},
     "1d": {"class_type": "ImageBatch", "inputs": {"image1": ["1", 0], "image2": ["1m", 0]}},
     "1fl": {"class_type": "ImageBatch", "inputs": {"image1": ["1", 0], "image2": ["1b", 0]}},
     "1c": {"class_type": "ImageBatch", "inputs": {"image1": ["1d", 0], "image2": ["1b", 0]}}}),
     "2": {"class_type": "UNETLoader", "inputs": {"unet_name": UNETS[j.get("model", "distilled")], "weight_dtype": "default"}},
     **({"2l": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": L["name"], "strength_model": L.get("strength", 0.95)}}} if L else {}),
     "3": {"class_type": "VAELoader", "inputs": {"vae_name": VVAE}},
     "4": {"class_type": "CLIPLoader", "inputs": {"clip_name": TE, "type": "ltxv"}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"text": j["prompt"], "clip": ["4", 0]}},
     "6": {"class_type": "CLIPTextEncode", "inputs": {"text": cfg["negative"], "clip": ["4", 0]}},
     "7": {"class_type": "LTXVConditioning", "inputs": {"positive": ["5", 0], "negative": ["6", 0], "frame_rate": cfg["fps"]}},
     "8": {"class_type": "LTXVScheduler", "inputs": {"steps": j.get("steps", cfg["steps"]), MAXK: 2.05, BASEK: 0.95, "stretch": True, "terminal": 0.1}},
     "9": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
     "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": j["seed"]}},
     "11": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": M, "positive": ["7", 0], "negative": ["7", 1], "video_cfg": j.get("cfg", cfg["cfg"]), "audio_cfg": 1.0}},
     "12": {"class_type": "LTXVBaseSampler", "inputs": {"model": M, "vae": ["3", 0], "width": j["w"], "height": j["h"], "num_frames": j["frames"],
            "guider": ["11", 0], "sampler": ["9", 0], "sigmas": ["8", 0], "noise": ["10", 0],
            # "i2v": true = condition on the first frame only, so the model animates freely (no frozen mid/end frames = no slideshow look)
            # "fl": true = anchor first + last frame only: the mark returns at the end (no vanishing) while the middle moves freely; also loops
            **({"optional_cond_images": ["1m", 0], "optional_cond_indices": str((j['frames'] - 1) // 2)} if j.get("solo") else
               {"optional_cond_images": ["1fl", 0], "optional_cond_indices": f"0,{j['frames'] - 1}"} if j.get("fl") else
               {"optional_cond_images": ["1", 0], "optional_cond_indices": "0"} if j.get("i2v") else
               {"optional_cond_images": ["1c" if j.get("end") else "1", 0], "optional_cond_indices": f"0,{(j['frames'] - 1) // 2},{j['frames'] - 1}"} if j.get("start") else {}),
            "strength": j.get("strength", cfg["strength"])}},
     "13": {"class_type": "LTXVSpatioTemporalTiledVAEDecode", "inputs": {"vae": ["3", 0], "latents": ["12", 0], "spatial_tiles": 4, "spatial_overlap": 1,
            "temporal_tile_length": 16, "temporal_overlap": 1, "last_frame_fix": False, "working_device": "auto", "working_dtype": "auto"}},
     "14": {"class_type": "CreateVideo", "inputs": {"images": ["13", 0], "fps": cfg["fps"]}},
     "15": {"class_type": "SaveVideo", "inputs": {"video": ["14", 0], "filename_prefix": "sc_" + j["id"], "format": "auto"}}}
first = True
LOOP = "--loop" in sys.argv   # keep rendering jobs as their keyframes arrive, until <kf dir>/KF_DONE exists
def ready(j): return all(os.path.exists(f"{KFD}/{j[k]}") for k in ("start", "mid", "end") if j.get(k))
def pending(): return [j for j in jobs if not (os.path.exists(f"{OUT}/{j['id']}.mp4") and os.path.getsize(f"{OUT}/{j['id']}.mp4") > 100000) and j["id"] not in failed]
failed = set()
def next_jobs():
    while True:
        todo = [j for j in pending() if ready(j)]
        if todo: return todo[:1]
        if not LOOP or os.path.exists(f"{KFD}/KF_DONE") and not [j for j in pending() if ready(j)]: return []
        time.sleep(30)
while True:
  nj = next_jobs()
  if not nj: break
  for j in nj:
    dst = f"{OUT}/{j['id']}.mp4"
    wf = graph(j)
    if first:
        bad = [(n, x["class_type"], k) for n, x in wf.items() for k in x["inputs"]
               if k not in set(info[x["class_type"]]["input"].get("required", {})) | set(info[x["class_type"]]["input"].get("optional", {}))]
        log("VALIDATE", bad or "OK"); first = False
        if bad: sys.exit(2)
    t0 = time.time()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": wf}).encode(), headers={"Content-Type": "application/json"}), timeout=120))
    except urllib.error.HTTPError as e:
        log("SUBMIT_ERR", j["id"], e.code, e.read().decode()[:1500]); failed.add(j["id"]); continue
    pid = r["prompt_id"]; done = None
    while time.time() - t0 < 1800:
        time.sleep(8)
        try: h = json.load(urllib.request.urlopen(BASE + "/history/" + pid, timeout=30))
        except Exception: continue
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("completed") or st.get("status_str") == "error": done = h[pid]; break
    if not done or done.get("status", {}).get("status_str") == "error":
        log("FAIL", j["id"], json.dumps((done or {}).get("status", {}))[:1200]); failed.add(j["id"]); continue
    vids = [v for o in done["outputs"].values() for v in (o.get("videos") or o.get("images") or o.get("gifs") or [])]
    src = None
    for v in vids:
        p = os.path.join("/workspace/ComfyUI/output", v.get("subfolder", ""), v["filename"])
        if p.endswith(".mp4") and os.path.exists(p): src = p
    if not src:
        c = sorted(glob.glob(f"/workspace/ComfyUI/output/**/sc_{j['id']}*.mp4", recursive=True)); src = c[-1] if c else None
    if not src: log("NOFILE", j["id"], json.dumps(done["outputs"])[:500]); failed.add(j["id"]); continue
    shutil.move(src, dst); log("OK", j["id"], f"{time.time() - t0:.0f}s", os.path.getsize(dst))
log("BATCH_END")
