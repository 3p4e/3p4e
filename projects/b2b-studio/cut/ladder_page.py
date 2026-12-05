#!/usr/bin/env python3
"""The studio's offer ladder (bigdogma.tech #pricing: nine rank cards) for the company pitch pages and their offer PDFs (5 Dec 2026,
owner: "make the template with the offers to all deployed web pages just like on the studio web page").
Prices: the company's market (region_of_country of the lead's country), the same region rule the pilot e-mail uses (SQUIRE_V3), read from
offer/catalog.py. Text: the catalogue's package names and included items in the page language. Nothing here is sent anywhere.
  section_html(lang, region, co_name) -> <section id="offer" class="sl">...</section>
  CSS                                 -> the <style> block the page needs (Russo heading font as on the studio site)"""
import os, sys, html as H
OFFER = "/home/user/3p4e/projects/b2b-studio/offer"; sys.path.insert(0, OFFER)
import catalog as C
import inject as INJ   # the studio's terms line, per language (the same text the studio pricing shows)
_CAT = C.build()
LANGS = ("mk", "sr", "sq", "en", "zh")
RANK_ORDER = ["squire", "herald", "knight", "baron", "count", "duke", "prince", "king", "custom"]
HOT = "prince"
UI = dict(
    en=dict(eb="Offer", sub="Every package is built from the items on our price list, with a package discount. Raise or lower any package, or build your own offer (EMPEROR).", cta="Configure", rec="Recommended", mo="month", frm="from", mail="Offer"),
    mk=dict(eb="Понуда", sub="Секој пакет е составен од ставките од ценовникот, со попуст за пакет. Можете да го зголемите или намалите секој пакет или да составите своја понуда (EMPEROR).", cta="Конфигурирај", rec="Препорачано", mo="месец", frm="од", mail="Понуда"),
    sr=dict(eb="Ponuda", sub="Svaki paket je sastavljen od stavki iz cenovnika, uz popust za paket. Možete povećati ili smanjiti bilo koji paket ili sastaviti sopstvenu ponudu (EMPEROR).", cta="Konfiguriši", rec="Preporučeno", mo="mesec", frm="od", mail="Ponuda"),
    sq=dict(eb="Oferta", sub="Çdo paketë është i përbërë nga artikujt e çmimores, me zbritje për paketën. Mund të rritni ose të ulni çdo paketë, ose të ndërtoni ofertën tuaj (EMPEROR).", cta="Konfiguro", rec="E rekomanduar", mo="muaj", frm="nga", mail="Oferta"),
)
UI["zh"] = dict(eb="方案", sub="每个套餐均由价目表中的项目组成，并提供套餐折扣。您可以调整任一套餐，或定制专属方案（EMPEROR）。", cta="配置方案", rec="推荐", mo="月", frm="起", mail="方案")
def region_price(region, rk):
    return _CAT["regions"][region]["packages"][rk]

def section_html(lang, region, co_name):
    L = lang if lang in LANGS else "en"; u = UI[L]; cl = _CAT["langs"][L]
    cards = []
    for k in RANK_ORDER:
        if k == "custom":
            name, desc = cl["ui"]["custom"], cl["ui"]["custom_d"]; rank = "EMPEROR"
            price = f'{u["frm"]} {C.fmt(region_price(region, "squire")["price"], L)}'
            items = [desc]
            href = f"mailto:inf.unit@bigdogma.tech?subject={H.escape(u['mail'] + ' · EMPEROR')}"
        else:
            p = region_price(region, k); pk = cl["packages"][k]; rank = C.RANK[k]; name = pk["name"]
            inc = pk["include"][:-1]
            if k == "baron": price = f'{u["frm"]} {C.fmt(p["price"], L)} / {u["mo"]}'
            else: price = C.fmt(p["price"], L)
            items = inc
            href = f"mailto:inf.unit@bigdogma.tech?subject={H.escape(u['mail'] + ' · ' + rank)}"
        hot = k == HOT
        lis = "".join(f"<li>{H.escape(x)}</li>" for x in items)
        tag = f'<span class="sl-tag">{u["rec"]}</span>' if hot else ""
        cards.append(f'<article class="sl-card{" hot" if hot else ""}">{tag}<h3 class="sl-rk">{H.escape(rank)}</h3>'
                     f'<div class="sl-pk">{H.escape(name)}</div><div class="sl-amt">{H.escape(price)}</div><ul>{lis}</ul>'
                     f'<a class="sl-btn{" a" if hot else ""}" href="{href}">{u["cta"]}</a></article>')
    return (f'<section id="offer" class="sl"><div class="sl-wrap"><div class="sl-eb">{u["eb"]}</div>'
            f'<h2 class="sl-h">{u["eb"]}</h2><p class="sl-sub">{H.escape(u["sub"])}</p>'
            f'<div class="sl-grid">{"".join(cards)}</div>'
            f'<p class="sl-terms">{H.escape(INJ.TERMS.get(L, INJ.TERMS["en"]))}</p></div></section>')

CSS = """@font-face{font-family:"Russo";src:url(russo.ttf) format("truetype")}
section.sl{padding:70px 0;color:#f4f1ea}
.sl-wrap{max-width:1180px;margin:0 auto;padding:0 20px}
.sl-eb{font-size:12px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#f2c14e}
.sl-h{font-family:"Russo",Arial,sans-serif;font-size:clamp(28px,4vw,40px);margin:10px 0 6px;letter-spacing:.02em}
.sl-sub{color:#a7a39a;font-size:16px;max-width:760px;margin:0 0 28px;line-height:1.55}
.sl-grid{display:grid;gap:18px;grid-template-columns:1fr}
@media(min-width:640px){.sl-grid{grid-template-columns:repeat(2,1fr)}}
@media(min-width:1000px){.sl-grid{grid-template-columns:repeat(3,1fr)}}
.sl-card{position:relative;display:flex;flex-direction:column;background:rgba(21,21,26,.8);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:26px 22px 22px}
.sl-card.hot{border:1.5px solid #f2c14e;background:linear-gradient(180deg,rgba(242,193,78,.08),rgba(21,21,26,.85) 40%);box-shadow:0 30px 80px -40px rgba(242,193,78,.7)}
.sl-tag{position:absolute;top:-13px;left:22px;background:#f2c14e;color:#0d0d0f;font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:5px 11px;border-radius:999px}
.sl-rk{font-family:"Russo",Arial,sans-serif;font-size:19px;letter-spacing:.12em;color:#f2c14e;margin:0;font-weight:400}
.sl-pk{color:#a7a39a;font-size:14.5px;margin-top:4px}
.sl-amt{font-family:"Russo",Arial,sans-serif;font-size:30px;line-height:1.15;margin:14px 0 4px;color:#f4f1ea}
.sl-card.hot .sl-amt{color:#f2c14e}
.sl-card ul{list-style:none;padding:0;margin:16px 0 22px;display:grid;gap:10px}
.sl-card li{display:flex;gap:10px;font-size:14.5px;line-height:1.45;color:#e9e6df}
.sl-card li:before{content:"✓";color:#f2c14e;font-weight:700;flex:none}
.sl-btn{margin-top:auto;display:block;text-align:center;padding:13px 20px;border-radius:999px;font-weight:700;text-decoration:none;border:1.5px solid rgba(255,255,255,.55);color:#fff}
.sl-btn.a{background:#f2c14e;color:#0d0d0f;border-color:#f2c14e}
.sl-terms{color:#a7a39a;font-size:12.5px;margin:22px 0 0;line-height:1.55}
"""
