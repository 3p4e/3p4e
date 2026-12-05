#!/usr/bin/env python3
"""Pilot: can a VLM judge pick the best keyframe? Blind (letters, shuffled), each shot judged twice with different orders per judge.
Compares the judges with the eye-review gold ranking and with the known hard defects.
usage: judge_kf.py <seed> <model> [<model> ...]   -> judge_<seed>.json + printed agreement"""
import json, base64, os, sys, io, random, time, urllib.request, itertools
from PIL import Image
K = os.environ["NVIDIA_API"]; SEED = sys.argv[1]; MODELS = sys.argv[2:]
T = json.load(open("tests.json")); CAND = ["base", "qwen", "flux3", "hidream", "ming"]
GOLD = {"7": {"sec_yacht_s1_h": ["ming", "qwen", "flux3", "hidream", "base"],          # hidream seed 7 put a person on deck ("no people")
              "sec_perfume_s1_h": ["hidream", "ming", "qwen", "base", "flux3"],       # flux3 bottle is not faceted
              "sec_evcharge_s2_h": ["hidream", "ming", "flux3", "qwen", "base"]}}      # base: badge + cartoon face
HARD = {"7": {("sec_evcharge_s2_h", "base"): "badge/emblem on the car", ("sec_yacht_s1_h", "hidream"): "a person on the deck"}}
RUBRIC = """You are the director of photography and the quality controller of a premium AI film studio. The images below are candidate
KEYFRAMES: the first frame of a 5-second commercial shot that a video model will animate. They were generated from this prompt:
"{p}"
Judge each candidate strictly (8+ only for work a luxury brand would approve as is). For each candidate give:
- adherence 1-10: every explicit requirement of the prompt; list each violated requirement (e.g. a logo, badge or lettering that the prompt
  excludes, people when the prompt says no people, a different object than described, wrong view or time of day);
- realism 1-10: reads as a real photograph (materials, scale, reflections, physics);
- defects: list visible AI artefacts (melted or duplicated parts, garbled text, warped geometry, cartoon look);
- craft 1-10: composition for 16:9, lighting, colour;
- animatable 1-10: will animate cleanly (clear subject, stable shapes, room for the camera move, no fine repeated detail that tends to morph);
- overall 1-10.
Then rank all candidates best to worst. Reply with JSON only:
{{"candidates": {{"A": {{"adherence": n, "violations": [], "realism": n, "defects": [], "craft": n, "animatable": n, "overall": n}}, ...}}, "ranking": ["A", ...]}}"""
def img(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((1024, 1024)); b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()}}
def ask(model, content):
    body = {"model": model, "messages": [{"role": "user", "content": content}], "max_tokens": 9000, "temperature": 0.2}
    if "nemotron" in model: body["chat_template_kwargs"] = {"enable_thinking": False}
    for a in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request("https://integrate.api.nvidia.com/v1/chat/completions", data=json.dumps(body).encode(),
                  headers={"Authorization": "Bearer " + K, "Content-Type": "application/json"}), timeout=300))
            c = r["choices"][0]["message"].get("content") or ""; c = c[c.find("{"): c.rfind("}") + 1]; return json.loads(c)
        except urllib.error.HTTPError as e: err = f"HTTP {e.code} {e.read().decode()[:120]}"
        except Exception as e: err = repr(e)[:160]
        time.sleep(15 * (a + 1))
    return {"error": err}
def tau(a, b):   # Kendall tau between two rankings of the same items
    pos = {x: i for i, x in enumerate(b)}; c = d = 0
    for x, y in itertools.combinations(a, 2):
        if pos[x] < pos[y]: c += 1
        else: d += 1
    return (c - d) / (c + d)
out = {}
for m in MODELS:
    for s in T["shots"]:
        for rep in range(2):
            order = CAND[:]; random.Random(f"{s['id']}{rep}").shuffle(order); L = dict(zip("ABCDE", order))
            content = [{"type": "text", "text": RUBRIC.format(p=s["kf_prompt"])}]
            for k, c in L.items():
                content += [{"type": "text", "text": f"Candidate {k}:"}, img(f"kf/{c}/{s['id']}.png" if c == "base" else f"kf/{c}/{s['id']}_{SEED}.png")]
            r = ask(m, content); key = f"{m}|{s['id']}|{rep}"
            if "error" in r or "ranking" not in r: out[key] = {"error": r.get("error", "no ranking")}; print(key, "ERROR", out[key]); continue
            rank = [L[x] for x in r["ranking"] if x in L]; rank += [c for c in CAND if c not in rank]
            viol = {L[k]: (v.get("violations") or []) + (v.get("defects") or []) for k, v in r["candidates"].items() if k in L}
            out[key] = {"rank": rank, "viol": viol, "scores": {L[k]: v.get("overall") for k, v in r["candidates"].items() if k in L}}
            t = tau(rank, GOLD[SEED][s["id"]])
            hard = {c: any(any(w in str(x).lower() for w in (["badge", "emblem", "logo", "letter"] if "badge" in why else ["person", "people", "human", "man", "woman"]))
                           for x in viol.get(c, [])) for (sh, c), why in HARD[SEED].items() if sh == s["id"]}
            print(f"{m.split('/')[1][:28]:28} {s['id']:18} rep{rep} tau={t:+.2f} rank={rank} hard_found={hard}", flush=True)
json.dump(out, open(f"judge_{SEED}.json", "w"), indent=1)
