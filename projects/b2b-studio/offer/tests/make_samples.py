# v3 (court-rank ladder) pricing checks + sample offer PDFs.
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
ADD = {a[0]: a[1] for a in C.ADDONS}

for r, R in cat["regions"].items():
    P = R["packages"]
    # 1. strict ascending ladder, every step >= 10 % (BARON = 3-month minimum), no ties
    L = C.ladder_prices(cat, r)
    for (r1, _, a), (r2, _, b) in zip(L, L[1:]): assert b >= a * 1.10, (r, r1, a, r2, b)
    assert [x[0] for x in L] == C.LADDER[:-1]
    # 2. package price = à la carte components (same add-on list, region-scaled) minus the bundle saving, rounded to €50
    for k, p in P.items():
        ala = sum(R["addons"][c]["price"] * n for c, n in p["comps"].items())
        assert p["alacarte"] == ala and abs(p["price"] - ala * (100 - p["save_pct"]) / 100.0) <= 50 and p["price"] % 50 == 0, (r, k)
        assert 0.05 <= (ala - p["price"]) / ala <= 0.13, (r, k, ala, p["price"])        # visible saving 5–13 % after rounding
        assert tot(dict(pkg=k, units=p["min_units"])) if r == "base" else True
    # KNIGHT: one price for both choices
    assert P["knight"]["alt_price"] == P["knight"]["price"]
    # add-ons identical across packages
    assert all(tot(dict(pkg=k, units=P[k]["min_units"], opts={"subs": 1}), r) - tot(dict(pkg=k, units=P[k]["min_units"]), r) == R["addons"]["subs"]["price"] * (P[k]["min_units"] if P[k]["per"] else 1)
               for k in ("squire", "prince", "king", "baron"))
B = cat["regions"]["base"]["packages"]
# base prices (owner summary)
assert [B[k]["price"] for k in C.LADDER_IDS] == [600, 700, 950, 400, 1550, 1950, 2350, 4000], [B[k]["price"] for k in C.LADDER_IDS]
# 3. express / rights on the net amount, never on each other
assert tot(dict(pkg="squire", express=1, rights=1)) == 600 + 120 + 150
# 4. volume discount only on à-la-carte add-ons, never on the package (no stacking with the bundle saving)
assert tot(dict(pkg="king")) == 4000                                              # no volume discount on a KING alone
assert tot(dict(pkg="king", opts={"film30": 8})) == 4000 + 4000 - 200               # 5 % on the €4,000 of add-ons only
assert tot(dict(pkg="custom", opts={"film30": 8})) == 4000 - 200                    # EMPEROR: à la carte, same rule
# 5. BARON commitment
assert tot(dict(pkg="baron", units=3)) == 1200 and tot(dict(pkg="baron", units=6)) == 2400 - 120 and tot(dict(pkg="baron", units=12)) == 4800 - 480
# 6. tamper / validation
assert bad(dict(pkg="nope")) and bad(dict(pkg="squire", opts={"zzz": 1})) and bad(dict(pkg="squire", opts={"subs": 99}))
assert bad(dict(pkg="custom", opts={"subs": 1})) and bad(dict(pkg="baron", units=2)) and bad(dict(pkg="custom", quote_only=True, brief=" "))
assert tot(dict(pkg="custom", quote_only=True, brief="LED loops for our fair stand")) == 0
assert C.price(cat, "en", dict(pkg="squire"), "nonsense")[1] == cat["regions"]["intl"]["packages"]["squire"]["price"]
assert C.resolve("p1")[0] == "squire" and C.resolve("b5")[0] == "king" and C.resolve("b2")[0] == "knight"
# 7. v4 item-list rule: raise / lower / restore / tamper
def det(sel, r="base"): return C.price(cat, "en", sel, r, detail=True)
full = dict(hero45=1, spot15=3, clips5=2)
d = det(dict(pkg="prince", items=full)); assert (d["mode"], d["total"], d["saving"]) == ("package", 2350, 300)                       # as the package
d = det(dict(pkg="prince", items=dict(full, spot15=5, subs=1))); assert (d["mode"], d["total"]) == ("package", 2350 + 2 * 350 + 80)   # raised: package + extras
d = det(dict(pkg="prince", items=dict(full, spot15=2))); assert (d["mode"], d["total"], d["saving"]) == ("alacarte", 1000 + 700 + 600, 0)  # lowered: à la carte
assert det(dict(pkg="prince", items=dict(full)))["total"] == 2350                                                                      # restored
assert det(dict(pkg="prince", items=dict(full, hero45=0, spot15=0, clips5=1, film30=1)))["total"] == 800                          # lowered, still >= minimum
assert bad(dict(pkg="prince", items=dict(clips5=1)))                                                                                # à la carte €300 < €600 minimum
assert bad(dict(pkg="prince", items=dict(full, spot15=-1))) and bad(dict(pkg="prince", items=dict(full, spot15=99))) and bad(dict(pkg="prince", items=dict(full, zzz=1)))
assert bad(dict(pkg="prince", items=dict(full, spot15="x"))) and bad(dict(pkg="prince", items=[1, 2]))
d = det(dict(pkg="custom", items=dict(film30=2))); assert (d["mode"], d["total"]) == ("alacarte", 1000)                              # EMPEROR
d = det(dict(pkg="baron", units=3, items=dict(clips5=2, cut15=1))); assert (d["mode"], d["total"]) == ("package", 1200 + 900)       # per month extras × months
d = det(dict(pkg="baron", units=3, items=dict(clips5=1))); assert (d["mode"], d["total"]) == ("alacarte", 900)                       # per month lowered
d = det(dict(pkg="knight", alt=True, items=dict(interior=3))); assert (d["mode"], d["total"]) == ("package", 950)                     # KNIGHT variant lines
d = det(dict(pkg="knight", items=dict(interior=3))); assert d["mode"] == "alacarte"                                                 # staging variant needs 5 apartments
assert det(dict(pkg="king", items=dict(KING := dict(C.PACKAGES["king"]["comps"])), express=1))["total"] == 4800                   # express on the package
assert det(dict(pkg="prince", opts=dict(spot15=1)))["total"] == 2700                                                                # v3 clients (opts = extras) still priced the same
print("pricing checks ok (ladder strict +10 %, bundle = components − saving, no stacking, v4 raise/lower/restore/tamper)")
for row in C.table(cat): print("  ", row)

today = datetime.date.today()
def mk(fn, lang, region, sel, client, number, brief="", page="https://pitch.bigdogma.tech/sample/"):
    D = C.price(cat, lang, sel, region, detail=True); lines, total, q = D["lines"], D["total"], D["quote_only"]; T = cat["langs"][lang]; pid, _ = C.resolve(sel["pkg"])
    alt = bool(sel.get("alt")); plain = T["ui"]["custom"] if pid == "custom" else T["packages"][pid]["altname" if alt else "name"]
    inc = [] if pid == "custom" else list(T["packages"][pid]["include"])
    if inc and T["packages"][pid].get("altname"): inc[0] = inc[0].split("  ")[-1 if alt else 0]
    if D["mode"] == "alacarte": inc = []
    offer_pdf.render(os.path.join(out, fn), cat, lang, dict(number=number, issued=today, pkg_name=C.ranked(C.RANK[pid], plain), include=inc, mode=D["mode"], saving=D["saving"],
                     lines=lines, total=total, quote_only=q, client=client, brief=brief, page_url=page))
    print(fn, lang, region, sel["pkg"], total); return total
mk("sample_sr_king_rs.pdf", "sr", "rs", dict(pkg="king", express=1),
   dict(company="Primer d.o.o.", name="Marko Marković", email="marko@primer.rs", country="Srbija", address="Bulevar 1", vat="100000000", phone="+381 11 000 000"), "BD-OF-2026-900002")
mk("sample_mk_squire.pdf", "mk", "base", dict(pkg="squire", opts={"formats": 1, "subs": 1}),
   dict(company="Пример ДООЕЛ", name="Петар Петровски", email="petar@primer.mk", country="Северна Македонија"), "BD-OF-2026-900004")
mk("sample_zh_prince_led_intl.pdf", "zh", "intl", dict(pkg="led"),
   dict(company="示例科技有限公司", name="王先生", email="wang@example.cn", country="中国", notes="希望在展会前交付。"), "BD-OF-2026-900003", brief="为新款LED透明屏制作展会循环视频。")
mk("sample_en_baron_west.pdf", "en", "west", dict(pkg="baron", units=6, opts={"subs": 1}, rights=1),
   dict(company="Example Ltd", name="Jane Smith", email="jane@example.co.uk", country="United Kingdom"), "BD-OF-2026-900005")
mk("sample_sq_emperor_quote.pdf", "sq", "base", dict(pkg="custom", quote_only=True, brief="Video për hapjen e hotelit të ri."),
   dict(company="Shembull sh.p.k.", name="Arta Krasniqi", email="arta@shembull.al", country="Kosova"), "BD-OF-2026-900006", brief="Video për hapjen e hotelit të ri.")
mk("sample_sl_knight_interiors.pdf", "sl", "si", dict(pkg="knight", alt=True),
   dict(company="Primer d.o.o.", name="Ana Novak", email="ana@primer.si", country="Slovenija"), "BD-OF-2026-900007")
mk("sample_en_duke_em.pdf", "en", "em", dict(pkg="duke", opts={"walk": 2}),
   dict(company="Example LLC", name="Ani Petrosyan", email="ani@example.am", country="Armenia"), "BD-OF-2026-900008")
mk("sample_en_prince_raised.pdf", "en", "intl", dict(pkg="prince", items=dict(hero45=1, spot15=5, clips5=2, subs=1)),
   dict(company="Example Ltd", name="Jane Smith", email="jane@example.com", country="China"), "BD-OF-2026-900009")
mk("sample_en_prince_lowered.pdf", "en", "intl", dict(pkg="prince", items=dict(hero45=1, spot15=2, clips5=2)),
   dict(company="Example Ltd", name="Jane Smith", email="jane@example.com", country="China"), "BD-OF-2026-900010")
mk("sample_mk_emperor.pdf", "mk", "base", dict(pkg="custom", items=dict(film30=1, loop=1, subs=2)),
   dict(company="Пример ДООЕЛ", name="Петар Петровски", email="petar@primer.mk", country="Северна Македонија"), "BD-OF-2026-900011")
