#!/usr/bin/env python3
"""After retire_pitch.py / retire_sev2.py: the heading over a page's own film grid ("7 concept films: ...", "3 films from your sector")
states how many films it shows; set its number to the grid's actual card count on every changed page (6 Dec 2026).
  fix_counts.py <backup dir> [--dry]"""
import glob, os, re, sys
BK = sys.argv[1]; DRY = "--dry" in sys.argv; SITE = "/opt/stacks/ai-studio-pitch/site"; n = 0
for b in sorted(glob.glob(f"{BK}/*/index.html")):
    idx = f"{SITE}/{os.path.basename(os.path.dirname(b))}/index.html"; h = open(idx, encoding="utf-8").read()
    g = re.search(r'<ul class="grid" id="fg">(.*?)</ul>', h, re.S)
    if not g: continue
    cards = g.group(1).count("<li"); a = h.rfind("<section", 0, g.start())
    m = re.search(r'<h2 class="sh rv">((\d+)\s[^<]*)</h2>', h[a:g.start()])   # any language: the heading starts with the count
    if not m: continue
    t = m.group(1); new = re.sub(r"^\d+", str(cards), t)
    if cards == 1:   # singular, in every page language (en, mk, sr/hr/bs, sq, sl, bg)
        new = re.sub(r"\bfilms\b", "film", new, count=1).replace("примери-филмови", "пример-филм", 1).replace("филмови", "филм", 1)
        for pl, sg in (("1 primera filmova", "1 primer filma"), ("1 primjera filmova", "1 primjer filma"), ("1 filmova", "1 film"),
                     ("1 filma", "1 film"), ("1 filmov", "1 film"), ("1 примерни филма", "1 примерен филм"), ("1 филма", "1 филм")):
            if new.startswith(pl + " ") or new == pl: new = sg + new[len(pl):]; break
    if new == t: continue
    print(os.path.basename(os.path.dirname(idx)), "|", t[:55], "->", new[:55]); n += 1
    if not DRY:
        s, e = a + m.start(1), a + m.end(1); h = h[:s] + new + h[e:]
        open(idx + ".new", "w", encoding="utf-8").write(h); os.replace(idx + ".new", idx)
print("headings fixed:" if not DRY else "headings to fix:", n)
