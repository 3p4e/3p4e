#!/usr/bin/env python3
"""BD logo QA v2 (owner 5 Dec 2026): extends bd_qa.py. Runs anywhere with NVIDIA_API in the environment (no server needed).
Two rubrics that bd_qa.py lacked, because the same clip is used in two very different places:
  hdr   the 52 top-left header clips (logo_fx/hdr/*.mp4). Judged AT HEADER SIZE (frames shrunk to 160 px wide, as shown on the page) next
        to the reference mark: is it still unmistakably the mark, is the palette brand-consistent, does it read refined or toy-like.
  bg    the 32 page-background logo films (media/lite/intro). Judged as a BACKGROUND BEHIND TEXT: calm enough, dark enough, logo not
        fighting content, no chaotic opening, no flashes.
Judge: nvidia/nemotron-3.5-super-vl-120b-a12b, second opinion nvidia/nemotron-3-nano-omni-30b-a3b-reasoning on mark fidelity only.
  bd_qa2.py run <hdr|bg> <dir of mp4> <out dir> [--workers 4]      bd_qa2.py report <out dir>
"""
import os, sys, json, time, glob, base64, subprocess, threading
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

URL = "https://integrate.api.nvidia.com/v1/chat/completions"
M1 = "nvidia/nemotron-3.5-super-vl-120b-a12b"; M2 = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
KEY = os.environ.get("NVIDIA_API", ""); RPM = int(os.environ.get("VQA_RPM", "30"))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.environ.get("BD_REF", os.path.join(HERE, "..", "..", "brand", "mark_gold.png"))
_l = threading.Lock(); _t = []


def slot():
    while True:
        with _l:
            n = time.time()
            while _t and n - _t[0] > 60: _t.pop(0)
            if len(_t) < RPM: _t.append(n); return
        time.sleep(.4)


def ask(content, model=M1, max_tokens=8000, tries=5):
    body = json.dumps({"model": model, "temperature": 0, "max_tokens": max_tokens, "messages": [{"role": "user", "content": content}]}).encode()
    last = ""
    for i in range(tries):
        slot()
        try:
            r = urllib.request.Request(URL, data=body, headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(r, timeout=240).read())["choices"][0]["message"]["content"] or ""
        except urllib.error.HTTPError as e:
            last = f"{e.code} {e.read()[:120]!r}"; time.sleep(4 * (i + 1))
        except Exception as e:
            last = repr(e)[:120]; time.sleep(4 * (i + 1))
    raise RuntimeError(last)


def jparse(s):
    s = s.strip()
    if "```" in s: s = s.split("```")[1].removeprefix("json")
    a, b = s.find("{"), s.rfind("}")
    try: return json.loads(s[a:b + 1])
    except Exception: return None


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout or 0)


def frame(p, t, w):
    return subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", "-vf", f"scale={w}:-2:flags=lanczos", "-q:v", "3",
                           "-f", "image2", "-c:v", "mjpeg", "-"], capture_output=True).stdout


def im(b, mime="image/jpeg"): return {"type": "image_url", "image_url": {"url": f"data:{mime};base64," + base64.b64encode(b).decode()}}


COMMON = """Image 1 is the REFERENCE MARK of the studio BIG DOGMA: the B is two small triangles stacked on top of each other, the D is one large
triangle pointing right (a play button); every edge is drawn loosely by hand as several parallel strokes, like a tattoo. Brand colours:
warm white and gold (#F2C14E) on near-black. Grade like a strict creative director at a luxury branding agency. 8+ only for work a top
agency would ship; most AI effects deserve 4-6. Be specific about what is wrong. """

HDR = COMMON + """The next 5 images are frames of a short looping effect that plays IN THE TOP-LEFT CORNER of the studio website, next to the
wordmark, at about 96 px wide (frames are shown at that size), keyed onto a dark page. Effect id: "{id}".
Score 1-10: fidelity (is it still unmistakably the reference mark, stroke structure intact, no extra or missing triangles, no melting),
small_size (does it read at 96 px: clean edges, no mush, no blur box), palette (consistent with warm white / gold brand; random neon, rainbow,
pink, toxic green are low), refinement (restrained, expensive, intentional; low if it looks like a stock video effect, a novelty filter or a
toy), calm (could sit in a header all day without tiring or distracting the reader; low if flashing, huge glow, particles flying away).
Also list defects with frame numbers (1-5) and a one-sentence root cause (what technical or creative choice made it weak).
JSON only: {{"fidelity": n, "small_size": n, "palette": n, "refinement": n, "calm": n, "defects": ["..."], "root_cause": "...", "verdict": "keep|retire", "why": "two sentences"}}"""

BG = COMMON + """The next 8 images are frames (time-ordered) of a logo film titled "{id}" that plays as a FULL-PAGE BACKGROUND behind the website's
headline, text and film grid (dimmed to about 40 % brightness by the page). Score 1-10: fidelity (the mark, where shown, is exactly the
reference), background_fit (calm, low contrast in the middle of the frame, no bright flashes, no busy detail that fights text; low if the
first seconds are chaotic or abstract), restraint (nothing cartoonish, no toy or craft look, no cliches), polish (light, material, camera),
brand (on palette, premium). Also defects with frame numbers (1-8) and a one-sentence root cause.
JSON only: {{"fidelity": n, "background_fit": n, "restraint": n, "polish": n, "brand": n, "defects": ["..."], "root_cause": "...", "verdict": "keep|retire", "why": "two sentences"}}"""

FID = """Image 1 is the reference mark (B = two small stacked triangles, D = one large right-pointing triangle, hand-drawn multi-stroke).
Images 2-4 are frames of an effect. Score 1-10 how exactly the effect shows that mark. JSON only: {"fidelity": n, "what": "one sentence"}"""


def one(kind, p, out):
    i = os.path.basename(p)[:-4]; o = f"{out}/{i}.json"
    if os.path.exists(o): return i
    d = dur(p); ref = im(open(REF, "rb").read(), "image/png")
    n, w = (5, 160) if kind == "hdr" else (8, 640)
    ts = [min(d - .05, d * f) for f in ([.1, .3, .5, .7, .92] if n == 5 else [.06, .18, .3, .42, .55, .68, .82, .95])]
    fr = [im(frame(p, t, w)) for t in ts]
    r = {"id": i, "kind": kind, "dur": d}
    try: r["main"] = jparse(ask([{"type": "text", "text": (HDR if kind == "hdr" else BG).format(id=i)}, ref] + fr)) or {}
    except Exception as e: r["main"] = {"error": str(e)}
    try: r["second"] = jparse(ask([{"type": "text", "text": FID}, ref] + [im(frame(p, t, 480)) for t in ts[-3:]], model=M2, max_tokens=6000)) or {}
    except Exception as e: r["second"] = {"error": str(e)}
    json.dump(r, open(o, "w")); return i


def n_(m, k):
    try: return float(m.get(k) or 0)
    except (TypeError, ValueError): return 0.0


def grade(r):
    m = r.get("main", {}); f2 = (r.get("second") or {}).get("fidelity")
    fid = min(n_(m, "fidelity"), float(f2)) if isinstance(f2, (int, float)) else n_(m, "fidelity")
    if r["kind"] == "hdr": sc = .3 * fid + .15 * n_(m, "small_size") + .15 * n_(m, "palette") + .25 * n_(m, "refinement") + .15 * n_(m, "calm")
    else: sc = .25 * fid + .3 * n_(m, "background_fit") + .15 * n_(m, "restraint") + .15 * n_(m, "polish") + .15 * n_(m, "brand")
    sc = round(sc, 2)
    g = "A" if sc >= 8 and fid >= 7 else "B" if sc >= 6.8 and fid >= 6 else "C" if sc >= 5.5 and fid >= 5 else "D" if sc >= 4.5 else "F"
    if fid < 4 or not m or "error" in m: g = "F"
    return fid, sc, g


if __name__ == "__main__":
    if sys.argv[1] == "run":
        kind, src, out = sys.argv[2:5]; os.makedirs(out, exist_ok=True)
        wk = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
        with ThreadPoolExecutor(wk) as ex:
            for i in ex.map(lambda p: one(kind, p, out), sorted(glob.glob(f"{src}/*.mp4"))): print(time.strftime("%H:%M:%S"), i, flush=True)
    else:
        rows = []
        for p in sorted(glob.glob(sys.argv[2] + "/*.json")):
            if p.endswith("report.json"): continue
            r = json.load(open(p)); fid, sc, g = grade(r); m = r["main"]
            rows.append({"id": r["id"], "kind": r["kind"], "grade": g, "score": sc, "fidelity": fid, "verdict": m.get("verdict"), "root_cause": m.get("root_cause"),
                         "why": m.get("why"), "defects": m.get("defects"), "scores": {k: v for k, v in m.items() if isinstance(v, (int, float))}})
        rows.sort(key=lambda x: x["score"]); json.dump(rows, open(sys.argv[2] + "/report.json", "w"), indent=1)
        import collections
        print(len(rows), dict(collections.Counter(x["grade"] for x in rows)))
        for x in rows: print(x["grade"], x["score"], x["fidelity"], x["id"], "|", (x["root_cause"] or "")[:140])
