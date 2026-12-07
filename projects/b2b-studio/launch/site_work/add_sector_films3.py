#!/usr/bin/env python3
"""Add the 6 studio sector films rendered 5 Dec 2026 (showcase/make_showcase.py ORDER10: yacht, whisky, EV charging, hotel, perfume, insurance)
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
FILMS = [("yacht", "Open Water"), ("whisky", "Patience"), ("evcharge", "Charged"), ("hotel", "Stay"), ("perfume", "Essence"), ("insurance", "Covered")]
if sys.argv[5:]: FILMS = [x for x in FILMS if x[0] in sys.argv[5:]]   # only the films that passed QA
_K = [k for k, _ in [("yacht", 0), ("whisky", 0), ("evcharge", 0), ("hotel", 0), ("perfume", 0), ("insurance", 0)]]
def _d(*w): return dict(zip(_K, w))
SEC = dict(
 mk=_d("јахти и наутика", "виски и жестоки пијалаци", "полнење на електрични возила", "хотели и одморалишта", "парфеми", "осигурување"),
 en=_d("yachts and marine", "whisky and spirits", "EV charging", "hotels and resorts", "perfume and fragrance", "insurance"),
 sq=_d("jahte dhe detari", "uiski dhe pije alkoolike", "karikim i automjeteve elektrike", "hotele dhe resorte", "parfume", "sigurime"),
 sr=_d("jahte i nautika", "viski i žestoka pića", "punjenje električnih vozila", "hoteli i odmarališta", "parfemi", "osiguranje"),
 hr=_d("jahte i nautika", "viski i žestoka pića", "punjenje električnih vozila", "hoteli i odmarališta", "parfemi", "osiguranje"),
 sl=_d("jahte in navtika", "viski in žgane pijače", "polnjenje električnih vozil", "hoteli in letovišča", "parfumi", "zavarovanje"),
 bg=_d("яхти и мореплаване", "уиски и спиртни напитки", "зареждане на електромобили", "хотели и курорти", "парфюми", "застраховане"),
 zh=_d("游艇与航海", "威士忌与烈酒", "电动汽车充电", "酒店与度假村", "香水", "保险"))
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
