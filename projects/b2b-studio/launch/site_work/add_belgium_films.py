#!/usr/bin/env python3
"""Append the nineteen finished Belgian concept films to the verified live catalogue.
Usage: add_belgium_films.py <classic.html> <i18n.js> <final-films dir> <edit-decision-list.json> <out dir>
The existing v3 page reads classic.html, so its layout and player remain unchanged.
"""
import hashlib, html, json, os, re, subprocess, sys
from pathlib import Path

IDX, I18N, FD, EDL, OUT = sys.argv[1:6]
FD = Path(FD)
OUT = Path(OUT)
OUT.mkdir(parents=True, exist_ok=True)
films = json.load(open(EDL, encoding='utf-8'))['films']
assert len(films) == 19

PHRASE = {
    'mk': 'Белгиски концепт', 'en': 'Belgian concept', 'sq': 'Koncept belg',
    'sr': 'Belgijski koncept', 'hr': 'Belgijski koncept', 'sl': 'Belgijski koncept',
    'bg': 'Белгийски концепт', 'zh': '比利时概念片',
}
LINE = {
    'mk': 'Концепт филм · не е нарачан од {b}',
    'en': 'Concept film · not commissioned by {b}',
    'sq': 'Film koncept · nuk është porositur nga {b}',
    'sr': 'Koncept film · nije ga naručio {b}',
    'hr': 'Konceptni film · nije ga naručio {b}',
    'sl': 'Konceptni film · ni ga naročil {b}',
    'bg': 'Концептуален филм · не е поръчан от {b}',
    'zh': '概念影片 · 非 {b} 委托制作',
}
ALT = {
    'mk': 'Кадар од концепт филмот: {t}', 'en': 'Frame from the concept film: {t}',
    'sq': 'Kuadër nga filmi koncept: {t}', 'sr': 'Kadar iz koncept filma: {t}',
    'hr': 'Kadar iz konceptnog filma: {t}', 'sl': 'Kader iz konceptnega filma: {t}',
    'bg': 'Кадър от концептуалния филм: {t}', 'zh': '概念影片画面：{t}',
}

def version(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()[:10]

def mmss(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, check=True)
    seconds = int(float(result.stdout.strip()))
    return f'{seconds // 60}:{seconds % 60:02d}'

h = open(IDX, encoding='utf-8').read()
s = open(I18N, encoding='utf-8').read()
h = h.replace('vplay.js?v=202611290708', 'vplay.js?v=20261212be')
assert 'data-f="con"' in h, 'existing concept category missing'
assert 'con_be_cime' not in h, 'Belgian films already patched'
a = s.index('{')
translations = json.loads(s[a:s.rindex('}') + 1])
assert set(translations) == set(PHRASE), 'unexpected site language set'
for lang in translations:
    for film in films:
        fid = 'con_' + film['film']
        title = f"{film['brand']} · {PHRASE[lang]}"
        translations[lang][fid + '.t'] = title
        translations[lang][fid + '.l'] = LINE[lang].format(b=film['brand'])
        translations[lang][fid + '.alt'] = ALT[lang].format(t=title)
(OUT / 'i18n.js').write_text(s[:a] + json.dumps(translations, ensure_ascii=False, separators=(',', ':')) + s[s.rindex('}') + 1:], encoding='utf-8')

count = len(films)
m = re.search(r'(<button type="button" class="chip" data-f="all" aria-pressed="true"><span data-i="f.all">[^<]*</span> <b>)(\d+)(</b></button>)', h)
assert m, 'all-films chip missing'
h = h[:m.start()] + m.group(1) + str(int(m.group(2)) + count) + m.group(3) + h[m.end():]
m = re.search(r'(<button type="button" class="chip" data-f="con"[^>]*>.*?<b>)(\d+)(</b></button>)', h, re.S)
assert m, 'concept-films chip missing'
h = h[:m.start()] + m.group(1) + str(int(m.group(2)) + count) + m.group(3) + h[m.end():]

cards = []
player = []
for film in films:
    key = film['film']
    fid = 'con_' + key
    mp4, jpg = FD / f'{fid}.mp4', FD / f'{fid}.jpg'
    assert mp4.is_file() and jpg.is_file(), f'missing final assets: {fid}'
    title = f"{film['brand']} · {PHRASE['mk']}"
    alt = html.escape(ALT['mk'].format(t=title), quote=True)
    line = html.escape(LINE['mk'].format(b=film['brand']))
    cards.append(f'''<li class="fc rv" data-cat="con"><a href="films/{fid}.mp4?v={version(mp4)}" data-film="{fid}">
<span class="im"><img src="films/{fid}.jpg?v={version(jpg)}" alt="{alt}" data-ia="alt:{fid}.alt" width="960" height="540" loading="lazy" decoding="async"><span class="ct" data-i="cat.con">Концепт</span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(mp4)}</span></span>
<span class="tx"><span class="h3" data-i="{fid}.t">{html.escape(title)}</span><span class="ln" data-i="{fid}.l">{line}</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>''')
    player.append({'id': fid, 'src': f'films/{fid}.mp4?v={version(mp4)}', 'poster': f'films/{fid}.jpg?v={version(jpg)}', 'sub': {}})
g = h.index('<ul class="grid" id="grid">')
e = h.index('</ul>', g)
h = h[:e] + '\n'.join(cards) + '\n' + h[e:]
m = re.search(r'window\.BD_FILMS=(\[.*?\]);', h, re.S)
assert m, 'player film list missing'
entries = json.loads(m.group(1)) + player
h = h[:m.start(1)] + json.dumps(entries, ensure_ascii=False) + h[m.end(1):]
(OUT / 'classic.html').write_text(h, encoding='utf-8')
print('patched', count, 'Belgian films;', len(entries), 'total player entries')
