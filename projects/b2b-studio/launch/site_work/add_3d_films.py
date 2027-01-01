#!/usr/bin/env python3
"""Add the Blender films (ATP synthase, gearbox) to bigdogma.tech as a new gallery category "3D animation" (owner approved 25 Dec 2026).
Patches the live files: v5/data (home page) and classic.html + i18n.js (source for later rebuilds). Run on the server.
  add_3d_films.py SITE FILMS_DIR OUT     writes patched copies to OUT, touches nothing live
  add_3d_films.py --live SITE OUT FILMS_DIR BACKUP     backs up, then installs OUT and the films"""
import hashlib, json, os, re, shutil, sys
C = "anim3d"; LANGS = ["mk", "en", "sq", "sr", "hr", "sl", "bg", "zh"]
FILES = ["classic.html", "i18n.js", "v5/data/catalog.json"] + [f"v5/data/i18n_{l}.json" for l in LANGS]
CAT = dict(mk="3D анимација", en="3D animation", sq="Animacion 3D", sr="3D animacija", hr="3D animacija", sl="3D animacija", bg="3D анимация", zh="三维动画")
FILMS = [("con_atp_synthase", "0:22",
  dict(mk="АТП-синтаза", en="ATP synthase", sq="ATP sintaza", sr="ATP sintaza", hr="ATP sintaza", sl="ATP-sintaza", bg="АТФ синтаза", zh="ATP合酶"),
  dict(mk="Илустрација според измерени протеински структури", en="Illustration based on measured protein structures", sq="Ilustrim i bazuar në struktura të matura proteinash",
       sr="Ilustracija prema izmerenim strukturama proteina", hr="Ilustracija prema izmjerenim strukturama proteina", sl="Ilustracija po izmerjenih strukturah beljakovin",
       bg="Илюстрация по измерени белтъчни структури", zh="基于实测蛋白质结构的示意动画")),
 ("con_gearbox", "0:11",
  dict(mk="Планетарен редуктор", en="Planetary gearbox", sq="Reduktor planetar", sr="Planetarni reduktor", hr="Planetarni reduktor", sl="Planetno gonilo", bg="Планетен редуктор", zh="行星齿轮箱"),
  dict(mk="Се склопува дел по дел", en="Assembles itself, part by part", sq="Montohet vetë, pjesë pas pjese", sr="Sklapa se deo po deo", hr="Sklapa se dio po dio",
       sl="Sestavi se del za delom", bg="Сглобява се част по част", zh="逐件自动组装"))]
rd = lambda p: open(p, encoding="utf-8").read()
v = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def build(site, fd, out):
    os.makedirs(f"{out}/v5/data", exist_ok=True); json.dump({f: hashlib.sha256(open(f"{site}/{f}", "rb").read()).hexdigest() for f in FILES}, open(f"{out}/base.json", "w"))
    def wr(p, s): open(f"{out}/{p}", "w", encoding="utf-8").write(s)
    c = json.loads(rd(f"{site}/v5/data/catalog.json")); assert not any(x["k"] == C for x in c["cats"]), "already added"
    src = {k: (f"films/{k}.mp4?v={v(f'{fd}/{k}.mp4')}", f"films/{k}.jpg?v={v(f'{fd}/{k}.jpg')}") for k, *_ in FILMS}
    c["cats"].insert(0, {"k": C, "i": f"cc.{C}", "n": len(FILMS)})
    c["films"] = [{"id": k, "c": C, "s": "/" + src[k][0], "p": "/" + src[k][1], "ty": f"cc.{C}", "du": du} for k, du, _, _ in FILMS] + c["films"]; wr("v5/data/catalog.json", dump(c))
    add = lambda l: {f"cc.{C}": CAT[l], **{k + s: d[l] for k, _, t, n in FILMS for s, d in ((".t", t), (".l", n), (".alt", t))}}
    for l in LANGS: j = json.loads(rd(f"{site}/v5/data/i18n_{l}.json")); j.update({k: x for k, x in add(l).items() if not k.endswith(".alt")}); wr(f"v5/data/i18n_{l}.json", dump(j))
    s = rd(f"{site}/i18n.js"); a = s.index("{"); b = s.rindex("}") + 1; D = json.loads(s[a:b]); [D[l].update(add(l)) for l in LANGS]; wr("i18n.js", s[:a] + dump(D) + s[b:])
    h = rd(f"{site}/classic.html"); m = re.search(r'(<button type="button" class="chip" data-c="all"[^>]*>.*?<b>)(\d+)(</b></button>)', h)
    h = h[:m.start()] + m[1] + str(int(m[2]) + len(FILMS)) + m[3] + f'\n<button type="button" class="chip" data-c="{C}" aria-pressed="false"><span data-i="cc.{C}">{CAT["mk"]}</span> <b>{len(FILMS)}</b></button>' + h[m.end():]
    cards = [f'<li class="vgh" data-c="{C}"><h3><span data-i="cc.{C}">{CAT["mk"]}</span> <b>{len(FILMS)}</b></h3></li>'] + [f'''<li class="fc rv" data-c="{C}"><a href="{src[k][0]}" data-film="{k}">
<span class="im"><img src="{src[k][1]}" alt="{t["mk"]}" data-ia="alt:{k}.alt" loading="lazy" decoding="async"><span class="ct" data-i="cc.{C}">{CAT["mk"]}</span><span class="pl" aria-hidden="true"></span><span class="du">{du}</span></span>
<span class="tx"><span class="h3" data-i="{k}.t">{t["mk"]}</span><span class="ln" data-i="{k}.l">{n["mk"]}</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>''' for k, du, t, n in FILMS]
    i = h.index('<li class="vgh"'); h = h[:i] + "\n".join(cards) + "\n" + h[i:]
    m = re.search(r"window\.BD_FILMS=(\[.*?\]);", h, re.S); L = json.loads(m[1]) + [{"id": k, "src": src[k][0], "poster": src[k][1], "sub": {}} for k, *_ in FILMS]; h = h[:m.start(1)] + json.dumps(L, ensure_ascii=False) + h[m.end(1):]
    h, n = re.subn(r"i18n\.js\?v=[0-9a-f]+", "i18n.js?v=" + v(f"{out}/i18n.js"), h); assert n >= 1; wr("classic.html", h); print("built", len(FILES), "files")


def live(site, out, fd, bak):
    base = json.load(open(f"{out}/base.json")); assert not os.path.exists(bak), "backup folder exists"
    for f in FILES: assert hashlib.sha256(open(f"{site}/{f}", "rb").read()).hexdigest() == base[f], f"{f} changed since the build: build again"
    for k, *_ in FILMS:
        for e in (".mp4", ".jpg"): assert not os.path.exists(f"{site}/films/{k}{e}"), f"{k}{e} exists"
    for f in FILES: os.makedirs(os.path.dirname(f"{bak}/{f}"), exist_ok=True); shutil.copy2(f"{site}/{f}", f"{bak}/{f}")
    def put(s, d): shutil.copyfile(s, d + ".new"); os.chmod(d + ".new", 0o644); os.replace(d + ".new", d)
    for k, *_ in FILMS: [put(f"{fd}/{k}{e}", f"{site}/films/{k}{e}") for e in (".jpg", ".mp4")]
    for f in [x for x in FILES if "catalog" not in x] + ["v5/data/catalog.json"]: put(f"{out}/{f}", f"{site}/{f}")
    print("LIVE; backup", bak)


a = sys.argv[1:]
live(*a[1:]) if a[0] == "--live" else build(*a)
