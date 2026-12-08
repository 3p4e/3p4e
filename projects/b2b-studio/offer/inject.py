# Adds the offer configurator (v3, court-rank packages) to a pitch page and rewrites its offer cards.
# Used by cut/pitch_v3.build (new pages) and patch_live_pages.py (live pages, run on the server).
#  - every v1 package card (recognised by its v1 price range) becomes a rank card: heading = RANK (English, every language),
#    the plain localized name under it, ONE price for the page's region ("from" only for per-month BARON), a short concrete
#    "what you get" line built from the catalogue, data-pkg=<rank id>; per-page overrides can retarget or drop a card
#  - quote-only pages: no prices, every card opens the brief-only "ask for a quote" mode
#  - the terms line is replaced by the v3 terms; an EMPEROR (custom) card is appended
#  - <link id="bd-offer-css"> before </head>, <script id="bd-offer-js" data-region=…> before </body>
# Idempotent: a page that already has id="bdcust" keeps its offer section; tags are added only once.
import os, re, json, html as H
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__))
_CAT = None
def catalog():
    global _CAT
    if _CAT is None: _CAT = json.load(open(os.path.join(HERE, "catalog.json"), encoding="utf-8"))
    return _CAT
def L(mk, sr, sq, sl, en, zh): return dict(mk=mk, sr=sr, sq=sq, sl=sl, en=en, zh=zh)

# v1 card ranges (launch/site_work/prices_by_lang.json, Nov 2026) -> v1 id; unique across all languages
V1 = {'600-900': 'p1', '1800-3500': 'p2', '400-900': 'p3', '1500-4000': 'b1', '200-600': 'b2', '300-1000': 'b3', '500-2000': 'b4', '2500-6000': 'b5', '1500-3500': 'b6',
      '700-1000': 'p1', '2100-4000': 'p2', '450-1000': 'p3', '1700-4600': 'b1', '350-1150': 'b3', '600-2300': 'b4', '2900-6900': 'b5', '1700-4000': 'b6',
      '800-1200': 'p1', '2400-4500': 'p2', '600-1200': 'p3', '2000-5200': 'b1', '400-1300': 'b3', '650-2600': 'b4', '3300-7800': 'b5', '2000-4500': 'b6',
      '900-1300': 'p1', '2800-5000': 'p2', '700-1400': 'p3', '2100-5600': 'b1', '420-1400': 'b3', '700-2800': 'b4', '3500-8400': 'b5', '2100-4900': 'b6',
      '900-1500': 'p1', '3500-6000': 'p2', '900-1800': 'p3', '3000-7000': 'b1', '400-1200': 'b3', '800-3000': 'b4', '4000-9000': 'b5', '2500-5500': 'b6'}

TERMS = L("Испорака 7–10 работни дена по одобрување на клучните кадри · 2 рунди корекции · права: веб, мрежи, ваши екрани, салони и саеми (ТВ / билборд / кино +25 %) · секој филм е генериран со AI и означен · секој кадар се проверува слика по слика: кадар со видлива AI грешка го правиме повторно бесплатно · цени во евра, ДДВ не се пресметува · понудата важи 30 дена.",
          "Isporuka 7–10 radnih dana od odobrenja ključnih kadrova · 2 runde izmena · prava: web, mreže, vaši ekrani, saloni i sajmovi (TV / bilbord / bioskop +25 %) · svaki film je generisan uz AI i označen · svaki kadar proveravamo slika po slika: kadar sa vidljivom AI greškom pravimo ponovo besplatno · cene u evrima, PDV se ne obračunava · ponuda važi 30 dana.",
          "Dorëzim 7–10 ditë pune pas miratimit të kuadrove kryesore · 2 raunde korrigjimesh · të drejta: web, rrjete, ekranet tuaja, sallone dhe panaire (TV / billboard / kinema +25 %) · çdo film krijohet me AI dhe shënohet · çdo kuadër kontrollohet pamje për pamje: kuadrin me gabim të dukshëm AI e ribëjmë falas · çmimet në euro, nuk llogaritet TVSH · oferta vlen 30 ditë.",
          "Dostava 7–10 delovnih dni po potrditvi ključnih kadrov · 2 kroga popravkov · pravice: splet, omrežja, vaši zasloni, saloni in sejmi (TV / plakati / kino +25 %) · vsak film je ustvarjen z UI in označen · vsak kader preverimo sličico za sličico: kader z vidno napako UI brezplačno ponovimo · cene v evrih, DDV se ne obračuna · ponudba velja 30 dni.",
          "Delivery 7–10 working days after key-frame approval · 2 revision rounds · rights: web, social, your own screens, showrooms and fairs (TV / outdoor / cinema +25 %) · every film is AI-generated and labelled · every shot is checked frame by frame: any shot with a visible AI defect is re-made free · prices in EUR, no VAT charged · offer valid 30 days.",
          "关键画面确认后7–10个工作日交付 · 2轮修改 · 使用权：网站、社交媒体、自有屏幕、展厅及展会（电视 / 户外 / 影院 +25%）· 所有影片由AI生成并标注 · 每个镜头逐帧检查：出现明显AI瑕疵的镜头免费重做 · 价格以欧元计，不收取增值税 · 报价有效期30天。")
ON_REQUEST = L("Цена на барање", "Cena na upit", "Çmimi sipas kërkesës", "Cena po povpraševanju", "Price on request", "价格面议")
ASK = L("Побарај понуда", "Zatraži ponudu", "Kërko ofertë", "Zahtevaj ponudbo", "Ask for an offer", "询价")
# card blurbs that replace the catalogue line for some sectors (finance / telecom: no "production or store film")
# Croatian and Bulgarian (site only; pitch pages are mk / sr / sq / sl / en / zh)
TERMS["hr"] = "Isporuka 7–10 radnih dana nakon odobrenja ključnih kadrova · 2 kruga izmjena · prava: web, mreže, vaši zasloni, saloni i sajmovi (TV / jumbo plakati / kino +25 %) · svaki film generira AI i označen je · svaki kadar provjeravamo sličicu po sličicu: kadar s vidljivom AI greškom radimo ponovno besplatno · cijene u eurima, PDV se ne obračunava · ponuda vrijedi 30 dana."
TERMS["bg"] = "Доставка 7–10 работни дни след одобрение на ключовите кадри · 2 кръга корекции · права: уеб, социални мрежи, вашите екрани, шоуруми и изложения (ТВ / билбордове / кино +25 %) · всеки филм е генериран с AI и е означен · всеки кадър се проверява кадър по кадър: кадър с видима AI грешка се прави наново безплатно · цени в евро, без ДДС · офертата е валидна 30 дни."
ON_REQUEST["hr"] = "Cijena na upit"; ON_REQUEST["bg"] = "Цена при запитване"
ASK["hr"] = "Zatražite ponudu"; ASK["bg"] = "Поискайте оферта"
TERMS["fr"] = "Livraison sous 7–10 jours ouvrés après validation des images clés · 2 séries de retouches · droits : web, réseaux sociaux, vos écrans, showrooms et salons (TV / affichage / cinéma +25 %) · chaque film est généré avec l’IA et identifié comme tel · chaque plan est vérifié image par image : tout plan présentant un défaut visible de l’IA est refait gratuitement · prix en euros, TVA non facturée · offre valable 30 jours."
ON_REQUEST["fr"] = "Prix sur demande"
ASK["fr"] = "Demander une offre"
BLURB_FR = "Film de marque 45 s · film principal 45 s · 6 spots produits / services de 15 s · 10 clips courts · 16:9, 9:16, 1:1 et 4:5"
BLURB = {
 "finance_king": L("Бренд филм 45 сек. · главен филм 45 сек. · 6 спотови 15 сек. за производи и услуги · 10 кратки клипови · 16:9, 9:16, 1:1 и 4:5",
                   "Brend film 45 sek. · glavni film 45 sek. · 6 spotova 15 sek. za proizvode i usluge · 10 kratkih klipova · 16:9, 9:16, 1:1 i 4:5",
                   "Film i markës 45 sek. · film kryesor 45 sek. · 6 spote 15 sek. për produkte dhe shërbime · 10 klipe të shkurtra · 16:9, 9:16, 1:1 dhe 4:5",
                   "Film blagovne znamke 45 s · glavni film 45 s · 6 spotov 15 s za izdelke in storitve · 10 kratkih posnetkov · 16:9, 9:16, 1:1 in 4:5",
                   "Brand film 45 s · hero film 45 s · 6 product / service spots 15 s · 10 short clips · 16:9, 9:16, 1:1 and 4:5",
                   "45秒品牌影片 · 45秒主片 · 6支15秒产品 / 服务短片 · 10条短视频 · 16:9、9:16、1:1 及 4:5"),
}
BLURB["finance_king"]["fr"] = BLURB_FR

def _rng(s):
    m = re.search(r"([\d\s.,]+)\s*[–-]\s*([\d\s.,]+)", s or "")
    return f'{int(re.sub(r"\D", "", m.group(1)))}-{int(re.sub(r"\D", "", m.group(2)))}' if m else None

def money(n, lang):
    s = f"{int(n):,}"
    if lang == "fr": return s.replace(",", "\u202f") + " €"
    return "€" + (s if lang in ("en", "zh") else s.replace(",", "."))

def card_price(pid, lang, region):
    """One price per card: '€2,350'; BARON: 'from €400 / month'."""
    cat = catalog(); T = cat["langs"][lang]; U = T["ui"]; pid = cat["legacy"].get(pid, pid)
    if pid == "custom":
        v = money(cat["regions"][region]["min_order"], lang); return f'{v}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {v}'
    p = cat["regions"][region]["packages"][pid]; v = money(p["price"], lang)
    if p["per"]: return (f'{v} / {T["units"]["unit"]}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {v} / {T["units"]["unit"]}')
    return v

def card_blurb(pid, lang, blurb=None):
    cat = catalog(); pid = cat["legacy"].get(pid, pid)
    if blurb and blurb in BLURB: return BLURB[blurb][lang]
    if pid == "custom": return cat["langs"][lang]["ui"]["custom_d"]
    inc = cat["langs"][lang]["packages"][pid]["include"]
    return " · ".join(i for i in inc[:-1])            # the component lines, without the long standard line

def rank_head(pid, lang):
    """Card heading: court rank (English, every language) with the plain localized name underneath."""
    cat = catalog(); T = cat["langs"][lang]; pid = cat["legacy"].get(pid, pid)
    plain = T["ui"]["custom"] if pid == "custom" else T["packages"][pid]["name"]
    return (f'<h3 class="bdo-rk" style="letter-spacing:.08em">{cat["rank"][pid]}</h3>'
            f'<div class="bdo-sub" style="opacity:.75;font-size:.95em;margin:-4px 0 6px">{H.escape(plain)}</div>')

def custom_card(lang, region, quote_only=False):
    cat = catalog(); U = cat["langs"][lang]["ui"]; mail = "mailto:inf.unit@bigdogma.tech?subject="
    amt = ON_REQUEST[lang] if quote_only else card_price("custom", lang, region)
    btn = "" if quote_only else f'<a class="btn a want" data-bd="custom" href="{mail}{quote(U["custom"])}">{H.escape(U["build"])}</a>'
    return (f'<!--bd-offer--><div class="price bund" id="bdcust" style="margin-top:16px"><div class="card rv in" data-pkg="custom">{rank_head("custom", lang)}'
            f'<div class="amt">{H.escape(amt)}</div><p>{H.escape(U["custom_d"])}</p><div class="bdo-btns">{btn}'
            f'<a class="btn b" data-bd="quote" href="{mail}{quote(U["quote"])}">{H.escape(U["quote"])}</a></div></div></div><!--/bd-offer-->')

def _cards(sec):
    """(start, end) of every <div class="card…"> in the section, matched by <div> depth."""
    out = []
    for m in re.finditer(r'<div class="card[^"]*"[^>]*>', sec):
        depth, i = 0, m.start()
        for t in re.finditer(r"<(/?)div\b[^>]*>", sec[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0: out.append((i, i + t.end())); break
    return out

def annotate_offer(offer, lang, region, cards=None, quote_only=False, blurb=None):
    """offer: <section id="offer">…</section>. cards: {v1 id: rank id | "-" (drop)} overrides; blurb: {rank id: BLURB key}."""
    if 'id="bdcust"' in offer: return offer
    cat = catalog(); lang = lang if lang in cat["langs"] else "en"; cards = cards or {}; blurb = blurb or {}
    out, last = [], 0
    for a, b in _cards(offer):
        c = offer[a:b]; amt = re.search(r'<div class="amt">(.*?)</div>', c, re.S)
        v1 = V1.get(_rng(amt.group(1))) if amt else None
        if not v1: continue                                   # unknown card (e.g. Foton "Localisation"): keep as is
        k = cards.get(v1, cat["legacy"][v1])
        out.append(offer[last:a]); last = b
        if k == "-": continue
        tag = re.match(r'<div class="card[^"]*"[^>]*>', c).group(0)
        hot = re.search(r'<span class="tag">.*?</span>', c, re.S)
        btn = re.search(r'<a [^>]*class="btn[^"]*"[^>]*>.*?</a>', c, re.S)
        pk = "quote" if quote_only else k
        price = ON_REQUEST[lang] if quote_only else card_price(k, lang, region)
        body = ((hot.group(0) if hot else "") + rank_head(k, lang) + f'<div class="amt">{H.escape(price)}</div>'
                + f'<p>{H.escape(card_blurb(k, lang, blurb.get(k)))}</p>' + (btn.group(0) if btn else ""))
        out.append(tag[:-1] + f' data-pkg="{pk}" data-rank="{cat["rank"][k]}">' + body + "</div>")
    offer = "".join(out) + offer[last:]
    offer = re.sub(r'<p class="terms[^"]*">.*?</p>', lambda m: f'<p class="terms rv">{H.escape(TERMS[lang])}</p>', offer, count=1, flags=re.S)
    i = offer.find('<p class="terms')
    if i < 0: i = offer.rfind("</div></section>")
    return offer[:i] + custom_card(lang, region, quote_only) + offer[i:]

VERSION = "5"    # cache-busting query on the configurator files; v5 adds French locale support

def tags(api_base="", region="intl", site=False):
    b = api_base.rstrip("/") + "/api/offer"; extra = ' data-site="1"' if site else f' data-region="{region}"'
    return (f'<link rel="stylesheet" id="bd-offer-css" href="{b}/static/configurator.css?v={VERSION}">',
            f'<script defer id="bd-offer-js" src="{b}/static/configurator.js?v={VERSION}" data-api="{b}"{extra}></script>')

def upgrade(page):
    """v3 -> v4 for pages that already carry the configurator: same card markup, only the asset version changes. Idempotent."""
    return re.sub(r'(/api/offer/static/configurator\.(?:js|css))(\?v=\w+)?"', lambda m: f'{m.group(1)}?v={VERSION}"', page)

def inject(page, lang=None, api_base=None, region=None, country=None, cards=None, quote_only=False, blurb=None, sector_map=None):
    """Whole page html -> patched page html (idempotent). region wins over country; both fall back to the page language.
    sector_map is the old name of cards."""
    import catalog as C
    if api_base is None: api_base = os.environ.get("OFFER_API_BASE", "")
    lang = lang or (re.search(r'<html lang="(\w+)"', page) or [None, "en"])[1]
    cat = catalog(); lang = lang if lang in cat["langs"] else "en"
    region = region if region in cat["regions"] else (C.region_of_country(country) if country else cat["lang_region"].get(lang, cat["default_region"]))
    m = re.search(r'<section id="offer".*?</section>', page, re.S)
    if m: page = page[:m.start()] + annotate_offer(m.group(0), lang, region, cards or sector_map, quote_only, blurb) + page[m.end():]
    css, js = tags(api_base, region)
    if 'id="bd-offer-css"' not in page: page = page.replace("</head>", css + "</head>", 1)
    if 'id="bd-offer-js"' not in page: page = page.replace("</body>", js + "</body>", 1)
    return page
