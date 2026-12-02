# clone an LED-maker pitch page for a new maker without films of its own: drop the source maker's own films, rename, fix the film count
import os, re, sys, shutil
SITE, SRC, DST, OLD, NEW = sys.argv[1:6]; s, d = f"{SITE}/{SRC}", f"{SITE}/{DST}"
assert not os.path.exists(d), "exists"
os.makedirs(d)
for f in os.listdir(s):
    if ".bak" in f or f.startswith(f"led_{OLD.lower()}_") or f in ("hls", "offer.pdf"): continue
    (shutil.copytree if os.path.isdir(f"{s}/{f}") else shutil.copy2)(f"{s}/{f}", f"{d}/{f}")
for page in ("index.html", "zh.html"):
    h = open(f"{s}/{page}", encoding="utf-8").read()
    h = re.sub(r'<li class="fc"><a href="led_%s_[a-z]+\.mp4".*?</li>' % OLD.lower(), "", h, flags=re.S)
    h = h.replace(OLD, NEW).replace(OLD.upper(), NEW)
    i = h.index('id="films"'); j = h.index(">", h.index("<h2", i)) + 1; k = h.index("</h2>", j)
    g = h.index('id="fg"'); n = h[g:h.index("</ul>", g)].count('<li class="fc"')
    h = h[:j] + re.sub(r"\d+", str(n), h[j:k], count=1) + h[k:]
    open(f"{d}/{page}", "w", encoding="utf-8").write(h)
    print(page, "films", n, "left:", len(re.findall(OLD, h, re.I)), "hls refs:", h.count("hls/"))
