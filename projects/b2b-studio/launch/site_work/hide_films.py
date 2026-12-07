#!/usr/bin/env python3
"""Take films off a bigdogma.tech gallery page (owner 6 Dec 2026, video QA: "fix the worst now" - films with a confirmed severity-3
defect leave the galleries until they are re-rendered). Works on the generated pages in place of re-running gen_site.py, which would
drop the films added later by add_sector_films*.py. Per film id:
  - the gallery card <li ...><a ... data-film="<id>">...</li> (both grids: #grid data-cat="<f>" and #cgrid data-c="<c>")
  - its chip counts: data-f="<f>" and data-f="all" (#grid) or data-c="<c>" and data-c="all" (#cgrid), minus one each
  - every {"id": "<id>", ...} object in the page scripts (window.BD_FILMS, window.BD_SHOWREEL, ...), braces matched
  - every "films/<id>.mp4" string in script lists (chip thumbnails, preloads)
The video files, posters, HLS and the i18n strings stay (Slop Hunt and old links keep working).
  hide_films.py <page.html> <out.html> <id> [<id> ...]     prints what was removed; exits 1 if an id is still referenced"""
import re, sys
SRC, OUT, IDS = sys.argv[1], sys.argv[2], sys.argv[3:]
h = open(SRC, encoding="utf-8").read(); log = []

def chip(h, attr, val, n):
    m = re.search(r'(<button[^>]*\b' + attr + r'="' + re.escape(val) + r'"[^>]*>(?:(?!</button>).)*?<b[^>]*>)(\d+)(</b>)', h, re.S)
    if not m: log.append(f"  chip {attr}={val} not found"); return h
    return h[:m.start(2)] + str(int(m.group(2)) - n) + h[m.end(2):]

def drop_obj(h, fid):
    k = 0
    while True:
        i = h.find('{"id": "' + fid + '"')
        if i < 0: return h, k
        d, j = 0, i
        while True:
            c = h[j]
            if c == "{": d += 1
            elif c == "}":
                d -= 1
                if d == 0: break
            j += 1
        j += 1
        if h[j:j + 2] == ", ": j += 2
        elif h[i - 2:i] == ", ": i -= 2
        elif h[j:j + 1] == ",": j += 1
        h = h[:i] + h[j:]; k += 1

for fid in IDS:
    cards = 0
    while True:
        m = re.search(r'data-film="' + re.escape(fid) + r'"', h)
        if not m: break
        a = h.rfind("<li", 0, m.start()); e = h.index("</li>", m.start()) + 5
        li = h[a:h.index(">", a) + 1]
        cat = re.search(r'data-cat="([^"]+)"', li); cc = re.search(r'data-c="([^"]+)"', li)
        if cat: h = chip(chip(h, "data-f", cat.group(1), 1), "data-f", "all", 1)
        if cc: h = chip(chip(h, "data-c", cc.group(1), 1), "data-c", "all", 1)
        h = h[:a] + h[e:].lstrip("\n") if h[e:e + 1] == "\n" else h[:a] + h[e:]; cards += 1
    h, objs = drop_obj(h, fid)
    s = '"films/' + fid + '.mp4"'; strs = h.count(s)
    h = h.replace(s + ",", "").replace("," + s, "").replace(s, "")
    log.append(f"{fid}: cards {cards}, script objects {objs}, path strings {strs}")
left = {fid: len(re.findall(r'(?<![\w.])' + re.escape(fid) + r'(?![\w])', re.sub(r'data-i[a]?="[^"]*"', "", h))) for fid in IDS}
open(OUT, "w", encoding="utf-8").write(h)
print("\n".join(log)); bad = {k: v for k, v in left.items() if v}
print("still referenced:", bad or "none"); sys.exit(1 if bad else 0)
