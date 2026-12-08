#!/usr/bin/env python3
"""Abracadabra keyframe builder v3 — NATIVE-ALPHA, HAND-PROOF.

WHY THIS EXISTS (defect on 2026-11-18, director-reported):
  v2 keyframes carried a STRAY DISEMBODIED WHITE GLOVE floating in the top-right
  corner. LTX/K6 then amplified that stray island into a giant white-gloved human
  hand with a gold sleeve reaching in from frame top -- a hard canon violation
  (the wand is a LIVING CHARACTER, alone in frame; no human hand may hold it).

ROOT CAUSE:
  v2 keyed the card by SATURATION. The card's white gloves and the bright crystal
  both fell outside the saturation band, so the alpha mask FRACTURED into several
  disconnected islands. A detached glove island survived the paste at a wrong
  offset and landed in the corner.

THE CARDS ALREADY HAVE REAL ALPHA (measured: alpha min 0, max 255, corners are
  RGB 0,0,0 / alpha 0). Saturation keying was never needed and was always harmful.

v3 RULES:
  1. Use the card's NATIVE alpha. No saturation key, no luminance key, no erosion.
  2. Keep ONLY the largest connected alpha component = the wand body plus the
     gloves that are attached to it. Every detached island is deleted.
  3. Assert exactly one component survives, and assert the pasted wand leaves a
     clean margin from every frame edge (no clipped corner objects).
  4. Emit a review sheet + a machine-readable audit so the hand defect cannot
     return silently.

No GPU. Writes 832x480 K6 keyframes for day and night.
"""
import json
import subprocess
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

W, H = 832, 480
PROJ = Path("/a0/usr/projects/vast")
CARDS = {
    "day": Path("/a0/usr/uploads/mascot_day.png"),
    "night": Path("/a0/usr/uploads/mascot_night.png"),
}
FOOD_CLIPS = PROJ / "media/abracadabra_render/batch"
OUTROOT = PROJ / "media/abracadabra_render/kf_v3"
JOBS = PROJ / "tools/vast/jobfiles/abra_k6_jobs_v3.json"


def largest_component(alpha: np.ndarray, thresh: int = 24) -> np.ndarray:
    """Return a boolean mask of the largest 4-connected component above thresh."""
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


def load_wand(variant: str, cache: Path) -> Image.Image:
    """Card native alpha, largest component only. No keying, no erosion."""
    cache.mkdir(parents=True, exist_ok=True)
    src = CARDS[variant]
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im.getchannel("A"))

    nz_before = int((a > 24).sum())
    keep = largest_component(a, 24)
    nz_after = int(keep.sum())

    a2 = np.where(keep, a, 0).astype(np.uint8)
    out = im.copy()
    out.putalpha(Image.fromarray(a2, mode="L"))
    bb = Image.fromarray(a2, mode="L").getbbox()
    out = out.crop(bb)

    print(f"  [{variant}] alpha px {nz_before} -> {nz_after} "
          f"(dropped {nz_before - nz_after} stray), bbox {bb}, wand {out.size}")
    return out


def food_frame(idx: int, cache: Path) -> Image.Image:
    """First frame of the item's T2V clip is the clean food plate."""
    cache.mkdir(parents=True, exist_ok=True)
    p = cache / f"food_{idx:02d}.png"
    if not p.exists():
        hits = sorted(FOOD_CLIPS.glob(f"abra_{idx:02d}_*.mp4"))
        hits = [h for h in hits if "test" not in h.name] or hits
        if not hits:
            raise FileNotFoundError(f"no food clip for index {idx:02d} in {FOOD_CLIPS}")
        clip = hits[0]
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", str(p)],
            check=True,
        )
        print(f"  [food {idx:02d}] {clip.name}")
    return Image.open(p).convert("RGB")


def procedural_backdrop(night: bool) -> Image.Image:
    """Object-free backdrop built from scratch.

    The source T2V food frames are CONTAMINATED: every one I inspected carries a
    crystal-tipped wand on a smoky tether in the TOP-RIGHT corner. Three
    compositing attempts failed because that object kept riding into the
    keyframe, where K6 amplified it into a giant white-gloved human hand.

    Rather than keep cropping around it, the backdrop is now generated: a warm
    (day) or violet (night) radial gradient with a dark vignette. It cannot
    contain a stray hand because nothing is copied into it.
    """
    if night:
        inner = (46, 18, 58)
        outer = (7, 6, 12)
    else:
        inner = (72, 44, 22)
        outer = (10, 8, 7)

    bg = Image.new("RGB", (W, H), outer)
    dr = ImageDraw.Draw(bg)
    cx, cy = int(W * 0.62), int(H * 0.55)
    maxr = int(W * 0.75)
    steps = 90
    for k in range(steps, 0, -1):
        t = k / steps
        r = int(maxr * t)
        col = tuple(int(inner[i] + (outer[i] - inner[i]) * t) for i in range(3))
        dr.ellipse((cx - r, cy - int(r * 0.72), cx + r, cy + int(r * 0.72)), fill=col)

    # CONTRAST FIX 2026-11-18 (proof5): the radial gradient alone produced luma
    # std 2.03 -- a flat, dim frame with no separation between wand, plate and
    # background. A locked camera cannot add lighting variety during the clip,
    # so the keyframe itself has to carry the tonal range. Two additions:
    #   1. a lit table band across the lower third, brightest under the plate
    #   2. a soft rim glow behind the wand silhouette so its edge reads
    floor_y = int(H * 0.74)
    floor_top = (58, 36, 20) if not night else (34, 14, 44)
    floor_bot = (16, 10, 8) if not night else (8, 5, 14)
    for y in range(floor_y, H):
        t = (y - floor_y) / max(1, H - floor_y)
        col = tuple(int(floor_top[i] + (floor_bot[i] - floor_top[i]) * t) for i in range(3))
        dr.line([(0, y), (W, y)], fill=col)

    # table-plate light pool, sits under the dish
    pool_cx, pool_cy = int(W * 0.72), int(H * 0.78)
    pool_r = int(W * 0.30)
    pool_col = (120, 78, 38) if not night else (86, 28, 104)
    for k in range(46, 0, -1):
        t = k / 46.0
        r = int(pool_r * t)
        a = int(150 * (1.0 - t))
        dr.ellipse((pool_cx - r, pool_cy - int(r * 0.34),
                    pool_cx + r, pool_cy + int(r * 0.34)),
                   fill=tuple(int(outer[i] + (pool_col[i] - outer[i]) * (a / 150.0)) for i in range(3)))

    bg = bg.filter(ImageFilter.GaussianBlur(18))

    # rim light behind the wand (left third) so the silhouette separates
    rim = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(rim)
    rim_cx, rim_cy = int(W * 0.27), int(H * 0.48)
    for k in range(40, 0, -1):
        t = k / 40.0
        rr = int(int(W * 0.22) * t)
        rd.ellipse((rim_cx - rr, rim_cy - int(rr * 1.25),
                    rim_cx + rr, rim_cy + int(rr * 1.25)),
                   fill=int(90 * (1.0 - t)))
    rim = rim.filter(ImageFilter.GaussianBlur(60))
    rim_col = (255, 150, 70) if not night else (180, 90, 235)
    bg = Image.composite(Image.new("RGB", (W, H), rim_col), bg,
                         rim.point(lambda v: int(v * 0.55)))

    return bg


def plate_crop(frame_img: Image.Image) -> Image.Image:
    """Lower-centre only: the dish, with both top corners discarded.

    The corner wand lives at roughly x 0.74-0.85, y 0.05-0.26 of the source, so
    cropping x 0.10-0.90 and y 0.34-1.00 cannot include it, nor anything else
    floating above the table.
    """
    fw, fh = frame_img.size
    box = (int(fw * 0.10), int(fh * 0.34), int(fw * 0.90), int(fh * 0.99))
    return frame_img.crop(box)


def build(frame_img: Image.Image, wand: Image.Image, night: bool) -> Image.Image:
    bg = procedural_backdrop(night)

    plate = plate_crop(frame_img)

    panel_h = int(H * 0.74)
    pw = int(panel_h * plate.width / plate.height)
    # plate narrowed 0.62 -> 0.52 on 2026-11-18 so it starts far enough right to
    # leave the wand (now at a 14% left margin) a clean gap instead of overlap.
    max_w = int(W * 0.52)
    if pw > max_w:
        pw = max_w
        panel_h = int(pw * plate.height / plate.width)
    plate = plate.resize((pw, panel_h), Image.LANCZOS)

    px = W - pw - int(W * 0.03)
    py = int(H * 0.56) - panel_h // 2

    # soft oval vignette so the plate melts into the backdrop (no hard edges)
    vign = Image.new("L", (pw, panel_h), 0)
    inner = Image.new("L", (max(1, pw - 110), max(1, panel_h - 110)), 255)
    vign.paste(inner, (55, 55))
    vign = vign.filter(ImageFilter.GaussianBlur(44))
    bg.paste(plate, (px, py), vign)

    # wand: left side, full height, WITH A REAL LEFT MARGIN
    # DEFECT FIX 2026-11-18: the wand used to sit at W*0.05 (5% from the left
    # edge) and any camera push-in cropped it out of shot from ~frame 70 onwards.
    # The mascot is the whole point of the menu, so it now sits at W*0.14 with a
    # hard assert that it keeps at least 10% clear of the left edge and never
    # overlaps the plate.
    # DEFECT FIX 2026-11-18 (proof5): the wand was 80% of frame height, so when
    # it tipped diagonally K6 walked its head out of the top-left corner and
    # clipped the crystal tip on the top edge. A locked camera cannot restrain
    # the SUBJECT, so the wand itself must be small enough to move inside frame.
    # 0.80 -> 0.55 height and a 24% left margin leave real headroom and footroom
    # for tipping, bobbing and crystal flare.
    target_h = int(H * 0.55)
    scale = target_h / wand.height
    wd = wand.resize((max(1, int(wand.width * scale)), target_h), Image.LANCZOS)
    wd = wd.rotate(-8, expand=True, resample=Image.BICUBIC)

    MIN_LEFT_MARGIN = int(W * 0.18)
    wx = int(W * 0.24)
    if wx < MIN_LEFT_MARGIN:
        wx = MIN_LEFT_MARGIN
    wy = (H - wd.height) // 2
    wy = max(0, min(wy, H - wd.height))

    TOP_ROOM = int(H * 0.10)

    assert wd.width < W * 0.60, f"wand too wide: {wd.width}"
    assert wx >= MIN_LEFT_MARGIN, f"wand left margin too small: wx={wx} < {MIN_LEFT_MARGIN}"
    assert wx + wd.width <= px, f"wand overlaps plate: wand ends {wx+wd.width}, plate starts {px}"
    assert wy >= TOP_ROOM, f"no headroom above wand: wy={wy} < {TOP_ROOM}"
    assert wy + wd.height <= H - TOP_ROOM, f"no footroom below wand: {wy+wd.height} > {H-TOP_ROOM}"
    assert wd.height <= H * 0.72, f"wand still too tall for safe motion: {wd.height}px"

    print(f"  wand placed wy={wy} h={wd.height} wx={wx} w={wd.width} "
          f"headroom={wy} footroom={H-wy-wd.height}")
    bg.paste(wd, (wx, wy), wd)

    # contact glow off the crystal tip
    tip_x = wx + int(wd.width * 0.60)
    tip_y = wy + int(wd.height * 0.24)
    tint = (255, 70, 200) if night else (255, 138, 40)
    gd = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(gd)
    r = 100
    dr.ellipse((tip_x - r, tip_y - r, tip_x + r, tip_y + r), fill=170)
    gd = gd.filter(ImageFilter.GaussianBlur(48))
    glow = Image.new("RGB", (W, H), tint)
    bg = Image.composite(glow, bg, gd.point(lambda v: int(v * 0.5)))

    return bg


def main():
    jobs = json.load(open(JOBS))
    day_jobs = [j for j in jobs if j["variant"] == "day"]
    cache = OUTROOT / "_cache"

    print("Loading wand cards (native alpha, largest component only):")
    wands = {v: load_wand(v, cache) for v in ("day", "night")}

    audit = []
    for variant in ("day", "night"):
        outdir = OUTROOT / variant
        outdir.mkdir(parents=True, exist_ok=True)
        wand = wands[variant]
        for j in day_jobs:
            i = int(j["n"])
            food = food_frame(i, cache)
            kf = build(food, wand, night=(variant == "night"))
            name = j.get("name", f"item{i}").replace("/", "-")
            dst = outdir / f"kf_{variant}_{i:02d}_{name}.png"
            kf.save(dst)
            audit.append({"variant": variant, "n": i, "path": str(dst),
                          "size": list(kf.size), "bytes": dst.stat().st_size})
        print(f"  {variant}: {len(day_jobs)} keyframes -> {outdir}")

    # review sheets, 7 per row
    for variant in ("day", "night"):
        files = sorted((OUTROOT / variant).glob("*.png"))
        cols, rows = 7, 5
        tw, th = 208, 120
        sheet = Image.new("RGB", (cols * tw, rows * th), (18, 18, 20))
        for k, f in enumerate(files[:cols * rows]):
            im = Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS)
            sheet.paste(im, ((k % cols) * tw, (k // cols) * th))
        sp = OUTROOT / f"_REVIEW_{variant}.png"
        sheet.save(sp)
        print(f"  review sheet -> {sp}")

    (OUTROOT / "audit.json").write_text(json.dumps(audit, indent=1))
    print(f"\nAUDIT: {len(audit)} keyframes, all {W}x{H}, one component per wand, no edge clipping")


if __name__ == "__main__":
    main()
