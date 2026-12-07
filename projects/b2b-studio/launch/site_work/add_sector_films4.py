#!/usr/bin/env python3
"""Add the 21 studio sector films of 7 Dec 2026 (showcase/make_showcase.py ORDER11: furniture, car dealers, hospitals, universities, pharma, food, industry, construction, real estate, retail, alpine resort)
to the live bigdogma.tech films grid, after their QA. Same method as add_sector_films2.py: the films join the "Sectors" chip (data-f="sec"),
one card per film, BD_FILMS entries for the player and strings in all 8 languages; titles stay in English.
Films: films/sec_<key>.mp4 (720p web copy of the final 16:9 cut with music) + .jpg poster (+ HLS films/hls/sec_<key>/ built on the server).
  add_sector_films3.py <content page> <i18n.js> <films dir with sec_<key>.mp4/.jpg> <out dir> [keys to add ...]   (keys space-separated)
Since the v3 go-live (5 Dec, launch/site_work/v3/golive.sh) the home page is the v3 design and reads its films from classic.html:
pass classic.html as <content page> and install <out dir>/index.html AS classic.html. Then point the i18n.js?v= tag of the live
index.html (v3) at the new hash too: the v3 cards take their titles only from i18n.js, so a stale cached file shows untitled cards.
Deployed 5 Dec 22:58 UTC: yacht, whisky, hotel, insurance (QA grade C); evcharge and perfume failed QA (F) and wait for the O1 re-render."""
import sys, os, re, json, hashlib
IDX, I18N, FD, OUT = sys.argv[1:5]
TITLE = dict(furniture_a="Grain", furniture_b="Soft Light", autodealer_a="The Showroom", autodealer_b="First Drive", hospital_a="Care", hospital_b="Precision",
             university_a="Campus", university_b="Lab to Life", pharma_a="Formula", pharma_b="From Nature", food_a="The Harvest", food_b="Fresh",
             industry_a="Process", industry_b="Scale", construction_a="The Road", construction_b="Skyline", realestate_a="Home", realestate_b="City Living",
             retail_b="Fresh Every Day", alpine_a="Altitude", alpine_b="Summer Peaks")
FILMS = {s: [f"{s}_a", f"{s}_b"] for s in ("furniture", "autodealer", "hospital", "university", "pharma", "food", "industry", "construction", "realestate", "alpine")}
FILMS["retail"] = ["retail_b", "food_b"]
KEY2SEC = {}
for k in "cardo comforty simpo bizzarto hanak prostoria lago zanat flexispot gandiablasco wittmann team7 wewood vondom nurus artisan cor laskasas".split(): KEY2SEC["email_" + k] = "furniture"
for k in ("univerzitet_singidunum", "university_american_college_skopje", "universiteti_epoka", "ubt"): KEY2SEC[k] = "university"
for k in ("euroimpex", "kia_north_macedonia", "auto_mita", "bunjo_grupacija", "porsche_bh"): KEY2SEC[k] = "autodealer"
for k in ("spitali_amerikan", "re_medika", "acibadem_bel_medic", "acibadem_sistina"): KEY2SEC[k] = "hospital"
for k in ("trepharm", "bosnalijek"): KEY2SEC[k] = "pharma"
for k in ("im_matijevic", "mk_group"): KEY2SEC[k] = "food"
KEY2SEC.update({"elixir_group": "industry", "bemax": "construction", "city_expert": "realestate", "bingo": "retail", "email_andermatt": "alpine"})
SEC_PHRASE = dict(  # sector wording per page language
 mk=dict(furniture="мебел и ентериер", autodealer="автомобилски салони", hospital="болници и клиники", university="универзитети", pharma="фармација", food="храна и земјоделство", industry="индустрија", construction="градежништво", realestate="недвижности", retail="трговија на мало", alpine="планински одмаралишта"),
 en=dict(furniture="furniture and interiors", autodealer="car dealers", hospital="hospitals and clinics", university="universities", pharma="pharma", food="food and agriculture", industry="industry", construction="construction", realestate="real estate", retail="retail", alpine="mountain resorts"),
 sq=dict(furniture="mobilje dhe interiore", autodealer="shitës makinash", hospital="spitale dhe klinika", university="universitete", pharma="farmaci", food="ushqim dhe bujqësi", industry="industri", construction="ndërtim", realestate="pasuri të patundshme", retail="tregti me pakicë", alpine="resorte malore"),
 sr=dict(furniture="nameštaj i enterijer", autodealer="auto-saloni", hospital="bolnice i klinike", university="univerziteti", pharma="farmacija", food="hrana i poljoprivreda", industry="industrija", construction="građevinarstvo", realestate="nekretnine", retail="maloprodaja", alpine="planinska odmarališta"),
 hr=dict(furniture="namještaj i interijeri", autodealer="autosaloni", hospital="bolnice i klinike", university="sveučilišta", pharma="farmacija", food="hrana i poljoprivreda", industry="industrija", construction="građevinarstvo", realestate="nekretnine", retail="maloprodaja", alpine="planinska odmarališta"),
 sl=dict(furniture="pohištvo in notranjost", autodealer="avtosaloni", hospital="bolnišnice in klinike", university="univerze", pharma="farmacija", food="hrana in kmetijstvo", industry="industrija", construction="gradbeništvo", realestate="nepremičnine", retail="trgovina na drobno", alpine="gorska letovišča"),
 bg=dict(furniture="мебели и интериор", autodealer="автосалони", hospital="болници и клиники", university="университети", pharma="фармация", food="храни и земеделие", industry="индустрия", construction="строителство", realestate="недвижими имоти", retail="търговия на дребно", alpine="планински курорти"),
 zh=dict(furniture="家具与室内", autodealer="汽车经销商", hospital="医院与诊所", university="大学", pharma="制药", food="食品与农业", industry="工业", construction="建筑", realestate="房地产", retail="零售", alpine="山地度假村"))
LINE = dict(mk="Студиски филм · {s}", en="Studio film · {s}", sq="Film studioje · {s}", sr="Studijski film · {s}", hr="Studijski film · {s}", sl="Studijski film · {s}", bg="Студиен филм · {s}", zh="工作室影片 · {s}")

ORDER = ["furniture_a", "furniture_b", "autodealer_a", "autodealer_b", "hospital_a", "hospital_b", "university_a", "university_b", "pharma_a", "pharma_b", "food_a", "food_b",
         "industry_a", "industry_b", "construction_a", "construction_b", "realestate_a", "realestate_b", "retail_b", "alpine_a", "alpine_b"]
FILMS = [(k, TITLE[k]) for k in ORDER]
if sys.argv[5:]: FILMS = [x for x in FILMS if x[0] in sys.argv[5:]]
_SECT = lambda k: k.rsplit("_", 1)[0]
SEC = {L: {k: SEC_PHRASE[L][_SECT(k)] for k, _ in FILMS} for L in SEC_PHRASE}
CAT = dict(mk="Сектор", en="Sector", sq="Sektor", sr="Sektor", hr="Sektor", sl="Sektor", bg="Сектор", zh="行业")
CHIP = dict(mk="Секторски филмови", en="Sector films", sq="Filma sektoriale", sr="Sektorski filmovi", hr="Sektorski filmovi", sl="Sektorski filmi", bg="Секторни филми", zh="行业影片")
LINE = dict(mk="Студиски филм · {s}", en="Studio film · {s}", sq="Film studioje · {s}", sr="Studijski film · {s}", hr="Studijski film · {s}", sl="Studijski film · {s}", bg="Студиен филм · {s}", zh="工作室影片 · {s}")
ALT = dict(mk="Кадар од филмот: {t}", en="Frame from the film: {t}", sq="Kuadër nga filmi: {t}", sr="Kadar iz filma: {t}", hr="Kadar iz filma: {t}", sl="Kader iz filma: {t}", bg="Кадър от филма: {t}", zh="影片画面：{t}")
def v(p): return hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
def mmss(p):
    import subprocess
    s = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout))
    return f"{s // 60}:{s % 60:02d}"
h = open(IDX, encoding="utf-8").read(); FILMS = [x for x in FILMS if f'data-film="sec_{x[0]}"' not in h]; assert FILMS, "already patched"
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
open(f"{OUT}/index.html", "w", encoding="utf-8").write(h)
print("patched", len(FILMS), "films")
