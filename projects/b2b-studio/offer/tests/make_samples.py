# v2 pricing checks + sample offer PDFs.
#   python3 offer/tests/make_samples.py <out dir>      (needs reportlab)
import os, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import catalog as C, offer_pdf
out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
cat = C.build()
def tot(sel, region="base", lang="en"): return C.price(cat, lang, sel, region)[1]
def bad(sel, region="base"):
    try: C.price(cat, "en", sel, region)
    except C.Invalid: return True
    return False

# --- package prices per region, exact
assert [cat["regions"][r]["packages"]["starter"]["price"] for r in ("base", "rs", "si", "intl", "west")] == [700, 800, 1000, 1050, 1400]
assert tot(dict(pkg="starter")) == 700 and tot(dict(pkg="campaign")) == 2400 and tot(dict(pkg="monthly", units=3)) == 1800
# --- the same add-on costs the same in every package (shared list)
d1 = tot(dict(pkg="starter", opts={"subs": 1})) - 700; d2 = tot(dict(pkg="monthly", units=3, opts={"subs": 1})) - 1800
assert d1 == d2 == 80, (d1, d2)
# --- volume discount: none on a plain Campaign; 5 % from €4,000 production, 10 % from €8,000 (base region)
assert not [l for l in C.price(cat, "en", dict(pkg="campaign"), "base")[0] if l["kind"] == "disc"]
lines, total, _ = C.price(cat, "en", dict(pkg="campaign", opts={"film30": 4}), "base")       # 2,400 + 2,000 = 4,400 -> -220
assert total == 4400 - 220, total
lines, total, _ = C.price(cat, "en", dict(pkg="campaign", opts={"film30": 4}), "west")       # thresholds scale with the region: 8,800 < 8,000*2? -> 5 %
assert total == 8800 - 440, total
# --- express and rights are both on the discounted production: no compounding
lines, t_both, _ = C.price(cat, "en", dict(pkg="starter", express=1, rights=1), "base")
assert t_both == 700 + 140 + 180, t_both     # 20 % and 25 % of 700 (rounded to 10)
# --- monthly commitment discount
assert tot(dict(pkg="monthly", units=6)) == 3600 - 360 and tot(dict(pkg="monthly", units=12)) == 7200 - 1080
# --- tamper / validation
assert bad(dict(pkg="nope")) and bad(dict(pkg="starter", opts={"zzz": 1})) and bad(dict(pkg="starter", opts={"subs": 99}))
assert bad(dict(pkg="starter", opts={"hero60": 1})) and bad(dict(pkg="custom", opts={"subs": 1}))           # hero60 only on campaign; custom below minimum
assert bad(dict(pkg="monthly", units=2)) and bad(dict(pkg="custom", quote_only=True, brief=" "))
assert tot(dict(pkg="custom", quote_only=True, brief="LED loops for our fair stand")) == 0
assert C.price(cat, "en", dict(pkg="starter"), "nonsense")[1] == 1050    # unknown region -> the language default (en = intl)
# --- legacy v1 ids and sector presets resolve to the same price list
assert C.resolve("p1") == ("starter", {}) and C.resolve("b5")[0] == "campaign"
for r in cat["regions"]:
    for b in C.BUNDLES: assert C.preset_total(cat, r, b) >= cat["regions"][r]["min_order"], (r, b)
for r in cat["regions"]:     # court-rank ladder ascends with price in every region
    L = C.ladder_prices(cat, r); assert [p for *_, p in L] == sorted(p for *_, p in L), (r, L)
print("pricing checks ok (incl. rank ladder)")
print("region table:"); [print("  ", row) for row in C.table(cat)]

today = datetime.date.today()
def mk(fn, lang, region, sel, client, number, brief="", page="https://pitch.bigdogma.tech/sample/", bundle=None):
    lines, total, q = C.price(cat, lang, sel, region); T = cat["langs"][lang]; pid, _ = C.resolve(sel["pkg"])
    name = T["bundles"][bundle] if bundle else (T["ui"]["custom"] if pid == "custom" else T["packages"][pid]["name"])
    name = C.ranked(C.RANK[bundle or pid], name)
    offer_pdf.render(os.path.join(out, fn), cat, lang, dict(number=number, issued=today, pkg_name=name, include=[] if pid == "custom" else T["packages"][pid]["include"],
                     lines=lines, total=total, quote_only=q, client=client, brief=brief, page_url=page))
    print(fn, lang, region, sel["pkg"], total); return total
b = C.BUNDLES["seasonal"]
mk("sample_sr_seasonal_rs.pdf", "sr", "rs", dict(pkg=b["pkg"], opts=b["opts"], express=1),
   dict(company="Primer d.o.o.", name="Marko Marković", email="marko@primer.rs", country="Srbija", address="Bulevar 1", vat="100000000", phone="+381 11 000 000"), "BD-OF-2026-900002", bundle="seasonal")
mk("sample_mk_starter.pdf", "mk", "base", dict(pkg="starter", opts={"formats": 1, "subs": 1}),
   dict(company="Пример ДООЕЛ", name="Петар Петровски", email="petar@primer.mk", country="Северна Македонија"), "BD-OF-2026-900004")
b = C.BUNDLES["led"]
mk("sample_zh_led_intl.pdf", "zh", "intl", dict(pkg=b["pkg"], opts=b["opts"]),
   dict(company="示例科技有限公司", name="王先生", email="wang@example.cn", country="中国", notes="希望在展会前交付。"), "BD-OF-2026-900003", brief="为新款LED透明屏制作展会循环视频。", bundle="led")
mk("sample_en_monthly_west.pdf", "en", "west", dict(pkg="monthly", units=6, opts={"subs": 1}, rights=1),
   dict(company="Example Ltd", name="Jane Smith", email="jane@example.co.uk", country="United Kingdom"), "BD-OF-2026-900005")
mk("sample_sq_quote.pdf", "sq", "base", dict(pkg="custom", quote_only=True, brief="Video për hapjen e hotelit të ri."),
   dict(company="Shembull sh.p.k.", name="Arta Krasniqi", email="arta@shembull.al", country="Kosova"), "BD-OF-2026-900006", brief="Video për hapjen e hotelit të ri.")
mk("sample_sl_employer.pdf", "sl", "si", dict(pkg="custom", opts=C.BUNDLES["employer"]["opts"]),
   dict(company="Primer d.o.o.", name="Ana Novak", email="ana@primer.si", country="Slovenija"), "BD-OF-2026-900007", bundle="employer")
