# Adds the two newer flexible-LED concept films (owner 2 Dec: "create 2 more concept flexled videos and deploy them") to every LED maker's
# private page, English index.html and Chinese zh.html, right after the existing "Spheres, modules and totems" film. Idempotent; backs up each
# page as *.bak-ledfilms2.
#   python3 patch_led_films2.py <site dir> <token> [<token> ...] [--undo]   (flexled_motion/flexled_shape .mp4/.jpg already in each token folder)
import os, re, sys, shutil
SITE = sys.argv[1]; TOKS = [t for t in sys.argv[2:] if t != "--undo"]; UNDO = "--undo" in sys.argv
FILMS = {"index.html": dict(tag="AI film", f=[("flexled_motion", "Light in Motion", "A flexible strip, a curved wall, a wave column, a jellyfish window and a stage that becomes a desert."),
                                            ("flexled_shape", "Shape of Light", "A wave panel, an ocean sphere, an aurora ceiling, a lit staircase and a 3D billboard.")]),
         "zh.html": dict(tag="AI 影片", f=[("flexled_motion", "流动的光", "柔性灯带、弧形墙、海浪立柱、水母橱窗，以及化身沙漠的舞台。"),
                                          ("flexled_shape", "光的形状", "波浪面板、海洋球体、极光天花、发光旋梯和裸眼 3D 广告屏。")])}
def li(fid, title, desc, tag):
    return (f'<li class="fc"><a href="{fid}.mp4" data-play="{fid}.mp4" data-t="{title}" data-p="{fid}.jpg"><span class="im"><img src="{fid}.jpg" alt="" loading="lazy"><span class="ct">{tag}</span>'
            f'<span class="pl"></span></span><span class="tx"><b>{title}</b><span>{desc}</span></span></a></li>')
done = 0
for tok in TOKS:
    for page, t in FILMS.items():
        p = f"{SITE}/{tok}/{page}"; bak = p + ".bak-ledfilms2"
        if not os.path.exists(p): print("skip (no page)", tok, page); continue
        if UNDO:
            if os.path.exists(bak): shutil.copy(bak, p); print("undone", tok, page)
            continue
        h = open(p, encoding="utf-8").read()
        if "flexled_motion.mp4" in h: print("already", tok, page); continue
        if not all(os.path.exists(f"{SITE}/{tok}/{fid}.{x}") for fid, _, _ in t["f"] for x in ("mp4", "jpg")): print("films missing", tok); continue
        i = h.index('data-play="flexled_shapes.mp4"'); e = h.index("</li>", i) + 5
        shutil.copy(p, bak)
        h = h[:e] + "".join(li(fid, ti, de, t["tag"]) for fid, ti, de in t["f"]) + h[e:]
        i = h.index('id="films"'); j = h.index(">", h.index("<h2", i)) + 1; k = h.index("</h2>", j)   # the number in the Films heading text (not the <h2> tag): +2
        head, n = re.subn(r"\d+", lambda m: str(int(m.group(0)) + 2), h[j:k], count=1)
        if n: h = h[:j] + head + h[k:]
        else: print("no number in heading", tok, page)
        open(p, "w", encoding="utf-8").write(h); done += 1; print("patched", tok, page)
print("done", done)
