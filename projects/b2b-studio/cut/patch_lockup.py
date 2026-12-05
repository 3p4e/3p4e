#!/usr/bin/env python3
"""Stacked BIG DOGMA lockup in the navigation of the studio pages and every pitch page (owner 5 Dec 2026: "this is the logo text and looks
and formatting that you should use everywhere ... in addition to the BD logo with the triangles"). The animated BD mark (.lfx) stays; the
text next to it (<span class="bt">BIG / DOGMA / AI STUDIO | MK</span>) becomes the vector lockup from brand/make_lockup.py, inline, so it
is sharp on every screen and needs no font. Idempotent.  patch_lockup.py <lockup_stack.svg> <html file or dir> [...]"""
import sys, os, re
SVG = open(sys.argv[1]).read().strip()
SVG = SVG.replace('<svg ', '<svg class="bdlk" aria-hidden="true" focusable="false" ', 1)
CSS = ('<style id="lockup-css">.brand .bt.bt2{display:block;line-height:0}.brand .bt.bt2 .bdlk{display:block;height:48px;width:auto}'
       '.nav.s .brand .bt.bt2 .bdlk{height:42px}@media(max-width:700px){.brand .bt.bt2 .bdlk{height:36px}}</style>')
RX = re.compile(r'<span class="bt(?: bt2)?">.*?</span>(?=</a>)', re.S)


def patch(p):
    h0 = open(p, encoding="utf-8").read(); h = h0
    m = RX.search(h)
    if not m: return "nobrand"
    h = h[:m.start()] + f'<span class="bt bt2">{SVG}</span>' + h[m.end():]
    h = re.sub(r'<style id="lockup-css">.*?</style>', '', h, flags=re.S)
    h = h.replace('</head>', CSS + '</head>', 1)
    if h == h0: return "same"
    tmp = p + ".tmp"; open(tmp, "w", encoding="utf-8").write(h); os.chmod(tmp, os.stat(p).st_mode & 0o777); os.replace(tmp, p); return "ok"


import collections
C = collections.Counter()
for a in sys.argv[2:]:
    files = [a] if os.path.isfile(a) else [os.path.join(a, t, f) for t in sorted(os.listdir(a)) if t != "_bdstudio" for f in ("index.html", "zh.html", "classic.html")]
    for f in files:
        if os.path.isfile(f): C[patch(f)] += 1
print(dict(C))
