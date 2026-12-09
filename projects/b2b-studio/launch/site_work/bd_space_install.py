#!/usr/bin/env python3
"""Install the reviewed BD space cinematic gallery entries into a site mirror.

Usage: python3 bd_space_install.py /path/to/bigdogma-site/site
The MP4/JPEG media is deployed separately under media/intro; media is not stored in git.
The operation is idempotent and changes only index.html, classic.html and i18n.js.
"""
from pathlib import Path
import hashlib
import json
import sys

FILMS = [
    ("bd_six_lances", "six_lances", "d054491c4c", "4b4075b8b5"),
    ("bd_aegis", "aegis", "537808ea6b", "2ddbf07c4d"),
    ("bd_triad_gate", "triad_gate", "2294ca0a02", "7048cf6284"),
]
TITLES = {
    "mk": {"bd_six_lances": "Шест копја", "bd_aegis": "Егида", "bd_triad_gate": "Тријадна порта"},
    "en": {"bd_six_lances": "Six Lances", "bd_aegis": "Aegis", "bd_triad_gate": "Triad Gate"},
    "sq": {"bd_six_lances": "Gjashtë shtiza", "bd_aegis": "Egida", "bd_triad_gate": "Porta e Triadës"},
    "sr": {"bd_six_lances": "Šest koplja", "bd_aegis": "Egida", "bd_triad_gate": "Trijadna kapija"},
    "hr": {"bd_six_lances": "Šest kopalja", "bd_aegis": "Egida", "bd_triad_gate": "Trijadna vrata"},
    "sl": {"bd_six_lances": "Šest sulic", "bd_aegis": "Egida", "bd_triad_gate": "Trijadna vrata"},
    "bg": {"bd_six_lances": "Шест копия", "bd_aegis": "Егида", "bd_triad_gate": "Триадна порта"},
    "zh": {"bd_six_lances": "六矛", "bd_aegis": "神盾", "bd_triad_gate": "三相之门"},
}
I18N_VERSION = "063d067d45"
SITE_VERSION = "20261209bd"


def entry(fid, stem, video_version, poster_version):
    src = f"media/intro/{stem}.mp4?v={video_version}"
    poster = f"media/intro/{stem}.jpg?v={poster_version}"
    title = "BD · " + TITLES["mk"][fid]
    alt = "Логото BD: " + TITLES["mk"][fid]
    return f'''<li class="fc rv" data-c="bd"><a href="{src}" data-film="{fid}">
<span class="im"><img src="{poster}" alt="{alt}" data-ia="alt:{fid}.alt" width="1536" height="864" loading="lazy" decoding="async"><span class="ct" data-i="ty.bdfilm">Лого филм</span><span class="pl" aria-hidden="true"></span><span class="du">0:05</span></span>
<span class="tx"><span class="h3" data-i="{fid}.t">{title}</span><span class="ln" data-i="{fid}.l">AI лого филм</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>'''


def install(root):
    root = Path(root)
    classic_path = root / "classic.html"
    classic = classic_path.read_text()
    if "data-film=\"bd_six_lances\"" not in classic:
        anchor = '<li class="fc rv" data-c="bd">'
        if anchor not in classic:
            raise RuntimeError("BD gallery anchor not found")
        classic = classic.replace(anchor, "\n".join(entry(*f) for f in FILMS) + "\n" + anchor, 1)
    p = classic.index("BD_FILMS=") + len("BD_FILMS=")
    films, end = json.JSONDecoder().raw_decode(classic[p:])
    existing = {f["id"] for f in films}
    additions = []
    for fid, stem, vv, pv in FILMS:
        if fid not in existing:
            additions.append({"id": fid, "src": f"media/intro/{stem}.mp4?v={vv}",
                              "poster": f"media/intro/{stem}.jpg?v={pv}", "sub": {}})
    if additions:
        classic = classic[:p] + json.dumps(additions + films, ensure_ascii=False) + classic[p + end:]
    classic_path.write_text(classic)

    i18n_path = root / "i18n.js"
    source = i18n_path.read_text()
    prefix = "window.BD_I18N="
    if not source.startswith(prefix):
        raise RuntimeError("Unexpected i18n wrapper")
    langs, end = json.JSONDecoder().raw_decode(source[len(prefix):])
    for lang, names in TITLES.items():
        reference = langs[lang]["bd_laser_show.t"].split("· ", 1)[-1]
        for fid, name in names.items():
            langs[lang][fid + ".t"] = "BD · " + name
            langs[lang][fid + ".l"] = langs[lang]["bd_laser_show.l"]
            langs[lang][fid + ".alt"] = langs[lang]["bd_laser_show.alt"].replace(reference, name)
    i18n_path.write_text(prefix + json.dumps(langs, ensure_ascii=False, separators=(",", ":")) + source[len(prefix) + end:])

    index_path = root / "index.html"
    index = index_path.read_text()
    import re
    index = re.sub(r'(<meta name="bd3-v" content=")[^"]+(">)', r"\g<1>" + SITE_VERSION + r"\2", index, count=1)
    index = re.sub(r'src="i18n\.js\?v=[^"]+"', f'src="i18n.js?v={I18N_VERSION}"', index, count=1)
    index_path.write_text(index)

    for fid, stem, vv, pv in FILMS:
        assert f'data-film="{fid}"' in classic
        for lang in TITLES:
            assert langs[lang][fid + ".t"] and langs[lang][fid + ".alt"]
    assert SITE_VERSION in index and I18N_VERSION in index
    print("Installed and validated: " + ", ".join(f[0] for f in FILMS))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 bd_space_install.py /path/to/site")
    install(sys.argv[1])
