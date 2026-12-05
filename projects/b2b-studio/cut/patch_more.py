#!/usr/bin/env python3
"""Add "More from the studio" + links to bigdogma.tech on every pitch page (owner, 5 Dec 2026). Runs on the server, idempotent.
Per page (<token>/index.html and zh.html): a nav link to the studio site (bigdogma.tech) and to the new section, the section
<section id="more" data-lang data-cats> before the BD gallery (filled by /_bdstudio/more.js from the studio catalogue: the page's
sector films first, then every other studio film by industry), a closing button to bigdogma.tech, and the script tag.
data-cats = studio industries of the films already on the page (studio_catalog.cats_for).
  patch_more.py <pitch site dir> <more.js version tag> [token ...]"""
import sys, os, re
sys.path.insert(0, "/opt/bd_work"); from studio_catalog import cats_for
P, VER = sys.argv[1:3]; ONLY = set(sys.argv[3:])
# floating Slop Hunt button (owner 5 Dec: on the company pages too), served from the studio site
FAB = __import__('hashlib').sha1(open('/opt/stacks/bigdogma-site/site/huntfab.js','rb').read()).hexdigest()[:10] if os.path.exists('/opt/stacks/bigdogma-site/site/huntfab.js') else ''
TX = {
 "en": ("More from the studio", "More AI films from BIG DOGMA", "Films from your sector first, then the whole studio gallery by industry. Every film is made with AI, without a shoot.", "Open the full studio at bigdogma.tech →", "More films", "Studio ↗"),
 "mk": ("Повеќе од студиото", "Уште AI филмови од BIG DOGMA", "Прво филмови од вашиот сектор, па целата галерија на студиото по индустрија. Секој филм е направен со AI, без снимање.", "Целото студио на bigdogma.tech →", "Уште филмови", "Студио ↗"),
 "sr": ("Više iz studija", "Još AI filmova iz BIG DOGMA", "Prvo filmovi iz vašeg sektora, zatim cela galerija studija po industrijama. Svaki film je napravljen pomoću AI, bez snimanja.", "Ceo studio na bigdogma.tech →", "Još filmova", "Studio ↗"),
 "sq": ("Më shumë nga studio", "Më shumë filma AI nga BIG DOGMA", "Së pari filma nga sektori juaj, pastaj e gjithë galeria e studios sipas industrive. Çdo film është bërë me AI, pa xhirim.", "I gjithë studio në bigdogma.tech →", "Më shumë filma", "Studio ↗"),
 "sl": ("Več iz studia", "Več AI filmov BIG DOGMA", "Najprej filmi iz vašega sektorja, nato celotna galerija studia po panogah. Vsak film je narejen z AI, brez snemanja.", "Celoten studio na bigdogma.tech →", "Več filmov", "Studio ↗"),
 "zh": ("工作室更多作品", "BIG DOGMA 更多 AI 影片", "先看您所在行业的影片，再按行业浏览工作室的全部作品。每部影片均由 AI 制作，无需实拍。", "访问 bigdogma.tech 完整工作室 →", "更多影片", "工作室 ↗"),
}
RE_OLD = [r'<script src="https://bigdogma\.tech/huntfab\.js\?v=\w+" defer></script>', r'<section id="more".*?</section>\n?', r'<script src="/_(?:bd)?studio/more\.js\?v=\w+" defer></script>', r'<a href="#more" data-more="1">[^<]*</a>', r'<a class="studio"[^>]*>[^<]*</a>']


def patch(path):
    h0 = open(path, encoding="utf-8").read(); h = h0
    for r in RE_OLD: h = re.sub(r, "", h, flags=re.S)
    m = re.search(r'<html lang="([a-zA-Z-]+)"', h); lg = (m.group(1) if m else "en").split("-")[0]; t = TX.get(lg, TX["en"])
    # the page's sector = the industries of its FIRST film (the main sector or brand film). Later films are often generic fillers shared
    # by hundreds of pages (product launch, solar timelapse...), so taking all of them made every page "the same sector".
    fg = re.search(r'<ul class="grid" id="fg">(.*?)</ul>', h, re.S)
    names = []
    for p in re.findall(r'data-play="([^"]+)"', fg.group(1) if fg else h):
        b = p.split("?")[0].split("/")[-1]; b = re.sub(r"\.mp4$", "", b); b = re.sub(r"_9x16$", "", b); b = re.sub(r"_film$", "", b)
        if b not in names: names.append(b)
    cats = []
    for n in names:
        cats = cats_for(n)
        if cats: break
    sec = (f'<section id="more" data-lang="{lg}" data-cats="{",".join(cats)}"><div class="wrap"><div class="eyebrow rv">{t[0]}</div><h2 class="sh rv">{t[1]}</h2>'
           f'<p class="sp rv">{t[2]}</p><div class="mr-sec"></div><div class="mr-all"></div>'
           f'<p class="mr-cta"><a class="btn a" href="https://bigdogma.tech/#industries">{t[3]}</a></p></div></section>\n')
    if '<section id="bd"' not in h: return "nobd"
    h = h.replace('<section id="bd"', sec + '<section id="bd"', 1)
    h = re.sub(r'(<div class="links">.*?)(</div>)', lambda m: m.group(1) + f'<a href="#more" data-more="1">{t[4]}</a><a class="studio" href="https://bigdogma.tech/">{t[5]}</a>' + m.group(2), h, count=1, flags=re.S)
    h = h.replace("</body>", f'<script src="/_bdstudio/more.js?v={VER}" defer></script>' + (f'<script src="https://bigdogma.tech/huntfab.js?v={FAB}" defer></script>' if FAB else '') + '</body>', 1)
    if h != h0:
        tmp = path + ".tmp"; open(tmp, "w", encoding="utf-8").write(h); os.chmod(tmp, os.stat(path).st_mode & 0o777); os.replace(tmp, path)
        return "ok"
    return "same"


import collections
C = collections.Counter()
for tok in sorted(os.listdir(P)):
    if ONLY and tok not in ONLY: continue
    for f in ("index.html", "zh.html"):
        p = os.path.join(P, tok, f)
        if os.path.isfile(p) and os.path.isdir(os.path.join(P, tok)) and tok != "_bdstudio": C[patch(p)] += 1
print(dict(C))
