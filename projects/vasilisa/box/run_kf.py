#!/usr/bin/env python3
"""Painted character sheets, first frames and catalogue pictures with Qwen-Image-Edit-2511 and Qwen-Image-2512 (ComfyUI, 8-step Lightning; graphs follow the official templates).
  run_kf.py sheets [--only a,b]       sheet_in/*.png -> cand/sheets/<who>_<seed>.png       the owner picks one of each (tools/approve.py sheet)
  run_kf.py keyframes [--only S01,..] kf_in/*.png + approved sheets -> cand/kf/<id>_<seed>.png    the owner picks again (approve.py kf)
  run_kf.py base|settings|drawing_styles    pictures for the two style dashboards (dash.json) -> cand/dash/<id>.png
  run_kf.py fix --only S36:vasilisa_shawl,..   repaint one person who stayed toy-like in a finished frame
  --dry lists the work. Finished files are skipped. Vasilisa's outfit sheets wait for her approved base sheet, so she keeps one face."""
import argparse, json, os, shutil, subprocess, sys, time, urllib.error, urllib.request
V = os.environ.get("VAS", "/workspace/vas"); C = os.environ.get("COMFY", "/workspace/ComfyUI"); BASE = "http://127.0.0.1:8188"
UNET, TE, VAE = "qwen_image_edit_2511_fp8mixed.safetensors", "qwen_2.5_vl_7b_fp8_scaled.safetensors", "qwen_image_vae.safetensors"
LORA = "Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors"
T2I, T2I_LORA = UNET, LORA   # the edit model also paints from text alone; lightx2v's Qwen-Image-2512 fp8 file gave pure noise in ComfyUI (25 Dec 2026)


def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)


NEG = "wooden doll, toy, figurine, mannequin, plastic, polygon model, cartoon, game graphics, palette knife blocks, oversaturated, text, signature, picture frame, canvas border, bird beak, elf ears"


def graph(names, prompt, seed, w, h, full=0.0, blur=0):   # full = share of the layout that is repainted (20 steps, real guidance); 0 = fast 8-step mode
    if not names:   # text to image
        g = {"2": ("UNETLoader", {"unet_name": T2I, "weight_dtype": "default"}), "3": ("LoraLoaderModelOnly", {"model": ["2", 0], "lora_name": T2I_LORA, "strength_model": 1.0}),
             "4": ("ModelSamplingAuraFlow", {"model": ["3", 0], "shift": 3.1}), "5": ("CLIPLoader", {"clip_name": TE, "type": "qwen_image"}), "6": ("VAELoader", {"vae_name": VAE}),
             "7": ("CLIPTextEncode", {"clip": ["5", 0], "text": prompt}), "8": ("CLIPTextEncode", {"clip": ["5", 0], "text": ""}), "9": ("EmptySD3LatentImage", {"width": w, "height": h, "batch_size": 1}),
             "10": ("KSampler", {"model": ["4", 0], "positive": ["7", 0], "negative": ["8", 0], "latent_image": ["9", 0], "seed": seed, "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}),
             "11": ("VAEDecode", {"samples": ["10", 0], "vae": ["6", 0]}), "13": ("SaveImage", {"images": ["11", 0], "filename_prefix": "vas"})}
        if full: g["10"][1].update(model=["4", 0], steps=20, cfg=4.0); g["4"][1]["model"] = ["2", 0]; g["8"][1]["text"] = NEG; del g["3"]
        return {k: {"class_type": c, "inputs": v} for k, (c, v) in g.items()}
    g = {"2": ("UNETLoader", {"unet_name": UNET, "weight_dtype": "default"}),
         "1": ("ModelSamplingAuraFlow", {"model": ["2", 0], "shift": 3.1}), "3": ("CFGNorm", {"model": ["1", 0], "strength": 1.0}),
         "4": ("LoraLoaderModelOnly", {"model": ["3", 0], "lora_name": LORA, "strength_model": 1.0}),
         "14": ("FluxKontextMultiReferenceLatentMethod", {"conditioning": ["7", 0], "reference_latents_method": "index_timestep_zero"}),
         "15": ("FluxKontextMultiReferenceLatentMethod", {"conditioning": ["8", 0], "reference_latents_method": "index_timestep_zero"}),
         "5": ("CLIPLoader", {"clip_name": TE, "type": "qwen_image"}), "6": ("VAELoader", {"vae_name": VAE}),
         "7": ("TextEncodeQwenImageEditPlus", {"clip": ["5", 0], "prompt": prompt, "vae": ["6", 0]}),
         "8": ("TextEncodeQwenImageEditPlus", {"clip": ["5", 0], "prompt": "", "vae": ["6", 0]}),
         "9": ("VAEEncode", {"pixels": ["21", 0], "vae": ["6", 0]}),
         "10": ("KSampler", {"model": ["4", 0], "positive": ["14", 0], "negative": ["15", 0], "latent_image": ["9", 0], "seed": seed,
                             "steps": 8, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}),
         "11": ("VAEDecode", {"samples": ["10", 0], "vae": ["6", 0]}),
         "12": ("ImageScale", {"image": ["11", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}),
         "13": ("SaveImage", {"images": ["12", 0], "filename_prefix": "vas"})}
    if full:   # guidance only in the first 10 of 16 steps: that is where shapes are decided; the rest costs half
        g["8"][1]["prompt"] = NEG; del g["4"]
        S = {"add_noise": "enable", "noise_seed": seed, "steps": 16, "cfg": 4.0, "sampler_name": "euler", "scheduler": "simple", "positive": ["14", 0], "negative": ["15", 0]}
        a = 0
        if full < 1: S["steps"] = round(16 / full); a = S["steps"] - 16
        e = S["steps"]; m = a + 10
        g["10"] = ("KSamplerAdvanced", {**S, "model": ["3", 0], "latent_image": ["9", 0], "start_at_step": a, "end_at_step": m, "return_with_leftover_noise": "enable"})
        g["17"] = ("KSamplerAdvanced", {**S, "model": ["3", 0], "add_noise": "disable", "cfg": 1.0, "latent_image": ["10", 0], "start_at_step": m, "end_at_step": e, "return_with_leftover_noise": "disable"}); g["11"][1]["samples"] = ["17", 0]
        if blur: g["16"] = ("ImageBlur", {"image": ["21", 0], "blur_radius": blur, "sigma": blur / 3}); g["9"][1]["pixels"] = ["16", 0]   # soft colours keep the positions and drop the model's hard edges
    for i, n in enumerate(names):
        g[str(21 + i)] = ("LoadImage", {"image": n})
        for k in ("7", "8"): g[k][1][f"image{i + 1}"] = [str(21 + i), 0]
    return {k: {"class_type": c, "inputs": v} for k, (c, v) in g.items()}


def req(path, data=None, t=60):
    r = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=t))


def edit(src, dst, prompt, seed, size=None, full=0.0, blur=0):
    from PIL import Image
    names = []
    for s in src: names.append("vas_" + s.replace("/", "_")); shutil.copy(f"{V}/{s}", f"{C}/input/{names[-1]}")
    w, h = size or Image.open(f"{V}/{src[0]}").size; t0 = time.time()
    try: pid = req("/prompt", {"prompt": graph(names, prompt, seed, w, h, full, blur)}, 120)["prompt_id"]
    except urllib.error.HTTPError as x: log("SUBMIT_ERR", dst, x.read().decode()[:600]); return False
    while time.time() - t0 < 900:
        time.sleep(1.5)
        try: e = req("/history/" + pid).get(pid)
        except OSError: continue
        im = [i for o in (e or {}).get("outputs", {}).values() for i in o.get("images", [])]
        if im:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            Image.open(os.path.join(C, "output", im[0].get("subfolder", ""), im[0]["filename"])).convert("RGB").save(dst + ".part", "PNG"); os.replace(dst + ".part", dst)
            log("OK", os.path.relpath(dst, V), round(time.time() - t0, 1), "s"); return True
        if e and e.get("status", {}).get("status_str") == "error": log("ERR", json.dumps(e["status"])[:600]); break
    log("FAIL", dst); return False


def todo(stage, only):
    out, wait = [], []
    if stage in ("base", "settings", "drawing_styles"):
        for j in json.load(open(f"{V}/dash.json"))[stage]:
            d = f"{V}/cand/dash/{j['id']}.png"; miss = [s for s in j["src"] if not os.path.exists(f"{V}/{s}")]
            if only and j["id"] not in only or os.path.exists(d): continue
            wait.append((j["id"], miss)) if miss else out.append((j["src"], d, j["prompt"], j["seed"], j["size"]))
        return out, wait
    for j in json.load(open(f"{V}/jobs.json"))[stage]:
        if only and j["id"] not in only: continue
        miss = [s for s in j["src"] if not os.path.exists(f"{V}/{s}")]
        if miss: wait.append((j["id"], miss)); continue
        for s in j["seeds"]:
            d = f"{V}/cand/{'sheets' if stage == 'sheets' else 'kf'}/{j['id']}_{s}.png"
            if not os.path.exists(d): out.append((j["src"], d, j["prompt"], s, j.get("size"), j.get("full", 0), j.get("blur", 0)))
    return out, wait


def comfy():
    try: req("/system_stats", t=3); return True
    except OSError: pass
    p = subprocess.Popen([sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188"], cwd=C, stdout=open(f"{V}/comfy.log", "w"), stderr=subprocess.STDOUT, start_new_session=True); open("/workspace/comfy.pid", "w").write(str(p.pid))
    for _ in range(80):
        try: req("/system_stats", t=3); return True
        except OSError: time.sleep(3)
    return False


def fix(items):
    """fix S36:vasilisa_shawl ...: second pass on a finished frame. That one toy-like person comes alive, everything else stays (proven on S20)."""
    J = json.load(open(f"{V}/jobs.json")); bad = 0
    for it in items:
        i, who = it.split(":"); k = next(x for x in J["keyframes"] if x["id"] == i); src = sorted(os.listdir(f"{V}/cand/kf")); src = [x for x in src if x.startswith(i + "_")][-1]
        n = int(src[4:-4]) + 1000; p = J["real"][who]
        T = f"Turn the stiff toy-like figure of {p['name']} in image 1 into the living {p['name'].removeprefix('the ')} of image 2, in the same place, at the same size, in the same pose, looking the same way: {p['real']}. Human skin, human hands. Make the whole painting sharp and finely finished. Keep every other person, the camera, the framing and every object and shadow of image 1 exactly as they are. " + J["style"]
        bad += not edit([f"cand/kf/{src}", f"sheets/{who}.png"], f"{V}/cand/kf/{i}_{n}.png", T, n, None, 1.0, 0)
    log("FIX_DONE failed:", bad); sys.exit(bad > 0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["sheets", "keyframes", "base", "settings", "drawing_styles", "fix"]); ap.add_argument("--only", default=""); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    if a.stage == "fix": assert comfy(); fix(a.only.split(","))
    T, wait = todo(a.stage, set(filter(None, a.only.split(","))))
    for i, m in wait: log("WAITING", i, "needs", ", ".join(m))
    if a.dry: log("DRY", len(T), "images to make,", len(wait), "waiting"); sys.exit(0)
    if T and not comfy(): log("COMFY_DOWN, see comfy.log"); sys.exit(1)
    bad = sum(not edit(*t) for t in T); log("KF_STAGE_DONE", a.stage, f"{len(T) - bad}/{len(T)} ok,", len(wait), "waiting"); sys.exit(1 if bad else 0)
