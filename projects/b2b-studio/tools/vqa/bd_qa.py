#!/usr/bin/env python3
"""BD logo films and effects QA (owner 5 Dec 2026: "program another slop hunt and cover all BD videos and effects and grade them for
retirement"). 60 items on bigdogma.tech: 31 AI logo films (media/intro/*.mp4) and 29 coded logo effects (media/bd/*.mp4), shown in the
"BD gallery" of every pitch page ("what AI can do with one logo ... we can do the same for your logo").
Each item is judged by nvidia/nemotron-3.5-super-vl-120b-a12b with the REFERENCE MARK (brand/mark_gold.png) next to 8 frames spread over the
video (the last frames weigh most: that is where the logo must read), and the second model re-scores logo fidelity.
Rubric: logo fidelity (is it unmistakably OUR mark: B = two small stacked triangles, D = one large triangle, drawn as loose hand-drawn
multi-line tattoo strokes), legibility, AI defects, craft (light, motion, composition), concept (fresh, memorable, sells "your logo, any
material"), premium feel. Verdict: keep / rerender (good idea, weak execution) / discard (weak idea or unfixable).
  bd_qa.py run [--workers 4]     -> /opt/bd_work/vqa/bd/<id>.json      bd_qa.py report -> bd_report.json + summary"""
import os, sys, json, time, glob, subprocess
sys.path.insert(0, "/opt/bd_work/vqa")
import vqa   # ask(), jparse(), frame(), b64(), probe(): same NIM client and rate limit
S = "/opt/stacks/bigdogma-site/site"; W = "/opt/bd_work/vqa/bd"; REF = "/opt/bd_work/vqa/mark_ref.png"
TITLES = json.load(open(f"{W}/titles.json")) if os.path.exists(f"{W}/titles.json") else {}

PROMPT = """You are the creative director and VFX supervisor of an AI film studio, grading the studio's own LOGO FILMS: short videos that
show what AI can do with one logo, to sell "logo films" to client companies ("we can do the same for your logo").
Image 1 is the REFERENCE MARK, the studio logo "BD": the B is two small triangles stacked on top of each other, the D is one large
triangle pointing right (a play button); every line is drawn loosely by hand, several parallel strokes per edge, like a tattoo.
Images 2-9 are frames of the video "{title}" ({kind}, {dur:.1f} s) at {ts}; the last frames matter most, that is where the logo must read.
Grade honestly and strictly (8+ only for work a top agency would show):
- logo_fidelity 1-10: in the frames where the logo is shown, is it unmistakably OUR mark (two small stacked triangles + one large triangle,
  hand-drawn strokes)? Low if the shape is wrong, melted, extra or missing triangles, generic letters "BD", or a different symbol.
- legibility 1-10: can a viewer read the mark clearly on a phone at the end of the video?
- defects: visible AI artefacts (morphing, melting, garbled shapes or text, physics errors, flicker), with frame times.
- craft 1-10 (light, colour, motion, composition), concept 1-10 (fresh, memorable, shows a material or world worth paying for),
  premium 1-10 (would a luxury brand accept it as their logo intro?).
- verdict: "keep" (premium as it is), "rerender" (strong idea, weak execution: say what to fix), "discard" (weak or tired idea, or unfixable).
Reply with JSON only: {{"logo_fidelity": n, "legibility": n, "defects": [{{"t": s, "what": "..."}}], "craft": n, "concept": n, "premium": n,
"verdict": "keep|rerender|discard", "why": "two sentences", "fix": "what a re-render must change (empty if keep)"}}"""

FID = """Image 1 is the reference studio mark "BD" (B = two small stacked triangles, D = one large right-pointing triangle, hand-drawn multi-line
tattoo strokes). Images 2-4 are the last frames of a logo video. Score 1-10 how unmistakably the logo in the video is this exact mark (shape,
triangle count and arrangement, hand-drawn strokes). JSON only: {{"logo_fidelity": n, "what": "one sentence"}}"""


def items():
    out = []
    for d, kind in (("media/intro", "AI logo film"), ("media/bd", "coded logo effect")):
        for p in sorted(glob.glob(f"{S}/{d}/*.mp4")):
            i = ("film_" if "intro" in d else "fx_") + os.path.basename(p)[:-4]; out.append((i, p, kind))
    return out


def img(path): return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + vqa.b64(open(path, "rb").read())}}


def one(i, p, kind):
    o = f"{W}/{i}.json"
    if os.path.exists(o): return i
    d = vqa.probe(p)["dur"]; ts = [round(d * f, 2) for f in (.08, .2, .32, .45, .58, .72, .86, .97)]
    fr = [{"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + vqa.b64(vqa.frame(p, min(t, d - .05), 768))}} for t in ts]
    title = TITLES.get(i, i)
    r = {"id": i, "path": p, "kind": kind, "dur": d}
    try: r["main"] = vqa.jparse(vqa.ask([{"type": "text", "text": PROMPT.format(title=title, kind=kind, dur=d, ts=", ".join(f"{t:.1f} s" for t in ts))}, img(REF)] + fr, max_tokens=9000)) or {}
    except Exception as x: r["main"] = {"error": str(x)}
    try: r["second"] = vqa.jparse(vqa.ask([{"type": "text", "text": FID}, img(REF)] + fr[-3:], model=vqa.M2, max_tokens=6000)) or {}
    except Exception as x: r["second"] = {"error": str(x)}
    json.dump(r, open(o, "w"), ensure_ascii=False); return i


def grade(r):
    m = r.get("main", {}); f2 = (r.get("second") or {}).get("logo_fidelity")
    def n(k):
        try: return float(m.get(k) or 0)
        except (TypeError, ValueError): return 0.0
    fid = min(n("logo_fidelity"), float(f2)) if isinstance(f2, (int, float)) else n("logo_fidelity")
    score = round(0.3 * fid + 0.15 * n("legibility") + 0.2 * n("craft") + 0.15 * n("concept") + 0.2 * n("premium"), 2)
    g = "A" if score >= 8 and fid >= 7 else "B" if score >= 6.5 and fid >= 6 else "C" if score >= 5.5 and fid >= 5 else "D" if score >= 4.5 else "F"
    if fid < 4: g = "F"          # not our logo = no use as a logo demo
    return fid, score, g


if __name__ == "__main__":
    vqa.KEY = vqa.key(); os.makedirs(W, exist_ok=True)
    if sys.argv[1] == "run":
        from concurrent.futures import ThreadPoolExecutor
        wk = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
        with ThreadPoolExecutor(wk) as ex:
            for i in ex.map(lambda a: one(*a), items()): print(time.strftime("%H:%M:%S"), i, flush=True)
    else:
        rows = []
        for p in sorted(glob.glob(f"{W}/*.json")):
            if p.endswith("titles.json"): continue
            r = json.load(open(p)); fid, sc, g = grade(r); m = r.get("main", {})
            rows.append({"id": r["id"], "kind": r["kind"], "title": TITLES.get(r["id"], r["id"]), "grade": g, "score": sc, "fidelity": fid, "verdict": m.get("verdict"),
                         "why": m.get("why"), "fix": m.get("fix"), "defects": m.get("defects"), "scores": {k: m.get(k) for k in ("legibility", "craft", "concept", "premium")}})
        rows.sort(key=lambda x: x["score"])
        json.dump(rows, open("/opt/bd_work/vqa/bd_report.json", "w"), ensure_ascii=False, indent=0)
        import collections
        print(len(rows), collections.Counter(x["grade"] for x in rows), collections.Counter(x["verdict"] for x in rows))
        for x in rows: print(x["grade"], x["score"], x["fidelity"], x["verdict"], x["id"], "|", (x["why"] or "")[:150])
