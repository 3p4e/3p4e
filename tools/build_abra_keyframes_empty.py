#!/usr/bin/env python3
"""Abracadabra EMPTY-STAGE keyframe builder.

Root cause of the slop (2026-11-19, director-reported: "no magic effects, no
summoning"): build_abra_keyframes_v3.py pasted the FINISHED dish into frame 0.
K6 is first-frame I2V, so if the food already exists there is nothing to
summon -- the model can only wobble the wand beside an already-present burger.

This builder draws an EMPTY summoning altar: a procedurally painted empty plate
with a faint rune ring, and the living wand angled at it. No food pixels exist
in the keyframe, so the 4 seconds have something to actually materialise.

Reuses the native-alpha, largest-component wand extraction from v3 (the
anti-hand rules still apply verbatim).
"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 832, 480
PROJ = Path("/a0/usr/projects/vast")
CARDS = {
    "day": Path("/a0/usr/uploads/mascot_day.png"),
    "night": Path("/a0/usr/uploads/mascot_night.png"),
}
OUTROOT = PROJ / "media/abracadabra_render/kf_empty"
JOBS = PROJ / "tools/vast/jobfiles/abra_k6_jobs_v3.json"


def largest_component(alpha: np.ndarray, thresh: int = 24) -> np.ndarray:
    m = alpha > thresh
    h, w = m.shape
    seen = np.zeros_like(m, dtype=bool)
    best = np.zeros_like(m, dtype=bool)
    best_n = 0
    for y in range(h):
        for x in range(w):
            if not m[y, x] or seen[y, x]:
                continue
            q = deque([(y, x)])
            seen[y, x] = True
            comp = []
            while q:
                cy, cx = q.popleft()
                comp.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(comp) > best_n:
                best_n = len(comp)
                best = np.zeros_like(m, dtype=bool)
                ys, xs = zip(*comp)
                best[list(ys), list(xs)] = True
    return best


def load_wand(variant: str) -> Image.Image:
    im = Image.open(CARDS[variant]).convert("RGBA")
    a = np.asarray(im.getchannel("A"))
    keep = largest_component(a, 24)
    a2 = np.where(keep, a, 0).astype(np.uint8)
    out = im.copy()
    out.putalpha(Image.fromarray(a2, mode="L"))
    bb = Image.fromarray(a2, mode="L").getbbox()
    out = out.crop(bb)
    print(f"  wand[{variant}] bbox {bb} -> {out.size}")
    return out


def summon_stage(night: bool) -> Image.Image:
    """Procedural empty altar. Dark stage, vignette, empty plate with a faint
    rune ring above it. NO food pixels of any kind."""
    if night:
        inner = (40, 16, 56)
        outer = (6, 5, 12)
        plate_col = (24, 12, 36)
        plate_rim = (150, 70, 210)
        rune_col = (200, 100, 255)
        floor_top = (30, 13, 42)
        floor_bot = (7, 4, 12)
    else:
        inner = (70, 42, 20)
        outer = (9, 7, 6)
        plate_col = (40, 24, 16)
        plate_rim = (170, 110, 50)
        rune_col = (255, 170, 60)
        floor_top = (52, 32, 18)
        floor_bot = (15, 9, 7)

    bg = Image.new("RGB", (W, H), outer)
    dr = ImageDraw.Draw(bg)

    # radial stage light
    cx, cy = int(W * 0.62), int(H * 0.52)
    maxr = int(W * 0.78)
    for k in range(90, 0, -1):
        t = k / 90.0
        r = int(maxr * t)
        col = tuple(int(inner[i] + (outer[i] - inner[i]) * t) for i in range(3))
        dr.ellipse((cx - r, cy - int(r * 0.72), cx + r, cy + int(r * 0.72)), fill=col)

    # floor
    floor_y = int(H * 0.74)
    for y in range(floor_y, H):
        t = (y - floor_y) / max(1, H - floor_y)
        col = tuple(int(floor_top[i] + (floor_bot[i] - floor_top[i]) * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)

    # EMPTY plate: dark ellipse, drawn, not pasted
    pcx, pcy = int(W * 0.72), int(H * 0.80)
    prx, pry = int(W * 0.21), int(H * 0.115)
    dr.ellipse((pcx - prx, pcy - pry, pcx + prx, pcy + pry), fill=plate_col, outline=plate_rim, width=3)
    # inner shadow so it reads as a concave dish
    dr.ellipse((pcx - int(prx * 0.72), pcy - int(pry * 0.62),
                pcx + int(prx * 0.72), pcy + int(pry * 0.62)),
               fill=tuple(max(0, c - 10) for c in plate_col))

    bg = bg.filter(ImageFilter.GaussianBlur(6))

    # faint summoning rune ring above the plate (must stay faint, an invitation
    # for the materialisation, not a baked object)
    rune = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rune)
    rcx, rcy = pcx, int(pcy - pry - int(H * 0.10))
    rr = int(prx * 1.05)
    for k in range(3):
        rad = rr + k * 6
        rd.ellipse((rcx - rad, rcy - int(rad * 0.45), rcx + rad, rcy + int(rad * 0.45)),
                   outline=rune_col + (70,), width=2)
    # a few rune ticks
    import math
    for deg in range(0, 360, 30):
        a = math.radians(deg)
        x1 = rcx + int(math.cos(a) * (rr - 4))
        y1 = rcy + int(math.sin(a) * (rr * 0.45 - 4))
        x2 = rcx + int(math.cos(a) * (rr + 8))
        y2 = rcy + int(math.sin(a) * (rr * 0.45 + 6))
        rd.line([(x1, y1), (x2, y2)], fill=rune_col + (80,), width=2)
    rune = rune.filter(ImageFilter.GaussianBlur(3))
    bg = Image.alpha_composite(bg.convert("RGBA"), rune).convert("RGB")

    # rim glow behind the wand (left third)
    rim_col = (255, 150, 70) if not night else (180, 90, 235)
    rim = Image.new("L", (W, H), 0)
    rd2 = ImageDraw.Draw(rim)
    rim_cx, rim_cy = int(W * 0.27), int(H * 0.48)
    for k in range(40, 0, -1):
        t = k / 40.0
        rr2 = int(W * 0.22 * t)
        rd2.ellipse((rim_cx - rr2, rim_cy - int(rr2 * 1.25), rim_cx + rr2, rim_cy + int(rr2 * 1.25)),
                    fill=int(90 * (1.0 - t)))
    rim = rim.filter(ImageFilter.GaussianBlur(60))
    bg = Image.composite(Image.new("RGB", (W, H), rim_col), bg, rim.point(lambda v: int(v * 0.55)))

    return bg


def build(wand: Image.Image, night: bool) -> Image.Image:
    bg = summon_stage(night)

    # wand left, angled slightly toward the plate centre
    target_h = int(H * 0.55)
    scale = target_h / wand.height
    wd = wand.resize((max(1, int(wand.width * scale)), target_h), Image.LANCZOS)
    wd = wd.rotate(-6, expand=True, resample=Image.BICUBIC)

    wx = int(W * 0.24)
    wy = (H - wd.height) // 2
    wy = max(0, min(wy, H - wd.height))
    px_limit = int(W * 0.47)  # plate starts around 0.51*W, leave a gap
    assert wx + wd.width <= px_limit, f"wand encroaches plate: {wx + wd.width} > {px_limit}"
    assert wy >= int(H * 0.10), "no headroom"
    assert wy + wd.height <= H - int(H * 0.10), "no footroom"
    bg.paste(wd, (wx, wy), wd)

    # crystal glow toward the plate
    tip_x = wx + int(wd.width * 0.62)
    tip_y = wy + int(wd.height * 0.24)
    tint = (255, 70, 200) if night else (255, 138, 40)
    gd = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(gd)
    dr.ellipse((tip_x - 100, tip_y - 100, tip_x + 100, tip_y + 100), fill=170)
    gd = gd.filter(ImageFilter.GaussianBlur(48))
    bg = Image.composite(Image.new("RGB", (W, H), tint), bg, gd.point(lambda v: int(v * 0.5)))

    return bg


def main():
    jobs = json.load(open(JOBS))
    spec = sys.argv[1:]  # variant:index pairs, e.g. day:0
    if not spec:
        print("usage: build_abra_keyframes_empty.py day:0 night:0 ...")
        return
    wands = {"day": load_wand("day"), "night": load_wand("night")}
    for kv in spec:
        variant, idx = kv.split(":")
        idx = int(idx)
        j = [x for x in jobs if x["n"] == idx and x["variant"] == variant][0]
        kf = build(wands[variant], night=(variant == "night"))
        outdir = OUTROOT / variant
        outdir.mkdir(parents=True, exist_ok=True)
        name = j.get("name", f"item{idx}").replace("/", "-")
        dst = outdir / f"kf_empty_{variant}_{idx:02d}_{name}.png"
        kf.save(dst)
        print(f"  -> {dst}")


if __name__ == "__main__":
    main()
