# Adds each LED maker's own two films (concept reel + inside-the-maker commercial) to its private page, English index.html and Chinese zh.html.
# Keeps the existing generic films (owner rule: same quality -> keep both). Idempotent, backs up each page as *.bak-ledfilms.
#   python3 patch_led_films.py <site dir> <tokens.json {key: token}> [--undo]       (films led_<key>_show/_maker .mp4/.jpg already in the token folder)
import os, re, sys, json, shutil
SITE, TOK = sys.argv[1], json.load(open(sys.argv[2])); UNDO = "--undo" in sys.argv
NAME = {"nexnovo": "Nexnovo", "muxwave": "Muxwave", "sostron": "SoStron", "gloshine": "Gloshine", "yestech": "YES TECH", "aoto": "AOTO", "ledman": "Ledman", "qiangli": "Qiangli Jucai", "esdlumen": "ESDlumen"}
TX = {"index.html": dict(tag="AI film", show=("{n}: screens that tell stories", "A concept reel made for your screens: product, facade and showroom."),
                         maker=("{n}: light, made to order", "A concept commercial from the factory floor to the skyline.")),
      "zh.html": dict(tag="AI 影片", show=("{n}：让屏幕讲故事", "为您的屏幕打造的概念影片：产品、外立面和展厅。"),
                      maker=("{n}：按需定制的光影", "一支从工厂车间到城市天际线的概念广告。"))}
def li(f, n, kind, t):
    title, desc = t[kind]; title = title.format(n=n); fid = f"led_{f}_{'show' if kind == 'show' else 'maker'}"
    return (f'<li class="fc"><a href="{fid}.mp4" data-play="{fid}.mp4" data-t="{title}" data-p="{fid}.jpg"><span class="im"><img src="{fid}.jpg" alt="" loading="lazy"><span class="ct">{t["tag"]}</span>'
            f'<span class="pl"></span></span><span class="tx"><b>{title}</b><span>{desc}</span></span></a></li>')
done = 0
for key, tok in TOK.items():
    for page, t in TX.items():
        p = f"{SITE}/{tok}/{page}"; bak = p + ".bak-ledfilms"
        if not os.path.exists(p): print("skip (no page)", key, page); continue
        if UNDO:
            if os.path.exists(bak): shutil.copy(bak, p); print("undone", key, page)
            continue
        h = open(p, encoding="utf-8").read()
        if f"led_{key}_show.mp4" in h: print("already", key, page); continue
        if not all(os.path.exists(f"{SITE}/{tok}/led_{key}_{k}.mp4") for k in ("show", "maker")): print("films missing", key); continue
        a = '<ul class="grid" id="fg">'; assert a in h, (key, page)
        shutil.copy(p, bak)
        h = h.replace(a, a + li(key, NAME[key], "show", t) + li(key, NAME[key], "maker", t), 1)
        i = h.index('id="films"'); j = h.index(">", h.index("<h2", i)) + 1; k = h.index("</h2>", j)   # the number in the Films heading text (not the <h2> tag): +2
        head, n = re.subn(r"\d+", lambda m: str(int(m.group(0)) + 2), h[j:k], count=1); assert n == 1, ("heading", key, page)
        h = h[:j] + head + h[k:]
        open(p, "w", encoding="utf-8").write(h); done += 1; print("patched", key, page)
print("done", done)
