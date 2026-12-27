#!/usr/bin/env python3
"""LTX-2.5 clips in ComfyUI: approved painted first frame + our low-poly depth film as motion guide -> painted clip.
The graph is Lightricks' own LTX-2.5_ICLoRA_Union_Control_Distilled workflow (8 steps small, x2 upscale, 3 steps), with our exact depth instead of an estimated one.
  run_ltx.py proof     the proof shots, plus S27 as S27_free (first frame only) to see whether the guide helps or hurts a face
  run_ltx.py full      everything else; refuses to start until the proof is approved (approvals.json proof = go)
  --only S01,S02   --route depth|free (default: per shot, from approvals.json: free where the painting left the 3D layout)   --strength 0.8 (how hard the guide pulls)   --seed-add N (re-roll under a new name)   --check (validate the graph)   --dry
Resume-safe: a clip is done only when it has the right number of frames. Stops at TIMEUP, so finished clips can still be pulled."""
import argparse, json, os, shutil, subprocess, sys, time, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_kf import C, V, comfy, log, req
W = os.environ.get("WS", "/workspace")
UNET, TE = "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"
VVAE, AVAE, UP, IC = "ltx-2.5-video-vae-bf16.safetensors", "ltx-2.5-audio-vae-bf16.safetensors", "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors", "ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors"
SW, SH = 704, 384   # first pass; the second pass doubles it to 1408x768. Both sides divisible by 64, as the half-size guide needs


def frames(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(",")
    return int(r) if r.isdigit() else 0


def graph(kf, guide, prompt, n, fps, seed, strength, tag):
    M = ["3", 0] if guide else ["2", 0]
    g = {"1": ("LoadImage", {"image": kf}), "2": ("UNETLoader", {"unet_name": UNET, "weight_dtype": "default"}),
         "4": ("VAELoader", {"vae_name": VVAE}), "5": ("VAELoader", {"vae_name": AVAE}), "6": ("CLIPLoader", {"clip_name": TE, "type": "ltxv"}), "7": ("LatentUpscaleModelLoader", {"model_name": UP}),
         "8": ("CLIPTextEncode", {"clip": ["6", 0], "text": prompt}), "9": ("CLIPTextEncode", {"clip": ["6", 0], "text": ""}),
         "10": ("LTXVConditioning", {"positive": ["8", 0], "negative": ["9", 0], "frame_rate": fps}),
         "11": ("EmptyLTXVLatentVideo", {"width": SW, "height": SH, "length": n, "batch_size": 1}),
         "12": ("LTXVImgToVideoInplace", {"vae": ["4", 0], "image": ["1", 0], "latent": ["11", 0], "strength": 1.0, "bypass": False}),
         "14": ("LTXVEmptyLatentAudio", {"audio_vae": ["5", 0], "frames_number": n, "frame_rate": fps, "batch_size": 1})}
    P, N, L = ["10", 0], ["10", 1], ["12", 0]
    if guide:
        g["3"] = ("LTXICLoRALoaderModelOnly", {"model": ["2", 0], "lora_name": IC, "strength_model": 1.0})
        g["20"] = ("LoadVideo", {"file": guide}); g["21"] = ("GetVideoComponents", {"video": ["20", 0]})
        g["13"] = ("LTXAddVideoICLoRAGuide", {"positive": P, "negative": N, "vae": ["4", 0], "latent": L, "image": ["21", 0], "frame_idx": 0, "strength": strength,
                   "latent_downscale_factor": ["3", 1], "crop": "center", "use_tiled_encode": False, "tile_size": 256, "tile_overlap": 64})
        P, N, L = ["13", 0], ["13", 1], ["13", 2]
    g.update({"15": ("LTXVConcatAVLatent", {"video_latent": L, "audio_latent": ["14", 0]}), "16": ("RandomNoise", {"noise_seed": seed}), "17": ("CFGGuider", {"model": M, "positive": P, "negative": N, "cfg": 1.0}),
              "18": ("KSamplerSelect", {"sampler_name": "euler_ancestral"}), "19": ("ManualSigmas", {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}),
              "22": ("SamplerCustomAdvanced", {"noise": ["16", 0], "guider": ["17", 0], "sampler": ["18", 0], "sigmas": ["19", 0], "latent_image": ["15", 0]}), "23": ("LTXVSeparateAVLatent", {"av_latent": ["22", 0]}),
              "24": ("LTXVCropGuides", {"positive": P, "negative": N, "latent": ["23", 0]}),
              "25": ("LTXVLatentUpsampler", {"samples": ["24", 2], "upscale_model": ["7", 0], "vae": ["4", 0]}),
              "26": ("LTXVImgToVideoInplace", {"vae": ["4", 0], "image": ["1", 0], "latent": ["25", 0], "strength": 1.0, "bypass": False}), "27": ("LTXVConcatAVLatent", {"video_latent": ["26", 0], "audio_latent": ["23", 1]}),
              "28": ("RandomNoise", {"noise_seed": seed + 7}), "29": ("CFGGuider", {"model": M, "positive": ["24", 0], "negative": ["24", 1], "cfg": 1.0}), "30": ("ManualSigmas", {"sigmas": "0.909375, 0.725, 0.421875, 0.0"}),
              "31": ("SamplerCustomAdvanced", {"noise": ["28", 0], "guider": ["29", 0], "sampler": ["18", 0], "sigmas": ["30", 0], "latent_image": ["27", 0]}), "32": ("LTXVSeparateAVLatent", {"av_latent": ["31", 0]}),
              "33": ("VAEDecode", {"samples": ["32", 0], "vae": ["4", 0]}),   # whole frame: 18 s on 48 GB; the tiled decoder took 170 s
              "34": ("CreateVideo", {"images": ["33", 0], "fps": fps}), "35": ("SaveVideo", {"video": ["34", 0], "filename_prefix": "vas_" + tag, "format": "auto", "codec": "auto"})})
    return {k: {"class_type": c, "inputs": v} for k, (c, v) in g.items()}


def validate(g):
    """every node exists on this box, and every input we send is one it knows, with no required one missing"""
    info, bad = req("/object_info", t=120), []
    for n, x in g.items():
        d = info.get(x["class_type"])
        if not d: bad.append(f"{x['class_type']} is not installed"); continue
        r, o = set(d["input"].get("required", {})), set(d["input"].get("optional", {})); have = set(x["inputs"])
        bad += [f"{x['class_type']}: unknown input {k}" for k in have - r - o] + [f"{x['class_type']}: missing input {k}" for k in r - have]
    return bad


def render(c, J, route, seed, strength, tag, out):
    kf = f"vas_kf_{c['id']}.png"; shutil.copy(f"{V}/kf/{c['id']}.png", f"{C}/input/{kf}"); gd = None
    if route == "depth": gd = f"vas_depth_{c['id']}.mp4"; shutil.copy(f"{V}/depth/{c['id']}.mp4", f"{C}/input/{gd}")
    t0 = time.time()
    try: pid = req("/prompt", {"prompt": graph(kf, gd, c["prompt"], c["frames"], J["fps"], seed, strength, tag)}, 120)["prompt_id"]
    except urllib.error.HTTPError as x: log("SUBMIT_ERR", tag, x.read().decode()[:900]); return False
    while time.time() - t0 < 1500:
        time.sleep(3)
        try: e = req("/history/" + pid).get(pid)
        except OSError: continue
        if not e: continue
        if e.get("status", {}).get("status_str") == "error": log("ERR", tag, json.dumps(e["status"])[-900:]); return False
        fs = [v for o in [e.get("outputs", {}).get("35", {})] for k in ("images", "videos", "gifs") for v in o.get(k, []) if v["filename"].endswith(".mp4")]
        if not fs: log("ERR", tag, "finished without a clip"); return False   # only node 35 counts: LoadVideo also reports the guide film
        src = os.path.join(C, "output", fs[0].get("subfolder", ""), fs[0]["filename"]); n = frames(src)
        if n != c["frames"]: log("FAIL", tag, "frames", n, "wanted", c["frames"]); return False
        shutil.copy(src, out + ".part"); os.replace(out + ".part", out); log("OK", tag, round(time.time() - t0), "s"); return True
    log("TIMEOUT", tag); return False


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["proof", "full"]); ap.add_argument("--only", default=""); ap.add_argument("--route", choices=["depth", "free"], default=""); ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--seed-add", type=int, default=0); ap.add_argument("--dry", action="store_true"); ap.add_argument("--check", action="store_true"); a = ap.parse_args()
    J = json.load(open(f"{V}/jobs.json")); F = f"{V}/approvals.json"; A = json.load(open(F)) if os.path.exists(F) else {}; only = set(filter(None, a.only.split(",")))
    if a.check:
        if not comfy(): log("COMFY_DOWN, see comfy.log"); sys.exit(1)
        bad = validate(graph("a.png", "a.mp4", "x", 97, 24, 1, 1.0, "x")); log("GRAPH", "OK" if not bad else "BAD " + "; ".join(bad)); sys.exit(bool(bad))
    if a.stage == "full" and A.get("proof") != "go" and not a.dry: log("BLOCKED: the proof clips are not approved yet"); sys.exit(3)
    todo = [(c, a.route or A.get("routes", {}).get(c["id"], "depth")) for c in J["clips"] if (not only or c["id"] in only) and (a.stage == "full" or only or c["proof"])]
    if a.stage == "proof" and not only: todo += [(c, "free") for c in J["clips"] if c["ab"]]
    os.makedirs(f"{V}/clips", exist_ok=True); bad, times, work = 0, [], []
    for c, route in todo:
        tag = c["id"] + ("" if route == "depth" else "_free") + (f"_g{round(a.strength * 100)}" if route == "depth" and a.strength != 1 else "") + (f"_r{a.seed_add}" if a.seed_add else ""); out = f"{V}/clips/{tag}.mp4"
        if os.path.exists(out) and frames(out) == c["frames"]: continue
        miss = [n for n in [f"kf/{c['id']}.png"] + ([f"depth/{c['id']}.mp4"] if route == "depth" else []) if not os.path.exists(f"{V}/{n}")]
        if c["id"] not in A.get("kf", {}): miss.append("approval of the first frame")
        if miss: log("SKIP", tag, "missing", *miss); bad += 1; continue
        work.append((c, route, tag, out))
    if a.dry: log("DRY", len(work), "clips to make,", bad, "waiting"); sys.exit(0)
    if work and not comfy(): log("COMFY_DOWN, see comfy.log"); sys.exit(1)
    for i, (c, route, tag, out) in enumerate(work):
        if os.path.exists(f"{W}/TIMEUP"): log("TIMEUP: stopping so finished clips can be pulled"); sys.exit(4)
        t = time.time()
        if not render(c, J, route, c["seed"] + a.seed_add, a.strength, tag, out): bad += 1; continue
        times.append(time.time() - t); log("left about", round(sum(times) / len(times) * (len(work) - i - 1) / 60), "min")
    log("LTX_STAGE_DONE", a.stage, "failed or skipped:", bad); sys.exit(1 if bad else 0)
