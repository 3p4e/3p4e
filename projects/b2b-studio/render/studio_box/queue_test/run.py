#!/usr/bin/env python3
"""Second queue: what the tutorials left open (plan: docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md, section 15). ComfyUI must run on $PORT.
  run.py plan            list every clip, check links, lengths and inputs (works anywhere; exit 1 on a fault)
  run.py check           every job against the running ComfyUI's own node list
  run.py pictures        start pictures: K0 = dragon at frame 0, two seeds. Look, then: run.py choose 0=8101 ; run.py pictures again makes 96, 192, 288 with the chosen K0 as look reference; choose those too
  run.py clips [prefix]  finished clips are skipped. S_ (sources) run first, others wait for them
  run.py sheets          blind sheets + key.json
K dragon: guided parts 0-96, 96-192, 192-288, each with its own first and last picture; KL = all 289 frames in one go; KA = cut-out of the parts.
T camera held by words: "the camera stands still", to compare with the four "tripod" clips of 26 Dec (same picture, text, seeds).
P push-in: zoom wording against a described walk. Z size: "gigantic" against size and weight tied to things in the picture. L look block with four headings against our style tail (text only).
F changing expression: plain or ordered thoughts x 121 or 193 frames. O effect before the subject. X blast: "it explodes" against a chain of causes. XW the same chain with Wan 2.2 (only when its files are there)."""
import json, os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "../exact_test"), os.path.join(H, "../guide_test")]
import importlib.util as U
_s = U.spec_from_file_location("gt", os.path.join(H, "../guide_test/run.py")); GT = U.module_from_spec(_s); _s.loader.exec_module(GT)
T, R, n, W = GT.T, GT.R, GT.n, GT.W; IN, G = T.IN, f"{W}/qt"
REAL = " Photorealistic live-action film shot, natural light, real materials."
STILL = "The camera stands still. Photorealistic live-action film shot, natural light, real materials."
# written from the 3D frames themselves (0, 96, 192, 288): red dragon, no river in view, the wall breaks at frame 172
PLACE = "Drone view of a medieval hilltop fortress of pale beige limestone: a long curved wall with battlements on the left, a round open stone tower in the foreground where the walls meet, a straight wall running back to the right. Grass and footpaths inside the walls, dense dark green trees on the right, a curved asphalt road below, a wide modern city of pale apartment blocks with some red roofs behind, a dark green mountain on the left under a clear pale blue sky. Morning sunlight. "
DRAGON = "A huge dark red dragon with black horns, black back spines, leathery bat wings and rough scales, its body longer than three houses, "
PART = {0: DRAGON + "flies in from the upper right with slow heavy wing beats, turns toward the camera and comes down over the walls. The drone sinks slowly forward. ",
        96: DRAGON + "comes toward the camera with wings spread wide, brakes in the air and lands with its claws on the rim of the round tower. The rim breaks under its weight and stones fall down the tower. Then its long tail swings down and smashes through the wall on the right; stone blocks tumble onto the grass and pale dust rises. ",
        192: DRAGON + "stands on the broken tower with wings half raised. The last stones roll to a stop on the grass and the pale dust drifts away. The dragon lifts its neck, turns its head slowly to the left and breathes heavily. "}
STAND = {0: "It flies small in the sky at the upper right, seen from the side.", 96: "It flies toward the camera above the grass inside the walls, wings spread wide.", 192: "It stands on the rim of the round tower with wings half raised; its tail lies across the broken wall on the right, stone blocks lie and fall on the grass.", 288: "It stands on the broken round tower with its neck raised and its head turned to the left; its tail lies on the broken wall on the right and rubble lies on the grass."}
WHOLE = DRAGON + "flies in from the upper right, comes down over the walls toward the camera with wings spread, brakes and lands with its claws on the rim of the round tower. The rim breaks and stones fall down the tower. Then its tail swings down and smashes through the wall on the right; blocks tumble onto the grass and pale dust rises. The dragon stays on the tower, lifts its neck and turns its head to the left. The drone sinks slowly forward. "
PUSH = {"zoom": "The camera zooms in on the stone ring. ", "walk": "One fixed 35 mm lens. The camera operator walks steadily forward toward the stone ring: the sand and the orange boulder in the foreground grow quickly and leave the picture at the edges, the ring grows slowly, the far mountain keeps its size. "}
SIZE = {"plain": "A gigantic whale made of grey stone floats slowly over a city street. ", "tied": "A whale made of grey stone floats slowly over a city street. Its body is as long as ten parked cars, its belly passes just above the roofs of the five-storey houses, its shadow covers both pavements and slides across the parked cars. Street lamps bend in the air it pushes aside, the tree tops shake, and people on the pavement are smaller than its eye. "}
LOOKS = {"tail": "Photorealistic commercial cinematography, crisp detail, energetic pacing.", "block": "Light: one low window on the left, the room behind stays dark. Colour: warm oak, deep green glass, neutral shadows. Lens and camera: 50 mm lens at table height, slow move to the right. Film: fine grain, soft highlights."}
CELLAR = "A winemaker in a dark blue apron draws red wine from an oak barrel into a glass and holds the glass up to the light in a stone cellar. "
FACE = "Close portrait of an invented woman of about fifty with short grey hair and a dark green jacket in a quiet workshop. "
FEEL = {"plain": "She reads a letter, first worried, then relieved and happy. ", "ordered": "Her eyes move along the lines of a letter below the picture. First her brow tightens and she stops breathing for a moment. Then she reads the same line again, slower. Her lips part, her brow opens, she breathes out and her shoulders sink. At last a small smile begins at the eyes and she looks up. "}
QUARRY = "Wide view of a pale limestone quarry with a high stepped rock face, dry ground in front, clear morning light. "
BLAST = {"plain": "The rock face explodes. ", "chain": "A row of small dust jets shoots out of the rock face from left to right. A moment later the whole front of the rock moves outward, breaks into blocks and slides down. The blocks hit the ground, the ground shakes, and only then a pale dust cloud rolls forward toward the camera. "}
SOURCE = {"S_face": FACE + "She sits still and looks down at a letter below the picture. Soft light from a window on the left. " + STILL, "S_quarry": QUARRY + "Nothing moves except thin haze. " + STILL}


def length(g, k): g["e"]["inputs"]["length"] = k; return g
def words(text, seed, frames=121): g = length(GT.bare(seed, False), frames); g["p"]["inputs"]["text"] = text; return g


def still(picture, text, seed, frames=121):                        # one start picture, no guide
    g = length(GT.street("B", "exact", seed), frames); g["i0"]["inputs"]["image"] = picture; g["p"]["inputs"]["text"] = text; return g


def dragon(a, b, seed):                                            # clay guide + first and last picture; for the long version also the pictures in between
    g = length(R.ltx("gear", seed, True), b - a + 1); long = b - a > 96; g["i0"]["inputs"]["image"] = f"kale_{a}.png"; g["i1"]["inputs"]["image"] = f"kale_{b}.png"
    g["gv"]["inputs"]["file"] = "kale_clay_all.mp4" if long else f"kale_clay_{a}.mp4"; g["p"]["inputs"]["text"] = PLACE + (WHOLE if long else PART[a]) + REAL.strip()
    if long:
        prev = "a0"
        for f in (96, 192):
            g[f"i{f}"] = n("LoadImage", image=f"kale_{f}.png"); g[f"j{f}"] = n("LTXVPreprocess", image=[f"i{f}", 0], img_compression=18)
            g[f"a{f}"] = n("LTXVAddGuide", positive=[prev, 0], negative=[prev, 1], vae=["v", 0], latent=[prev, 2], image=[f"j{f}", 0], frame_idx=f, strength=1.0); prev = f"a{f}"
        g["a1"]["inputs"].update(positive=[prev, 0], negative=[prev, 1], latent=[prev, 2])
    return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix="qt/k", format="mp4", codec="h264")}


def cut(clip, seed): return length(GT.addon(GT.ALPHA, clip, "", seed), 97)
def wan(seed): g = R.wan("gear", seed); g["p"]["inputs"]["text"] = QUARRY + BLAST["chain"] + STILL; g["gv"]["inputs"]["file"] = "quarry_wan.mp4"; g["mv"]["inputs"]["file"] = "quarry_mask.mp4"; return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix="qt/x", format="mp4", codec="h264")}


def picture(f, seed):                                              # coloured 3D frame -> photograph; later frames take their look from the chosen first one
    g = T.edit("p03", seed, False, True, .9, 4.0); g["i1"]["inputs"]["image"] = f"kale_{f}_layout.png"; g["o"]["inputs"]["filename_prefix"] = "qt/pic"
    t = "Turn picture 1 into a real photograph. " + PLACE + DRAGON.rstrip(", ") + ". " + STAND[f] + " Every flat surface becomes a natural one: weathered limestone blocks, real grass and trees, real buildings, leathery wing skin with veins, rough scales. Trace picture 1 exactly: the same camera angle, walls, tower, houses and the same pose, size and place of the dragon. A real drone photograph with natural muted colours."
    if f: g["i2"] = n("LoadImage", image="kale_0.png"); t += " Picture 2 is a photograph from the same film: take from it only the skin and colour of the dragon, the stone, the light and the haze."
    for k in ("p", "q"):
        if f and "image1" in g[k]["inputs"]: g[k]["inputs"]["image2"] = ["i2", 0]
    g["p"]["inputs"]["prompt"] = t; return g


def models(name): return os.path.exists(f"{W}/ComfyUI/models/{name}") or sys.argv[1] == "plan"


def jobs():                                                        # (id, job, files it needs in ComfyUI/input)
    for s in SOURCE: yield s, lambda s=s: words(SOURCE[s], 8001), []
    for k in range(2):                                             # most important first, one seed of everything before the second
        for a in (0, 96, 192): yield f"K_{a:03d}_s{k + 1}", lambda a=a, k=k: dragon(a, a + 96, 8201 + k), [f"kale_{a}.png", f"kale_{a + 96}.png", f"kale_clay_{a}.mp4"]
    if models(f"loras/{GT.ALPHA}"):
        for a in (0, 96, 192): yield f"KA_{a:03d}_s1", lambda a=a: cut(f"K_{a:03d}_s1.mp4", 8301), [f"K_{a:03d}_s1.mp4"]
    for k in range(3):
        if k < 2:
            for b in BLAST: yield f"X_{b}_s{k + 1}", lambda b=b, k=k: still("S_quarry.png", QUARRY + BLAST[b] + STILL, 8401 + k), ["S_quarry.png"]
            for t in FEEL:
                for fr in (121, 193): yield f"F_{t}{fr}_s{k + 1}", lambda t=t, fr=fr, k=k: still("S_face.png", FACE + FEEL[t] + STILL, 8501 + k, fr), ["S_face.png"]
        for z in SIZE: yield f"Z_{z}_s{k + 1}", lambda z=z, k=k: words(SIZE[z] + STILL, 8601 + k), []
        for p in PUSH: yield f"P_{p}_s{k + 1}", lambda p=p, k=k: still("p04_first.png", T.SCENE["p04"] + " " + PUSH[p] + REAL.strip(), 8701 + k), ["p04_first.png"]
        for l in LOOKS: yield f"L_{l}_s{k + 1}", lambda l=l, k=k: words((LOOKS[l] + " " + CELLAR) if l == "block" else CELLAR + LOOKS[l], 8801 + k), []
    for k in range(4): yield f"T_still_s{k + 1}", lambda k=k: still("stop_B.png", GT.STREET["B"] + GT.REAL + GT.TEXT["exact"] + STILL, 9701 + k), ["stop_B.png"]
    for k in range(2): yield f"O_shadow_s{k + 1}", lambda k=k: words("A quiet stone courtyard with a long wooden table and glasses of water in warm evening light. The water in the glasses begins to tremble. A huge winged shadow slides across the table and over the wall, napkins lift in the wind. The sky stays outside the picture. " + STILL, 8901 + k), []
    yield "KL_all_s1", lambda: dragon(0, 288, 8201), [f"kale_{f}.png" for f in (0, 96, 192, 288)] + ["kale_clay_all.mp4"]
    if models("diffusion_models/wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors"):
        for k in range(2): yield f"XW_chain_s{k + 1}", lambda k=k: wan(8401 + k), ["quarry_wan.mp4", "quarry_mask.mp4"]


def everything(): return [(i, m()) for i, m, _ in jobs()] + [(f"pic{f}", picture(f, 1)) for f in STAND]


def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def after(i, dst):                                                 # what later jobs need from a finished clip
    if i.startswith("K_"): shutil.copy(dst, IN)
    if not i.startswith("S_"): return
    ff("-i", dst, "-frames:v", "1", f"{IN}/{i}.png")
    if i == "S_quarry":                                            # Wan: frame 1 is given (mask black), the rest is free (grey picture, white mask), 81 frames at 16 per second
        ff("-loop", "1", "-framerate", "16", "-i", f"{IN}/{i}.png", "-f", "lavfi", "-i", "color=0x7f7f7f:s=1280x704:r=16", "-filter_complex", "[0:v][1:v]overlay=enable='gte(n,1)',format=yuv444p", "-frames:v", "81", "-crf", "4", f"{IN}/quarry_wan.mp4")
        ff("-f", "lavfi", "-i", "color=black:s=1280x704:r=16", "-f", "lavfi", "-i", "color=white:s=1280x704:r=16", "-filter_complex", "[0:v][1:v]overlay=enable='gte(n,1)',format=yuv444p", "-frames:v", "81", "-crf", "4", f"{IN}/quarry_mask.mp4")


def check():
    info = R.get("/object_info"); bad = []
    for name, g in everything():
        for k, x in g.items():
            i = info.get(x["class_type"], {}).get("input")
            if i is None: bad.append((name, k, x["class_type"], "missing node")); continue
            req, opt = i.get("required", {}), i.get("optional", {}); bad += [(name, k, a, "unknown") for a in x["inputs"] if a not in req and a not in opt] + [(name, k, a, "not given") for a in req if a not in x["inputs"]]
            for a, v in x["inputs"].items():
                want = (req.get(a) or opt.get(a) or ["?"])[0]
                if isinstance(v, list):
                    o = info[g[v[0]]["class_type"]]["output"]
                    if v[1] >= len(o): bad.append((name, k, a, "no such output"))
                    elif isinstance(want, str) and want not in ("*", o[v[1]]) and o[v[1]] not in want.split(",") and o[v[1]] != "*": bad.append((name, k, a, f"{o[v[1]]} into {want}"))
                elif a in ("unet_name", "vae_name", "clip_name", "lora_name") and v not in str(req.get(a)): bad.append((name, k, a, "file missing", v))
    print("PROBLEMS" if bad else "GRAPHS OK", *bad, sep="\n"); return not bad


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c != "plan": os.makedirs(f"{G}/pic", exist_ok=True); os.makedirs(f"{G}/out", exist_ok=True)
    if c == "plan":
        bad = 0; L = list(jobs()); ids = [i for i, _, _ in L]; frames = 0
        for i, m, need in L:
            g = m(); miss = [v[0] for x in g.values() for v in x["inputs"].values() if isinstance(v, list) and v[0] not in g]; k = g["e"]["inputs"]["length"] if "e" in g else g["w"]["inputs"]["length"]; text = g["p"]["inputs"]["text"]; t = len(text.split()); frames += k
            used = {v for x in g.values() for v in x["inputs"].values() if isinstance(v, str) and v.endswith((".png", ".mp4"))}
            f = [*(["links " + str(miss)] if miss else []), *(["length"] if "e" in g and k % 8 != 1 else []), *(["over 200 words"] if t > 200 else []), *(["inputs differ: " + str(used ^ set(need))] if used != set(need) else [])]
            bad += len(f); print(i, k, "frames", "guide" if "gv" in g else "-", t, "words", *f)
        if len(set(ids)) != len(ids): bad += 1; print("double id")
        print(len(L), "clips", frames, "frames", "ALL OK" if not bad else f"{bad} FAULTS"); sys.exit(bool(bad))
    if c == "check": sys.exit(not check())
    if c == "pictures":
        for f in (STAND if os.path.exists(f"{IN}/kale_0.png") else [0]):
            shutil.copy(f"{G}/kale_{f}_layout.png", IN)
            for s in (8101, 8102):
                dst = f"{G}/pic/kale_{f}_{s}.png"
                if not os.path.exists(dst): T.run(picture(f, s), dst, f"picture {f} {s}")
    if c == "choose":
        for x in a: f, s = x.split("="); shutil.copy(f"{G}/pic/kale_{f}_{s}.png", f"{IN}/kale_{f}.png"); print("chosen", f, s)
    if c == "clips":
        for i, m, need in jobs():
            dst = f"{G}/out/{i}.mp4"
            if (a and not i.startswith(tuple(a))) or os.path.exists(dst): continue
            gone = [x for x in need if not os.path.exists(f"{IN}/{x}")]
            if gone: print("SKIPPED", i, "needs", *gone, flush=True); continue
            T.run(m(), dst, i)
            if os.path.exists(dst): after(i, dst)
        print("CLIPS_END", *a, flush=True)
    if c == "sheets":
        for i in [x[:-4] for x in sorted(os.listdir(f"{G}/out")) if x.startswith("KA_")]:      # cut-out dragon on a checkerboard
            os.makedirs(f"{G}/comp", exist_ok=True)
            ff("-i", f"{G}/out/K_{i[3:]}.mp4", "-i", f"{G}/out/{i}.mp4", "-f", "lavfi", "-i", "color=gray:s=1280x704:r=24,format=gray,geq=lum='if(mod(floor(X/32)+floor(Y/32),2),200,90)'", "-filter_complex", "[1:v]format=gray[m];[0:v]format=gbrp[s];[s][m]alphamerge[f];[2:v]format=gbrp[b];[b][f]overlay=shortest=1,format=yuv420p", "-an", "-crf", "16", f"{G}/comp/{i}_check.mp4")
        key = {}; D = f"{G}/sheets"; os.makedirs(D, exist_ok=True); rng = random.Random(); L = [i for i, _, _ in jobs() if os.path.exists(f"{G}/out/{i}.mp4")]
        for grp in ("X", "F", "Z", "P", "L", "T", "O", "K"):
            m = [i for i in L if i.split("_")[0].rstrip("ALW") == grp or i.split("_")[0] == grp]; rng.shuffle(m)
            for k, i in enumerate(m):
                code = f"{grp}_{k + 1:02d}"; key[code] = i; cnt = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f"{G}/out/{i}.mp4"], capture_output=True, text=True).stdout.strip().strip(",")) - 1; f = "+".join(f"eq(n,{round(cnt * q / 5)})" for q in range(6))
                ff("-i", f"{G}/out/{i}.mp4", "-vf", f"select='{f}',scale=640:-2,tile=3x2", "-frames:v", "1", "-fps_mode", "passthrough", f"{D}/{code}.jpg")
        json.dump(key, open(f"{G}/key.json", "w"), indent=1); print(len(key), "sheets")
