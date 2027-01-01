#!/usr/bin/env python3
"""Pictures for the hero shot, Qwen-Image-Edit-2511 in ComfyUI. pics.py jobs.json   jobs: [{"name","images":[files in ComfyUI/input],"prompt","seeds":[..],"hold":0-1 (below 1 = start from picture 1, keeps the layout),"w","h"}]  -> /workspace/pics/NAME_SEED.png, skips finished"""
import json, os, shutil, sys, time, urllib.request
W = "/workspace"; os.makedirs(f"{W}/pics", exist_ok=True); n = lambda c, **i: {"class_type": c, "inputs": i}
NEG = "cartoon, animation, plastic, toy, 3D render, video game screenshot, painting, oversaturated, extra legs, extra wings, extra heads, two dragons, deformed anatomy, floating objects, text, watermark, low quality"
def get(p, b=None): return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8188" + p, data=json.dumps(b).encode() if b else None, headers={"Content-Type": "application/json"}), timeout=60))
def graph(j, seed):
    w, h, hold = j.get("w", 1664), j.get("h", 944), j.get("hold", 1.0)
    g = {"m": n("UNETLoader", unet_name="qwen_image_edit_2511_fp8mixed.safetensors", weight_dtype="default"), "sh": n("ModelSamplingAuraFlow", model=["m", 0], shift=3.1), "nm": n("CFGNorm", model=["sh", 0], strength=1.0),
         "c": n("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image"), "v": n("VAELoader", vae_name="qwen_image_vae.safetensors")}
    im = {}
    for k, f in enumerate(j["images"], 1): g[f"i{k}"] = n("LoadImage", image=f); im[f"image{k}"] = [f"i{k}", 0]
    g["p"] = n("TextEncodeQwenImageEditPlus", clip=["c", 0], prompt=j["prompt"], vae=["v", 0], **im); g["q"] = n("TextEncodeQwenImageEditPlus", clip=["c", 0], prompt=NEG, vae=["v", 0], **im)
    if hold < 1: g["z"] = n("ImageScale", image=["i1", 0], upscale_method="lanczos", width=w, height=h, crop="disabled"); g["e"] = n("VAEEncode", pixels=["z", 0], vae=["v", 0])
    else: g["e"] = n("EmptySD3LatentImage", width=w, height=h, batch_size=1)
    for a, b in (("p", "pr"), ("q", "qr")): g[b] = n("FluxKontextMultiReferenceLatentMethod", conditioning=[a, 0], reference_latents_method="index_timestep_zero")
    return g | {"s": n("KSampler", model=["nm", 0], positive=["pr", 0], negative=["qr", 0], latent_image=["e", 0], seed=seed, steps=j.get("steps", 40), cfg=j.get("cfg", 4.0), sampler_name="euler", scheduler="simple", denoise=hold), "d": n("VAEDecode", samples=["s", 0], vae=["v", 0]), "o": n("SaveImage", images=["d", 0], filename_prefix="h")}
for j in json.load(open(sys.argv[1])):
    for s in j["seeds"]:
        o = f"{W}/pics/{j['name']}_{s}.png"
        if os.path.exists(o): continue
        t = time.time(); i = get("/prompt", {"prompt": graph(j, s)})["prompt_id"]
        while not (h := get(f"/history/{i}").get(i)): time.sleep(1)
        f = [x for v in h["outputs"].values() for x in v.get("images", [])]
        if not f: print("FAIL", j["name"], s, json.dumps(h["status"])[-600:], flush=True); continue
        shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", o); print("OK", o, round(time.time() - t), "s", flush=True)
