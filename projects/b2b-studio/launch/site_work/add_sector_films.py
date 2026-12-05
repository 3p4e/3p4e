#!/usr/bin/env python3
"""Add the eight studio sector films (3 Dec 2026) to the live bigdogma.tech films grid (owner 3 Dec: "add them to the studio page").
Same method as add_concept_films.py: patches the live index.html and i18n.js with the 8 films added to the existing "Sectors" chip (data-f="sec"), one card per
film, BD_FILMS entries for the player and strings in all 8 languages. Films: films/sec_<key>.mp4/.jpg (+ HLS films/hls/sec_<key>/).
  add_sector_films.py <index.html> <i18n.js> <films dir with sec_<key>.mp4/.jpg> <out dir>"""
import sys, os, re, json, hashlib
IDX, I18N, FD, OUT = sys.argv[1:5]
FILMS = [("cosmetics", "First Light"), ("furniture", "The Kitchen at Seven"), ("water", "Source"), ("spa", "Steam"),
         ("clinic", "The Clinic"), ("heatpump", "Quiet Winter"), ("bank", "Morning in the City"), ("education", "First Day")]
SEC = dict(
 mk=dict(cosmetics="козметика", furniture="мебел и ентериери", water="вода и пијалаци", spa="спа и велнес", clinic="приватни клиники", heatpump="греење и топлински пумпи", bank="банкарство", education="образование"),
 en=dict(cosmetics="cosmetics", furniture="furniture and interiors", water="water and drinks", spa="spa and wellness", clinic="private clinics", heatpump="heating and heat pumps", bank="banking", education="education"),
 sq=dict(cosmetics="kozmetikë", furniture="mobilie dhe interier", water="ujë dhe pije", spa="spa dhe mirëqenie", clinic="klinika private", heatpump="ngrohje dhe pompa nxehtësie", bank="bankar", education="arsim"),
 sr=dict(cosmetics="kozmetika", furniture="nameštaj i enterijer", water="voda i pića", spa="spa i velnes", clinic="privatne klinike", heatpump="grejanje i toplotne pumpe", bank="bankarstvo", education="obrazovanje"),
 hr=dict(cosmetics="kozmetika", furniture="namještaj i interijer", water="voda i pića", spa="spa i wellness", clinic="privatne klinike", heatpump="grijanje i dizalice topline", bank="bankarstvo", education="obrazovanje"),
 sl=dict(cosmetics="kozmetika", furniture="pohištvo in notranja oprema", water="voda in pijače", spa="spa in wellness", clinic="zasebne klinike", heatpump="ogrevanje in toplotne črpalke", bank="bančništvo", education="izobraževanje"),
 bg=dict(cosmetics="козметика", furniture="мебели и интериор", water="вода и напитки", spa="спа и уелнес", clinic="частни клиники", heatpump="отопление и термопомпи", bank="банкиране", education="образование"),
 zh=dict(cosmetics="美妆护肤", furniture="家具与室内", water="饮用水与饮料", spa="水疗与康养", clinic="私立诊所", heatpump="供暖与热泵", bank="银行金融", education="教育"))
CAT = dict(mk="Сектор", en="Sector", sq="Sektor", sr="Sektor", hr="Sektor", sl="Sektor", bg="Сектор", zh="行业")
CHIP = dict(mk="Секторски филмови", en="Sector films", sq="Filma sektoriale", sr="Sektorski filmovi", hr="Sektorski filmovi", sl="Sektorski filmi", bg="Секторни филми", zh="行业影片")
LINE = dict(mk="Студиски филм · {s}", en="Studio film · {s}", sq="Film studioje · {s}", sr="Studijski film · {s}", hr="Studijski film · {s}", sl="Studijski film · {s}", bg="Студиен филм · {s}", zh="工作室影片 · {s}")
ALT = dict(mk="Кадар од филмот: {t}", en="Frame from the film: {t}", sq="Kuadër nga filmi: {t}", sr="Kadar iz filma: {t}", hr="Kadar iz filma: {t}", sl="Kader iz filma: {t}", bg="Кадър от филма: {t}", zh="影片画面：{t}")
def v(p): return hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
def mmss(p):
    import subprocess
    s = int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout))
    return f"{s // 60}:{s % 60:02d}"
h = open(IDX, encoding="utf-8").read(); assert 'data-film="sec_cosmetics"' not in h, "already patched"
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
sc = re.search(r'(<button type="button" class="chip" data-f="sec"[^>]*>.*?<b>)(\d+)(</b>)', h, re.S)   # existing "Sectors" chip: count + 8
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
open(f"{OUT}/{os.path.basename(IDX)}", "w", encoding="utf-8").write(h)   # same name as the page given: classic.html since the v3 go-live
print("patched", len(FILMS), "films")
