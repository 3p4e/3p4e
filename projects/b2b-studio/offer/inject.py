# Adds the offer configurator (v2) to a pitch page (used by cut/pitch_v3.build and by patch_live_pages.py on the server).
#  - every package card in <section id="offer"> gets data-pkg (starter / campaign / monthly / a sector preset); cards built with
#    the v1 price ranges are recognised by their range and their price text is REWRITTEN to the v2 price of the page's region,
#    so the card and the configurator always show the same number
#  - a "Custom offer" card (#bdcust) is added at the end of the offer section
#  - <link id="bd-offer-css"> before </head>, <script id="bd-offer-js" data-region=…> before </body>
# Idempotent: running it again on an already patched page changes nothing.
import os, re, json, html as H
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__))
_CAT = None
def catalog():
    global _CAT
    if _CAT is None: _CAT = json.load(open(os.path.join(HERE, "catalog.json"), encoding="utf-8"))
    return _CAT

# v1 card ranges (launch/site_work/prices_by_lang.json, Nov 2026) -> v1 id; unique across all languages
V1 = {'600-900': 'p1', '1800-3500': 'p2', '400-900': 'p3', '1500-4000': 'b1', '200-600': 'b2', '300-1000': 'b3', '500-2000': 'b4', '2500-6000': 'b5', '1500-3500': 'b6',
      '700-1000': 'p1', '2100-4000': 'p2', '450-1000': 'p3', '1700-4600': 'b1', '350-1150': 'b3', '600-2300': 'b4', '2900-6900': 'b5', '1700-4000': 'b6',
      '800-1200': 'p1', '2400-4500': 'p2', '600-1200': 'p3', '2000-5200': 'b1', '400-1300': 'b3', '650-2600': 'b4', '3300-7800': 'b5', '2000-4500': 'b6',
      '900-1300': 'p1', '2800-5000': 'p2', '700-1400': 'p3', '2100-5600': 'b1', '420-1400': 'b3', '700-2800': 'b4', '3500-8400': 'b5', '2100-4900': 'b6',
      '900-1500': 'p1', '3500-6000': 'p2', '900-1800': 'p3', '3000-7000': 'b1', '400-1200': 'b3', '800-3000': 'b4', '4000-9000': 'b5', '2500-5500': 'b6'}

def _rng(s):
    m = re.search(r"([\d.,]+)\s*[–-]\s*([\d.,]+)", s or "")
    return f'{int(re.sub(r"[.,]", "", m.group(1)))}-{int(re.sub(r"[.,]", "", m.group(2)))}' if m else None

def money(n, lang):
    s = f"{int(n):,}"; return "€" + (s if lang in ("en", "zh") else s.replace(",", "."))

def card_price(pid, lang, region):
    """The v2 price text for a card: '€700', '€600 / month', 'from €3,520' (sector presets are configurable)."""
    import catalog as C
    cat = catalog(); T = cat["langs"][lang]; R = cat["regions"][region]; U = T["ui"]
    pid = cat["legacy"].get(pid, pid)
    if pid in R["packages"]:
        p = R["packages"][pid]; return money(p["price"], lang) + (f' / {T["units"]["unit"]}' if p["per"] else "")
    v = money(C.preset_total(cat, region, pid, lang), lang)
    return f'{v}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {v}'

def rank_head(pid, lang):
    """Card heading: court rank (English, every language) with the plain localized name underneath."""
    cat = catalog(); T = cat["langs"][lang]; pid = cat["legacy"].get(pid, pid)
    plain = T["bundles"][pid] if pid in cat["bundles"] else (T["ui"]["custom"] if pid == "custom" else T["packages"][pid]["name"])
    return (f'<h3 class="bdo-rk" style="letter-spacing:.08em">{cat["rank"][pid]}</h3>'
            f'<div class="bdo-sub" style="opacity:.75;font-size:.95em;margin:-4px 0 6px">{H.escape(plain)}</div>')

def custom_card(lang, region):
    cat = catalog(); T = cat["langs"].get(lang) or cat["langs"]["en"]; U = T["ui"]
    v = money(cat["regions"][region]["min_order"], lang); amt = f'{v}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {v}'
    mail = "mailto:inf.unit@bigdogma.tech?subject="
    return (f'<!--bd-offer--><div class="price bund" id="bdcust" style="margin-top:16px"><div class="card rv in" data-pkg="custom">{rank_head("custom", lang)}'
            f'<div class="amt">{H.escape(amt)}</div><p>{H.escape(U["custom_d"])}</p><div class="bdo-btns">'
            f'<a class="btn a want" data-bd="custom" href="{mail}{quote(U["custom"])}">{H.escape(U["build"])}</a>'
            f'<a class="btn b" data-bd="quote" href="{mail}{quote(U["quote"])}">{H.escape(U["quote"])}</a></div></div></div><!--/bd-offer-->')

def annotate_offer(offer, lang, region, sector_map=None):
    """offer: the <section id="offer">…</section> html. Adds data-pkg, rewrites v1 prices to v2, appends the custom card.
    sector_map: optional {v1 id: preset} for a page whose sector card should open another preset (e.g. LED makers {"b5": "led"})."""
    if 'id="bdcust"' in offer: return offer
    cat = catalog(); lang = lang if lang in cat["langs"] else "en"; sector_map = sector_map or {}
    def card(m):
        tag, head, amt, rest = m.group(1), m.group(2), m.group(3), m.group(4)
        if "data-pkg" in tag: return m.group(0)
        v1 = V1.get(_rng(amt)); k = sector_map.get(v1, v1)
        if not k: return m.group(0)
        head = re.sub(r"<h3[^>]*>.*?</h3>", lambda _: rank_head(k, lang), head, count=1, flags=re.S)
        return tag[:-1] + f' data-pkg="{k}">' + head + H.escape(card_price(k, lang, region)) + rest
    offer = re.sub(r'(<div class="card[^"]*"[^>]*>)(.*?<div class="amt">)(.*?)(</div>)', card, offer, flags=re.S)
    i = offer.find('<p class="terms')
    if i < 0: i = offer.rfind("</div></section>")
    return offer[:i] + custom_card(lang, region) + offer[i:]

def tags(api_base="", region="intl"):
    b = api_base.rstrip("/") + "/api/offer"
    return (f'<link rel="stylesheet" id="bd-offer-css" href="{b}/static/configurator.css">',
            f'<script defer id="bd-offer-js" src="{b}/static/configurator.js" data-api="{b}" data-region="{region}"></script>')

def inject(page, lang=None, api_base=None, region=None, country=None, sector_map=None):
    """Whole page html -> patched page html (idempotent). region wins over country; both fall back to the page language."""
    import catalog as C
    if api_base is None: api_base = os.environ.get("OFFER_API_BASE", "")
    lang = lang or (re.search(r'<html lang="(\w+)"', page) or [None, "en"])[1]
    cat = catalog()
    region = region if region in cat["regions"] else (C.region_of_country(country) if country else cat["lang_region"].get(lang, cat["default_region"]))
    m = re.search(r'<section id="offer".*?</section>', page, re.S)
    if m: page = page[:m.start()] + annotate_offer(m.group(0), lang, region, sector_map) + page[m.end():]
    css, js = tags(api_base, region)
    if 'id="bd-offer-css"' not in page: page = page.replace("</head>", css + "</head>", 1)
    if 'id="bd-offer-js"' not in page: page = page.replace("</body>", js + "</body>", 1)
    return page
