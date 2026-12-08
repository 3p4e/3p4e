#!/usr/bin/env python3
"""Portrait 544x736 keyframes for LTX-2.5 Tier 1.

Clip index maps directly: abra_{n:02d}_*.mp4 = job n food clip.
544x736 = closest 32-divisible portrait to deployed 540x720 slot.
"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

W, H = 544, 736
PROJ = Path("/a0/usr/projects/vast")
CARDS = {"day": Path("/a0/usr/uploads/mascot_day.png"),
         "night": Path("/a0/usr/uploads/mascot_night.png")}
CLIPS = sorted((PROJ / "media/abracadabra_render/batch").glob("*.mp4"))
OUT = PROJ / "media/abracadabra_render/kf_portrait"
OUT.mkdir(parents=True, exist_ok=True)

def food_frame(clip, t=0.3):
    out = "/tmp/_ff.png"
    subprocess.run(["ffmpeg","-y","-ss",str(t),"-i",str(clip),
                    "-frames:v","1","-q:v","2",out], capture_output=True)
    return Image.open(out).convert("RGB") if Path(out).exists() else None

def build(n, variant):
    if n >= len(CLIPS):
        print(f"  SKIP {n}: no clip"); return None
    clip = CLIPS[n]
    food = food_frame(clip)
    if not food:
        print(f"  NOFRAME {n}"); return None
    fw, fh = food.size
    tr = W / H
    cw = min(fw, int(fh * tr)); ch = min(fh, int(fw / tr))
    l = (fw - cw) // 2; t_ = (fh - ch) // 2
    food = food.crop((l, t_, l+cw, t_+ch)).resize((W, H), Image.LANCZOS)
    food = ImageEnhance.Brightness(food).enhance(0.82)
    food = ImageEnhance.Contrast(food).enhance(1.12)
    canvas = food.convert("RGBA")
    card = Image.open(CARDS[variant]).convert("RGBA")
    mh = int(H * 0.48)
    card = card.resize((int(card.width * mh / card.height), mh), Image.LANCZOS)
    mx = (W - card.width) // 2
    my = int(H * 0.03)
    canvas.paste(card, (mx, my), card)
    v = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(v)
    vd.ellipse((-W*0.35, -H*0.25, W*1.35, H*1.25), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(100))
    canvas = Image.composite(canvas, Image.new("RGBA",(W,H),(5,5,8,255)), v)
    return canvas.convert("RGB")

TIER1 = [0,1,2,3,4,5,6,7,8,9,10,11]
for n in TIER1:
    for v in ["day","night"]:
        img = build(n, v)
        if img:
            out = OUT / f"kf_{v}_{n:02d}.png"
            img.save(out, "PNG")
            print(f"  OK {v}_{n:02d}")

d = len(list(OUT.glob("kf_day_*.png")))
n = len(list(OUT.glob("kf_night_*.png")))
print(f"BUILT: {d}+{n}={d+n} in {OUT}")
