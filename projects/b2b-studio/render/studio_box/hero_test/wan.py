#!/usr/bin/env python3
"""Wan 2.2 I2V A14B in ComfyUI, maker settings (40 steps, shift 5, guidance 3.5, hand-over at 0.9), 1280x720, 81 frames, 16 fps.
wan.py jobs.json   jobs: [{"name","image":file in ComfyUI/input,"prompt","seeds":[..],"end":optional last picture,"frames":81}] -> /workspace/clips/NAME_SEED.mp4, skips finished"""
import json, os, shutil, sys, time, urllib.request
W = "/workspace"; n = lambda c, **i: {"class_type": c, "inputs": i}
NEG = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，畸形的，毁容的，形态畸形的肢体，静止不动的画面，杂乱的背景, two dragons, extra wings, extra legs, extra heads, cartoon, plastic, hovering, floating in place"
def split(steps, shift, edge):
    "first step whose noise level is below the maker's hand-over point"
    for k in range(steps):
        t = 1 - k / steps
        if shift * t / (1 + (shift - 1) * t) < edge: return k
    return steps
def graph(j, seed):
    st, w, h, L = j.get("steps", 40), j.get("w", 1280), j.get("h", 720), j.get("frames", 81); cut = split(st, 5.0, .9)
    g = {"c": n("CLIPLoader", clip_name="umt5_xxl_fp16.safetensors", type="wan"), "v": n("VAELoader", vae_name="wan_2.1_vae.safetensors"), "i": n("LoadImage", image=j["image"]),
         "p": n("CLIPTextEncode", clip=["c", 0], text=j["prompt"]), "q": n("CLIPTextEncode", clip=["c", 0], text=NEG)}
    for k in ("high", "low"):
        g[k] = n("UNETLoader", unet_name=f"wan2.2_i2v_{k}_noise_14B_fp16.safetensors", weight_dtype="default"); g[k + "s"] = n("ModelSamplingSD3", model=[k, 0], shift=5.0)
    a = dict(positive=["p", 0], negative=["q", 0], vae=["v", 0], width=w, height=h, length=L, batch_size=1, start_image=["i", 0])
    if j.get("end"): g["e"] = n("LoadImage", image=j["end"]); g["x"] = n("WanFirstLastFrameToVideo", **a, end_image=["e", 0])
    else: g["x"] = n("WanImageToVideo", **a)
    s = dict(noise_seed=seed, steps=st, cfg=j.get("cfg", 3.5), sampler_name="uni_pc", scheduler="simple", positive=["x", 0], negative=["x", 1])
    g["k1"] = n("KSamplerAdvanced", model=["highs", 0], latent_image=["x", 2], add_noise="enable", start_at_step=0, end_at_step=cut, return_with_leftover_noise="enable", **s)
    g["k2"] = n("KSamplerAdvanced", model=["lows", 0], latent_image=["k1", 0], add_noise="disable", start_at_step=cut, end_at_step=10000, return_with_leftover_noise="disable", **s)
    return g | {"d": n("VAEDecode", samples=["k2", 0], vae=["v", 0]), "m": n("CreateVideo", images=["d", 0], fps=16.0), "o": n("SaveVideo", video=["m", 0], filename_prefix="wan", format="mp4", codec="h264")}
def get(p, b=None): return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8188" + p, data=json.dumps(b).encode() if b else None, headers={"Content-Type": "application/json"}), timeout=60))
if __name__ == "__main__":
    os.makedirs(f"{W}/clips", exist_ok=True)
    for j in json.load(open(sys.argv[1])):
        for s in j["seeds"]:
            o = f"{W}/clips/{j['name']}_{s}.mp4"
            if os.path.exists(o): continue
            t = time.time(); i = get("/prompt", {"prompt": graph(j, s)})["prompt_id"]
            while not (h := get(f"/history/{i}").get(i)): time.sleep(2)
            f = [x for v in h["outputs"].values() for k in ("images", "video", "videos") for x in v.get(k, []) if isinstance(x, dict)]
            if not f: print("FAIL", j["name"], s, json.dumps(h["status"])[-800:], flush=True); continue
            shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", o); print("OK", o, round(time.time() - t), "s", flush=True)
