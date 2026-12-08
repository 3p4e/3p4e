#!/usr/bin/env python3
"""Build Abracadabra I2V keyframes from the ORIGINAL repo wand assets.

Wand source = the deployed living-wand renders in the repo:
    projects/abracadabra-menu/assets/video/wand_idle_day.mp4
    projects/abracadabra-menu/assets/video/wand_idle_night.mp4
(540x720, 10 s, near-black backdrop -- measured 77.6% / 88.7% dark).

The portal screengrab (mascot_day.png) is NOT used: it carried a bright
rising-glow ring that pasted as a white halo around the wand.

Alpha is built from saturation (the wand is gold + warm crystal; the portal
glow is bright-but-grey), then ERODED by a few pixels to discard the
fringe so no ring survives, then softened.

Outputs, for both variants:
    media/abracadabra_render/kf/{variant}/kf_{variant}_{idx:02d}_{id}.png
and review sheets per variant. No GPU.
"""
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

W, H = 1280, 736  # must stay divisible by 32 for the LTX-2.5 VAE

PROJ = Path("/a0/usr/projects/vast")
MENU = PROJ / "projects/abracadabra-menu"
CLIPS = PROJ / "media/abracadabra_render/batch"
OUTROOT = PROJ / "media/abracadabra_render/kf"
SPEC = MENU / "clip_specification.json"

SOURCES = {
    "day": MENU / "assets/video/wand_idle_day.mp4",
    "night": MENU / "assets/video/wand_idle_night.mp4",
}
FRAME_T = "3.0"


def extract_wand(variant, cache_dir):
    """Pull one clean frame of the deployed wand from the repo video."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    p = cache_dir / f"wand_{variant}_t{FRAME_T}.png"
    if not p.exists():
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", FRAME_T, "-i", str(SOURCES[variant]),
             "-frames:v", "1", str(p)],
            check=True,
        )
    return Image.open(p).convert("RGB")


def key_wand(im, erode_px=3, sat_lo=0.13, sat_hi=0.44, white_val=0.55, white_sat=0.32):
    """Saturation key + alpha erosion so no bright fringe ring can survive."""
    hsv = np.asarray(im.convert("HSV")).astype(np.float32)
    S = hsv[:, :, 1] / 255.0
    V = hsv[:, :, 2] / 255.0

    core = np.clip((S - sat_lo) / (sat_hi - sat_lo), 0.0, 1.0)
    # bright + grey = portal glow / backdrop haze -> kill
    core = np.where((V >= white_val) & (S < white_sat), 0.0, core)
    # near-black backdrop -> kill
    core = np.where(V < 0.10, 0.0, core)

    alpha = Image.fromarray((core * 255).astype(np.uint8), mode="L")
    # ERODE: shrink by erode_px so fringe pixels are dropped entirely
    if erode_px > 0:
        k = erode_px * 2 + 1
        alpha = alpha.filter(ImageFilter.MinFilter(k))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.1))

    out = im.convert("RGBA")
    out.putalpha(alpha)
    bb = alpha.getbbox()
    if bb:
        out = out.crop(bb)
    return out


def first_frame(clip: Path, tmp: Path) -> Image.Image:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", str(tmp)],
        check=True,
    )
    return Image.open(tmp).convert("RGB")


def build(frame_img, wand_img, night=False):
    """Food plate in scene + the repo wand floating over it, tip toward the dish."""
    # 1. background: the food frame, blurred and darkened
    bg = frame_img.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(22))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    if night:
        bg = ImageEnhance.Color(bg).enhance(1.30)

    # 2. crisp dish inset with soft oval vignette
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

    vign = Image.new("L", (panel_w, panel_h), 0)
    inner = Image.new("L", (panel_w - 90, panel_h - 90), 255)
    vign.paste(inner, (45, 45))
    vign = vign.filter(ImageFilter.GaussianBlur(38))
    bg.paste(plate, (px, py), vign)

    # 3. the repo wand: upright, hovering just above the dish
    target_h = int(H * 0.78)
    scale = target_h / wand_img.height
    wand = wand_img.resize((max(1, int(wand_img.width * scale)), target_h), Image.LANCZOS)
    wand = wand.rotate(-10, expand=True, resample=Image.BICUBIC)

    tip_x = int(W * 0.52)
    tip_y = int(H * 0.30)
    wx = tip_x - wand.width // 2
    wy = tip_y - int(wand.height * 0.14)
    bg.paste(wand, (wx, wy), wand)

    # 4. contact glow under the tip
    tint = (255, 70, 200) if night else (255, 138, 40)
    gd = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(gd)
    r = 118
    dr.ellipse((tip_x - r, tip_y - r + 42, tip_x + r, tip_y + r + 42), fill=190)
    gd = gd.filter(ImageFilter.GaussianBlur(52))
    glow = Image.new("RGB", (W, H), tint)
    bg = Image.composite(Image.blend(bg, glow, 0.60), bg, gd)

    return bg


def halo_pct(im):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    h, w, _ = a.shape
    z = a[int(h * 0.05):int(h * 0.65), int(w * 0.28):int(w * 0.72)]
    return float(((z[:, :, 0] > 190) & (z[:, :, 1] > 175) & (z[:, :, 2] > 140)).mean() * 100)


def main():
    import json

    spec = json.load(open(SPEC))
    clips = spec["clips"]
    cache = PROJ / "media/abracadabra_render/wand_src"
    tmp = cache / "_tmp_food_frame.png"

    source_clips = sorted(
        f for f in os.listdir(CLIPS)
        if f.startswith("abra_") and "_test" not in f and (CLIPS / f).stat().st_size > 100_000
    )
    print(f"source clips: {len(source_clips)}")

    for variant in ("day", "night"):
        outdir = OUTROOT / variant
        outdir.mkdir(parents=True, exist_ok=True)
        for old in outdir.glob("*.png"):
            old.unlink()

        wand = key_wand(extract_wand(variant, cache))
        wand.save(cache / f"cut_{variant}_v2.png")
        print(f"[{variant}] wand cutout {wand.size}")

        made = []
        for idx, (clip, item) in enumerate(zip(source_clips, clips)):
            frame = first_frame(CLIPS / clip, tmp)
            out = build(frame, wand, night=(variant == "night"))
            p = outdir / f"kf_{variant}_{idx:02d}_{item['id']}.png"
            out.save(p, optimize=True)
            made.append(p)

        if tmp.exists():
            tmp.unlink()

        halos = [halo_pct(Image.open(p)) for p in made]
        print(f"[{variant}] built {len(made)} keyframes  halo mean {sum(halos)/len(halos):.2f}%  max {max(halos):.2f}%")

        # 2x2 review sheet
        picks = [made[0], made[6], made[14], made[22]]
        cw, chh = 640, 368
        sheet = Image.new("RGB", (cw * 2, chh * 2), "black")
        for n, p in enumerate(picks):
            im = Image.open(p).convert("RGB").resize((cw, chh), Image.LANCZOS)
            sheet.paste(im, ((n % 2) * cw, (n // 2) * chh))
        rp = OUTROOT / f"_REVIEW_{variant}.png"
        sheet.save(rp)
        print(f"[{variant}] review sheet {rp}")


if __name__ == "__main__":
    main()
