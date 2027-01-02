#!/usr/bin/env python3
"""Keyframes only, against keyframes + moving guide, on exact Blender scenes (plan: docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md, section 7).
  run.py check | run.py [ids...]     ComfyUI must run on $PORT (8188). Finished clips are skipped. Output: /workspace/out/<id>.mp4
T0 LTX-2.5, first + last frame.  T1 the same graph + clay clip through Layout-To-Render.  T1H the same at 1920x1056 (no result on record; 1056 is not a multiple of 64: before use set 1920x1088 and render guide and keyframes at that size).  T2 Wan 2.2 VACE-Fun, edges (ATP: depth) + the same two frames.
Same keyframes, prompts and seeds in all; the keyframes are exact Blender frames."""
import json, os, shutil, sys, time, urllib.request, urllib.error
W = os.environ.get("WORK", "/workspace"); BASE = "http://127.0.0.1:" + os.environ.get("PORT", "8188"); OUT = f"{W}/out"; os.makedirs(OUT, exist_ok=True)
NEG = "low quality, blurry, distorted parts, text, subtitles, logos, watermark, oversaturated, cartoon"
PROMPT = {
 "gear": "Slow camera move around a planetary gearbox that assembles itself in front of a pale plaster wall in low warm sun: the carrier, three bronze planet gears and the steel sun gear slide into the toothed aluminium ring, the clamp ring closes, eight black screws turn in, then the gears run smoothly. Photorealistic, crisp machined metal, fine even teeth.",
 "atp": "A molecular machine built from thousands of small matte spheres stands in a cell membrane on a dark background. Its golden ring and orange central shaft turn steadily while the grey head and the teal outer stalk stay still. The camera holds almost still. Photorealistic studio light, crisp detail."}
SIG = "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"            # Lightricks' own 2.5 single-stage distilled workflow
L = "ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors"


def n(c, **i): return {"class_type": c, "inputs": i}
def video(file): return n("LoadVideo", file=file)


def ltx(s, seed, guide, w=1280, h=704):
    g = {"m": n("UNETLoader", unet_name="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", weight_dtype="default"), "v": n("VAELoader", vae_name="ltx-2.5-video-vae-bf16.safetensors"),
         "c": n("CLIPLoader", clip_name="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", type="ltxv"), "p": n("CLIPTextEncode", text=PROMPT[s], clip=["c", 0]), "q": n("CLIPTextEncode", text=NEG, clip=["c", 0]),
         "k": n("LTXVConditioning", positive=["p", 0], negative=["q", 0], frame_rate=24.0), "e": n("EmptyLTXVLatentVideo", width=w, height=h, length=121, batch_size=1),
         "i0": n("LoadImage", image=f"{s}_first.png"), "i1": n("LoadImage", image=f"{s}_last.png"), "j0": n("LTXVPreprocess", image=["i0", 0], img_compression=18), "j1": n("LTXVPreprocess", image=["i1", 0], img_compression=18),
         "a0": n("LTXVAddGuide", positive=["k", 0], negative=["k", 1], vae=["v", 0], latent=["e", 0], image=["j0", 0], frame_idx=0, strength=1.0),
         "a1": n("LTXVAddGuide", positive=["a0", 0], negative=["a0", 1], vae=["v", 0], latent=["a0", 2], image=["j1", 0], frame_idx=-1, strength=1.0)}
    last, model = "a1", ["m", 0]
    if guide:
        g |= {"l": n("LTXICLoRALoaderModelOnly", model=["m", 0], lora_name=L, strength_model=1.0), "gv": video(f"{s}_clay.mp4"), "gc": n("GetVideoComponents", video=["gv", 0]),
              "a2": n("LTXAddVideoICLoRAGuide", positive=["a1", 0], negative=["a1", 1], vae=["v", 0], latent=["a1", 2], image=["gc", 0], frame_idx=0, strength=1.0, latent_downscale_factor=1.0, crop="disabled",
                      use_tiled_encode=False, tile_size=256, tile_overlap=64)}; last, model = "a2", ["l", 0]
    return g | {"cf": n("CFGGuider", model=model, positive=[last, 0], negative=[last, 1], cfg=1.0), "sa": n("KSamplerSelect", sampler_name="euler_ancestral"), "si": n("ManualSigmas", sigmas=SIG), "no": n("RandomNoise", noise_seed=seed),
                "s": n("SamplerCustomAdvanced", noise=["no", 0], guider=["cf", 0], sampler=["sa", 0], sigmas=["si", 0], latent_image=[last, 2]), "cr": n("LTXVCropGuides", positive=[last, 0], negative=[last, 1], latent=["s", 0]),
                "d": n("VAEDecodeTiled", samples=["cr", 2], vae=["v", 0], tile_size=768, overlap=128, temporal_size=128, temporal_overlap=16), "cv": n("CreateVideo", images=["d", 0], fps=24.0)}


def wan(s, seed):
    g = {"c": n("CLIPLoader", clip_name="umt5_xxl_fp8_e4m3fn_scaled.safetensors", type="wan"), "v": n("VAELoader", vae_name="wan_2.1_vae.safetensors"), "p": n("CLIPTextEncode", text=PROMPT[s], clip=["c", 0]), "q": n("CLIPTextEncode", text=NEG, clip=["c", 0]),
         "gv": video(f"{s}_wan.mp4"), "gc": n("GetVideoComponents", video=["gv", 0]), "mv": video("wan_mask.mp4"), "mc": n("GetVideoComponents", video=["mv", 0]), "mk": n("ImageToMask", image=["mc", 0], channel="red"),
         "w": n("WanVaceToVideo", positive=["p", 0], negative=["q", 0], vae=["v", 0], width=1280, height=704, length=81, batch_size=1, strength=1.0, control_video=["gc", 0], control_masks=["mk", 0])}
    for k in ("high", "low"):
        g |= {f"m{k}": n("UNETLoader", unet_name=f"wan2.2_fun_vace_{k}_noise_14B_fp8_scaled.safetensors", weight_dtype="default"), f"l{k}": n("LoraLoaderModelOnly", model=[f"m{k}", 0], lora_name=f"wan2.2_t2v_lightx2v_4steps_lora_v1.1_{k}_noise.safetensors", strength_model=1.0),
              f"s{k}": n("ModelSamplingSD3", model=[f"l{k}", 0], shift=5.0)}
    K = dict(noise_seed=seed, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple", positive=["w", 0], negative=["w", 1])
    return g | {"k1": n("KSamplerAdvanced", model=["shigh", 0], add_noise="enable", latent_image=["w", 2], start_at_step=0, end_at_step=4, return_with_leftover_noise="enable", **K),
                "k2": n("KSamplerAdvanced", model=["slow", 0], add_noise="disable", latent_image=["k1", 0], start_at_step=4, end_at_step=8, return_with_leftover_noise="disable", **K),
                "d": n("VAEDecode", samples=["k2", 0], vae=["v", 0]), "cv": n("CreateVideo", images=["d", 0], fps=16.0)}


def jobs():
    for k in range(3):
        for s in ("gear", "atp"):
            yield f"{s}_T0_s{k + 1}", lambda s=s, k=k: ltx(s, 9101 + k, False)
            yield f"{s}_T1_s{k + 1}", lambda s=s, k=k: ltx(s, 9101 + k, True)
        if k == 0:
            for s in ("gear", "atp"): yield f"{s}_T2_s1", lambda s=s: wan(s, 9101)
    for s in ("gear", "atp"): yield f"{s}_T2_s2", lambda s=s: wan(s, 9102)
    for s in ("gear", "atp"): yield f"{s}_T1H_s1", lambda s=s: ltx(s, 9101, True, 1920, 1056)


def get(p, data=None): return json.load(urllib.request.urlopen(urllib.request.Request(BASE + p, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"}), timeout=120))


def check():
    info = get("/object_info"); bad = []
    for name, g in (("ltx", ltx("gear", 1, True)), ("wan", wan("atp", 1))):
        for k, x in g.items():
            if x["class_type"] not in info: bad.append((name, k, x["class_type"], "missing node")); continue
            i = info[x["class_type"]]["input"]; req, opt = i.get("required", {}), i.get("optional", {}); outs = {kk: len(info[g[kk]["class_type"]]["output"]) for kk in g if g[kk]["class_type"] in info}
            bad += [(name, k, a, "unknown") for a in x["inputs"] if a not in req and a not in opt] + [(name, k, a, "not given") for a in req if a not in x["inputs"]]
            bad += [(name, k, a, "bad link") for a, v in x["inputs"].items() if isinstance(v, list) and v[1] >= outs.get(v[0], 0)]
            bad += [(name, k, a, "type " + str(info[g[v[0]]["class_type"]]["output"][v[1]])) for a, v in x["inputs"].items() if isinstance(v, list) and v[0] in outs and v[1] < outs[v[0]] and (req.get(a) or opt.get(a) or ["?"])[0] != info[g[v[0]]["class_type"]]["output"][v[1]]]
    print("PROBLEMS" if bad else "GRAPHS OK", *bad, sep="\n"); return not bad


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]: sys.exit(0 if check() else 1)
    for i, make in jobs():
        dst = f"{OUT}/{i}.mp4"
        if (sys.argv[1:] and i not in sys.argv[1:]) or os.path.exists(dst): continue
        g = make(); g["o"] = n("SaveVideo", video=["cv", 0], filename_prefix="exact/" + i, format="mp4", codec="h264"); t = time.time()
        try: pid = get("/prompt", {"prompt": g})["prompt_id"]
        except urllib.error.HTTPError as e: print("REFUSED", i, e.read().decode()[:1500], flush=True); continue
        while pid not in (h := get("/history/" + pid)): time.sleep(3)
        st = h[pid]["status"]; f = [x for o in h[pid]["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and x.get("type") == "output" and str(x.get("filename", "")).endswith(".mp4")]   # LoadVideo reports its input too
        if st["status_str"] != "success" or not f: print("FAILED", i, json.dumps(st)[-1500:], flush=True); continue
        shutil.move(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", dst); print(time.strftime("%T"), "OK", i, round(time.time() - t), "s", flush=True)
    print("TEST_END", flush=True)
