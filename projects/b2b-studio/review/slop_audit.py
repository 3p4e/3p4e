# AI-slop audit of published films: 1 frame per second -> timestamped contact sheet -> vision model -> list of defects
# (time, severity 1-3, what is wrong). Results: <out>/<id>.json + <out>/<id>.jpg; summary: <out>/_all.json
#   OPENAI_API_KEY=... python3 slop_audit.py <dir with films/*.mp4> <out dir> [ids...]
import os, sys, json, base64, subprocess, requests, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[3:]); os.makedirs(OUT, exist_ok=True)
MODEL = os.environ.get("SLOP_MODEL", "gpt-5.4")
PROMPT = """You are a strict quality inspector for AI-generated commercial films. The image is a contact sheet: one frame per second, each tile labelled with its time in seconds.
Find visible AI-generation defects ("AI slop"): deformed or extra/missing fingers and hands, distorted faces or eyes, melted or merged people/objects, garbled or fake text/logos/signage, impossible anatomy or physics, objects morphing between neighbouring frames (same shot, object changes shape/identity), floating or duplicated objects, broken perspective, smeared textures.
Ignore: the dark end card with the brand name, crossfades/dissolves between two shots (a ghosted overlap of the outgoing and incoming shot is an intentional transition), normal motion blur, intentional stylisation, timelapse changes that are the point of the film (empty room becoming furnished, building rising).
Return JSON {"slop": [{"t": seconds (number), "sev": 1|2|3, "what": "short concrete description"}], "overall": "ok"|"minor"|"bad"}.
sev 3 = obvious to any viewer, 2 = noticeable when looking, 1 = subtle. Report each distinct defect once (first time it appears). Empty list if the film is clean. Be precise, do not invent defects."""
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def sheet(fid, path):
    tmp = f"{OUT}/_{fid}"; os.makedirs(tmp, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=1,scale=360:-2", f"{tmp}/f%03d.jpg"], check=True)
    fr = sorted(os.listdir(tmp)); ims = [Image.open(f"{tmp}/{x}").convert("RGB") for x in fr]
    w, h = ims[0].size; cols = 6 if w > h else 8; rows = (len(ims) + cols - 1) // cols
    m = Image.new("RGB", (cols * w, rows * h), (0, 0, 0)); d = ImageDraw.Draw(m)
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    except Exception: font = ImageFont.load_default()
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * h; m.paste(im, (x, y)); d.rectangle([x, y, x + 62, y + 30], fill=(0, 0, 0)); d.text((x + 6, y + 3), f"{i}s", fill=(255, 220, 0), font=font)
    for x in fr: os.remove(f"{tmp}/{x}")
    os.rmdir(tmp); p = f"{OUT}/{fid}.jpg"; m.save(p, quality=82); return p
VPROMPT = """These are consecutive frames from one AI-generated film, each labelled with its exact time in seconds. A first pass reported this defect around {t}s: "{what}".
Look closely. A crossfade between two shots (ghosted overlap) is an intentional transition, not a defect. If the defect is really visible in one of these frames, return {{"ok": true, "t": exact seconds of the frame where it is clearest, "sev": 1|2|3, "what": "precise description incl. where in the frame"}}. If it is not visible in any frame, return {{"ok": false}}. Answer in JSON only."""
def frames_strip(path, t, total):
    ts = [x for x in range(int(t) - 3, int(t) + 4) if 0 <= x < total - 0.2]; ims = []
    for x in ts:
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(x + 0.5), "-i", path, "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True).stdout
        if p: ims.append((x, p))
    return ims
def verify(path, d, total):
    content = [{"type": "text", "text": VPROMPT.format(t=d["t"], what=d["what"])}]
    for x, p in frames_strip(path, d["t"], total):
        content += [{"type": "text", "text": f"t={x}s"}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(p).decode(), "detail": "high"}}]
    for a in range(3):
        try:
            r = requests.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}, timeout=240,
                              json={"model": MODEL, "response_format": {"type": "json_object"}, "messages": [{"role": "user", "content": content}]})
            v = json.loads(r.json()["choices"][0]["message"]["content"]); return v if v.get("ok") else None
        except Exception: pass
    return None
def audit(fid):
    o = f"{OUT}/{fid}.json"
    if os.path.exists(o): return json.load(open(o))
    path = f"{SRC}/{fid}.mp4"; sp = sheet(fid, path)
    b64 = base64.b64encode(open(sp, "rb").read()).decode()
    for a in range(3):
        try:
            r = requests.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}, timeout=240, json={
                "model": MODEL, "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": [{"type": "text", "text": PROMPT}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64, "detail": "high"}}]}]})
            res = json.loads(r.json()["choices"][0]["message"]["content"]); res["id"] = fid; total = dur(path); res["dur"] = round(total, 1)
            res["candidates"] = res.get("slop", []); res["slop"] = [v for v in (verify(path, d, total) for d in res["candidates"]) if v]   # only confirmed defects count
            json.dump(res, open(o, "w"), ensure_ascii=False, indent=1); return res
        except Exception as e: err = str(e)[:150]
    print("FAIL", fid, err, flush=True); return None
ids = sorted(f[:-4] for f in os.listdir(SRC) if f.endswith(".mp4") and (not ONLY or f[:-4] in ONLY))
with cf.ThreadPoolExecutor(int(os.environ.get("SLOP_PAR", "4"))) as ex: res = [x for x in ex.map(audit, ids) if x]
json.dump(res, open(f"{OUT}/_all.json", "w"), ensure_ascii=False, indent=1)
print("audited", len(res), "| films with slop", sum(1 for x in res if x.get("slop")), "| defects", sum(len(x.get("slop", [])) for x in res), flush=True)
