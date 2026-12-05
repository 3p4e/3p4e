#!/usr/bin/env python3
"""Video QA of every deployed film (owner, 5 Dec 2026): slop/defect detection frame by frame + a professional cinematography critique,
with the NVIDIA NIM vision model nvidia/nemotron-3.5-super-vl-120b-a12b (largest vision model on our NIM account; takes video AND image
input) and nvidia/nemotron-3-nano-omni-30b-a3b-reasoning as the second opinion. Plan and rules: docs/PLAN_video_QA_2026-12-05.md.
Runs on the Mumbai host (the films are there). Work dir /opt/bd_work/vqa. Resumable: one result file per video in res/.

  vqa.py meta  <repo subset dir>          # inventory (inventory.json) -> meta.json: title, sector, description, shots + prompts
  vqa.py run   [--only id,id] [--limit N] [--workers W]   # passes A-E per video -> res/<vid>.json
  vqa.py report                           # -> report.json + report.html (+ evidence frames) + slop list

Passes per video:
  A tech   every frame (ffmpeg signalstats at 320 px): freezes, flicker spikes, black frames, duration/size/fps
  B shot   every shot sent as a video clip (640 px) with the film context and the shot's own keyframe + motion prompts
  C frames every frame at 2 fps, 6 consecutive frames per request (640 px), neighbouring frames compared
  D verify every reported defect of severity >= 2: 3 full-size frames around it, judged again with thinking by both models
  E critique one mid frame per shot + all facts above -> cinematography scores, verdict, concrete fixes
"""
import os, sys, re, json, time, base64, glob, subprocess, threading, hashlib, statistics, html, random
from concurrent.futures import ThreadPoolExecutor, as_completed

W = "/opt/bd_work/vqa"; INV = "/opt/bd_work/vqa_inventory.json"; HUNT = "/opt/stacks/offer/data/hunt_films.json"
PITCH = "/opt/stacks/ai-studio-pitch/site"; SITE = "/opt/stacks/bigdogma-site/site"
URL = "https://integrate.api.nvidia.com/v1/chat/completions"
M1 = "nvidia/nemotron-3.5-super-vl-120b-a12b"; M2 = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
RPM = int(os.environ.get("VQA_RPM", "36"))


def key():
    for l in open("/opt/stacks/offer/.env"):
        if l.startswith("NVIDIA_API_KEY="): return l.split("=", 1)[1].strip().strip('"')


KEY = None


# ---------------------------------------------------------------- media helpers
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration,bit_rate",
                        "-of", "json", p], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}"); s = (d.get("streams") or [{}])[0]; f = d.get("format", {})
    n, dd = (s.get("r_frame_rate") or "24/1").split("/")
    return {"w": s.get("width"), "h": s.get("height"), "fps": round(float(n) / float(dd or 1), 3), "dur": round(float(f.get("duration") or 0), 3),
            "kbps": int(float(f.get("bit_rate") or 0) / 1000)}


def frame(p, t, w=640, q=4):
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", p, "-frames:v", "1", "-vf", f"scale={w}:-2", "-q:v", str(q),
                           "-f", "image2", "-c:v", "mjpeg", "-"], capture_output=True).stdout


def clip(p, s, d, w=640):
    out = f"/dev/shm/vqa_{os.getpid()}_{threading.get_ident()}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-t", f"{d:.3f}", "-i", p, "-an", "-vf", f"scale={w}:-2", "-c:v", "libx264",
                    "-crf", "27", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out])
    b = open(out, "rb").read(); os.remove(out); return b


def b64(b): return base64.b64encode(b).decode()


# ---------------------------------------------------------------- NIM client with a shared rate limit
_lock = threading.Lock(); _times = []


def _slot():
    while True:
        with _lock:
            now = time.time()
            while _times and now - _times[0] > 60: _times.pop(0)
            if len(_times) < RPM: _times.append(now); return
        time.sleep(0.5)


def ask(content, model=M1, think=True, max_tokens=7000, tries=5):
    import urllib.request, urllib.error
    body = {"model": model, "temperature": 0.0, "max_tokens": max_tokens, "messages": [{"role": "user", "content": content}]}
    if not think: body["chat_template_kwargs"] = {"enable_thinking": False}
    data = json.dumps(body).encode(); last = ""
    for i in range(tries):
        _slot()
        req = urllib.request.Request(URL, data=data, headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "Accept": "application/json"})
        try:
            r = json.loads(urllib.request.urlopen(req, timeout=300).read()); txt = r["choices"][0]["message"].get("content") or ""
            return re.sub(r"(?s)<think>.*?</think>", "", txt).strip()
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code} {e.read()[:160]!r}"
            if e.code == 429:
                with open(f"{W}/http429.log", "a") as fh: fh.write(time.strftime("%H:%M:%S") + "\n")
            if e.code in (400, 401, 403, 404, 413): break
        except Exception as e: last = str(e)[:160]
        time.sleep(min(90, 8 * 2 ** i) + random.random() * 3)
    raise RuntimeError(last)


def jparse(txt):
    """Last JSON object in a model answer (models sometimes wrap it in prose or ```json fences)."""
    t = re.sub(r"```(?:json)?", "", txt or "")
    for m in sorted(re.finditer(r"\{", t), key=lambda m: m.start()):
        depth = 0
        for j in range(m.start(), len(t)):
            depth += t[j] == "{"; depth -= t[j] == "}"
            if depth == 0:
                try: return json.loads(t[m.start():j + 1])
                except ValueError: break
    return None


# ---------------------------------------------------------------- prompts
TAXO = """Defect types (use these names): anatomy (hands, fingers, limbs, bodies: extra, missing, fused, bent the wrong way), face (distorted or melting
faces, wrong eyes or teeth, faces appearing on objects, animals or machines), morph (a person, animal or object changes shape, identity, colour, size or
count from one frame to the next inside one shot, melts or merges into something else), object (things appear or vanish without cause, pass through
each other, float without support), physics (liquid, smoke, fire, cloth, hair or gravity behaving impossibly), geometry (straight lines, walls,
furniture, vehicles or architecture that bend, wobble or have impossible structure), text (garbled, nonsense or changing letters, logos or numbers),
duplicate (repeated people, objects or body parts that should be one), product (the product itself is deformed, inconsistent or unlike what the
prompt describes: critical for a brand film), texture (boiling, crawling or swimming surfaces, flicker inside the image), intent (the shot clearly
does not show what the prompt asks for), other.
NOT defects: motion blur, depth of field, film grain, compression, lens flare, stylised lighting or colour grading, deliberate crossfades between two
shots (both images faint and overlapping), camera moves, reflections, out-of-focus background detail, ordinary splashes, deliberate slow motion,
timelapse effects that the prompt asks for, the studio's own closing title card (clean text and logo on a dark background, animated in or out). Also NOT defects: the small "AI-generated" label in a corner of the frame (a legal disclosure we add on purpose), a hard cut or
dissolve to the next shot (the scene changing completely in one frame is the edit), and surreal or impossible imagery that the shot's prompt
deliberately asks for (for example an ocean inside a whisky glass, a product forming out of light): judge it against the prompt.
Severity: 3 = obvious at normal viewing on a phone, ruins the film's credibility; 2 = noticeable to an attentive viewer or on a big screen;
1 = subtle, only when pausing on the frame."""


def ctx(m):
    s = f'Film: "{m.get("title") or m["id"]}"'
    if m.get("sector"): s += f' (sector: {m["sector"]})'
    if m.get("desc"): s += f'. About the film: {m["desc"][:600]}'
    return s


def shot_prompt(m, k, n, s, e, intent, asp):
    return (f"You are the senior VFX supervisor and quality controller of a premium AI film studio. Watch this {e - s:.1f}-second clip FRAME BY FRAME. "
            f"It is shot {k} of {n} ({s:.1f}-{e:.1f} s) of an AI-generated {asp} film. {ctx(m)}.\n"
            f"What this shot is SUPPOSED to show (our own generation prompts): {intent or '(no prompt on file; judge from the film context)'}\n\n"
            f"List every visible AI-generation defect in this clip.\n{TAXO}\n"
            "t = seconds from the start of THIS clip. Be precise and honest: list only defects you can actually see; an empty list is fine.\n"
            "Also rate this shot: realism 1-10 (10 = indistinguishable from a real camera), intent_match 1-10 (does it show what the prompt asks).\n"
            'Reply with JSON only: {"defects": [{"t": 1.2, "sev": 2, "type": "anatomy", "what": "short description", "where": "where in the frame", '
            '"conf": 0.8}], "realism": 7, "intent_match": 8, "summary": "one sentence about the shot"}')


def frames_prompt(m, ts, intents):
    return (f"These {len(ts)} images are consecutive frames of an AI-generated film, at {', '.join(f'{t:.2f}' for t in ts)} seconds. {ctx(m)}.\n"
            f"Intended content around these times: {intents or '(not on file)'}\n"
            "Inspect every frame closely and compare each frame with its neighbours (objects, hands, faces, products and lines must stay consistent "
            f"within a shot; a cut or crossfade to a new shot is normal).\n{TAXO}\n"
            "t = the time of the frame where the defect is clearest. List only defects you can actually see; an empty list is fine.\n"
            'Reply with JSON only: {"defects": [{"t": 3.33, "sev": 2, "type": "morph", "what": "short description", "where": "where in the frame", "conf": 0.8}]}')


def verify_prompt(m, d):
    k = d.get("shot") or 0; intent = m["shots"][k - 1][:600] if 0 < k <= len(m["shots"]) else "(not on file)"
    return (f"Quality check of an AI-generated film. {ctx(m)}.\nWhat this shot is SUPPOSED to show (our generation prompt): {intent}\n"
            f"Not defects: the small 'AI-generated' label in a corner (legal disclosure, on purpose); a cut or dissolve to another shot; surreal imagery "
            f"the prompt asks for.\nA first reviewer reported this defect at {d['t']:.2f} s: \"{d.get('what', '')}\" "
            f"(type {d.get('type')}, location: {d.get('where', '?')}). The three images are full-size frames at {d['t'] - 0.25:.2f}, {d['t']:.2f} and "
            f"{d['t'] + 0.25:.2f} s.\nIs this a REAL AI-generation defect clearly visible in these frames? Normal motion blur, depth of field, grain, "
            "crossfades between shots, lighting style and camera moves are NOT defects. Be strict: when unsure, answer false.\n"
            'Reply with JSON only: {"real": true, "conf": 0.0-1.0, "sev": 1-3, "what": "what you see, one sentence"}')


def critique_prompt(m, facts):
    return ("You are a senior cinematographer and creative director reviewing a film made by an AI film studio that sells premium commercial "
            f"films to companies. The images are one frame from the middle of every shot, in order. {ctx(m)}.\nFacts from our measurements and "
            f"defect review:\n{facts}\n\nGive a professional, honest critique as a cinematographer would: composition and framing, lighting, camera "
            "movement and lens choice, colour grade, continuity between shots, editing rhythm, clarity of the subject/product/brand, storytelling and "
            "emotion, realism, and whether it feels premium or like cheap AI 'slop'. Scores 1-10 (be demanding: 8+ only for work a top agency would "
            "ship). verdict: premium | good | needs_work | slop.\nReply with JSON only: {\"scores\": {\"composition\": n, \"lighting\": n, \"camera\": n, "
            "\"colour\": n, \"continuity\": n, \"editing\": n, \"subject_clarity\": n, \"storytelling\": n, \"realism\": n, \"premium\": n}, \"overall\": n, "
            "\"verdict\": \"good\", \"strengths\": [\"...\"], \"weaknesses\": [\"...\"], \"fixes\": [\"concrete action, e.g. drop shot 3, regrade warmer, "
            "re-render shot 2 with a locked-off camera\"], \"best_shot\": k, \"weakest_shot\": k}")


# ---------------------------------------------------------------- meta
def cmd_meta(src):
    inv = json.load(open(INV)); hunt = json.load(open(HUNT)) if os.path.exists(HUNT) else {}
    plans = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{src}/catfilms/plan/*.json")}
    regen = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{src}/catfilms/plan_regen/*.json")}
    # titles/lines of pitch films from the pages themselves (data-t + .tx span), and which page shows each file
    T, PAGES = {}, {}
    for f in glob.glob(f"{PITCH}/*/index.html"):
        tok = f.split("/")[-2]; h = open(f, encoding="utf-8", errors="ignore").read()
        for mm in re.finditer(r'data-play="([^"/?]+?)\.mp4"[^>]*?data-t="([^"]*)".*?<span class="tx"><b>[^<]*</b>(?:<span>([^<]*)</span>)?', h, re.S):
            T.setdefault(mm.group(1), (html.unescape(mm.group(2)), html.unescape(mm.group(3) or "")))
        for mm in re.finditer(r'(?:src|data-play|data-v)="([^"/?]+?)\.mp4', h): PAGES.setdefault(mm.group(1), set()).add(tok)
    def sc_shots(k, asp):
        jp = f"{src}/showcase/films/{k}/jobs.json"
        if not os.path.exists(jp): return []
        J = json.load(open(jp)); kp = f"{src}/showcase/films/{k}/keyframes/kf_prompts.json"
        KF = {x["file"].rsplit(".", 1)[0]: x.get("prompt", "") for x in json.load(open(kp)).get("keyframes", [])} if os.path.exists(kp) else {}
        out = {}
        for j in J.get("jobs", []):
            mm = re.match(r".*_s(\d+)_([hv])(_c\d+)?$", j.get("id", ""))
            if mm and mm.group(2) == asp and int(mm.group(1)) not in out:
                i = int(mm.group(1)); out[i] = ("Keyframe: " + KF.get(f"{k}_s{i}_{asp}", "")[:500] + " | Motion: " + j.get("prompt", "")[:400]).strip()
        return [out[i] for i in sorted(out)]
    meta = {}
    for v in inv:
        p = v["path"]; vid = hashlib.sha1(p.encode()).hexdigest()[:12]; pr = probe(p)
        asp = "v" if (pr["h"] or 0) > (pr["w"] or 1) else "h"
        m = {"vid": vid, "path": p, "probe": pr, "aspect": "9:16" if asp == "v" else "16:9", "site": v["site"], "pitch_names": v["names"],
             "n_pages": v["pitch"], "title": "", "sector": "", "desc": "", "shots": [], "kind": ""}
        if v["site"]:
            fid = v["site"][0]; m["id"] = fid; m["kind"] = "studio"; e = hunt.get(fid, {})
            m["title"] = e.get("title") or fid; m["desc"] = e.get("desc", "")
            mm = re.match(r"^cf_(.+)_(\d+)_([a-z]+)$", fid)
            F = None
            if fid in regen: F = regen[fid]
            elif mm and mm.group(1) in plans:
                F = next((x for x in plans[mm.group(1)]["films"] if x.get("id") == fid), None)
            if mm and mm.group(1) in plans: m["sector"] = plans[mm.group(1)].get("en", mm.group(1))
            if F and F.get("shots"):
                m["shots"] = ["Keyframe: " + s.get("kf", "")[:500] + " | Motion: " + s.get("motion", "")[:400] for s in F["shots"]]
                m["title"] = F.get("title_en") or m["title"]; m["desc"] = F.get("desc_en") or m["desc"]
            else:
                k = fid[4:] if fid.startswith(("con_", "sec_")) and not os.path.isdir(f"{src}/showcase/films/{fid}") else fid
                m["shots"] = sc_shots(k, asp) or [s[2] for s in e.get("shots", [])]
            if fid.startswith("sec_"): m["sector"] = fid[4:]
        else:
            n = v["names"][0]; m["id"] = n; base = re.sub(r"_9x16$", "", n); k = re.sub(r"_film$", "", base)
            m["kind"] = "pitch_excerpt" if n in ("hero", "shot", "how") else "pitch"
            t = T.get(base) or T.get(n) or ("", ""); m["title"] = t[0] or k; m["desc"] = t[1]
            m["shots"] = sc_shots(k, asp) or sc_shots(k.replace("sec_", "sec_"), asp)
            if k.startswith("sec_"): m["sector"] = k[4:]
            if m["kind"] == "pitch_excerpt":
                m["desc"] = f"A short {n} clip on a company pitch page (an excerpt of one of the page's films)."
        m["pages"] = sorted(PAGES.get(re.sub(r"\.mp4$", "", os.path.basename(p)), set()))[:5]
        meta[vid] = m
    json.dump(meta, open(f"{W}/meta.json", "w"), ensure_ascii=False, indent=0)
    print("videos", len(meta), "with prompts", sum(1 for m in meta.values() if m["shots"]), "studio", sum(1 for m in meta.values() if m["kind"] == "studio"),
          "pitch", sum(1 for m in meta.values() if m["kind"] == "pitch"), "excerpts", sum(1 for m in meta.values() if m["kind"] == "pitch_excerpt"))


# ---------------------------------------------------------------- passes
_SEG = {}


def detect_cuts(p, fps):
    """Shot changes (hard cuts and dissolves) from 64x36 grey frames: a dissolve shows as a peak of |f[i+h] - f[i-h]| (h = 0.25 s) well
    above its +-2.5 s neighbourhood. Returns transition centres in seconds."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=64:36,format=gray", "-an", "-f", "rawvideo", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 36 * 64).astype(np.float32)
    if len(F) < 20: return []
    h = max(2, round(0.25 * fps)); n = len(F)
    d = np.zeros(n); d[h:n - h] = np.abs(F[2 * h:] - F[:n - 2 * h]).mean(1)
    e = np.zeros(n); e[1:] = np.abs(F[1:] - F[:-1]).mean(1)
    W = round(2.5 * fps); cuts = []
    for i in range(h, n - h):
        lo, hi = max(0, i - W), min(n, i + W); base = np.median(d[lo:hi]) + 1e-3
        win = d[max(0, i - round(fps)):min(n, i + round(fps))]
        if (d[i] > max(6, 2.2 * base) and d[i] >= win.max()) or e[i] > max(25, 8 * (np.median(e[lo:hi]) + 1e-3)):
            t = i / fps
            if not cuts or t - cuts[-1] > 1.5: cuts.append(round(t, 2))
    return cuts


def segments(m):
    """Shots of a film: [{k, s, e, core: (s, e) without crossfades, xf: [(a, b) crossfade windows], end: bool}].
    Our cut is 5 s clips joined with 0.5 s (16:9) or 0.04 s (9:16) crossfades + the end card: the plan grid is used when it fits the
    duration; otherwise the shot changes are detected in the picture."""
    if m["vid"] in _SEG: return _SEG[m["vid"]]
    d = m["probe"]["dur"]; n = len(m["shots"]); x = 0.04 if m["aspect"] == "9:16" else 0.5; S = []
    if n and abs((5 - x) * n + x - d) < 6:
        b = [[round(i * (5 - x), 2), round(min(d, i * (5 - x) + 5), 2)] for i in range(n)]
        if d - b[-1][1] > 1.0: b.append([b[-1][1], round(d, 2)])
        for k, (s, e) in enumerate(b, 1):
            S.append({"k": k, "s": s, "e": e, "core": (round(s + (x if k > 1 else 0), 2), round(e - (x if k < len(b) else 0), 2)),
                      "end": k > n})
    else:
        cuts = [c for c in detect_cuts(m["path"], m["probe"]["fps"] or 24) if 0.8 < c < d - 0.8]
        edges = [0.0] + cuts + [round(d, 2)]
        for k in range(len(edges) - 1):
            s, e = edges[k], edges[k + 1]
            S.append({"k": k + 1, "s": s, "e": e, "core": (round(s + (0.3 if k else 0), 2), round(e - (0.3 if k < len(edges) - 2 else 0), 2)), "end": False})
        if len(S) > 1 and m["kind"] != "pitch_excerpt" and S[-1]["e"] - S[-1]["s"] <= 3.5: S[-1]["end"] = True
    _SEG[m["vid"]] = S
    return S


def shot_bounds(m): return [[g["s"], g["e"]] for g in segments(m)]


_CUTS = {}


def cuts(m):
    """Shot changes detected in the picture, for every film (the plan grid can be off, e.g. 9:16 cuts with other shot lengths)."""
    if m["vid"] not in _CUTS: _CUTS[m["vid"]] = detect_cuts(m["path"], m["probe"]["fps"] or 24)
    return _CUTS[m["vid"]]


def in_xfade(m, t, pad=0.12):
    """True when t falls in a crossfade or cut between two shots (overlapping or changing images there are the edit, not a defect)."""
    S = segments(m)
    for a, b in zip(S, S[1:]):
        if a["core"][1] - pad <= t <= b["core"][0] + pad: return True
    return any(abs(t - c) <= 0.4 for c in cuts(m))


def in_end(m, t): return any(g["end"] and g["s"] - 0.1 <= t for g in segments(m))


def shotlist(m):
    return " ".join(f"[{i + 1}] {s[:220]}" for i, s in enumerate(m["shots"][:14])) or "(not on file)"


def pass_tech(m):
    p = m["path"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=320:-2,signalstats,metadata=print:file=-", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    T, Y, D = [], [], []; t = None
    for l in r.stdout.splitlines():
        mm = re.search(r"pts_time:([\d.]+)", l)
        if mm: t = float(mm.group(1)); T.append(t); Y.append(None); D.append(None); continue
        mm = re.search(r"lavfi\.signalstats\.(YAVG|YDIF)=([\d.]+)", l)
        if mm and T:
            if mm.group(1) == "YAVG": Y[-1] = float(mm.group(2))
            else: D[-1] = float(mm.group(2))
    dur = m["probe"]["dur"]; notes = []
    dd = [x for x in D[1:] if x is not None]; med = statistics.median(dd) if dd else 0
    bounds = [b[0] for b in shot_bounds(m)]
    near = lambda t: any(abs(t - b) < 0.7 for b in bounds)
    run = 0
    for i, (t, y, d) in enumerate(zip(T, Y, D)):
        if i and d is not None and d < 0.08 and t < dur - 3.5: run += 1
        else:
            if run >= 12: notes.append({"t": round(T[i - run], 2), "type": "freeze", "what": f"{run} identical frames ({run / m['probe']['fps']:.1f} s)"})
            run = 0
        if i and d is not None and med > 0 and d > max(12, 7 * med) and not near(t):
            notes.append({"t": round(t, 2), "type": "flicker", "what": f"luma jump {d:.0f} (median {med:.1f}) inside a shot"})
        if y is not None and y < 14 and 0.5 < t < dur - 2.5:
            notes.append({"t": round(t, 2), "type": "black", "what": "black frame"})
    merged = []
    for n_ in notes:
        if merged and merged[-1]["type"] == n_["type"] and n_["t"] - merged[-1]["t"] < 1: continue
        merged.append(n_)
    return {"frames": len(T), "ydif_median": round(med, 2), "issues": merged[:40]}


def pass_shots(m):
    p = m["path"]; S = segments(m); n = len(S); out = []
    asp = "vertical 9:16" if m["aspect"] == "9:16" else "horizontal 16:9"
    for g in S:
        k = g["k"]; cs, ce = g["core"]
        if g["end"] or ce - cs < 0.6: out.append({"k": k, "s": g["s"], "e": g["e"], "skipped": "end card" if g["end"] else "too short"}); continue
        intent = m["shots"][k - 1] if k - 1 < len(m["shots"]) else ""
        try:
            txt = ask([{"type": "text", "text": shot_prompt(m, k, n, cs, ce, intent, asp) + "\nThe whole film's shots in order (prompts): " + shotlist(m)},
                       {"type": "video_url", "video_url": {"url": "data:video/mp4;base64," + b64(clip(p, cs, ce - cs))}}])
            j = jparse(txt)
            if j is None or "defects" not in j:   # the reasoning used up the answer budget: ask again without thinking
                txt = ask([{"type": "text", "text": shot_prompt(m, k, n, cs, ce, intent, asp)},
                           {"type": "video_url", "video_url": {"url": "data:video/mp4;base64," + b64(clip(p, cs, ce - cs))}}], think=False, max_tokens=3000)
                j = jparse(txt) or {"error": "no JSON", "raw": (txt or "")[-300:]}
        except Exception as x: j = {"error": str(x)}
        for d in j.get("defects") or []:
            try: d["t"] = round(cs + float(d.get("t") or 0), 2)
            except (TypeError, ValueError): d["t"] = cs
            d["shot"] = k; d["src"] = "shot"
        out.append({"k": k, "s": g["s"], "e": g["e"], "core": [cs, ce], "intent": intent[:300], **j})
    return out


def pass_frames(m, fps=2, per=6):
    p = m["path"]; d = m["probe"]["dur"]; S = segments(m)
    ts = [round(i / fps + 0.1, 2) for i in range(int(d * fps)) if i / fps + 0.1 < d - 0.05]
    ts = [t for t in ts if not in_end(m, t)]
    xfs = [f"{a['core'][1]:.2f}-{b['core'][0]:.2f} s" for a, b in zip(S, S[1:]) if b["core"][0] - a["core"][1] > 0.05]
    out = []
    for i in range(0, len(ts), per):
        g = ts[i:i + per]
        ks = sorted({x["k"] for t in g for x in S if x["s"] <= t < x["e"]})
        intents = " / ".join(f"shot {k}: {m['shots'][k - 1][:260]}" for k in ks if k - 1 < len(m["shots"]))
        note = (" Crossfades between shots (two images deliberately overlapping, NOT a defect) at: " + ", ".join(xfs) + ".") if xfs else ""
        content = [{"type": "text", "text": frames_prompt(m, g, intents) + note}] + [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(frame(p, t))}} for t in g]
        try: j = jparse(ask(content, think=False, max_tokens=3000)) or {}
        except Exception as x: j = {"error": str(x)}
        keep = []
        for dd in j.get("defects") or []:
            try: dd["t"] = round(float(dd.get("t") or g[0]), 2)
            except (TypeError, ValueError): dd["t"] = g[0]
            if int(dd.get("sev") or 0) < 1 or in_xfade(m, dd["t"]) or in_end(m, dd["t"]): continue
            dd["src"] = "frames"; keep.append(dd)
        j["defects"] = keep
        out.append({"ts": g, **j})
    return out


def pass_verify(m, cands):
    p = m["path"]; out = []
    for d in cands:
        if in_xfade(m, d["t"]) or in_end(m, d["t"]):
            d["confirmed"] = False; d["sev_final"] = 0; d["verify"] = {"skipped": "crossfade or end card"}; out.append(d); continue
        ims = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(frame(p, d["t"] + o, 1280, 3))}} for o in (-0.25, 0, 0.25)]
        v = {}
        for tag, model in (("v1", M1), ("v2", M2)):
            try: v[tag] = jparse(ask([{"type": "text", "text": verify_prompt(m, d)}] + ims, model=model, max_tokens=8000)) or {}
            except Exception as x: v[tag] = {"error": str(x)}
        a, b = v.get("v1", {}), v.get("v2", {})
        c1 = float(a.get("conf") or 0) if a.get("real") else 0.0
        d["confirmed"] = bool(a.get("real")) and c1 >= 0.6 and (bool(b.get("real")) or c1 >= 0.85)
        d["sev_final"] = int(a.get("sev") or d.get("sev") or 0) if d["confirmed"] else 0
        d["verify"] = v; out.append(d)
    return out


def merge(defs):
    """Reports of the same thing from the shot and frame passes: keep one per 0.8 s window and type (highest severity)."""
    out = []
    for d in sorted(defs, key=lambda d: (-int(d.get("sev") or 0), d["t"])):
        if any(abs(d["t"] - o["t"]) < 0.8 and d.get("type") == o.get("type") for o in out):
            continue
        out.append(d)
    return sorted(out, key=lambda d: d["t"])


def pass_critique(m, res):
    p = m["path"]; B = shot_bounds(m)
    ims = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(frame(p, (s + e) / 2, 640))}} for s, e in B[:14]]
    conf = [d for d in res.get("defects", []) if d.get("confirmed")]
    facts = [f"duration {m['probe']['dur']:.1f} s, {m['probe']['w']}x{m['probe']['h']}, {m['probe']['fps']} fps, {m['probe']['kbps']} kbps, {len(B)} shots",
             "per-shot realism: " + ", ".join(f"{s.get('k')}:{s.get('realism', '?')}" for s in res.get("shots", [])),
             "per-shot intent match: " + ", ".join(f"{s.get('k')}:{s.get('intent_match', '?')}" for s in res.get("shots", []))]
    facts += [f"confirmed defect at {d['t']:.1f} s (shot {d.get('shot', '?')}, severity {d.get('sev_final')}): {d.get('what')}" for d in conf[:12]] or ["no confirmed defects"]
    facts += [f"technical: {x['type']} at {x['t']} s: {x['what']}" for x in res.get("tech", {}).get("issues", [])[:6]]
    try: return jparse(ask([{"type": "text", "text": critique_prompt(m, "\n".join("- " + f for f in facts))}] + ims, max_tokens=9000)) or {}
    except Exception as x: return {"error": str(x)}


def shot_of(m, t):
    for k, (s, e) in enumerate(shot_bounds(m), 1):
        if s <= t < e: return k
    return len(shot_bounds(m))


def run_one(m):
    out = f"{W}/res/{m['vid']}.json"
    res = json.load(open(out)) if os.path.exists(out) else {"vid": m["vid"], "id": m["id"]}
    def save(): json.dump(res, open(out + ".tmp", "w"), ensure_ascii=False); os.replace(out + ".tmp", out)
    if res.get("v", 1) < 2:   # 5 Dec: v2 filters (disclosure label, detected cuts, prompt-aware verification): redo verify + critique
        for k in ("defects", "critique", "done"): res.pop(k, None)
        res["v"] = 2
    if "tech" not in res: res["tech"] = pass_tech(m); save()
    if "shots" not in res: res["shots"] = pass_shots(m); save()
    if "frames" not in res: res["frames"] = pass_frames(m); save()
    if "defects" not in res:
        raw = [d for s in res["shots"] for d in s.get("defects") or []] + [d for f in res["frames"] for d in f.get("defects") or []]
        for d in raw: d.setdefault("shot", shot_of(m, d["t"]))
        raw = [d for d in raw if not in_xfade(m, d["t"]) and not in_end(m, d["t"])
               and not re.search(r"ai.?generated|watermark|label in the (top|corner)|disclosure", (d.get("what") or "") + " " + (d.get("where") or ""), re.I)]
        c = merge(raw); hi = [d for d in c if int(d.get("sev") or 0) >= 2 and float(d.get("conf") or 0.5) >= 0.4 and d.get("type") != "intent"]
        hi = sorted(hi, key=lambda d: (-int(d.get("sev") or 0), -float(d.get("conf") or 0.5)))[:12]
        res["defects"] = pass_verify(m, hi) + [d for d in c if d not in hi]; res["defects"].sort(key=lambda d: d["t"]); save()
    if "critique" not in res: res["critique"] = pass_critique(m, res); save()
    res["done"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); save()
    return m["vid"]


def cmd_run(args):
    global KEY; KEY = key(); os.makedirs(f"{W}/res", exist_ok=True)
    meta = json.load(open(f"{W}/meta.json")); only = None; limit = 0; workers = 4
    if "--only" in args: only = set(args[args.index("--only") + 1].split(","))
    if "--limit" in args: limit = int(args[args.index("--limit") + 1])
    if "--workers" in args: workers = int(args[args.index("--workers") + 1])
    todo = [m for m in meta.values() if (not only or m["vid"] in only or m["id"] in only)]
    def fin(m):
        p = f"{W}/res/{m['vid']}.json"
        if not os.path.exists(p): return False
        r = json.load(open(p)); return bool(r.get("done")) and r.get("v", 1) >= 2
    todo = [m for m in todo if not fin(m)]
    todo.sort(key=lambda m: (-(m.get("n_html") or 0) if m["kind"] != "studio" else 1, -m["n_pages"]))   # films on company pages first, most-used first
    if limit: todo = todo[:limit]
    print(time.strftime("%H:%M:%S"), "todo", len(todo), flush=True); n = 0
    with ThreadPoolExecutor(workers) as ex:
        fs = {ex.submit(run_one, m): m for m in todo}
        for f in as_completed(fs):
            n += 1
            try: f.result(); print(time.strftime("%H:%M:%S"), n, fs[f]["id"], flush=True)
            except Exception as x: print(time.strftime("%H:%M:%S"), n, fs[f]["id"], "FAILED", x, flush=True)


# ---------------------------------------------------------------- report
DISSOLVE = re.compile(r"superimpos|double.?exposure|translucent|semi-transparent|ghost|crossfade|cross-fade|dissolv|overlay of two|fades? (in|out) over", re.I)   # soft dissolves the cut detector missed (eye review 16:54)


def status(m, r):
    conf = [d for d in r.get("defects", []) if d.get("confirmed") and d.get("type") != "intent" and not DISSOLVE.search((d.get("what") or "") + " " + str((d.get("verify") or {}).get("v1", {}).get("what", "")))]
    s3 = [d for d in conf if d.get("sev_final", 0) >= 3]; s2 = [d for d in conf if d.get("sev_final", 0) == 2]
    c = r.get("critique", {}); ov = c.get("overall") or 0
    try: ov = float(ov)
    except (TypeError, ValueError): ov = 0
    bad_shots = sorted({d.get("shot") for d in s3 + s2})
    slop = bool(s3) or len(bad_shots) >= 2 or (0 < ov <= 4) or c.get("verdict") == "slop"
    B = shot_bounds(m); n = len(B)
    # trim plan: drop the defective shots when they are few, not the first shot nor the end card, and the film stays >= 12 s and >= 60 %
    trim = None
    if slop and bad_shots and len(bad_shots) <= max(1, (n - 1) // 4) and 1 not in bad_shots and n not in bad_shots:
        left = m["probe"]["dur"] - sum(B[k - 1][1] - B[k - 1][0] - (0.5 if m["aspect"] == "16:9" else 0.04) for k in bad_shots)
        if left >= max(12, 0.6 * m["probe"]["dur"]): trim = {"drop_shots": bad_shots, "new_dur": round(left, 1)}
    st = "slop" if slop else ("minor" if conf else "clean")
    return st, trim, bad_shots


def grade(st, trim, r):
    """A premium · B good · C usable (minor issues) · D fix (cut or re-render one shot) · F retire. Objective rule, same for every film:
    confirmed defects (two-model check) and the critique's overall score decide, never the film's age or where it is used."""
    c = r.get("critique", {}) or {}
    try: ov = float(c.get("overall") or 0)
    except (TypeError, ValueError): ov = 0.0
    conf = [d for d in r.get("defects", []) if d.get("confirmed") and d.get("type") != "intent" and not DISSOLVE.search((d.get("what") or "") + " " + str((d.get("verify") or {}).get("v1", {}).get("what", "")))]
    s3 = sum(1 for d in conf if d.get("sev_final", 0) >= 3); s2 = sum(1 for d in conf if d.get("sev_final", 0) == 2)
    if st == "slop": return "D" if trim and ov >= 5 else "F"
    if ov and ov <= 4: return "F"
    if ov >= 8 and not (s3 or s2): return "A"
    if ov >= 6.5 and not s3 and s2 <= 1: return "B"
    if ov >= 5: return "C"
    return "D"


def cmd_report():
    meta = json.load(open(f"{W}/meta.json")); rows = []
    os.makedirs(f"{W}/ev", exist_ok=True)
    for vid, m in meta.items():
        p = f"{W}/res/{vid}.json"
        if not os.path.exists(p): continue
        r = json.load(open(p))
        if not r.get("done"): continue
        st, trim, bad = status(m, r); c = r.get("critique", {}); g = grade(st, trim, r)
        conf = [d for d in r.get("defects", []) if d.get("confirmed")]
        for i, d in enumerate(conf[:6]):
            ev = f"{W}/ev/{vid}_{i}.jpg"
            if not os.path.exists(ev): open(ev, "wb").write(frame(m["path"], d["t"], 480, 5))
            d["ev"] = f"ev/{vid}_{i}.jpg"
        rows.append({"vid": vid, "id": m["id"], "kind": m["kind"], "title": m["title"], "aspect": m["aspect"], "dur": m["probe"]["dur"], "n_pages": m["n_pages"],
                     "site": m["site"], "pitch_names": m["pitch_names"], "pages": m.get("pages", []), "grade": g, "status": st, "trim": trim, "bad_shots": bad,
                     "defects": [{k: d.get(k) for k in ("t", "shot", "sev_final", "type", "what", "where", "ev")} for d in conf],
                     "tech": r.get("tech", {}).get("issues", []), "critique": c,
                     "realism": [s.get("realism") for s in r.get("shots", [])], "intent": [s.get("intent_match") for s in r.get("shots", [])]})
    rows.sort(key=lambda x: ({"slop": 0, "minor": 1, "clean": 2}[x["status"]], -x["n_pages"]))
    json.dump(rows, open(f"{W}/report.json", "w"), ensure_ascii=False, indent=0)
    json.dump({"ids": sorted({s for x in rows if x["status"] == "slop" and not x["trim"] for s in x["site"]})}, open(f"{W}/slop_site_ids.json", "w"))
    cnt = {s: sum(1 for x in rows if x["status"] == s) for s in ("slop", "minor", "clean")}
    gr = {k: sum(1 for x in rows if x["grade"] == k) for k in "ABCDF"}
    print("reviewed", len(rows), cnt, "trimmable", sum(1 for x in rows if x["trim"]), "grades", gr, "retire (F)", gr["F"])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "meta": cmd_meta(sys.argv[2])
    elif c == "run": cmd_run(sys.argv[2:])
    elif c == "report": cmd_report()
