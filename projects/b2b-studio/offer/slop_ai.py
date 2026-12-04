# Slop Hunt AI judge (owner 2026-12-04): a player marks a spot in any frame of any film; the server cuts the frames around that moment,
# draws the mark, adds a zoomed crop and the film's description, and an NVIDIA NIM vision model decides whether the marked spot shows an
# AI-generation defect. Stdlib + Pillow (already installed with reportlab) + the ffmpeg binary.
#   Env: NVIDIA_API_KEY, SLOP_MODEL (default nvidia/nemotron-3.5-super-vl-120b-a12b), SLOP_MODEL2 (optional second opinion)
import os, io, re, json, subprocess, urllib.request, base64
from PIL import Image, ImageDraw

URL = "https://integrate.api.nvidia.com/v1/chat/completions"
OFFSETS = (-1.0, -0.5, 0.0, 0.5, 1.0)      # seconds around the click: morphs and identity changes show up between neighbouring frames

def frame(path, t, w=640):
    """One RGB frame at t seconds (accurate seek), scaled to width w."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0.0, t):.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "image2pipe",
                        "-vcodec", "png", "-"], capture_output=True, timeout=30)
    if r.returncode or not r.stdout: return None
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")

def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True, timeout=20)
    try: return float(r.stdout.strip())
    except ValueError: return 0.0

def _mark(im, x, y, r):
    d = ImageDraw.Draw(im); cx, cy = x * im.width, y * im.height
    for k, col in ((3, (0, 0, 0)), (0, (255, 40, 40))):
        d.ellipse((cx - r - k, cy - r - k, cx + r + k, cy + r + k), outline=col, width=3)
    return im

def evidence(path, t, x, y):
    """Composite JPEG: top = 5 frames t-1..t+1 s (the click frame framed in red), all with the red circle; bottom = 2x crop around the
    mark at t (unmarked, so the model sees the pixels under the circle) and the full click frame with the mark."""
    dur = duration(path); fr = []
    for o in OFFSETS:
        tt = min(max(0.0, t + o), max(0.0, dur - 0.05)); im = frame(path, tt, 360)
        if im: fr.append(im)
    big = frame(path, min(t, max(0.0, dur - 0.05)), 960)
    if not big or not fr: return None
    fw, fh = fr[0].size; strip = Image.new("RGB", (fw * len(fr) + 8 * (len(fr) - 1), fh), (20, 20, 20))
    for i, im in enumerate(fr):
        im = _mark(im.resize((fw, fh)), x, y, max(10, fw // 14)); strip.paste(im, (i * (fw + 8), 0))
        if OFFSETS[i] == 0: ImageDraw.Draw(strip).rectangle((i * (fw + 8), 0, i * (fw + 8) + fw - 1, fh - 1), outline=(255, 40, 40), width=4)
    cw, ch = big.width // 3, big.height // 3; cx, cy = int(x * big.width), int(y * big.height)
    box = (min(max(0, cx - cw // 2), big.width - cw), min(max(0, cy - ch // 2), big.height - ch)); crop = big.crop((box[0], box[1], box[0] + cw, box[1] + ch))
    H = strip.height + 8 + fh * 2
    crop = crop.resize((int(cw * (fh * 2) / ch), fh * 2)); full = _mark(big.resize((int(big.width * fh * 2 / big.height), fh * 2)), x, y, max(12, fh // 7))
    W = max(strip.width, crop.width + 8 + full.width); out = Image.new("RGB", (W, H), (20, 20, 20))
    out.paste(strip, (0, 0)); out.paste(crop, (0, strip.height + 8)); out.paste(full, (crop.width + 8, strip.height + 8))
    if out.width > 1600: out = out.resize((1600, int(out.height * 1600 / out.width)))
    b = io.BytesIO(); out.save(b, "JPEG", quality=82); return b.getvalue()

PROMPT = """You are the referee of "Slop Hunt", a game on an AI film studio's website. Visitors look for AI-generation mistakes ("slop") in the studio's AI-generated films and win a small discount when they find a real one.

Film: {title}
What the film shows: {desc}

The player paused at {t:.1f} s and marked a spot with the RED CIRCLE. The image you get has:
- TOP ROW: five frames at {t0} s (left to right). The frame framed in red is the moment of the click. The red circle is drawn on every frame.
- BOTTOM LEFT: a 2x zoom of the click frame around the marked spot, WITHOUT the circle, so you can see the pixels under it.
- BOTTOM RIGHT: the full click frame with the circle.

Decide whether the marked spot (inside the circle or touching it) shows a REAL AI-generation defect. Count as defects:
deformed or extra/missing/fused fingers, hands or limbs; faces or eyes appearing on objects, animals or machines; people or objects that melt, morph, merge or change identity, shape, count or position between the neighbouring frames within the same shot; impossible geometry or physics (objects passing through each other, floating without support, impossible structures); garbled or nonsense lettering; duplicated or mirrored body parts.
NOT defects: normal motion blur, depth of field, film grain, compression, lens flare, stylised or dreamy lighting, a deliberate crossfade between two different shots (both images faint and overlapping), the camera moving, reflections, tiny background details that are simply out of focus, normal liquid splashes.
Judge only the marked spot. If the defect is elsewhere in the frame but not at the circle, answer defect=false. Be strict: when unsure, answer false.

Reply with JSON only, no other text:
{{"defect": true or false, "at_mark": true or false, "confidence": 0.0 to 1.0, "severity": 1 (subtle) or 2 (noticeable) or 3 (obvious), "what": "one short sentence about what is wrong at the mark, or what is there"}}"""

def judge(jpeg, title, desc, t, model=None, key=None, timeout=150, think=True):
    key = key or os.environ.get("NVIDIA_API_KEY") or os.environ.get("NVIDIA_API"); model = model or os.environ.get("SLOP_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b")
    t0 = ", ".join(f"{max(0, t + o):.1f}" for o in OFFSETS)
    body = {"model": model, "temperature": 0.0, "max_tokens": 6000, "messages": [{"role": "user", "content": [
        {"type": "text", "text": PROMPT.format(title=title, desc=desc or "(no description)", t=t, t0=t0)},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()}}]}]}
    if not think: body["chat_template_kwargs"] = {"enable_thinking": False}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "Accept": "application/json"})
    raw = json.loads(urllib.request.urlopen(req, timeout=timeout).read())
    txt = (raw["choices"][0]["message"].get("content") or "")
    m = re.findall(r"\{[^{}]*\"defect\"[^{}]*\}", txt, re.S)
    if not m: return {"defect": False, "at_mark": False, "confidence": 0.0, "severity": 0, "what": "no verdict", "raw": txt[-300:], "model": model}
    v = json.loads(m[-1]); v["model"] = model
    v["defect"] = bool(v.get("defect")); v["at_mark"] = bool(v.get("at_mark"))
    try: v["confidence"] = float(v.get("confidence") or 0)
    except (TypeError, ValueError): v["confidence"] = 0.0
    try: v["severity"] = int(v.get("severity") or 0)
    except (TypeError, ValueError): v["severity"] = 0
    v["what"] = str(v.get("what") or "")[:240]
    return v

def accepted(v, min_conf=0.7):
    return v["defect"] and v["at_mark"] and v["confidence"] >= min_conf and v["severity"] in (1, 2, 3)

def describe(path, title, model=None, key=None):
    """A factual description of a whole film from a 1-frame-per-2-seconds contact sheet (stored once per film)."""
    dur = duration(path); ims = [frame(path, t, 320) for t in [i * 2.0 + 0.5 for i in range(int(dur // 2) + 1)] if t < dur]
    ims = [i for i in ims if i][:24]; cols = 6; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (0, 0, 0))
    for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    b = io.BytesIO(); sheet.save(b, "JPEG", quality=80)
    key = key or os.environ.get("NVIDIA_API_KEY") or os.environ.get("NVIDIA_API"); model = model or os.environ.get("SLOP_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b")
    q = (f"This contact sheet shows the AI-generated film \"{title}\" ({dur:.0f} s), one frame every 2 seconds, left to right, top to bottom. "
         "Describe factually what the film shows, shot by shot: setting, people (no names), objects, products, actions and camera moves, and what each object "
         "is supposed to look like (for example 'a clay cooking pot with two handles'). 80 to 150 words, plain prose, no opinions, no mention of AI quality.")
    body = {"model": model, "temperature": 0.2, "max_tokens": 5000, "messages": [{"role": "user", "content": [{"type": "text", "text": q},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()}}]}]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    txt = json.loads(urllib.request.urlopen(req, timeout=120).read())["choices"][0]["message"].get("content") or ""
    return re.sub(r"(?s)<think>.*?</think>", "", txt).strip()[:1500]
