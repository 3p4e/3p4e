#!/usr/bin/env python3
"""BIG DOGMA studio outro (owner rule 2026-12-23, see CLAUDE.md "Film delivery rules"). PROPOSAL pending owner approval.
6 s, 1920x1080, 24 fps. The approved stacked lockup (owner 5 Dec 2026: BD mark + BIG / DOGMA / AI STUDIO | MK on three rows; brand/lockup_mark_stack_3000.png, 9:16: lockup_mark_stack_vertical_1600.png) is revealed by two different glitches:
(1) a block-tear reveal (mosaic blocks snap in, displaced and colour-tinted, with scanline flicker), then (2) a gold scan-bar tear with flicker; it settles to the exact logo.
Then an English film line, and as the very last frames the studio website and email. All outro text is English.
  make_outro.py "<film line in English>" <out.mp4> [--portrait] [--still out.png] [--sheet out.png]   (--portrait: 1080x1920 for 9:16 films)
A video file cannot hold a live link: the website is shown as text; wherever the film plays in a page or email, wrap it in a real link."""
import sys, os, math, random, subprocess
from PIL import ImageChops, Image, ImageDraw, ImageFont
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "..", "brand"); PORTRAIT = "--portrait" in sys.argv
W, H, FPS, DUR = (1080, 1920, 24, 6.0) if PORTRAIT else (1920, 1080, 24, 6.0)
# Layout rules (research, see CLAUDE.md): keep everything inside the inner 80% of the frame (10% margin each side), one clear priority (the website,
# as a gold button), email second, phone-legible sizes: button text ~6-7% of frame height, email ~4.4%. 9:16 keeps all content above ~80% height
# (social player controls). Logo = the owner-approved stacked lockup (BIG / DOGMA / AI STUDIO | MK beside the mark; 9:16: mark above).
LY = dict(logo="lockup_mark_stack_vertical_1600.png", logo_w=520, oy=280, btn_h=124, web_f=70, mail_f=46, TEXT_K=0.92, OFF=(60, 166, 240, 410, 534)) if PORTRAIT else \
     dict(logo="lockup_mark_stack_3000.png", logo_w=980, oy=112, btn_h=118, web_f=66, mail_f=48, TEXT_K=0.88, OFF=(40, 140, 226, 384, 488))
# TEXT_K: the BIG / DOGMA / AI STUDIO | MK block is drawn a little smaller than the BD mark (16:9: block height = 88% of mark height; 9:16: block width = 92% of mark width)
BG, GOLD, WHITE, GREY = (13, 13, 15), (242, 193, 78), (242, 240, 234), (150, 150, 155)
# Brand disclaimer (owner request 2026-12-23, English only): films may show branded cars, luxury items, wine. Wording is a studio statement, not legal advice.
DISCLAIMER = ("Studio demonstration. AI-generated; not an advertisement for any brand.",
              "Not commissioned, sponsored or endorsed by any brand shown. All names belong to their owners.")
WEB, MAIL = "bigdogma.tech", "inf.unit@bigdogma.tech"
F = lambda n, s: ImageFont.truetype(os.path.join(B, "fonts", n), s)
cl = lambda v, a=0.0, b=1.0: max(a, min(b, v))
ss = lambda t: t * t * (3 - 2 * t)
def prog(t, s, d): return cl((t - s) / d)
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def ctext(im, y, t, font, fill, spacing=0):
    d = ImageDraw.Draw(im); w = d.textlength(t, font=font) + spacing * (len(t) - 1); x = (W - w) / 2
    if spacing:
        for ch in t: d.text((x, y), ch, font=font, fill=fill); x += d.textlength(ch, font=font) + spacing
    else: d.text((x, y), t, font=font, fill=fill)
def fade(img, a):
    if a >= 1: return img
    r, g, b, al = img.split(); return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
def runs_of(mask1d, minw=4):
    runs, s = [], None
    for x, v in enumerate(mask1d):
        if v and s is None: s = x
        if not v and s is not None:
            if x - s >= minw: runs.append((s, x))
            s = None
    if s is not None: runs.append((s, len(mask1d)))
    return runs
FLAME = None
def split_logo():
    """-> dict(mark, text, w, h, rows): RGBA layers of one composed lockup (gold BD mark; text block = BIG, DOGMA, AI STUDIO | MK scaled to TEXT_K of the mark) and the text's row range."""
    lg = Image.open(os.path.join(B, LY["logo"])).convert("RGBA"); lg = lg.crop(lg.getbbox()); lg = lg.resize((LY["logo_w"], int(lg.height * LY["logo_w"] / lg.width)), Image.LANCZOS)
    arr = np.array(lg); al = arr[:, :, 3] > 20; gold = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 140) & (arr[:, :, 2] < 150) & al; white = al & ~gold
    if PORTRAIT: cut = int(np.where(white.any(axis=1))[0].min()) - 6; mk, tx = lg.crop((0, 0, lg.width, cut)), lg.crop((0, cut, lg.width, lg.height))
    else: cut = int(np.where(white.any(axis=0))[0].min()) - 6; mk, tx = lg.crop((0, 0, cut, lg.height)), lg.crop((cut, 0, lg.width, lg.height))
    mk, tx = mk.crop(mk.getbbox()), tx.crop(tx.getbbox())
    k = LY["TEXT_K"] * (mk.width / tx.width if PORTRAIT else mk.height / tx.height); tx = tx.resize((int(tx.width * k), int(tx.height * k)), Image.LANCZOS)
    gap = int(LY["logo_w"] * (0.075 if PORTRAIT else 0.06))
    if PORTRAIT:
        w, h = max(mk.width, tx.width), mk.height + gap + tx.height; mx, my, tx_, ty_ = (w - mk.width) // 2, 0, (w - tx.width) // 2, mk.height + gap
    else:
        w, h = mk.width + gap + tx.width, max(mk.height, tx.height); mx, my, tx_, ty_ = 0, (h - mk.height) // 2, mk.width + gap, (h - tx.height) // 2
    M = Image.new("RGBA", (w, h), (0, 0, 0, 0)); M.alpha_composite(mk, (mx, my)); T = Image.new("RGBA", (w, h), (0, 0, 0, 0)); T.alpha_composite(tx, (tx_, ty_))
    return dict(mark=M, text=T, w=w, h=h, rows=(ty_, ty_ + tx.height))

def button(text, h, fsize):
    f = F("RussoOne-400.ttf", fsize); d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4))); tw = d0.textlength(text, font=f); tri = int(h * .30); pad = int(h * .62); gap = int(h * .26)
    w = int(pad + tri + gap + tw + pad); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(h * .2), fill=GOLD)
    cx, cy = pad, h // 2; d.polygon([(cx, cy - tri * .62), (cx, cy + tri * .62), (cx + tri, cy)], fill=BG)   # play triangle, the studio mark's own shape
    d.text((pad + tri + gap, h / 2), text, font=f, fill=BG, anchor="lm"); return im

def static_layers(line):
    L = {}
    b = layer(); ctext(b, LY["line"], line, F("Oswald-600.ttf", 54 if not PORTRAIT else 50), WHITE); L["line"] = b
    c = layer(); ctext(c, LY["cta"], "Your brand deserves a film like this.", F("Oswald-400.ttf", 38 if not PORTRAIT else 36), (200, 200, 205)); L["cta"] = c
    e = layer(); bt = button(WEB, LY["btn_h"], LY["web_f"]); e.alpha_composite(bt, ((W - bt.width) // 2, LY["btn"])); L["web"] = e
    m = layer(); ctext(m, LY["mail"], MAIL, F("Oswald-600.ttf", LY["mail_f"]), WHITE, spacing=1.5); L["mail"] = m
    n = layer(); fn = F("Oswald-400.ttf", 24)
    for i, tx in enumerate(DISCLAIMER): ctext(n, LY["note"] + i * 32, tx, fn, GREY)
    L["note"] = n
    return L
T_ST = {"line": (1.9, .6), "cta": (2.7, .5), "web": (3.0, .6), "mail": (3.6, .6), "note": (.8, .6)}   # the disclaimer is on screen from 0.8 s to the end

def shx(a, dx):
    """horizontal shift without wrap-around (no pixels leak to the other side of the frame)"""
    o = np.zeros_like(a)
    if dx > 0: o[:, dx:] = a[:, :-dx]
    elif dx < 0: o[:, :dx] = a[:, -dx:]
    else: o = a.copy()
    return o
def glitch_a(T, t, seed=3):
    """Glitch 1, block-tear reveal 0.5-1.35 s: mosaic blocks of the text snap in at random; freshly snapped blocks are displaced sideways and colour-tinted
    (cyan / magenta), with scanline flicker until the reveal completes. Exact logo afterwards."""
    p = prog(t, .5, .85)
    if p <= 0: return Image.new("RGBA", T.size, (0, 0, 0, 0))
    if p >= 1: return T
    arr = np.array(T); h, w = arr.shape[:2]; bs = 20; gy, gx = -(-h // bs), -(-w // bs)
    r = np.random.RandomState(seed).rand(gy, gx); thr = ss(p) * 1.18
    full = np.kron(r, np.ones((bs, bs)))[:h, :w]; rev = full < thr; fresh = rev & (full > thr - 0.17)
    rr = random.Random(int(t * FPS) * 131 + seed); dx = rr.choice([-1, 1]) * rr.randint(18, 44)
    out = arr.copy(); out[~rev] = 0
    sh = shx(arr, dx); tint = sh.copy(); gold = (242, 193, 78) if rr.random() < .6 else (255, 228, 160); m = tint[:, :, 3] > 0
    tint[m, 0], tint[m, 1], tint[m, 2] = gold                      # freshly snapped blocks flash studio gold (brand colours only)
    out[fresh] = tint[fresh]
    sl = np.ones(h); sl[::4] = 0.55; out[:, :, 3] = (out[:, :, 3] * sl[:, None] * (0.8 + 0.2 * rr.random())).astype(np.uint8)
    return Image.fromarray(out)
def glitch_b(word, rows, t, seed):
    """Glitch 2, gold scan-bar tear (1.45-1.95 s) + flicker echo (2.0-2.12 s): a bright gold bar sweeps down the text; inside the bar the text is torn sideways and
    turned gold, with a short vertical-hold jump and alpha flicker. Brand colours only (gold / warm white)."""
    if 2.0 <= t < 2.12:
        rr = random.Random(int(t * FPS) * 31 + seed); arr = np.array(word); arr[:, :, 3] = (arr[:, :, 3] * rr.choice([0.35, 0.7, 0.5])).astype(np.uint8); return Image.fromarray(arr)
    if not (1.45 <= t < 1.95): return word
    rr = random.Random(int(t * FPS) * 7919 + seed); arr = np.array(word); y0, y1 = rows; p = (t - 1.45) / 0.5
    bh = max(40, (y1 - y0) // 4); by = int(y0 - bh + (y1 - y0 + bh) * ss(p)); a0, a1 = max(0, by), min(arr.shape[0], by + bh)
    out = arr.copy()
    if a1 > a0:
        band = shx(arr[a0:a1], rr.choice([-1, 1]) * rr.randint(26, 60)); m = band[:, :, 3] > 0
        band[m, 0], band[m, 1], band[m, 2] = 242, 193, 78; out[a0:a1] = band
        ghost = shx(arr[a0:a1], rr.randint(-14, 14)); g = (ghost[:, :, 3] > 0) & ~m; out[a0:a1][g] = ghost[g]
    if rr.random() < .3: out = np.roll(out, rr.choice([-12, 12]), axis=0)                 # vertical-hold jump
    out[:, :, 3] = (out[:, :, 3] * (0.55 if rr.random() < .22 else 1.0)).astype(np.uint8)
    return Image.fromarray(out)
def flame_frames(path, P, ox, oy):
    """Owner 2026-12-24: the smoke-reveal BD animation replaces the static mark (--flame <smoke_reveal.mp4>). Frames are scaled so the glowing mark
    matches the static mark's box, edges feathered, and returned as full-frame layers on black for a screen blend."""
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=24", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    last = a[-1].astype(int); hot = (last[:, :, 0] > 120) & (last[:, :, 0] - last[:, :, 2] > 50)          # the glowing strokes, not the smoke
    ys, xs = np.where(hot); x0, x1, y0, y1 = np.percentile(xs, .5), np.percentile(xs, 99.5), np.percentile(ys, .5), np.percentile(ys, 99.5)
    mx0, my0, mx1, my1 = P["mark"].getbbox(); k = min((mx1 - mx0) / (x1 - x0), (my1 - my0) / (y1 - y0))
    nw, nh = int(w * k), int(h * k); cx, cy = ox + (mx0 + mx1) / 2, oy + (my0 + my1) / 2
    px, py = int(cx - (x0 + x1) / 2 * k), int(cy - (y0 + y1) / 2 * k)
    yy, xx = np.mgrid[0:nh, 0:nw]; fx = np.clip(np.minimum(xx, nw - 1 - xx) / (nw * .12), 0, 1); fy = np.clip(np.minimum(yy / (nh * .24), (nh - 1 - yy) / (nh * .14)), 0, 1)
    mask = (fx * fy)[:, :, None]; out = []
    for f in a:
        im = np.asarray(Image.fromarray(f).resize((nw, nh), Image.LANCZOS), np.float32)
        im = np.clip(im - 6, 0, 255) * mask                                                                  # crush the master's near-black
        c = Image.new("RGB", (W, H)); c.paste(Image.fromarray(im.astype(np.uint8)), (px, py)); out.append(c)
    return out
def render_frame(t, P, L, seed):
    fr = Image.new("RGBA", (W, H), BG + (255,)); ox, oy = (W - P["w"]) // 2, LY["oy"]
    if FLAME:
        n = len(FLAME); i = int(max(0.0, t - .15) * FPS); tail = 30
        if i >= n: j = (i - n) % (2 * tail); i = n - 1 - (j if j < tail else 2 * tail - 1 - j)                 # ping-pong the settled flames
        fl = FLAME[i] if t >= .15 else Image.new("RGB", (W, H))
        fr = ImageChops.screen(fr.convert("RGB"), fl).convert("RGBA")
    else: fr.alpha_composite(fade(P["mark"], ss(prog(t, .2, .7))), (ox, oy))
    word = glitch_a(P["text"], t) if t < 1.35 else P["text"]
    word = glitch_b(word, P["rows"], t, seed)
    fr.alpha_composite(word, (ox, oy))
    for k_, (s, d) in T_ST.items(): fr.alpha_composite(fade(L[k_], ss(prog(t, s, d))))
    f = ss(prog(t, 0, .35))
    return Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, f) if f < 1 else fr
def main():
    line, out = sys.argv[1], sys.argv[2]; P = split_logo(); bot = LY["oy"] + P["h"]
    if PORTRAIT: LY["oy"] = max(180, int((H - (P["h"] + LY["OFF"][4] + 40)) / 2) - 30); bot = LY["oy"] + P["h"]
    LY["line"], LY["cta"], LY["btn"], LY["mail"], LY["note"] = [bot + o for o in LY["OFF"][:1] + LY["OFF"][1:2] + LY["OFF"][2:5]]
    L = static_layers(line); n = int(DUR * FPS)
    global FLAME
    fm = sys.argv[sys.argv.index("--flame") + 1] if "--flame" in sys.argv else os.path.join(B, "smoke_reveal.mp4")     # owner-approved default, 2026-12-24
    if "--static" not in sys.argv: FLAME = flame_frames(fm, P, (W - P["w"]) // 2, LY["oy"])
    if "--still" in sys.argv: render_frame(5.9, P, L, 1).convert("RGB").save(sys.argv[sys.argv.index("--still") + 1])
    if "--sheet" in sys.argv:
        ts = [.55, .75, .95, 1.2, 1.5, 1.65, 2.0, 2.4]; ch = P["h"] + 40; tiles = [render_frame(t, P, L, 1).convert("RGB").crop((W // 2 - 560, LY["oy"] - 20, W // 2 + 560, LY["oy"] + ch - 20)).resize((660, int(ch * 660 / 1120))) for t in ts]
        th = tiles[0].height; sh = Image.new("RGB", (1320, th * 4)); [sh.paste(im, ((i % 2) * 660, (i // 2) * th)) for i, im in enumerate(tiles)]; sh.save(sys.argv[sys.argv.index("--sheet") + 1])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(render_frame(i / FPS, P, L, 1).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
main()
