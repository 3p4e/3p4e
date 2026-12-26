#!/usr/bin/env python3
"""LTX-2.5: a fictional person speaks our finished voice file (the sound is frozen, the picture follows).  lips.py ID WAV SEED "PROMPT" [FRAMES]   -> $WORK/out/ID.mp4"""
import json, os, shutil, sys, time, urllib.request
i, wav, seed, prompt = sys.argv[1:5]; F = int(sys.argv[5]) if len(sys.argv) > 5 else 121; W = os.environ.get("WORK", "/workspace"); C = W + "/ComfyUI"; U = "http://127.0.0.1:" + os.environ.get("PORT", "8188")
shutil.copy(wav, f"{C}/input/{i}.wav"); os.makedirs(W + "/out", exist_ok=True); n = lambda c, **k: {"class_type": c, "inputs": k}
NEG = "cartoon, 3d render, distorted face, extra teeth, frozen mouth, subtitles, text, watermark, camera shake"
g = {"m": n("UNETLoader", unet_name="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", weight_dtype="default"), "v": n("VAELoader", vae_name="ltx-2.5-video-vae-bf16.safetensors"), "av": n("VAELoader", vae_name="ltx-2.5-audio-vae-bf16.safetensors"),
     "c": n("CLIPLoader", clip_name="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", type="ltxv"), "p": n("CLIPTextEncode", text=prompt, clip=["c", 0]), "q": n("CLIPTextEncode", text=NEG, clip=["c", 0]),
     "k": n("LTXVConditioning", positive=["p", 0], negative=["q", 0], frame_rate=24.0), "e": n("EmptyLTXVLatentVideo", width=1280, height=704, length=F, batch_size=1),
     "la": n("LoadAudio", audio=f"{i}.wav"), "ta": n("TrimAudioDuration", audio=["la", 0], start_index=0.0, duration=F / 24), "ae": n("LTXVAudioVAEEncode", audio=["ta", 0], audio_vae=["av", 0]), "sm": n("SolidMask", value=0.0, width=1024, height=1024),
     "nm": n("SetLatentNoiseMask", samples=["ae", 0], mask=["sm", 0]), "cl": n("LTXVConcatAVLatent", video_latent=["e", 0], audio_latent=["nm", 0]), "no": n("RandomNoise", noise_seed=int(seed)), "cf": n("CFGGuider", model=["m", 0], positive=["k", 0], negative=["k", 1], cfg=1.0),
     "sa": n("KSamplerSelect", sampler_name="euler_ancestral"), "si": n("ManualSigmas", sigmas="1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"), "s": n("SamplerCustomAdvanced", noise=["no", 0], guider=["cf", 0], sampler=["sa", 0], sigmas=["si", 0], latent_image=["cl", 0]),
     "sp": n("LTXVSeparateAVLatent", av_latent=["s", 0]), "d": n("VAEDecodeTiled", samples=["sp", 0], vae=["v", 0], tile_size=768, overlap=128, temporal_size=128, temporal_overlap=16), "cv": n("CreateVideo", images=["d", 0], audio=["ta", 0], fps=24.0),
     "o": n("SaveVideo", video=["cv", 0], filename_prefix="lips/" + i, format="auto", codec="auto")}
info = json.load(urllib.request.urlopen(U + "/object_info", timeout=60)); miss = [x["class_type"] for x in g.values() if x["class_type"] not in info]; assert not miss, miss
for x in g.values(): s = info[x["class_type"]]["input"]; ok = set(s.get("required", {})) | set(s.get("optional", {})); [x["inputs"].pop(k) for k in list(x["inputs"]) if k not in ok]
try: pid = json.load(urllib.request.urlopen(urllib.request.Request(U + "/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"}), timeout=60))["prompt_id"]
except urllib.error.HTTPError as e: sys.exit("REFUSED " + e.read().decode()[:900])
t0 = time.time()
while pid not in (h := json.load(urllib.request.urlopen(f"{U}/history/{pid}", timeout=30))): time.sleep(3)
h = h[pid]; assert h["status"]["status_str"] == "success", json.dumps(h["status"])[-900:]
f = next(v for o in h["outputs"].values() for k in ("videos", "images", "gifs") for v in o.get(k, []) if v["filename"].endswith(".mp4")); shutil.copy(f"{C}/output/{f['subfolder']}/{f['filename']}", f"{W}/out/{i}.mp4"); print("OK", i, int(time.time() - t0), "s")
