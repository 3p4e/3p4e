#!/usr/bin/env python3
"""Build I2V start keyframes for the Abracadabra per-item magic clips.

Route: deployed wand identity (mascot_day.png / mascot_night.png, luminance-keyed)
plus the food plate taken from each T2V clip's first frame.

Keyframe layout (1280x736, both dims divisible by 32 per LTX-2.5 VAE rule):
  - background : the T2V food frame, resized to canvas, blurred and darkened
                 (this buries any wand the T2V pass invented -> no double wand)
  - right panel: crisp crop of the food plate
  - left strip : the deployed wand cutout, identity-locked

No GPU. Pure local composite.
"""
import os
import subprocess
import sys

from PIL import Image, ImageFilter, ImageEnhance

W, H = 1280, 736  # must stay divisible by 32

PROJ = "/a0/usr/projects/vast"
CLIPS = os.path.join(PROJ, "media/abracadabra_render/batch")
OUT = os.path.join(PROJ, "media/abracadabra_render/i2v_keyframes")
WAND_DAY = os.path.join(PROJ, "projects/abracadabra-menu/assets/mascot_day.png")
WAND_NIGHT = os.path.join(PROJ, "projects/abracadabra-menu/assets/mascot_night.png")


def key_wand(path, target_h=560):
    """Cut the wand out by SATURATION, not brightness.

    The deployed still is a wand floating inside a portal with bright rune
    rings. A luminance key keeps the portal's desaturated white glow and pastes
    it as a hard halo (that was the white ring defect). The wand body is gold
    and its crystal is warm -- both strongly saturated -- while the glow is
    bright but nearly grey. So key on saturation and explicitly zero the
    bright+desaturated portal pixels.
    """
    import numpy as np

    im = Image.open(path).convert("RGBA")
    rgb = im.convert("RGB")
    arr = np.asarray(rgb).astype(np.float32)
    hsv = np.asarray(rgb.convert("HSV")).astype(np.float32)
    sat = hsv[:, :, 1] / 255.0
    val = hsv[:, :, 2] / 255.0

    # gold body / crystal: saturated
    core = np.clip((sat - 0.16) / 0.34, 0.0, 1.0)
    # bright and grey = the portal ring glow -> force to zero
    glow = (val >= 0.52) & (sat < 0.30)
    core = np.where(glow, 0.0, core)
    # very dark pixels are the portal backdrop
    core = np.where(val < 0.10, 0.0, core)

    alpha = Image.fromarray((core * 255).astype(np.uint8), mode="L")
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.6))
    im.putalpha(alpha)

    box = alpha.getbbox()
    if box:
        im = im.crop(box)

    scale = target_h / im.height
    return im.resize((max(1, int(im.width * scale)), target_h), Image.LANCZOS)


def first_frame(clip_path, tmp_png):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", clip_path, "-frames:v", "1", tmp_png],
        check=True,
    )
    return Image.open(tmp_png).convert("RGB")


def build(frame_img, wand_img, night=False):
    """Compose an in-scene wand hovering over the dish, tip near the food.

    The wand is NOT a side logo: it is rotated diagonally and placed so its
    crystal tip sits just above the hero point of the dish, which gives the
    I2V pass a natural action to continue (tip sparks -> food reacts).
    """
    # 1. background: whole food frame, blurred + darkened (buries any T2V wand)
    bg = frame_img.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(22))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    if night:
        bg = ImageEnhance.Color(bg).enhance(1.3)

    # 2. the dish, large and centred
    fw, fh = frame_img.size
    cw, ch = int(fw * 0.78), int(fh * 0.82)
    left = (fw - cw) // 2
    top = int((fh - ch) * 0.55)
    plate = frame_img.crop((left, top, left + cw, top + ch))

    panel_h = int(H * 0.86)
    panel_w = int(panel_h * cw / ch)
    if panel_w > W - 40:
        panel_w = W - 40
        panel_h = int(panel_w * ch / cw)
    plate = plate.resize((panel_w, panel_h), Image.LANCZOS)

    px = (W - panel_w) // 2
    py = int(H * 0.62) - panel_h // 2

    # soft oval vignette so the dish sits in the scene instead of a hard box
    vign = Image.new("L", (panel_w, panel_h), 0)
    dv = Image.new("L", (panel_w - 90, panel_h - 90), 255)
    vign.paste(dv, (45, 45))
    vign = vign.filter(ImageFilter.GaussianBlur(38))
    bg.paste(plate, (px, py), vign)

    # 3. deployed wand, rotated, tip landing near the dish hero point
    wand = wand_img.rotate(-24, expand=True, resample=Image.BICUBIC)
    tip_x = int(W * 0.50)   # crystal tip target (just above the food)
    tip_y = int(H * 0.34)
    # the crystal tip sits near the image's top-centre after rotation
    wx = tip_x - wand.width // 2
    wy = tip_y - int(wand.height * 0.12)
    bg.paste(wand, (wx, wy), wand)

    # 4. contact glow where the crystal tip meets the dish
    from PIL import ImageDraw
    tint = (255, 70, 200) if night else (255, 138, 40)
    gd = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(gd)
    r = 120
    dr.ellipse((tip_x - r, tip_y - r + 40, tip_x + r, tip_y + r + 40), fill=190)
    gd = gd.filter(ImageFilter.GaussianBlur(52))
    glow = Image.new("RGB", (W, H), tint)
    bg = Image.composite(Image.blend(bg, glow, 0.62), bg, gd)

    return bg


def main():
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "_tmp_frame.png")
    wands = {False: key_wand(WAND_DAY), True: key_wand(WAND_NIGHT)}
    print("wand cutouts:", {k: v.size for k, v in wands.items()})

    clips = sorted(
        f for f in os.listdir(CLIPS)
        if f.startswith("abra_") and "_test" not in f
        and os.path.getsize(os.path.join(CLIPS, f)) > 100_000  # skip truncated pulls only
    )
    if not clips:
        print("no batch clips found", file=sys.stderr)
        return 1
    print(f"valid clips: {len(clips)}")

    made = []
    for idx, name in enumerate(clips):
        frame = first_frame(os.path.join(CLIPS, name), tmp)
        # this batch is the DAY set (menu spec keeps night as a separate pass)
        night = os.environ.get("ABRA_NIGHT") == "1"
        out = build(frame, wands[night], night=night)
        stem = name.replace("_00001_.mp4", "")
        p = os.path.join(OUT, f"kf_{stem}.png")
        out.save(p, optimize=True)
        made.append(p)

    if os.path.exists(tmp):
        os.remove(tmp)

    print(f"keyframes built: {len(made)}")
    sample = Image.open(made[0])
    print("sample size:", sample.size, "div32:", sample.width % 32 == 0 and sample.height % 32 == 0)
    total = sum(os.path.getsize(p) for p in made)
    print(f"total bytes: {total}")
    for p in made[:3]:
        print('  ', p, os.path.getsize(p))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
