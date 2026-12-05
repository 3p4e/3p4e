#!/usr/bin/env python3
"""Add the 17 studio sector films rendered 4 Dec 2026 (showcase/make_showcase.py ORDER7 + ORDER8) to the live bigdogma.tech films grid
(owner 5 Dec: "add the new videos to the studio website"; owner choice: sector films now, brand films only after each company has its email).
Same method as add_sector_films.py (3 Dec): patches the live index.html and i18n.js: the 17 films join the existing "Sectors" chip
(data-f="sec"), one card per film, BD_FILMS entries for the player and strings in all 8 languages. Titles stay in English (they are names).
Films: films/sec_<key>.mp4 (720p web copy of the final cut with music) + .jpg poster (+ HLS films/hls/sec_<key>/ built on the server).
  add_sector_films2.py <index.html> <i18n.js> <films dir with sec_<key>.mp4/.jpg> <out dir>"""
import sys, os, re, json, hashlib
IDX, I18N, FD, OUT = sys.argv[1:5]
FILMS = [("jewellery", "Fine Light"), ("industrial", "Made Here"), ("tech", "Small Wonders"), ("ebike", "City in Motion"), ("it", "Signal"),
         ("logistics", "On Time"), ("fashion", "Thread"), ("tiles", "Stone, Water, Light"), ("coffee", "From Cherry to Cup"), ("chocolate", "Slow Gold"),
         ("pet", "Real Ingredients, Real Joy"), ("outdoor", "The Outdoor Room"), ("paint", "Colour Moves In"), ("origin", "Origin"), ("agri", "The Season"),
         ("gear", "Into the Wild"), ("packaging", "Made to Hold")]
_K = [k for k, _ in FILMS]
def _d(*w): return dict(zip(_K, w))
SEC = dict(
 mk=_d("накит", "индустрија и производство", "потрошувачка технологија", "електрични велосипеди", "IT и телекомуникации", "логистика", "мода", "плочки и камен", "кафе",
       "чоколадо и слатки", "храна за миленици", "надворешен простор", "бои и премази", "производи со потекло", "земјоделство", "опрема за природа", "пакување"),
 en=_d("fine jewellery", "industry and manufacturing", "consumer technology", "e-bikes", "IT and telecoms", "logistics", "fashion", "tiles and stone", "coffee",
       "chocolate and confectionery", "pet food", "outdoor living", "paint and colour", "origin products", "agriculture", "outdoor gear", "packaging"),
 sq=_d("bizhuteri", "industri dhe prodhim", "teknologji konsumi", "biçikleta elektrike", "IT dhe telekomunikacion", "logjistikë", "modë", "pllaka dhe gur", "kafe",
       "çokollatë dhe ëmbëlsira", "ushqim për kafshë shtëpiake", "hapësira të jashtme", "bojëra dhe ngjyra", "produkte me origjinë", "bujqësi", "pajisje për natyrë", "paketim"),
 sr=_d("nakit", "industrija i proizvodnja", "potrošačka tehnologija", "električni bicikli", "IT i telekomunikacije", "logistika", "moda", "pločice i kamen", "kafa",
       "čokolada i slatkiši", "hrana za ljubimce", "spoljni prostor", "boje i premazi", "proizvodi sa poreklom", "poljoprivreda", "oprema za prirodu", "ambalaža"),
 hr=_d("nakit", "industrija i proizvodnja", "potrošačka tehnologija", "električni bicikli", "IT i telekomunikacije", "logistika", "moda", "pločice i kamen", "kava",
       "čokolada i slatkiši", "hrana za kućne ljubimce", "vanjski prostor", "boje i premazi", "proizvodi s podrijetlom", "poljoprivreda", "oprema za prirodu", "ambalaža"),
 sl=_d("nakit", "industrija in proizvodnja", "potrošniška tehnologija", "električna kolesa", "IT in telekomunikacije", "logistika", "moda", "ploščice in kamen", "kava",
       "čokolada in slaščice", "hrana za hišne ljubljenčke", "zunanji prostor", "barve in premazi", "izdelki s poreklom", "kmetijstvo", "oprema za naravo", "embalaža"),
 bg=_d("бижута", "индустрия и производство", "потребителска техника", "електрически велосипеди", "ИТ и телекомуникации", "логистика", "мода", "плочки и камък", "кафе",
       "шоколад и сладкарство", "храна за домашни любимци", "открити пространства", "бои и покрития", "продукти с произход", "земеделие", "екипировка за природата", "опаковки"),
 zh=_d("珠宝首饰", "工业制造", "消费电子", "电动自行车", "IT与通信", "物流", "时尚服饰", "瓷砖与石材", "咖啡", "巧克力与糖果", "宠物食品", "户外生活", "涂料与色彩", "原产地产品",
       "农业", "户外装备", "包装"))
CAT = dict(mk="Сектор", en="Sector", sq="Sektor", sr="Sektor", hr="Sektor", sl="Sektor", bg="Сектор", zh="行业")
CHIP = dict(mk="Секторски филмови", en="Sector films", sq="Filma sektoriale", sr="Sektorski filmovi", hr="Sektorski filmovi", sl="Sektorski filmi", bg="Секторни филми", zh="行业影片")
LINE = dict(mk="Студиски филм · {s}", en="Studio film · {s}", sq="Film studioje · {s}", sr="Studijski film · {s}", hr="Studijski film · {s}", sl="Studijski film · {s}", bg="Студиен филм · {s}", zh="工作室影片 · {s}")
ALT = dict(mk="Кадар од филмот: {t}", en="Frame from the film: {t}", sq="Kuadër nga filmi: {t}", sr="Kadar iz filma: {t}", hr="Kadar iz filma: {t}", sl="Kader iz filma: {t}", bg="Кадър от филма: {t}", zh="影片画面：{t}")
def v(p): return hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
def mmss(p):
    import subprocess
    s = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout))
    return f"{s // 60}:{s % 60:02d}"
h = open(IDX, encoding="utf-8").read(); assert 'data-film="sec_jewellery"' not in h, "already patched"
# strings
s = open(I18N, encoding="utf-8").read(); a = s.index("{"); D = json.loads(s[a:s.rindex("}") + 1])
for L in D:
    D[L].setdefault("cat.sec", CAT[L])   # the site already has the "Sectors" chip and label
    for k, t in FILMS:
        D[L][f"sec_{k}.t"] = t; D[L][f"sec_{k}.l"] = LINE[L].format(s=SEC[L][k]); D[L][f"sec_{k}.alt"] = ALT[L].format(t=t)
open(f"{OUT}/i18n.js", "w", encoding="utf-8").write(s[:a] + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + s[s.rindex("}") + 1:])
# chips: + concept chip, "all" count + 4
m = re.search(r'(<button type="button" class="chip" data-f="all" aria-pressed="true"><span data-i="f.all">[^<]*</span> <b>)(\d+)(</b></button>)', h)
h = h[:m.start()] + m.group(1) + str(int(m.group(2)) + len(FILMS)) + m.group(3) + h[m.end():]
sc = re.search(r'(<button type="button" class="chip" data-f="sec"[^>]*>.*?<b>)(\d+)(</b>)', h, re.S)   # existing "Sectors" chip: count + 17
h = h[:sc.start(2)] + str(int(sc.group(2)) + len(FILMS)) + h[sc.end(2):]
# cards at the end of #grid
cards = []
for k, t in FILMS:
    fid = f"sec_{k}"; mp4, jpg = f"{FD}/{fid}.mp4", f"{FD}/{fid}.jpg"; title = t
    cards.append(f'''<li class="fc rv" data-cat="sec"><a href="films/{fid}.mp4?v={v(mp4)}" data-film="{fid}">
<span class="im"><img src="films/{fid}.jpg?v={v(jpg)}" alt="{ALT["mk"].format(t=title)}" data-ia="alt:{fid}.alt" width="960" height="540" loading="lazy" decoding="async"><span class="ct" data-i="cat.sec">{CAT["mk"]}</span><span class="pl" aria-hidden="true"></span><span class="du">{mmss(mp4)}</span></span>
<span class="tx"><span class="h3" data-i="{fid}.t">{title}</span><span class="ln" data-i="{fid}.l">{LINE["mk"].format(s=SEC["mk"][k])}</span></span><span class="sr" data-i="work.play">Пуштете го филмот</span></a></li>''')
g = h.index('<ul class="grid" id="grid">'); e = h.index("</ul>", g)
h = h[:e] + "\n".join(cards) + "\n" + h[e:]
# player list
m = re.search(r"window\.BD_FILMS=(\[.*?\]);", h, re.S); L = json.loads(m.group(1))
L += [{"id": f"sec_{k}", "src": f"films/sec_{k}.mp4?v={v(f'{FD}/sec_{k}.mp4')}", "poster": f"films/sec_{k}.jpg?v={v(f'{FD}/sec_{k}.jpg')}", "sub": {}} for k, _ in FILMS]
h = h[:m.start(1)] + json.dumps(L, ensure_ascii=False) + h[m.end(1):]
# the page loads i18n.js?v=<tag>; browsers and Cloudflare keep the old file under the old tag, so the new keys would be missing and
# site.js would blank the new titles (seen live 5 Dec). Tag the new file with its own hash.
h = re.sub(r"i18n\.js\?v=[\w-]+", "i18n.js?v=" + v(f"{OUT}/i18n.js"), h)
open(f"{OUT}/{os.path.basename(IDX)}", "w", encoding="utf-8").write(h)   # same name as the page given: classic.html since the v3 go-live
print("patched", len(FILMS), "films")
