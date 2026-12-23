#!/usr/bin/env python3
"""BIG DOGMA studio outro (owner rule 2026-12-23, see CLAUDE.md "Film delivery rules"). PROPOSAL pending owner approval.
5 s, 1920x1080, 24 fps. The approved lockup (brand/logo.png: BD mark + BIG DOGMA + AI STUDIO | MK) lands with the same kind of per-letter 3D flip
the studio page uses on its headings (perspective, rotateY/rotateX, drop-in), then a short RGB-split glitch burst and settles to the exact logo.
Then an English film line, and as the very last frames the studio website and email. All outro text is English.
  make_outro.py "<film line in English>" <out.mp4> [--still out.png] [--sheet out.png]
A video file cannot hold a live link: the website is shown as text; wherever the film plays in a page or email, wrap it in a real link."""
import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "..", "brand"); W, H, FPS, DUR = 1920, 1080, 24, 5.0
BG, GOLD, WHITE, GREY = (13, 13, 15), (242, 193, 78), (245, 245, 245), (150, 150, 155)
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

def logo_parts():
    lg = Image.open(os.path.join(B, "logo.png")).convert("RGBA"); lg = lg.crop(lg.getbbox()); k = 1150 / lg.width
    lg = lg.resize((1150, int(lg.height * k)), Image.LANCZOS); al = np.array(lg)[:, :, 3] > 20
    cols = al.any(axis=0); runs, s = [], None
    for x, v in enumerate(cols):                      # connected column runs = mark parts and letters
        if v and s is None: s = x
        if not v and s is not None: runs.append((s, x)); s = None
    if s is not None: runs.append((s, len(cols)))
    # the wordmark row ("BIG DOGMA") is the tall white text; the mark is the leftmost runs before the big gap; the subline is below the wordmark
    rows = al.any(axis=1); H0 = lg.height
    return lg, al, runs
def split_logo():
    lg, al, runs = logo_parts(); arr = np.array(lg); gold = (arr[:, :, 0] > 200) & (arr[:, :, 1] > 150) & (arr[:, :, 2] < 140) & (arr[:, :, 3] > 20)
    white = (arr[:, :, 3] > 20) & ~gold
    # wordmark = white pixels; letters = column runs of the white mask
    wcols = white.any(axis=0); runs, s = [], None
    for x, v in enumerate(wcols):
        if v and s is None: s = x
        if not v and s is not None:
            runs.append((s, x)); s = None
    if s is not None: runs.append((s, len(wcols)))
    letters = []
    for a, b in runs:
        if b - a < 6: continue
        part = arr.copy(); m = np.zeros(arr.shape[:2], bool); m[:, a:b] = white[:, a:b]; part[~m] = 0; letters.append((a, Image.fromarray(part)))
    mx = np.where(white.any(axis=1))[0]; wy0, wy1 = mx.min(), mx.max()
    # mark+subline = gold pixels
    gp = arr.copy(); gp[~gold] = 0
    # subline = gold pixels below the wordmark's top-third boundary and right of the mark
    return lg, letters, Image.fromarray(gp), (wy0, wy1)

def static_layers(line):
    L = {}
    b = layer(); ctext(b, 520, line, F("Oswald-600.ttf", 58), WHITE); ImageDraw.Draw(b).rectangle([W // 2 - 60, 626, W // 2 + 60, 629], fill=GOLD); L["line"] = b
    c = layer(); ctext(c, 665, "Your brand deserves a film like this.", F("Oswald-400.ttf", 44), (205, 205, 210)); L["cta"] = c
    e = layer(); f = F("RussoOne-400.ttf", 116); ctext(e, 725, WEB, f, GOLD); d = ImageDraw.Draw(e); w = d.textlength(WEB, font=f)
    d.rectangle([(W - w) / 2, 865, (W + w) / 2, 870], fill=GOLD); L["web"] = e
    m = layer(); ctext(m, 905, MAIL, F("Oswald-600.ttf", 62), WHITE, spacing=2); L["mail"] = m
    n = layer(); ctext(n, 1015, "Demo film. All shots are AI-generated.", F("Oswald-400.ttf", 26), GREY); L["note"] = n
    return L
T_ST = {"line": (1.9, .6), "cta": (2.8, .5), "web": (3.1, .6), "mail": (3.6, .6), "note": (.8, .6)}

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
    fr = Image.new("RGBA", (W, H), BG + (255,)); ox, oy = (W - lg.width) // 2, 150
    # mark + subline (gold): fade in 0.2-0.9
    fr.alpha_composite(fade(gold, ss(prog(t, .2, .7))), (ox, oy))
    # wordmark letters: staggered 3D flip + drop, then glitch burst, then rest
    word = layer(); n = len(letters)
    for i, (x0, im) in enumerate(letters):
        p = prog(t, .45 + .065 * i, .5); rng = random.Random(i)
        li, e = flip_letter(im, p, rng)
        dy = int(-70 * (1 - ss(p))); a = ss(cl(p * 1.6))
        word.alpha_composite(fade(li, a), (ox + (0 if i >= 0 else 0), oy + dy)) if True else None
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
        ts = [.6, .85, 1.1, 1.5, 1.6, 1.75, 2.0, 2.4]; tiles = [render_frame(t, lg, letters, gold, wy, L, 1).convert("RGB").crop((300, 120, 1620, 460)).resize((660, 170)) for t in ts]
        sh = Image.new("RGB", (1320, 170 * 4)); [sh.paste(im, ((i % 2) * 660, (i // 2) * 170)) for i, im in enumerate(tiles)]; sh.save(sys.argv[sys.argv.index("--sheet") + 1])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(render_frame(i / FPS, lg, letters, gold, wy, L, 1).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
main()
