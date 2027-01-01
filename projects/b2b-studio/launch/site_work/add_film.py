#!/usr/bin/env python3
"""Add one film to an existing gallery category of bigdogma.tech, at the top of that category. Run on the server. Same files and safety as add_3d_films.py.
  add_film.py FILM.json SITE FILMS_DIR OUT                     writes patched copies to OUT, touches nothing live
  add_film.py --live FILM.json SITE FILMS_DIR OUT BACKUP       checks nothing changed since the build, backs up, installs
FILM.json: {"id","cat","du","t":{lang:title},"l":{lang:line}} with all 8 languages; FILMS_DIR holds <id>.mp4 and <id>.jpg"""
import hashlib, json, os, re, shutil, sys
LANGS = ["mk", "en", "sq", "sr", "hr", "sl", "bg", "zh"]
FILES = ["classic.html", "i18n.js", "v5/data/catalog.json"] + [f"v5/data/i18n_{l}.json" for l in LANGS]
rd = lambda p: open(p, encoding="utf-8").read()
raw = lambda p: open(p, "rb").read()
v = lambda p: hashlib.sha1(raw(p)).hexdigest()[:10]
sha = lambda p: hashlib.sha256(raw(p)).hexdigest()
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def one(pat, fn, s):
    s, n = re.subn(pat, fn, s, flags=re.S); assert n == 1, (n, pat); return s


def build(F, site, fd, out):
    k, C, du, T, N = F["id"], F["cat"], F["du"], F["t"], F["l"]; assert set(T) == set(N) == set(LANGS)
    os.makedirs(f"{out}/v5/data"); json.dump({f: sha(f"{site}/{f}") for f in FILES}, open(f"{out}/base.json", "w"))
    def wr(p, s): open(f"{out}/{p}", "w", encoding="utf-8").write(s)
    mp4, jpg = (f"films/{k}{e}?v={v(f'{fd}/{k}{e}')}" for e in (".mp4", ".jpg"))
    c = json.loads(rd(f"{site}/v5/data/catalog.json")); assert not any(x["id"] == k for x in c["films"]), "already added"
    cat = next(x for x in c["cats"] if x["k"] == C); cat["n"] += 1
    c["films"].insert(next(i for i, x in enumerate(c["films"]) if x["c"] == C), {"id": k, "c": C, "s": "/" + mp4, "p": "/" + jpg, "ty": f"cc.{C}", "du": du}); wr("v5/data/catalog.json", dump(c))
    for l in LANGS: j = json.loads(rd(f"{site}/v5/data/i18n_{l}.json")); label = j[f"cc.{C}"] if l == "mk" else None; mk = label or mk; j.update({k + ".t": T[l], k + ".l": N[l]}); wr(f"v5/data/i18n_{l}.json", dump(j))
    s = rd(f"{site}/i18n.js"); a = s.index("{"); b = s.rindex("}") + 1; D = json.loads(s[a:b]); [D[l].update({k + ".t": T[l], k + ".l": N[l], k + ".alt": T[l]}) for l in LANGS]; wr("i18n.js", s[:a] + dump(D) + s[b:])
    h = rd(f"{site}/classic.html"); up = lambda m: m[1] + str(int(m[2]) + 1) + m[3]
    h = one(r'(<button type="button" class="chip" data-c="all"[^>]*>(?:(?!</button>).)*?<b>)(\d+)(</b></button>)', up, h)
    h = one(rf'(<button type="button" class="chip" data-c="{C}"[^>]*>(?:(?!</button>).)*?<b>)(\d+)(</b></button>)', up, h)
    card = f'''\n<li class="fc rv" data-c="{C}"><a href="{mp4}" data-film="{k}">
<span class="im"><img src="{jpg}" alt="{T["mk"]}" data-ia="alt:{k}.alt" loading="lazy" decoding="async"><span class="ct" data-i="cc.{C}">{mk}</span><span class="pl" aria-hidden="true"></span><span class="du">{du}</span></span>
<span class="tx"><span class="h3" data-i="{k}.t">{T["mk"]}</span><span class="ln" data-i="{k}.l">{N["mk"]}</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>'''
    h = one(rf'(<li class="vgh" data-c="{C}">(?:(?!</li>).)*?<b>)(\d+)(</b></h3></li>)', lambda m: up(m) + card, h)
    m = re.search(r"window\.BD_FILMS=(\[.*?\]);", h, re.S); L = json.loads(m[1]) + [{"id": k, "src": mp4, "poster": jpg, "sub": {}}]; h = h[:m.start(1)] + json.dumps(L, ensure_ascii=False) + h[m.end(1):]
    h, n = re.subn(r"i18n\.js\?v=[0-9a-f]+", "i18n.js?v=" + v(f"{out}/i18n.js"), h); assert n >= 1; wr("classic.html", h); print("built", len(FILES), "files;", len(c["films"]), "films")


def live(F, site, fd, out, bak):
    k = F["id"]; base = json.load(open(f"{out}/base.json")); assert not os.path.exists(bak), "backup folder exists"
    for f in FILES: assert sha(f"{site}/{f}") == base[f], f"{f} changed since the build: build again"
    for e in (".mp4", ".jpg"): assert not os.path.exists(f"{site}/films/{k}{e}"), f"{k}{e} exists"
    for f in FILES: os.makedirs(os.path.dirname(f"{bak}/{f}"), exist_ok=True); shutil.copy2(f"{site}/{f}", f"{bak}/{f}")
    def put(s, d): shutil.copyfile(s, d + ".new"); os.chmod(d + ".new", 0o644); os.replace(d + ".new", d)
    for e in (".jpg", ".mp4"): put(f"{fd}/{k}{e}", f"{site}/films/{k}{e}")
    for f in [x for x in FILES if "catalog" not in x] + ["v5/data/catalog.json"]: put(f"{out}/{f}", f"{site}/{f}")
    print("LIVE; backup", bak)


if __name__ == "__main__":
    a = sys.argv[1:]; go = a[0] == "--live"; a = a[go:]; F = json.loads(rd(a[0])); (live if go else build)(F, *a[1:])
