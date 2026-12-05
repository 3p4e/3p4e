#!/usr/bin/env python3
"""BIG DOGMA stacked lockup (owner 5 Dec 2026: "this is the logo text and looks and formatting that you should use everywhere: studio
webpage, pitch webpages, all video intros and outros, together with the BD triangle mark").
Three lines, all set to the same width, Russo One: BIG / DOGMA in warm white, AI STUDIO | MK in studio gold, letter-spaced.
Text is converted to vector outlines (fontTools), so the SVGs are sharp at any size and need no font on the page.
  make_lockup.py <out dir>   -> lockup_stack.svg (text only), lockup_mark_stack.svg (BD mark + text), lockup_mark_stack_vertical.svg
                                 (mark above text); PNGs are rendered from these by render_lockup.js."""
import sys, os, re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
F = TTFont(os.path.join(HERE, "fonts", "RussoOne-400.ttf")); GS = F.getGlyphSet(); CM = F.getBestCmap(); UPM = F["head"].unitsPerEm
WHITE, GOLD = "#F2F0EA", "#F2C14E"


def line(text, track):
    """Outline of one line at 1 unit = 1 font unit; returns (path d, width, top, bottom) with the ink box measured from the glyphs."""
    pen = SVGPathPen(GS); x = 0; bp = BoundsPen(GS); n = len(text)
    for i, ch in enumerate(text):
        g = CM.get(ord(ch));
        if g is None: continue
        GS[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0))); GS[g].draw(TransformPen(bp, (1, 0, 0, -1, x, 0)))
        x += GS[g].width + (track * UPM if i < n - 1 else 0)
    xmin, ymin, xmax, ymax = bp.bounds
    return pen.getCommands(), xmin, xmax, ymin, ymax


def block(W=1000):
    """The three lines justified to width W: returns svg group markup and the block height."""
    L = [("BIG", .02, WHITE), ("DOGMA", .07, WHITE), ("AI STUDIO | MK", .26, GOLD)]
    gap = [0.13, 0.15]          # gaps between lines, in units of the block width (matches the owner's reference image)
    out, y = [], 0
    for k, (t, tr, col) in enumerate(L):
        d, x0, x1, y0, y1 = line(t, tr); s = W / (x1 - x0); h = (y1 - y0) * s
        out.append(f'<path fill="{col}" transform="translate({-x0 * s:.2f},{y - y0 * s:.2f}) scale({s:.5f})" d="{d}"/>')
        y += h + (gap[k] * W * (0.55 if k == 0 else 0.4) if k < 2 else 0)
    return "\n".join(out), y


def mark_path():
    s = open(os.path.join(HERE, "mark.svg")).read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1).split(); paths = re.findall(r'<path[^>]*\sd="([^"]+)"', s)
    return [float(v) for v in vb], paths


def write(name, body, w, h):
    open(os.path.join(OUT, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="BIG DOGMA AI STUDIO | MK">\n{body}\n</svg>\n')


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    g, h = block(1000); write("lockup_stack.svg", g, 1000, h)
    vb, paths = mark_path(); mw, mh = vb[2], vb[3]
    # horizontal: mark as tall as the text block, gap 0.18 of the block width
    sc = h / mh; mark = "".join(f'<path fill="{GOLD}" d="{p}"/>' for p in paths)
    body = f'<g transform="translate(0,0) scale({sc:.5f}) translate({-vb[0]},{-vb[1]})">{mark}</g>\n<g transform="translate({mw * sc + 180:.1f},0)">{g}</g>'
    write("lockup_mark_stack.svg", body, mw * sc + 180 + 1000, h)
    # vertical (end cards for 9:16): mark centred above the block
    sc2 = 760 / mw; mh2 = mh * sc2
    body = f'<g transform="translate({(1000 - 760) / 2:.1f},0) scale({sc2:.5f}) translate({-vb[0]},{-vb[1]})">{mark}</g>\n<g transform="translate(0,{mh2 + 140:.1f})">{g}</g>'
    write("lockup_mark_stack_vertical.svg", body, 1000, mh2 + 140 + h)
    print("ok", OUT)
