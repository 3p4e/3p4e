#!/usr/bin/env python3
"""bd_fantasy_install.py — idempotent installer for the six BD Fantasy Worlds films.

Deployed 2026-12-15 under the owner order "Deploy them in the studio webpage
rotation and also place them in the BD gallery". Applies, against a clean copy
of the Mumbai site root (/opt/stacks/bigdogma-site/site/):

  1. logo_fx/hero_bg.js  — add the six rotation names to BD6, bump the bdbg
     cache tag ?v=bd6 -> ?v=bd7.
  2. classic.html — six <li class="fc rv" data-c="bd"> gallery entries, six
     window.BD_FILMS objects, chip count 59->65, heading 60->66, and the
     hero_bg.js script ref bumped to v=20261215fw.
  3. motion.html — same hero_bg.js ref bump.
  4. index.html / v3.html — bd3-v meta bumped 20261215fleetgone -> 20261215fw.
  5. i18n.js — <fid>.t/.l/.alt keys for mk, en, sq, sr, hr, sl, bg, zh.

Media (not in git) is uploaded separately; sha256 values for every file are
recorded in bd_fantasy_manifest.json next to this script.

Usage: python3 bd_fantasy_install.py /path/to/site/root
Rerun-safe: every step no-ops when its marker is already present.
"""
import hashlib
import json
import os
import re
import sys

FILMS = [
    ("bd_caldera_vault", "caldera_vault", "bd_caldera"),
    ("bd_geode_abyss", "geode_abyss", "bd_geode"),
    ("bd_orrery_spire", "orrery_spire", "bd_orrery"),
    ("bd_rainforest_afterlight", "rainforest_afterlight", "bd_rainforest"),
    ("bd_wyrms_hoard", "wyrms_hoard", "bd_hoard"),
    ("bd_triad_window", "triad_window", "bd_triad"),
]

TITLES = {
    "bd_caldera_vault": {"mk": "Калдера", "en": "Caldera Vault", "sq": "Kaldera",
        "sr": "Калдера", "hr": "Kaldera", "sl": "Kaldera", "bg": "Калдера", "zh": "火山熔窟"},
    "bd_geode_abyss": {"mk": "Геодска бездна", "en": "Geode Abyss", "sq": "Abis Gjeode",
        "sr": "Geodska bezdna", "hr": "Geodska bezdna", "sl": "Geodska brezno", "bg": "Геодска бездна", "zh": "晶洞深渊"},
    "bd_orrery_spire": {"mk": "Ореј кула", "en": "Orrery Spire", "sq": "Kulla Orrery",
        "sr": "Orij kula", "hr": "Orij kula", "sl": "Orij stolp", "bg": "Орей кула", "zh": "星仪塔"},
    "bd_rainforest_afterlight": {"mk": "Светлина по бура", "en": "Rainforest Afterlight", "sq": "Dritë pas shiu",
        "sr": "Svetlost posle kiše", "hr": "Svjetlost posle kiše", "sl": "Svetloba po dežju", "bg": "Светлина след буря", "zh": "雨林夕照"},
    "bd_wyrms_hoard": {"mk": "Змејско богатство", "en": "Wyrm's Hoard", "sq": "Thesari i zmajit",
        "sr": "Zmajevsko blago", "hr": "Zmajevsko blago", "sl": "Zmajevsko bogastvo", "bg": "Змеево съкровище", "zh": "巨龙宝库"},
    "bd_triad_window": {"mk": "Тријаден прозорец", "en": "Triad Window", "sq": "Dritarja e Triadës",
        "sr": "Trijadni prozor", "hr": "Trijadni prozor", "sl": "Trijadno okno", "bg": "Триаден прозорец", "zh": "三相彩窗"},
}

LABEL = {
    "mk": ("AI лого филм", "Логото BD: %s"), "en": ("AI logo film", "The BD logo: %s"),
    "sq": ("Film logoje AI", "Logoja BD: %s"), "sr": ("AI logo film", "BD logo: %s"),
    "hr": ("AI logo film", "BD logo: %s"), "sl": ("AI film logotipa", "BD logotip: %s"),
    "bg": ("AI лого филм", "Логото BD: %s"), "zh": ("AI 标志电影", "BD 标志：%s"),
}

LANGS = ["mk", "en", "sq", "sr", "hr", "sl", "bg", "zh"]
HERO_REF_NEW = "hero_bg.js?v=20261215fw"
HERO_REF_OLD = "hero_bg.js?v=20261205bd5"
BD3V_OLD = 'bd3-v" content="20261215fleetgone"'
BD3V_NEW = 'bd3-v" content="20261215fw"'


def sha10(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]


def media_versions(site_root):
    """Return {stem: (mp4_v, jpg_v)} from the media files on the server."""
    out = {}
    for _fid, stem, _short in FILMS:
        mp4 = os.path.join(site_root, "media/intro/%s.mp4" % stem)
        jpg = os.path.join(site_root, "media/intro/%s.jpg" % stem)
        out[stem] = (sha10(mp4), sha10(jpg))
    return out


def patch_hero_bg(s):
    if '"caldera", "geode", "hoard", "orrery", "rainforest", "triad"' in s:
        return s
    assert s.count("?v=bd6") == 2, "unexpected bdbg cache tag state"
    s = s.replace("?v=bd6", "?v=bd7")
    anchor = '"intro/truck_tracks"], BASE ='
    assert anchor in s, "BD6 tail anchor missing"
    return s.replace(anchor, '"intro/truck_tracks",\n'
        '    // 15 Dec 2026 (owner: "Deploy them in the studio webpage rotation"): the six BD Fantasy Worlds films join the rotation\n'
        '    "caldera", "geode", "hoard", "orrery", "rainforest", "triad"], BASE =')


def gallery_entry(fid, stem, mv, pv):
    t = TITLES[fid]["mk"]
    return (
        '<li class="fc rv" data-c="bd"><a href="media/intro/%s.mp4?v=%s" data-film="%s">\n'
        '<span class="im"><img src="media/intro/%s.jpg?v=%s" alt="Логото BD: %s" data-ia="alt:%s.alt" loading="lazy" decoding="async">'
        '<span class="ct" data-i="ty.bdfilm">Лого филм</span><span class="pl" aria-hidden="true"></span><span class="du">0:07</span></span>\n'
        '<span class="tx"><span class="h3" data-i="%s.t">BD · %s</span><span class="ln" data-i="%s.l">AI лого филм</span></span>'
        '<span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>'
    ) % (stem, mv, fid, stem, pv, t, fid, fid, t, fid)


def patch_classic(s, vers):
    s = s.replace(HERO_REF_OLD, HERO_REF_NEW)
    if 'data-film="bd_caldera_vault"' not in s:
        entries = [gallery_entry(fid, stem, vers[stem][0], vers[stem][1]) for fid, stem, _ in FILMS]
        items = [(m.start(), m.end()) for m in re.finditer(r'<li class="fc rv" data-c="bd">.*?</li>', s, re.S)]
        assert items, "no bd gallery entries found"
        at = items[-1][1]
        s = s[:at] + "\n" + "\n".join(entries) + s[at:]
        objs = ['{"id": "%s", "src": "media/intro/%s.mp4?v=%s", "poster": "media/intro/%s.jpg?v=%s", "sub": {}}'
                % (fid, stem, vers[stem][0], stem, vers[stem][1]) for fid, stem, _ in FILMS]
        anchor = "}];window.BD_CONTACT="
        i = s.find(anchor)
        assert i > 0, "BD_FILMS anchor missing"
        s = s[:i + 1] + ", " + ", ".join(objs) + s[i + 1:]
        s = re.sub(r'(data-c="bd" aria-pressed="false"><span data-i="cc.bd">[^<]*</span> <b>)59(</b>)', r"\g<1>65\g<2>", s)
        s = re.sub(r'(<li class="vgh" data-c="bd"><h3><span[^>]*>[^<]*</span> <b>)60(</b>)', r"\g<1>66\g<2>", s)
    return s


def block_end(s, start):
    p = s.find("{", start)
    depth, instr, esc = 0, False, False
    for i in range(p, len(s)):
        c = s[i]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
            continue
        if c == '"':
            instr = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
    raise ValueError("unbalanced braces")


def patch_i18n(s):
    if s.count('"bd_triad_window.t"') == 8:
        return s
    for lang in LANGS:
        start = s.find('"%s":{' % lang)
        assert start > 0, "language block %s missing" % lang
        end = block_end(s, start)
        add = ",".join(
            '"%s.t":"BD · %s","%s.l":"%s","%s.alt":"%s"' % (
                fid, TITLES[fid][lang], fid, LABEL[lang][0], fid, LABEL[lang][1] % TITLES[fid][lang])
            for fid, _stem, _short in FILMS)
        s = s[:end] + "," + add + s[end:]
    return s


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "/opt/stacks/bigdogma-site/site/"
    vers = media_versions(root)

    p = os.path.join(root, "logo_fx/hero_bg.js")
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(patch_hero_bg(s))

    p = os.path.join(root, "classic.html")
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(patch_classic(s, vers))

    for name in ["motion.html", "index.html", "v3.html"]:
        p = os.path.join(root, name)
        s = open(p, encoding="utf-8").read()
        s = s.replace(HERO_REF_OLD, HERO_REF_NEW).replace(BD3V_OLD, BD3V_NEW)
        open(p, "w", encoding="utf-8").write(s)

    p = os.path.join(root, "i18n.js")
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(patch_i18n(s))

    # validation
    classic = open(os.path.join(root, "classic.html"), encoding="utf-8").read()
    assert classic.count('data-film="bd_caldera_vault"') == 1
    i = classic.find("window.BD_FILMS=")
    j = classic.find("];window.BD_CONTACT", i)
    json.loads(classic[i + len("window.BD_FILMS="):j + 1])
    i18n = open(os.path.join(root, "i18n.js"), encoding="utf-8").read()
    assert i18n.count('"bd_triad_window.t"') == 8
    hero = open(os.path.join(root, "logo_fx/hero_bg.js"), encoding="utf-8").read()
    assert '"caldera", "geode", "hoard", "orrery", "rainforest", "triad"' in hero
    print("bd_fantasy_install: OK (rotation + gallery + i18n, idempotent)")


if __name__ == "__main__":
    main()
