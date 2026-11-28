# Adds the package configurator to a pitch page (used by cut/pitch_v3.build and by patch_live_pages.py on the server).
#  - every package card in <section id="offer"> gets data-pkg="p1|p2|p3|b1..b6" (matched by the price range it shows in that language)
#  - a "Custom offer" card (#bdcust) is added at the end of the offer section (build your own / ask for a custom quote)
#  - <link id="bd-offer-css"> before </head> and <script id="bd-offer-js" defer> before </body>
# Idempotent: running it again on an already patched page changes nothing.
import os, re, json, html as H
HERE = os.path.dirname(os.path.abspath(__file__))
_CAT = None
def catalog():
    global _CAT
    if _CAT is None: _CAT = json.load(open(os.path.join(HERE, "catalog.json"), encoding="utf-8"))
    return _CAT

def _rng(s):
    m = re.search(r"([\d.,]+)\s*[–-]\s*([\d.,]+)", s or "")
    return (int(re.sub(r"[.,]", "", m.group(1))), int(re.sub(r"[.,]", "", m.group(2)))) if m else None

def custom_card(lang):
    L = catalog()["langs"].get(lang) or catalog()["langs"]["en"]; U = L["ui"]; pk = L["packages"]["custom"]
    amt = ("€{:,}".format(pk["min"]) if lang in ("en", "zh") else "€{:,}".format(pk["min"]).replace(",", "."))
    amt = f'{amt}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {amt}'
    sub = H.escape(pk["name"]); mail = "mailto:inf.unit@bigdogma.tech?subject="
    from urllib.parse import quote
    return (f'<!--bd-offer--><div class="price bund" id="bdcust" style="margin-top:16px"><div class="card rv in" data-pkg="custom"><h3>{H.escape(U["custom"])}</h3>'
            f'<div class="amt">{H.escape(amt)}</div><p>{H.escape(U["custom_d"])}</p><div class="bdo-btns">'
            f'<a class="btn a want" data-bd="custom" href="{mail}{quote(pk["name"])}">{H.escape(U["build"])}</a>'
            f'<a class="btn b" data-bd="quote" href="{mail}{quote(U["quote"])}">{H.escape(U["quote"])}</a></div></div></div><!--/bd-offer-->')

def annotate_offer(offer, lang):
    """offer: the <section id="offer">…</section> html. Returns it with data-pkg on known cards and the custom card appended."""
    if 'id="bdcust"' in offer: return offer
    L = catalog()["langs"].get(lang) or catalog()["langs"]["en"]
    ranges = {_rng(p["range"]): k for k, p in L["packages"].items() if p.get("range")}
    def card(m):
        tag, body = m.group(1), m.group(2)
        if "data-pkg" in tag: return m.group(0)
        a = re.search(r'<div class="amt">(.*?)</div>', body, re.S); k = ranges.get(_rng(a.group(1))) if a else None
        return (tag[:-1] + f' data-pkg="{k}">' if k else tag) + body
    offer = re.sub(r'(<div class="card[^"]*"[^>]*>)(.*?<div class="amt">.*?</div>)', card, offer, flags=re.S)
    i = offer.find('<p class="terms')
    if i < 0: i = offer.rfind("</div></section>")
    return offer[:i] + custom_card(lang) + offer[i:]

def tags(api_base=""):
    b = api_base.rstrip("/") + "/api/offer"
    return (f'<link rel="stylesheet" id="bd-offer-css" href="{b}/static/configurator.css">',
            f'<script defer id="bd-offer-js" src="{b}/static/configurator.js" data-api="{b}"></script>')

def inject(page, lang=None, api_base=None):
    """Whole page html -> patched page html (idempotent)."""
    if api_base is None: api_base = os.environ.get("OFFER_API_BASE", "")
    lang = lang or (re.search(r'<html lang="(\w+)"', page) or [None, "en"])[1]
    m = re.search(r'<section id="offer".*?</section>', page, re.S)
    if m: page = page[:m.start()] + annotate_offer(m.group(0), lang) + page[m.end():]
    css, js = tags(api_base)
    if 'id="bd-offer-css"' not in page: page = page.replace("</head>", css + "</head>", 1)
    if 'id="bd-offer-js"' not in page: page = page.replace("</body>", js + "</body>", 1)
    return page
