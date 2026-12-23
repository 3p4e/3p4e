#!/usr/bin/env python3
"""BIG DOGMA studio outro (owner rule 2026-12-23, see CLAUDE.md "Film delivery rules"). PROPOSAL pending owner approval.
6 s, 1920x1080, 24 fps. The approved stacked lockup (owner 5 Dec 2026: BD mark + BIG / DOGMA / AI STUDIO | MK on three rows; brand/lockup_mark_stack_3000.png, 9:16: lockup_mark_stack_vertical_1600.png) lands with the same kind of per-letter 3D flip
the studio page uses on its headings (perspective, rotateY/rotateX, drop-in), then a short RGB-split glitch burst and settles to the exact logo.
Then an English film line, and as the very last frames the studio website and email. All outro text is English.
  make_outro.py "<film line in English>" <out.mp4> [--portrait] [--still out.png] [--sheet out.png]   (--portrait: 1080x1920 for 9:16 films)
A video file cannot hold a live link: the website is shown as text; wherever the film plays in a page or email, wrap it in a real link."""
import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "..", "brand"); PORTRAIT = "--portrait" in sys.argv
W, H, FPS, DUR = (1080, 1920, 24, 6.0) if PORTRAIT else (1920, 1080, 24, 6.0)
# Layout rules (research, see CLAUDE.md): keep everything inside the inner 80% of the frame (10% margin each side), one clear priority (the website,
# as a gold button), email second, phone-legible sizes: button text ~6-7% of frame height, email ~4.4%. 9:16 keeps all content above ~80% height
# (social player controls). Logo = the owner-approved stacked lockup (BIG / DOGMA / AI STUDIO | MK beside the mark; 9:16: mark above).
LY = dict(logo="lockup_mark_stack_vertical_1600.png", logo_w=520, oy=280, line=1070, dash=0, cta=1176, btn=1250, btn_h=124, web_f=70, mail=1420, mail_f=46, note=1544) if PORTRAIT else \
     dict(logo="lockup_mark_stack_3000.png", logo_w=980, oy=112, line=468, dash=0, cta=568, btn=654, btn_h=118, web_f=66, mail=812, mail_f=48, note=916)
BG, GOLD, WHITE, GREY = (13, 13, 15), (242, 193, 78), (242, 240, 234), (150, 150, 155)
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
def split_logo():
    """lockup -> (resized lockup, white letters [(x, y, RGBA image)], gold layer (mark + AI STUDIO | MK), white bbox rows). Letters = connected column runs per text row."""
    lg = Image.open(os.path.join(B, LY["logo"])).convert("RGBA"); lg = lg.crop(lg.getbbox()); lg = lg.resize((LY["logo_w"], int(lg.height * LY["logo_w"] / lg.width)), Image.LANCZOS)
    arr = np.array(lg); al = arr[:, :, 3] > 20; gold = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 140) & (arr[:, :, 2] < 150) & al; white = al & ~gold
    letters = []
    for y0, y1 in runs_of(white.any(axis=1), 6):                       # BIG row, DOGMA row
        band = white[y0:y1]
        for a, b in runs_of(band.any(axis=0), 4):
            part = np.zeros_like(arr); m = np.zeros(white.shape, bool); m[y0:y1, a:b] = white[y0:y1, a:b]; part[m] = arr[m]
            letters.append((0, 0, Image.fromarray(part)))
    gp = arr.copy(); gp[~gold] = 0
    ys = np.where(white.any(axis=1))[0]
    return lg, letters, Image.fromarray(gp), (int(ys.min()), int(ys.max()))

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
    n = layer(); ctext(n, LY["note"], "Demo film. All shots are AI-generated.", F("Oswald-400.ttf", 24), GREY); L["note"] = n
    return L
T_ST = {"line": (1.9, .6), "cta": (2.7, .5), "web": (3.0, .6), "mail": (3.6, .6), "note": (.8, .6)}

def flip_letter(img, p, rng):
    """one letter landing: rotateY 75 deg -> 0 with perspective-like keystone, rotateX tilt, drop-in from above and back; p in 0..1"""
    if p >= 1: return img, 1.0
    e = ss(p); ang = math.radians(78 * (1 - e)); sx = max(0.04, math.cos(ang)); w, h = img.size
    nw = max(2, int(w * sx)); out = img.resize((nw, h), Image.BICUBIC)
    cv = Image.new("RGBA", (w, h), (0, 0, 0, 0)); cv.alpha_composite(out, ((w - nw) // 2, 0))
    k = 0.00045 * (1 - e) * w                          # keystone: far edge shorter
    cv = cv.transform((w, h), Image.PERSPECTIVE, (1, k / h * 0 + 0, 0, 0, 1, 0, 0.00018 * (1 - e), 0), Image.BICUBIC)
    return cv, e
def render_frame(t, lg, letters, gold, wy, L, rng_seed):
    fr = Image.new("RGBA", (W, H), BG + (255,)); ox, oy = (W - lg.width) // 2, LY["oy"]
    # mark + subline (gold): fade in 0.2-0.9
    fr.alpha_composite(fade(gold, ss(prog(t, .2, .7))), (ox, oy))
    # wordmark letters: staggered 3D flip + drop, then glitch burst, then rest
    word = layer(); n = len(letters)
    for i, (_x, _y, im) in enumerate(letters):
        p = prog(t, .45 + .065 * i, .5); rng = random.Random(i)
        li, e = flip_letter(im, p, rng)
        dy = int(-70 * (1 - ss(p))); a = ss(cl(p * 1.6))
        word.alpha_composite(fade(li, a), (ox, oy + dy))
    # glitch burst 1.45-1.85 s (and a tiny echo at 2.0 s): RGB split + horizontal slice jitter, exact rest pose outside the burst
    gb = (1.45 <= t < 1.85) or (2.0 <= t < 2.12)
    if gb:
        rr = random.Random(int(t * FPS) * 7919 + rng_seed); amp = 14 if t < 1.85 else 7
        arr = np.array(word); y0 = oy + wy[0]; y1 = oy + wy[1]; slabs = 7; hh = max(1, (y1 - y0) // slabs)
        sh = arr.copy()
        for s_ in range(slabs):
            if rr.random() < .55:
                dx = rr.randint(-amp, amp) * 2; a0 = y0 + s_ * hh; a1 = min(H, a0 + hh); sh[a0:a1] = np.roll(arr[a0:a1], dx, axis=1)
        R = np.roll(sh, -rr.randint(6, amp), axis=1); Bc = np.roll(sh, rr.randint(6, amp), axis=1)
        out = np.zeros_like(sh); out[:, :, 0] = R[:, :, 0]; out[:, :, 1] = sh[:, :, 1]; out[:, :, 2] = Bc[:, :, 2]
        out[:, :, 3] = np.maximum(np.maximum(R[:, :, 3], Bc[:, :, 3]), sh[:, :, 3]); word = Image.fromarray(out)
        # tint the split edges toward gold/cyan like a monitor fault
    fr.alpha_composite(word)
    for k_, (s, d) in T_ST.items(): fr.alpha_composite(fade(L[k_], ss(prog(t, s, d))))
    f = ss(prog(t, 0, .35)); 
    return Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, f) if f < 1 else fr
def main():
    line, out = sys.argv[1], sys.argv[2]; lg, letters, gold, wy = split_logo(); L = static_layers(line)
    n = int(DUR * FPS)
    if "--still" in sys.argv: render_frame(4.9, lg, letters, gold, wy, L, 1).convert("RGB").save(sys.argv[sys.argv.index("--still") + 1])
    if "--sheet" in sys.argv:
        ts = [.6, .85, 1.1, 1.5, 1.6, 1.75, 2.0, 2.4]; tiles = [render_frame(t, lg, letters, gold, wy, L, 1).convert("RGB").crop((W // 2 - 560, LY["oy"] - 20, W // 2 + 560, LY["oy"] + 380)).resize((660, 236)) for t in ts]
        sh = Image.new("RGB", (1320, 236 * 4)); [sh.paste(im, ((i % 2) * 660, (i // 2) * 236)) for i, im in enumerate(tiles)]; sh.save(sys.argv[sys.argv.index("--sheet") + 1])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(render_frame(i / FPS, lg, letters, gold, wy, L, 1).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
main()
