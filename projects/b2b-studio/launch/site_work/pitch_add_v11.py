#!/usr/bin/env python3
"""Owner 6 Dec 2026: "pitch pages that are sent to companies and have no videos inside at all ... generate keyframes and at least 2 videos for them
(sector content, usable on the studio webpage too)". Puts the 22 v11 sector films (showcase/make_showcase.py ORDER11) back on the 40 emailed pitch pages
that lost every film in the 6 Dec video-QA retirement (list: /opt/bd_work/vqa/empty_pages_info.json).
For every page: the original films section (and the 9:16 row, where the page had one) is taken from the QA backup of that page, its cards are replaced
by the two films of the page's sector, the number in the heading follows, and the block goes back where it was (before the section that followed it);
the web copies are hard-linked into the page folder. Backup of every live page first. 'retail' pages (Bingo) get retail_b + food_b (retail_a is held).
  pitch_add_v11.py <web dir with sec_*.mp4/.jpg> <backup dir for the live pages> [--dry]"""
import sys, os, re, json, glob
WEB, BK = sys.argv[1], sys.argv[2]; DRY = "--dry" in sys.argv
SITE = "/opt/stacks/ai-studio-pitch/site"; QB = "/opt/bd_work"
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
SEC = dict(  # sector wording per page language
 mk=dict(furniture="мебел и ентериер", autodealer="автомобилски салони", hospital="болници и клиники", university="универзитети", pharma="фармација", food="храна и земјоделство", industry="индустрија", construction="градежништво", realestate="недвижности", retail="трговија на мало", alpine="планински одмаралишта"),
 en=dict(furniture="furniture and interiors", autodealer="car dealers", hospital="hospitals and clinics", university="universities", pharma="pharma", food="food and agriculture", industry="industry", construction="construction", realestate="real estate", retail="retail", alpine="mountain resorts"),
 sq=dict(furniture="mobilje dhe interiore", autodealer="shitës makinash", hospital="spitale dhe klinika", university="universitete", pharma="farmaci", food="ushqim dhe bujqësi", industry="industri", construction="ndërtim", realestate="pasuri të patundshme", retail="tregti me pakicë", alpine="resorte malore"),
 sr=dict(furniture="nameštaj i enterijer", autodealer="auto-saloni", hospital="bolnice i klinike", university="univerziteti", pharma="farmacija", food="hrana i poljoprivreda", industry="industrija", construction="građevinarstvo", realestate="nekretnine", retail="maloprodaja", alpine="planinska odmarališta"),
 hr=dict(furniture="namještaj i interijeri", autodealer="autosaloni", hospital="bolnice i klinike", university="sveučilišta", pharma="farmacija", food="hrana i poljoprivreda", industry="industrija", construction="građevinarstvo", realestate="nekretnine", retail="maloprodaja", alpine="planinska odmarališta"),
 sl=dict(furniture="pohištvo in notranjost", autodealer="avtosaloni", hospital="bolnišnice in klinike", university="univerze", pharma="farmacija", food="hrana in kmetijstvo", industry="industrija", construction="gradbeništvo", realestate="nepremičnine", retail="trgovina na drobno", alpine="gorska letovišča"),
 bg=dict(furniture="мебели и интериор", autodealer="автосалони", hospital="болници и клиники", university="университети", pharma="фармация", food="храни и земеделие", industry="индустрия", construction="строителство", realestate="недвижими имоти", retail="търговия на дребно", alpine="планински курорти"),
 zh=dict(furniture="家具与室内", autodealer="汽车经销商", hospital="医院与诊所", university="大学", pharma="制药", food="食品与农业", industry="工业", construction="建筑", realestate="房地产", retail="零售", alpine="山地度假村"))
LINE = dict(mk="Студиски филм · {s}", en="Studio film · {s}", sq="Film studioje · {s}", sr="Studijski film · {s}", hr="Studijski film · {s}", sl="Studijski film · {s}", bg="Студиен филм · {s}", zh="工作室影片 · {s}")
def card(fid, lang, sec, ct, v):
    name = f"sec_{fid}"; t = TITLE[fid]; has9 = os.path.exists(f"{WEB}/{name}_9x16.mp4") and fid.endswith("_a")
    dv = f' data-v="{name}_9x16.mp4" data-vp="{name}_9x16.jpg"' if has9 and v else ""
    return (f'<li class="fc"><a href="{name}.mp4" data-play="{name}.mp4" data-t="{t}" data-p="{name}.jpg"{dv}><span class="im"><img src="{name}.jpg" alt="" loading="lazy">'
            f'<span class="ct">{ct}</span><span class="pl"></span></span><span class="tx"><b>{t}</b><span>{LINE[lang].format(s=SEC[lang][sec])}</span></span></a></li>')
info = json.load(open(f"{QB}/vqa/empty_pages_info.json")); rep = []
for it in info:
    tok, key = it["tok"], it["key"]; sec = KEY2SEC.get(key)
    if not sec: rep.append((tok, key, "NO SECTOR")); continue
    live = f"{SITE}/{tok}/index.html"; h = open(live, encoding="utf-8").read()
    if 'id="fg"' in h: rep.append((tok, key, "page still has its own films grid: skipped")); continue
    bk = [x for x in sorted(glob.glob(f"{QB}/backup_qa_retire_*_20261206/{tok}/index.html")) if 'id="fg"' in open(x, encoding="utf-8").read()]
    if not bk: rep.append((tok, key, "NO BACKUP WITH A FILMS SECTION")); continue
    b = open(bk[0], encoding="utf-8").read(); lang = re.search(r'<html lang="(\w+)"', h).group(1)
    s = b.find('<section id="films"'); g = b.find('id="fg"', s)
    if s < 0 or g < 0: rep.append((tok, key, "backup without films section")); continue
    e = b.find("</section>", g) + 10; films_part = b[s:e]; ct = re.search(r'<span class="ct">([^<]*)</span>', films_part).group(1)
    ids = FILMS[sec]; has_v = any(f.endswith("_a") and os.path.exists(f"{WEB}/sec_{f}_9x16.mp4") for f in ids)
    nxt = b[e:e + 400]; vr = re.match(r'\s*<section class="alt"><div class="wrap"><div class="eyebrow rv">[^<]*</div><h2 class="sh rv">[^<]*</h2><p class="sp rv">[^<]*</p><ul class="vrow">.*?</ul></div></section>', nxt + b[e + 400:e + 4000], re.S)
    vpart = ""
    if vr:
        vtxt = vr.group(0); e2 = e + len(vtxt)
        if has_v:
            items = "".join(f'<li><video data-src="sec_{f}_9x16.mp4" poster="sec_{f}_9x16.jpg" muted loop playsinline preload="none"></video><span>{TITLE[f]}</span></li>' for f in ids if f.endswith("_a") and os.path.exists(f"{WEB}/sec_{f}_9x16.mp4"))
            vpart = re.sub(r'<ul class="vrow">.*?</ul>', lambda m: f'<ul class="vrow">{items}</ul>', vtxt, flags=re.S)
        e = e2
    grid = '<ul class="grid" id="fg">' + "".join(card(f, lang, sf, ct, has_v) for f, sf in zip(ids, (sec, sec) if sec != "retail" else ("retail", "food"))) + "</ul>"
    new = re.sub(r'<ul class="grid" id="fg">.*?</ul>', lambda m: grid, films_part, flags=re.S)
    new = re.sub(r'(<h2 class="sh rv">)\d+', lambda m: m.group(1) + str(len(ids)), new, count=1)
    if sl_fix := (lang == "sl"): new = new.replace("filmi iz", "filma iz")
    if not has_v: new = re.sub(r'<div class="fmt rv".*?</div>\s*', "", new, flags=re.S)
    marker = b[e:e + 160]; blk = new + ("\n" + vpart if vpart else "")
    if h.count(marker) != 1: rep.append((tok, key, f"marker found {h.count(marker)}x")); continue
    out = h.replace(marker, blk + "\n" + marker, 1)
    files = [f"sec_{f}.mp4" for f in ids] + [f"sec_{f}.jpg" for f in ids] + [f"sec_{f}_9x16.{x}" for f in ids if f.endswith("_a") for x in ("mp4", "jpg")]
    miss = [f for f in files if not os.path.exists(f"{WEB}/{f}")]
    if miss and not DRY: rep.append((tok, key, f"missing files {miss[:2]}")); continue
    if not DRY:
        os.makedirs(f"{BK}/{tok}", exist_ok=True); open(f"{BK}/{tok}/index.html", "w", encoding="utf-8").write(h)
        for f in files:
            d = f"{SITE}/{tok}/{f}"
            if not os.path.exists(d): os.link(f"{WEB}/{f}", d)
        tmp = live + ".new"; open(tmp, "w", encoding="utf-8").write(out); os.replace(tmp, live)
    rep.append((tok, key, f"OK {sec} lang={lang} films={len(ids)} 9x16={'y' if has_v else 'n'} +{len(out) - len(h)}B"))
for r in rep: print(*r)
print("ok:", sum(1 for r in rep if r[2].startswith("OK")), "of", len(rep))
