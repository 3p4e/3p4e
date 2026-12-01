#!/usr/bin/env python3
# v4 package overview PDFs for the pitch pages (owner 2026-12-01: offer.pdf was still the v3 range sheet).
# Input: the --export JSON of bake_v4_pages.py (per page: folder, file, lang, region, quote, title, baked offer section).
# Output: <out>/<folder>/offer.pdf, one per page folder: the page's own (baked v4) package cards + the standard line, prices for
# the page's region, validity, price note, AI note and a pointer to the page's offer builder. Folders with an English page and a
# Chinese twin get one PDF with an English page and a 中文 page (both pages link the same offer.pdf).
# Rendered with Playwright/Chromium (A4).   python3 offer_overview_pdf.py <export.json> <out dir> [catalog.json]
import sys, os, re, json, html as H, datetime, subprocess

EXP, OUT = sys.argv[1], sys.argv[2]
CAT = json.load(open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog.json"), encoding="utf-8"))
AI = dict(en="All films are made with AI; every film says so from its first frame.",
          mk="Сите филмови се направени со AI; секој филм тоа го наведува од првиот кадар.",
          sr="Svi filmovi su napravljeni uz pomoć AI; svaki film to navodi od prvog kadra.",
          sq="Të gjithë filmat janë bërë me AI; çdo film e tregon këtë që nga kuadri i parë.",
          sl="Vsi filmi so narejeni z AI; vsak film to navede že v prvem kadru.",
          hr="Svi filmovi izrađeni su pomoću AI; svaki film to navodi od prvog kadra.",
          bg="Всички филми са създадени с AI; всеки филм посочва това от първия кадър.",
          zh="所有影片均由AI制作，每部影片从第一帧起即予以标注。")
CFG = dict(en='The "{b}" button on your page makes an exact offer for your selection.',
           mk="Копчето „{b}“ на вашата страница прави точна понуда за вашиот избор.",
           sr="Dugme „{b}“ na vašoj stranici pravi tačnu ponudu za vaš izbor.",
           sq="Butoni „{b}“ në faqen tuaj krijon një ofertë të saktë për zgjedhjen tuaj.",
           sl="Gumb »{b}« na vaši strani pripravi natančno ponudbo za vašo izbiro.",
           hr="Gumb „{b}” na vašoj stranici izrađuje točnu ponudu za vaš odabir.",
           bg="Бутонът „{b}“ на вашата страница прави точна оферта за вашия избор.",
           zh="点击您页面上的“{b}”按钮，即可为所选内容生成精确报价。")
FOR = dict(en="Video packages for {c}", mk="Видео пакети за {c}", sr="Video paketi za {c}", sq="Paketa video për {c}",
           sl="Video paketi za {c}", hr="Video paketi za {c}", bg="Видео пакети за {c}", zh="{c} 视频套餐")
TODAY = datetime.date.today(); VALID = TODAY + datetime.timedelta(days=int(CAT.get("validity_days", 30)))
def dfmt(d, lang): return d.isoformat() if lang == "zh" else d.strftime("%d.%m.%Y")

def cards(sec):
    out = []
    for m in re.finditer(r'<div class="card[^"]*"[^>]*\bdata-pkg="([^"]+)"[^>]*>', sec):
        depth, i = 0, m.start()
        for t in re.finditer(r"<(/?)div\b[^>]*>", sec[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0: out.append(sec[i:i + t.end()]); break
    return out

def txt(rx, blk):
    m = re.search(rx, blk, re.S); return H.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""

def section(p):
    lang = p["lang"]; T = CAT["langs"][lang]; U = T["ui"]; P = T["pdf"]
    company = re.sub(r"^\s*BIG DOGMA\s*[×x]\s*", "", p["title"]).strip()
    rows = []
    for blk in cards(p["offer"]):
        rank = txt(r'<h3[^>]*>(.*?)</h3>', blk); name = txt(r'<div class="bdo-sub"[^>]*>(.*?)</div>', blk)
        amt = txt(r'<div class="amt"[^>]*>(.*?)</div>', blk); inc = txt(r"<p>(.*?)</p>", blk); hot = txt(r'<span class="tag"[^>]*>(.*?)</span>', blk)
        items = "".join(f"<li>{H.escape(x)}</li>" for x in inc.split(" · ") if x)
        rows.append(f'<div class="card"><div class="hd"><span class="rk">{H.escape(rank)}</span> <span class="nm">{H.escape(name)}</span>'
                    + (f' <span class="tag">{H.escape(hot)}</span>' if hot else "") + f'<span class="amt">{H.escape(amt)}</span></div><ul>{items}</ul></div>')
    std = T["packages"]["squire"]["include"][-1]
    return (f'<section lang="{lang}"><header><div class="brand">{H.escape(CAT["brand"])}</div><div class="doc">{H.escape(P["title"])}</div></header>'
            + (f'<h1>{H.escape(FOR[lang].format(c=company))}</h1>' if company else "")
            + f'<p class="meta">{H.escape(P["valid"])}: {dfmt(VALID, lang)} · {H.escape(U["vatnote"])}</p>'
            + "".join(rows)
            + f'<p class="std">{H.escape(std)}</p><p class="note">{H.escape(CFG[lang].format(b=U["build"]))}</p>'
            + f'<p class="note">{H.escape(AI[lang])}</p><footer>{H.escape(CAT["email"])} · {H.escape(CAT["site"])}</footer></section>')

CSS = ("@page{size:A4;margin:14mm}body{font:10.5px/1.45 'Noto Sans','Noto Sans CJK SC',system-ui,sans-serif;color:#111;margin:0}"
       "section{page-break-after:always}section:last-child{page-break-after:auto}"
       "header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #111;padding-bottom:6px;margin-bottom:10px}"
       ".brand{font-weight:800;font-size:15px;letter-spacing:.04em}.doc{font-weight:700;color:#555}h1{font-size:17px;margin:4px 0 2px}"
       ".meta{color:#555;font-size:9.5px;margin:0 0 10px}.card{border:1px solid #ccc;border-radius:8px;padding:7px 10px;margin:0 0 7px;page-break-inside:avoid}"
       ".hd{display:flex;gap:6px;align-items:baseline}.rk{font-weight:800;letter-spacing:.08em}.nm{color:#333}.amt{margin-left:auto;font-weight:800;font-size:13px}"
       ".tag{font-size:8.5px;background:#f2c14e;padding:1px 6px;border-radius:99px}ul{margin:4px 0 0 16px;padding:0}li{margin:0}"
       ".std{font-size:9.5px;color:#333;border-top:1px solid #ddd;padding-top:6px}.note{font-size:9.5px;color:#555;margin:3px 0}footer{margin-top:8px;font-size:9.5px;color:#555}")

pages = json.load(open(EXP, encoding="utf-8")); by = {}
for p in pages: by.setdefault(p["folder"], []).append(p)
jobs = []
for folder, ps in by.items():
    ps.sort(key=lambda p: (p["file"] != "index.html", p["file"]))      # main page first, zh twin second
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(section(p) for p in ps)}</body></html>'
    d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True); open(f"{d}/offer.html", "w", encoding="utf-8").write(html); jobs.append(f"{d}/offer.html")
JS = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      "for(const f of process.argv.slice(1)){await p.goto('file://'+f,{waitUntil:'load'});await p.pdf({path:f.replace('offer.html','offer.pdf'),format:'A4',printBackground:true});}"
      "await b.close()})()")
subprocess.run(["node", "-e", JS] + jobs, check=True, cwd="/tmp")
for f in jobs: os.remove(f)
print("pdfs", len(jobs))
