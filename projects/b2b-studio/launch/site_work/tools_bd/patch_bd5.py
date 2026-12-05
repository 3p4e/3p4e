#!/usr/bin/env python3
"""BD motion v5 patch (5 Dec 2026), run on the Mumbai VPS. Idempotent. Usage: patch_bd5.py [--apply]
 1. bumps ?v= keys of hdr.js / hero_bg.js (pitch pages) and core.js + bd3-v (studio v3 pages) to NEWV
 2. removes the BD_FILMS JSON entries and the gallery cards ("<li ...>...media/(bd|intro)/ID.mp4...</li>") of the retired films and effects
No file is touched unless --apply; every changed file is already backed up in /opt/bd_work/bd_motion_pre_v5_20261205."""
import re, sys, glob, os
APPLY = "--apply" in sys.argv; NEWV = "20261205bd5"
RETIRED = ("ships_aurora vine_growth blades_blue_red ink_water ships_warp blades_red_blue cathedral_window nazca_lines ships_storm ships_peaks neon_sign "
           "frost_bloom toxic aurora runes lava nebula_fire vortex fx_fire").split()
CARD = [re.compile(r'<li\b[^>]*>(?:(?!<li\b|</li>).)*?media/(?:bd|intro)/%s\.mp4(?:(?!</li>).)*</li>\s*' % re.escape(i), re.S) for i in RETIRED]
SITE = "/opt/stacks/bigdogma-site/site"; PITCH = "/opt/stacks/ai-studio-pitch/site"
OBJ = [re.compile(r'\{"id": "bdx?_%s", "src": "[^"]*", "poster": "[^"]*", "sub": \{\}\}(?:, |(?=\]))' % re.escape(i)) for i in RETIRED]   # entries of window.BD_FILMS (the v3 home reads them from classic.html)
files = sorted(set(glob.glob(PITCH + "/*.html") + glob.glob(PITCH + "/*/*.html") + glob.glob(SITE + "/*.html") + glob.glob(SITE + "/v3/*.html")))
stat = {"files": 0, "changed": 0, "cards": 0, "keys": 0}; per = {}
for p in files:
    s = o = open(p, encoding="utf-8", errors="surrogateescape").read(); stat["files"] += 1
    s, n = re.subn(r'((?:hdr|hero_bg)\.js\?v=)(?!%s)[0-9a-z]+' % NEWV, r'\g<1>' + NEWV, s); stat["keys"] += n
    s, n = re.subn(r'(core\.js\?v=)(?!%s)[0-9a-z]+' % NEWV, r'\g<1>' + NEWV, s); stat["keys"] += n
    s, n = re.subn(r'(name="bd3-v" content=")(?!%s)[^"]*' % NEWV, r'\g<1>' + NEWV, s); stat["keys"] += n
    for i, rx in zip(RETIRED, CARD):
        s, n = rx.subn("", s)
        if n: stat["cards"] += n; per[i] = per.get(i, 0) + n
    for i, rx in zip(RETIRED, OBJ):
        s, n = rx.subn("", s)
        if n: stat["objs"] = stat.get("objs", 0) + n
    s = s.replace(", ]", "]")
    if s != o:
        stat["changed"] += 1
        if APPLY: open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
print(("APPLIED " if APPLY else "DRY RUN "), stat); print("cards per id:", per)
