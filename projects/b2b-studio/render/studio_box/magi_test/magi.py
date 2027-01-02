#!/usr/bin/env python3
"""Prompt wording corrected 1 Jan 2027 (standard, sections 15-16); the clips of 31 Dec used the older text, see git history. For a new landing build on landing 3 (magi_more.py): landing 1 touches down in two steps, and landings 1 and 2 have no damage that stays.
MAGI-2 preview (Apache 2.0) test on one 96 GB card, picture to video, no sound decoder. Runs on the box: magi.py [host:port]; `magi.py graph` prints the graphs.
First pass: 10 s, 896x512, 12.5 fps, 50 steps. Which shots: TAKES="T L" (default; only these two are made here, L2, L3, T2 and N by magi_l2.py and magi_more.py); TAKES= (empty) makes none and hands over to them.
The 1080p finish (1920x1088, 25 fps, 5 steps, about 18 min, from the same sampled clip in ComfyUI's cache) gave a knitted texture on 31 Dec: off since 2 Jan 2027, FINISH=1 makes it. Without it leave T_1080 and L_1080 out of shoot.py's clip list, or it waits for them."""
import json, os, shutil, sys, time, urllib.request
STEPS = int(os.environ.get("STEPS", 50)); W = os.environ.get("WORK", "/workspace"); LIMIT = float(os.environ.get("LIMIT_MIN", 83)); NEED = 19
TAKES = os.environ.get("TAKES", "T L").split(); FINISH = os.environ.get("FINISH") == "1"

LOOK = ("one colossal dragon, several times larger than a horse: midnight blue scales, golden belly plates, two long dark horns with gold bands, a long strong neck, four muscular legs with claws, "
        "a long tapering tail, and two very large leathery bat-like wings, each with a thick arm bone, long finger bones and dark red skin stretched between them")
PLACE = ("an old pale stone fortress with two square crenellated towers and long walls on a hill, a red and yellow flag on the farther tower, a wide city below, a green mountain with a small cross on top, dark storm clouds")
KEEP = ["The dragon keeps exactly the head, horns, neck length, wing shape, colours and size of the first frame through the whole clip.", "Exactly two wings, four legs, one tail and one head at every moment; both wings keep their dark red skin from every side.",
        "The two towers, the walls, the city and the mountain keep their exact shape and place.", "One continuous take, one fixed camera, constant warm low sunlight from the left under dark clouds."]
def cap(core, story, beats, image):
    return json.dumps({"global_caption": {"core_caption": core, "format_and_structure": "10-second live-action shot from a big-budget fantasy film, one continuous take, chronological.", "narrative_and_emotional_design": story,
        "visual_design": "Realistic live-action cinematography at 25 frames per second, true-to-life scales and leathery wing skin, matte surfaces, natural motion blur, deep focus, fine film grain; warm low sun from the left on pale stone, cool dark storm sky.",
        "audio_design": "Wind, deep wing beats and stone only.", "continuity_requirements": KEEP},
      "reference_bank": [{"id": "dragon", "appearance_or_design": LOOK}, {"id": "place", "appearance_or_design": PLACE}, {"id": "first_frame", "appearance_or_design": image}],
      "shot_timeline": [{"time": t, "action_and_physics": a, "background_motion": b, "camera": c} for t, a, b, c in beats],
      "audio_event_timeline": [], "visible_text": [],
      "generation_requirements": ["The dragon is in motion from the first frame.", "Heavy body, real momentum: the wings push air, the body answers each beat, the neck leads and the tail follows late.", "Natural animal joints; limbs keep their length and volume."]}, ensure_ascii=False)
FIX = "The camera stands still, wide shot, the whole fortress stays in frame."
BG = "The storm clouds drift steadily to the right, the flag flutters hard, dry grass bends in the wind."
SHOTS = {
 "T": ("bank.jpg", 1201, cap(
    "Starting from the first frame, the dragon flies through a steep banked turn just above the fortress wall, levels out with powerful wing beats, circles behind the near tower and climbs away over the city.",
    "Speed and enormous weight above a silent old fortress.",
    [("0.0-2.5", "Steep bank to the left at high speed: one wing points to the sky, the other sweeps low over the wall. The neck bends into the curve, the spine follows, the tail swings out behind. The wing skin bulges and trembles under the air. His shadow races along the stones and dust is torn from the top of the wall.", BG, FIX),
     ("2.5-5.0", "He rolls level: the raised wing comes down in one deep stroke that lifts his chest, the lowered wing rises, the shoulders work under the scales, the hind legs trail back. He flies to the left past the front of the near tower.", BG, FIX),
     ("5.0-7.5", "Two full slow wing beats, down hard and up folded. Each downstroke pushes the body higher. He curves away from the camera and passes behind the near tower, which hides him for a moment.", BG, FIX),
     ("7.5-10.0", "He comes out on the other side, smaller with distance, gliding on wide open wings over the city towards the mountain.", BG, FIX)],
    "The dragon in mid-air in a banked turn above the wall, seen from the side, heading left.")),
 "L": ("f_flare2.jpg", 1301, cap(
    "Starting from the first frame, the dragon brakes in the air and lands with great weight on top of the fortress wall, absorbs the impact, folds his wings and looks out over the city.",
    "The arrival of a king: violent weight, then calm.",
    [("0.0-1.5", "Both wings swing forward and beat once hard against the air to brake; the body tips upright and loses speed as he glides in over the wall, hind legs reaching forward for the stones. Dust and grass blow away beneath him.", BG, FIX),
     ("1.5-3.0", "The hind feet strike the stones of the wall first, the knees bend deeply, then the front feet slam down and the claws grip the stone. The wall shudders, dust bursts outward from under the feet, loose stones crack free, roll and fall over the edge. The head stays above the shoulders.", BG, FIX),
     ("3.0-6.0", "The chest sinks, then rises as the legs take the weight. The momentum carries the wings forward, then they fold in, finger bones closing one after another against the sides. The tail whips down and settles along the wall. The dust drifts off to the right.", BG, FIX),
     ("6.0-10.0", "He stands on all four legs, raises his head high, breathes slowly with moving ribs and turns his gaze to the city.", BG, FIX)],
    "The dragon in mid-air just above the top of the wall, wings spread, heading right."))}

def node(c, **i): return {"class_type": c, "inputs": i}
def graph(name, finish):
    img, seed, text = SHOTS[name]
    g = {"1": node("UNETLoader", unet_name="magi2_preview_nvfp4_comfy.safetensors", weight_dtype="default"), "10": node("VAELoader", vae_name="Wan2.2_VAE.pth"), "21": node("LoadImage", image=img),
         "2": node("MAGI2TextEncode", text=text, kind="prompt", ckpt_root="", image=["21", 0], vae=["10", 0], width=896, height=512, text_encoder_device="gpu (low RAM)"),
         "3": node("MAGI2TextEncode", text="", kind="default negative prompt", ckpt_root="", text_encoder_device="gpu (low RAM)"), "4": node("EmptyMAGI2Latent", width=896, height=512, batch_size=1),
         "5": node("MAGI2Guider", model=["1", 0], positive=["2", 0], negative=["3", 0], video_cfg=5.0, audio_cfg=7.0, cfg_rescale=0.0), "6": node("MAGI2Sigmas", steps=STEPS, shift=7.0), "7": node("MAGI2SamplerUniPC"), "8": node("RandomNoise", noise_seed=seed),
         "9": node("SamplerCustomAdvanced", noise=["8", 0], guider=["5", 0], sampler=["7", 0], sigmas=["6", 0], latent_image=["4", 0])}
    last, fps = ["9", 0], ["4", 1]
    if finish:
        a = json.load(open(os.environ.get("REF_GRAPH", W + "/ComfyUI/custom_nodes/comfyui-magi2-native/workflows/magi2_model_1080p_api.json")))["prompt"]
        # the pack's own finishing chain, renumbered, its first pass replaced by ours
        by = lambda c: [k for k, n in a.items() if n["class_type"] == c]
        ref = by("MAGI2RefinerLatent")[0]; samp = [k for k in by("SamplerCustomAdvanced") if a[k]["inputs"]["latent_image"][0] == ref][0]; same = {"MAGI2TextEncode:prompt": "2", "MAGI2TextEncode:default negative prompt": "3", "VAELoader": "10"}
        def take(k):
            n = a[k]; key = n["class_type"] + (":" + n["inputs"]["kind"] if "kind" in n["inputs"] else "")
            if key in same: return same[key]
            if n["class_type"] == "SamplerCustomAdvanced" and k != samp: return "9"
            if "f" + k not in g: g["f" + k] = 0; g["f" + k] = node(n["class_type"], **{i: ([take(v[0]), v[1]] if isinstance(v, list) else v) for i, v in n["inputs"].items()})
            return "f" + k
        last = [take(samp), 0]; fps = ["f" + ref, 1]
    g["11"] = node("VAEDecode", samples=last, vae=["10", 0]); g["13"] = node("CreateVideo", images=["11", 0], fps=fps); g["14"] = node("SaveVideo", video=["13", 0], filename_prefix=f"m/{name}_{'1080' if finish else '540'}", format="mp4", **{"format.codec": "auto"})
    return g
def texts(): g = {}; [g.update({(k if k in ("3", "10") else n + k): v for k, v in graph(n, False).items() if k in ("2", "3", "10", "21")}) for n in SHOTS]; [g[n + "2"]["inputs"].update(image=[n + "21", 0]) for n in SHOTS]; [g.update({f"p{k}": node("PreviewAny", source=[k, 0])}) for k in list(g) if k.endswith(("2", "3"))]; return g
def post(host, g):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(f"http://{host}/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"}), timeout=60))["prompt_id"]
    except urllib.error.HTTPError as e: raise SystemExit("REJECTED " + e.read().decode()[:1500])
def run(host, g):
    i = post(host, g)
    while True:
        time.sleep(3); h = json.load(urllib.request.urlopen(f"http://{host}/history/{i}", timeout=60)).get(i)
        if h and h["status"].get("status_str"): return h
if __name__ == "__main__":
    if sys.argv[1:] == ["graph"]: print(json.dumps({"texts": texts(), **{f"{n}_{f}": graph(n, f) for n in SHOTS for f in (False, True)}})); sys.exit()
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1:8188"; T0 = float(open(W + "/T0").read()); t = time.time()
    if TAKES: h = run(host, texts()); print("texts", h["status"]["status_str"], int(time.time() - t), "s", flush=True)   # read the prompts first, before the big model is loaded
    for name, fin in [(n, False) for n in TAKES] + [(n, True) for n in TAKES if FINISH]:
        n = f"{name}_{'1080' if fin else '540'}"; t = time.time()
        if name not in SHOTS: print(f"FAIL clips/{n}.mp4 is not a shot of magi.py", flush=True); continue
        if LIMIT - (t - T0) / 60 < NEED: print(f"FAIL clips/{n}.mp4 no time left", flush=True); continue
        h = run(host, graph(name, fin)); f = [x for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and str(x.get("filename", "")).endswith(".mp4")]
        if h["status"]["status_str"] == "success" and f: shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", f"{W}/clips/{n}.mp4"); print(f"OK clips/{n}.mp4 {int(time.time() - t)} s", flush=True)
        else: print(f"FAIL clips/{n}.mp4", str([m[1].get("exception_message") for m in h["status"]["messages"] if m[0] == "execution_error"])[:400], flush=True)
    print("ALLDONE", flush=True)
