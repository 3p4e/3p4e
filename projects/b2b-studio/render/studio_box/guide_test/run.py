#!/usr/bin/env python3
"""Six small tests in one rental (plan: docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md, section 12). ComfyUI must run on $PORT.
  run.py plan                 list every clip (works anywhere)
  run.py check                graphs against the running ComfyUI
  run.py pictures             start pictures for B (two views) and C (night), 3 seeds each -> $WORK/gt/pic/stop_<A|B|N>_<seed>.png. Look at them, then: run.py choose A=9502 B=9501 N=9503
  run.py clips [prefix ...]   A_... = how much detail does the guide need? | B_... = repair the picture or the text? | C_... = night from one repainted picture | D_... = style words. | S_ E_ = cut-out | F_ = night add-on. Finished clips are skipped
  run.py sheets               blind sheets (random codes) + key.json: judge first, open the key afterwards
Test A: same start picture, text and seeds; only the guide differs: full = detailed clay, blocky = plain car body, cabin and wheels, box = one box per thing, none = text only.
Test B: same junction, car and distance to the line. Two pictures (A diagonal, B from behind the line) x two texts (plain, exact) x four seeds. Pass = the whole car stands before the line in the last frame and the line is still there.
Test C: shot p03, same clay guide, night start picture x two texts (night = only says so, light = names each light and what it falls on) x three seeds. Pass = same drive and camera, night holds to the last frame, headlight beam moves with the car.
Test D: shot p03, same guide, picture and seeds; only the last sentence differs: ad = our style tail from the standard, section 2; camera = says how it was filmed. The owner judges blind which looks filmed.
Test E (only with loras/ltx-2.5-22b-ic-lora-alpha-gen-0.9.safetensors): cut a moving subject out, two seeds each: hair and glass (made here as S_hair, S_glass), car = our finished shot p03 with dust. Empty prompt. Pass = clean edges on checkerboard and with our logo behind, no holes, no flicker, right subject.
Test F (only with loras/ltx-2.5-22b-ic-lora-day-to-night-0.9.safetensors): finished daylight shot p03 to night, three seeds; same pass rule as C, compared with C. Prompt and strength follow the official card; the card uses 30 steps with guidance 3-4 on the full model, we use the fast distilled one, so a weak result is no verdict on the add-on."""
import json, os, random, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../exact_test")); import portal as T; R, n, W = T.R, T.n, T.W; IN, G = T.IN, f"{W}/gt"
STREET = {"A": "View across an empty city junction from the opposite corner. A dark red boxy off-road car with a roof rack comes toward us in its lane on the far side of the junction, with a white stop line painted on the asphalt in front of it. ",
          "B": "High view from the right pavement of an empty city street. A dark red boxy off-road car with a loaded roof rack stands in the right lane at the lower left, seen from above on its right side, its bonnet pointing up the street. Ahead of it a broad white stop line is painted across the lane, then an empty junction. "}
REAL = "Plain plaster and brick town houses with rows of windows, grey asphalt, pale stone pavements, white road markings, soft daylight. "
TEXT = {"plain": "The car drives forward slowly and stops at the white stop line. ",
        "exact": "The car rolls forward slowly, brakes early and comes to a complete standstill with its front bumper one metre before the white stop line. The painted line stays fully visible on the empty asphalt in front of the car. The car stays completely still until the final frame. "}
NIGHT = {"night": "It is night in the desert. ",
         "light": "Night in the desert. Cold blue moonlight from the upper left lies on the roof of the vehicle, on the sand ridges and on the mountain. The two round headlights of the vehicle throw a warm beam forward onto the sand and the stones ahead, and the beam moves with the vehicle. The teal bulbs light the violet stalks beside them and the dust behind the wheels glows softly in the moonlight. "}
STYLE = {"ad": "Photorealistic commercial cinematography, crisp detail, energetic pacing.",
         "camera": "Filmed from a second car that drives alongside, hand-held on a 50 mm lens; the operator corrects the framing slightly late, the focus settles on the front wheel, dust drifts between lens and vehicle."}
DUSK_TEXT = "A realistic nighttime outdoor scene. " + NIGHT["light"] + "Photorealistic moonlight, deep natural shadows. Only the lighting changes from day to night; identical composition, framing, camera movement and motion."
SOURCE = {"hair": "A woman in a dark green coat with long loose curly hair walks slowly past a plain pale plaster wall from left to right. Every step makes the curls swing, single strands stand out against the wall. Soft daylight from the window side. ",
          "glass": "A clear wine glass, half full of red wine, turns slowly on a small round stand in front of a plain grey studio wall. The wall is visible through the empty upper half of the glass. Soft light from the left makes one long highlight on the rim. "}
ALPHA, DUSK = "ltx-2.5-22b-ic-lora-alpha-gen-0.9.safetensors", "ltx-2.5-22b-ic-lora-day-to-night-0.9.safetensors"
TAIL = "The camera is locked off on a tripod. Photorealistic live-action film shot, natural light, real materials."


def street(view, text, seed):
    g = R.ltx("gear", seed, False); g["p"]["inputs"]["text"] = STREET[view] + REAL + TEXT[text] + TAIL; g["i0"]["inputs"]["image"] = f"stop_{view}.png"
    for k in ("i1", "j1", "a1"): del g[k]
    for x in g.values():
        for k, v in x["inputs"].items():
            if isinstance(v, list) and v[0] == "a1": x["inputs"][k] = ["a0", v[1]]
    return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix="gt/b", format="mp4", codec="h264")}


def guided(shot, guide, seed):
    g = T.clip(shot, seed, guide != "none")
    if guide != "none": g["gv"]["inputs"]["file"] = f"{shot}_{guide}.mp4"
    return g


def night(text, seed):                                              # the scene text without its daylight words
    g = guided("p03", "full", seed); t = T.SCENE["p03"].replace(" Hazy amber sky.", " Dark night sky."); g["i0"]["inputs"]["image"] = "stop_N.png"; g["p"]["inputs"]["text"] = NIGHT[text] + t + T.CAR + " The camera drives alongside at the same speed. Photorealistic live-action film shot, real materials."; return g


def styled(style, seed): g = guided("p03", "full", seed); g["p"]["inputs"]["text"] = T.SCENE["p03"] + T.CAR + " The camera drives alongside at the same speed. " + STYLE[style]; return g


def bare(seed, guide):                                              # our LTX graph without any start or end picture
    g = R.ltx("gear", seed, guide); to = {0: ["k", 0], 1: ["k", 1], 2: ["e", 0]}
    for k in ("i0", "j0", "a0", "i1", "j1", "a1"): del g[k]
    for x in g.values():
        for k, v in x["inputs"].items():
            if isinstance(v, list) and v[0] == "a1": x["inputs"][k] = to[v[1]]
    g["e"]["inputs"]["length"] = 73; return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix="gt/e", format="mp4", codec="h264")}


def source(what, seed): g = bare(seed, False); g["p"]["inputs"]["text"] = SOURCE[what] + TAIL; return g


def addon(lora, clip, text, seed):                                  # whole finished clip in, changed clip out; the add-on's own scale is read from its file
    g = bare(seed, True); g["l"]["inputs"]["lora_name"] = lora; g["gv"]["inputs"]["file"] = clip; g["a2"]["inputs"]["latent_downscale_factor"] = ["l", 1]; g["p"]["inputs"]["text"] = text
    if lora == ALPHA: g["q"]["inputs"]["text"] = " "
    return g


def have(lora): return os.path.exists(f"{W}/ComfyUI/models/loras/{lora}") or sys.argv[1] == "plan"


def picture(view, seed):
    if view == "N":
        g = T.edit("p03", seed, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "p03_first.png"; g["o"]["inputs"]["filename_prefix"] = "gt/pic"; g["p"]["inputs"]["prompt"] = "Turn this daylight photograph into the same place at night. " + NIGHT["light"] + "Keep the camera, the framing, the vehicle, the plants, the rocks and every position exactly as they are. A real night photograph with soft film grain."; return g
    g = T.edit("p03", seed, False, True, .95, 4.0); t = "Turn picture 1 into a real photograph. " + STREET[view] + REAL + "Trace picture 1 exactly: the same camera angle, car position, houses and road markings. A real 35 mm photograph with natural muted colours."
    g["i1"]["inputs"]["image"] = f"stop_{view}_layout.png"; g["p"]["inputs"]["prompt"] = t; g["o"]["inputs"]["filename_prefix"] = "gt/pic"; return g


def jobs():
    for k in range(3):                                             # one seed of everything first: a stopped run still gives a full comparison
        for s in ("p04", "p03"):
            for v in ("full", "blocky", "box", "none"): yield f"A_{s}_{v}_s{k + 1}", lambda s=s, v=v, k=k: guided(s, v, 9601 + k)
    for k in range(4):
        for v in "AB":
            for t in TEXT: yield f"B_{v}_{t}_s{k + 1}", lambda v=v, t=t, k=k: street(v, t, 9701 + k)


    for k in range(3):
        for t in NIGHT: yield f"C_{t}_s{k + 1}", lambda t=t, k=k: night(t, 9801 + k)
        for t in STYLE: yield f"D_{t}_s{k + 1}", lambda t=t, k=k: styled(t, 9601 + k)
    if have(ALPHA):
        for w in SOURCE: yield f"S_{w}", lambda w=w: source(w, 9901)
        for k in range(2):
            for w in ("hair", "glass", "car"): yield f"E_{w}_s{k + 1}", lambda w=w, k=k: addon(ALPHA, "p03_film.mp4" if w == "car" else f"S_{w}.mp4", "", 9911 + k)
    if have(DUSK):
        for k in range(3): yield f"F_addon_s{k + 1}", lambda k=k: addon(DUSK, "p03_film.mp4", DUSK_TEXT, 9801 + k)


def check():
    info = R.get("/object_info"); bad = []
    for name, g in (("guided", guided("p04", "box", 1)), ("free", guided("p04", "none", 1)), ("street", street("A", "plain", 1)), ("picture", picture("A", 1)), ("dark", picture("N", 1)), ("night", night("light", 1)), ("source", source("hair", 1)), *([("cutout", addon(ALPHA, "p03_film.mp4", "", 1))] if have(ALPHA) else []), *([("dusk", addon(DUSK, "p03_film.mp4", "x", 1))] if have(DUSK) else [])):
        for k, x in g.items():
            i = info.get(x["class_type"], {}).get("input")
            if i is None: bad.append((name, k, x["class_type"], "missing node")); continue
            req, opt = i.get("required", {}), i.get("optional", {}); bad += [(name, k, a, "unknown") for a in x["inputs"] if a not in req and a not in opt] + [(name, k, a, "not given") for a in req if a not in x["inputs"]]
            bad += [(name, k, a, "file missing", v) for a, v in x["inputs"].items() if a in ("unet_name", "vae_name", "clip_name", "lora_name") and v not in str(req.get(a))]
    print("PROBLEMS" if bad else "GRAPHS OK", *bad, sep="\n"); return not bad


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]; os.makedirs(f"{G}/pic", exist_ok=True) if c != "plan" else None; os.makedirs(f"{G}/out", exist_ok=True) if c != "plan" else None
    if c == "plan":
        L = list(jobs()); ok = True
        for i, m in L:                                             # every link must point to a node that exists
            g = m(); miss = [(k, v) for k, x in g.items() for v in x["inputs"].values() if isinstance(v, list) and v[0] not in g]; ok &= not miss; print(i, g["no"]["inputs"]["noise_seed"], g["e"]["inputs"]["length"], "guide" if "gv" in g else "-", len(g["p"]["inputs"]["text"].split()), "words", miss or "")
        print(len(L), "clips", "LINKS OK" if ok else "BROKEN LINKS"); sys.exit(not ok)
    if c == "check": sys.exit(not check())
    if c == "pictures":
        for s in (9501, 9502, 9503):
            for v in "ABN":
                dst = f"{G}/pic/stop_{v}_{s}.png"
                if v != "N": shutil.copy(f"{G}/stop_{v}_layout.png", f"{IN}/stop_{v}_layout.png")
                if not os.path.exists(dst): T.run(picture(v, s), dst, f"picture {v} {s}")
    if c == "choose":
        for x in a: v, s = x.split("="); shutil.copy(f"{G}/pic/stop_{v}_{s}.png", f"{IN}/stop_{v}.png"); print("chosen", v, s)
    if c == "clips":
        for i, m in jobs():
            dst = f"{G}/out/{i}.mp4"
            if (a and not i.startswith(tuple(a))) or os.path.exists(dst): continue
            T.run(m(), dst, i)
            if i.startswith("S_") and os.path.exists(dst): shutil.copy(dst, IN)                 # the cut-out needs it as input
        print("CLIPS_END", *a, flush=True)
    if c == "sheets":
        for i, _ in jobs():                                        # each cut-out on a checkerboard and with our logo behind the subject
            if not i.startswith("E_") or not os.path.exists(f"{G}/out/{i}.mp4"): continue
            w = i.split("_")[1]; src = f"{IN}/p03_film.mp4" if w == "car" else f"{G}/out/S_{w}.mp4"; os.makedirs(f"{G}/comp", exist_ok=True)
            for bg, inp in (("check", ["-f", "lavfi", "-i", "color=gray:s=1280x704:r=24,format=gray,geq=lum='if(mod(floor(X/32)+floor(Y/32),2),200,90)'"]), ("logo", ["-loop", "1", "-framerate", "24", "-i", f"{G}/logo.png"])):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", f"{G}/out/{i}.mp4", *inp, "-filter_complex", "[1:v]format=gray[m];[0:v]format=gbrp[s];[s][m]alphamerge[f];[2:v]format=gbrp[b];[b][f]overlay=shortest=1,format=yuv420p", "-an", "-crf", "16", f"{G}/comp/{i}_{bg}.mp4"], check=True)
        key = {}; D = f"{G}/sheets"; os.makedirs(D, exist_ok=True); rng = random.Random(); L = [i for i, _ in jobs() if os.path.exists(f"{G}/out/{i}.mp4")]
        for grp in ("A_p04", "A_p03", "B", "C", "D", "E", "F"):
            m = [i for i in L if i.startswith(grp)]; rng.shuffle(m)
            for k, i in enumerate(m):
                code = f"{grp}_{k + 1:02d}"; key[code] = i; last = 120 if grp == "B" else 72; f = "+".join(f"eq(n,{round(last * q / 3)})" for q in range(4))
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{G}/out/{i}.mp4", "-vf", f"select='{f}',scale=640:-2,tile=4x1", "-frames:v", "1", "-fps_mode", "passthrough", f"{D}/{code}.jpg"], check=True)
        json.dump(key, open(f"{G}/key.json", "w"), indent=1); print(len(key), "sheets")
