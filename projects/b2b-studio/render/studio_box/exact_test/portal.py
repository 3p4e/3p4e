#!/usr/bin/env python3
"""The tutorial film (buggy drives through the ring portal, 10 shots x 3 s): coloured low-poly frame -> photoreal picture -> LTX-2.5 clip that follows the clay guide.
  portal.py kf [p03 ...] [seed=N] [full] [try]   pictures (full = 30 steps, started from the layout; hold=0.8: lower keeps more of it; try = save as <id>_try<hold>.png)  -> $WORK/portal/kf/<id>_first.png   (look reference for all: $WORK/portal/look.png, made with "full", which looks real but drifts from the layout)
  portal.py ltx [p03 ...] [seed=N] [text]   clips -> $WORK/portal/out/<id>_s<seed>.mp4 ("text" = same graph, no guide: the control)
Inputs in $WORK/portal: beauty/<id>_first.jpg, clay/<id>.mp4 (73 frames, 24 fps, 1280x704), jobs = render/previz/portal2_ltx_jobs.json"""
import json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import run as R
from run import n, W
P = f"{W}/portal"; IN = f"{W}/ComfyUI/input"; J = {j["id"]: j for j in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../previz/portal2_ltx_jobs.json")))["jobs"]}
CAR = " The vehicle has a dusty dark red boxy steel body with an upright rear, black steel arches and bumpers, round lamps, a snorkel, a grey roof rack with an olive crate and a bed roll."
MAT = " Every flat polygon facet becomes natural surface: boulders are rounded, wind-eroded sandstone with fine grain; trees are real tropical trees with thousands of small irregular leaves, thin twigs and rough bark; ferns have real fronds; the stone blocks are chipped, lichen-stained masonry."
LOOK = " It is a real 35 mm photograph: soft hazy daylight, natural muted colours, gentle contrast, fine true detail in sand, stone, leaves and dusty paint. Trace picture 1 exactly: the same camera angle, the same side of the vehicle, the same rocks, plants and stones in the same places, and open ground stays open."
SCENE = {                                                          # written from the 3D frame itself: a text that describes another view pulls the picture away from the layout
    'p01': 'High aerial view, looking steeply down on a wide plain of orange sand strewn with small stones. A small dusty dark red off-road vehicle in the centre, seen from above and behind, drives up the picture toward a ring of grey stone at the top edge. Slender dark violet stalk plants with glowing teal bulbs stand on the left and on the right; big sandstone boulders in the upper corners.',
    'p02': 'Low three-quarter rear view of the vehicle on orange sand; it points to the left, its spare wheel, ladder and rear window are on the right. Part of a huge carved grey stone ring stands at the left edge with a few green trees behind it; a sandstone mountain stands on the right with two dark violet stalk plants with glowing teal bulbs; reddish stones lie in the foreground. Hazy amber sky.',
    'p03': 'Exact side view of the vehicle driving to the right on orange sand: bonnet and headlights on the right, dust trail on the left. Dark violet stalk plants with glowing teal bulbs and pale boulders on the left, a stepped sandstone mountain behind, reddish stones and dry grass on the right; in the upper right corner the edge of a grove of green trees. Hazy amber sky.',
    'p04': 'Wide view. The small vehicle is cut by the left edge of the picture, seen from its right side, and drives to the right over orange sand. In the centre stands exactly one enormous ring of carved grey stone blocks between two square stone obelisks, on a floor of stone slabs. Behind the vehicle a stepped sandstone mountain and boulders with teal-bulb plants. Trees and pale cliffs with thin waterfalls behind the ring, a tree at the right edge, a big orange boulder in the right foreground. Hazy amber sky.',
    'p05': 'Head-on view of the vehicle driving straight toward the camera over orange sand, round headlights, black tube bar in front. Dark violet stalk plants with glowing teal bulbs on both sides, reddish stones, dry grass, a pale hazy sandstone cliff behind.',
    'p06': 'Close view up into an enormous ring of carved grey stone blocks, seen from slightly below: its left side runs down the left third of the picture, its right side fills the right edge. Narrow grooves in the stone glow electric blue. A thin veil of blue-green mist fills the opening; through it we see jungle trees, ferns and a pale waterfall. Orange desert and a green tree at the far left. There is no vehicle.',
    'p07': 'High view looking down at the vehicle from behind and above; it stands on a floor of grey stone slabs and drives up the picture, into a huge ring of carved grey stone blocks. The opening of the ring is filled with a slowly turning spiral of glowing blue-green light. Orange sand with stones on the left and in front, green ferns on the right, an orange boulder in the lower right corner.',
    'p08': 'View from directly behind the vehicle, which stands small in the centre on wide cracked grey stone slabs and drives away from us: spare wheel, ladder and rear window face the camera. Huge carved stone blocks of the ring with narrow glowing blue lines frame the upper left and the upper right corner. Ahead lies a misty green jungle with ferns, tree trunks and a pale waterfall. Blue light on the slabs.',
    'p09': 'Side view, slightly from behind, of the vehicle driving to the left over a mossy green clearing: bonnet on the left, spare wheel on the right. A row of tall brown tree trunks, ferns and mossy boulders behind. At the right edge orange sandstone rocks, sand and a few grey stone slabs. Small stones and tufts of grass in the foreground. Soft daylight.',
    'p10': 'View over a dense green jungle: large trees on the left and on the right frame a grassy path in the middle that leads to a tall white waterfall on a pale mossy cliff in the centre. Only the roof rack with crates and the top of the dark red vehicle are visible at the bottom edge, left of the centre. Ferns and mossy boulders on both sides. Soft daylight, thin mist.',
}


def edit(i, seed, ref, full=False, hold=.8, cfg=2.5):
    text = "Turn picture 1 into a real photograph. " + SCENE[i] + ("" if i == "p06" else CAR) + MAT + LOOK + (" Picture 2 shows the same vehicle and the photographic style: copy its body design, dusty dark red paint, wheels, grille and lamps, and its true-to-life materials and soft contrast. Camera angle, composition, vehicle position and surroundings come only from picture 1." if ref else "")
    g = {"m": n("UNETLoader", unet_name="qwen_image_edit_2511_fp8mixed.safetensors", weight_dtype="default"), "l": n("LoraLoaderModelOnly", model=["m", 0], lora_name="Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors", strength_model=1.0),
         "sh": n("ModelSamplingAuraFlow", model=["l", 0], shift=3.1), "nm": n("CFGNorm", model=["sh", 0], strength=1.0), "c": n("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image"), "v": n("VAELoader", vae_name="qwen_image_vae.safetensors"),
         "i1": n("LoadImage", image=f"{i}_layout.png"), "p": n("TextEncodeQwenImageEditPlus", clip=["c", 0], prompt=text, vae=["v", 0], image1=["i1", 0]), "q": n("ConditioningZeroOut", conditioning=["p", 0]), "e": n("EmptySD3LatentImage", width=1280, height=704, batch_size=1)}
    if ref: g["i2"] = n("LoadImage", image="portal_look.png"); g["p"]["inputs"]["image2"] = ["i2", 0]
    if full:                                                       # 30 steps with real guidance instead of the 8-step shortcut: calmer colours, slower
        g["sh"]["inputs"]["model"] = ["m", 0]; g["q"] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {**g["p"]["inputs"], "prompt": "low poly, polygon facets, cartoon, plastic, 3D render, game graphics, oversaturated, low quality"}}; del g["l"]
        g["e"] = n("VAEEncode", pixels=["i1", 0], vae=["v", 0])            # start from the layout, not from pure noise: this is what keeps camera and positions
    for a, b in (("p", "pr"), ("q", "qr")): g[b] = n("FluxKontextMultiReferenceLatentMethod", conditioning=[a, 0], reference_latents_method="index_timestep_zero")
    return g | {"s": n("KSampler", model=["nm", 0], positive=["pr", 0], negative=["qr", 0], latent_image=["e", 0], seed=seed, steps=30 if full else 8, cfg=cfg if full else 1.0, sampler_name="euler", scheduler="simple", denoise=hold if full else 1.0), "d": n("VAEDecode", samples=["s", 0], vae=["v", 0]), "o": n("SaveImage", images=["d", 0], filename_prefix=f"portal/{i}")}


def clip(i, seed, guide=True):
    g = R.ltx("gear", seed, guide); t = J[i]["prompt"]; k = t.find("The vehicle rushes" if i == "p05" else "The camera"); g["p"]["inputs"]["text"] = SCENE[i] + ("" if i == "p06" else CAR) + " " + t[k:] + " Photorealistic live-action film shot, natural light, anamorphic lens, fine film grain, real materials."; g["e"]["inputs"]["length"] = 73; g["i0"]["inputs"]["image"] = f"{i}_first.png"
    for k in ("i1", "j1", "a1"): del g[k]                              # only the first frame is given: the guide carries the rest
    for x in g.values():
        for k, v in x["inputs"].items():
            if isinstance(v, list) and v[0] == "a1": x["inputs"][k] = ["a0", v[1]]
    if guide: g["gv"]["inputs"]["file"] = f"{i}_clay.mp4"
    return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix=f"portal/{i}", format="mp4", codec="h264")}


def run(g, dst, name):
    t = time.time()
    try: pid = R.get("/prompt", {"prompt": g})["prompt_id"]
    except R.urllib.error.HTTPError as e: print("REFUSED", name, e.read().decode()[:1500], flush=True); return
    while pid not in (h := R.get("/history/" + pid)): time.sleep(1)
    f = [x for o in h[pid]["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and x.get("type") == "output"]
    if not f: print("FAILED", name, json.dumps(h[pid]["status"])[-1200:], flush=True); return
    shutil.move(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", dst); print(time.strftime("%T"), "OK", name, round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    what, a = sys.argv[1], sys.argv[2:]; seed = next((int(x[5:]) for x in a if x.startswith("seed=")), None); ids = [x for x in a if x in J] or ["p03"] + [x for x in J if x != "p03"]; os.makedirs(P + "/kf", exist_ok=True); os.makedirs(P + "/out", exist_ok=True)
    if what == "check":
        info = R.get("/object_info"); bad = []
        for g in (edit("p01", 1, True), clip("p01", 1)):
            for k, x in g.items():
                i = info.get(x["class_type"], {}).get("input"); bad += [(k, x["class_type"], "missing")] if i is None else [(k, x["class_type"], y) for y in x["inputs"] if y not in i.get("required", {}) and y not in i.get("optional", {})] + [(k, x["class_type"], y, "not given") for y in i.get("required", {}) if y not in x["inputs"]]
        print("PROBLEMS" if bad else "GRAPHS OK", *bad, sep="\n"); sys.exit(bool(bad))
    for i in ids:
        s = seed or J[i]["seed"]; name = f"{i}_s{s}"
        if what == "kf":
            shutil.copy(f"{P}/beauty/{i}_first.jpg", f"{IN}/{i}_layout.png"); ref = os.path.exists(f"{P}/look.png")
            if ref: shutil.copy(f"{P}/look.png", f"{IN}/portal_look.png")
            full = "full" in a; hold = next((float(x[5:]) for x in a if x.startswith("hold=")), .92); cfg = next((float(x[4:]) for x in a if x.startswith("cfg=")), 4.0); run(edit(i, s, ref, full, hold, cfg), f"{P}/kf/{i}_{f'try{hold}' if 'try' in a else 'a' if full else 'first'}.png", "picture " + name)
            if full and 'try' not in a: shutil.copy(f"{P}/kf/{i}_a.png", f"{IN}/{i}_layout.png"); run(edit(i, s, ref, full, .8, cfg), f"{P}/kf/{i}_first.png", "second pass " + name)   # starts from the first result: positions stay, the last polygons go
            continue
        text = "text" in a; dst = f"{P}/out/{name}{'_text' if text else ''}.mp4"
        if os.path.exists(dst): continue
        shutil.copy(f"{P}/kf/{i}_first.png", f"{IN}/{i}_first.png"); shutil.copy(f"{P}/clay/{i}.mp4", f"{IN}/{i}_clay.mp4"); run(clip(i, s, not text), dst, "clip " + name)
