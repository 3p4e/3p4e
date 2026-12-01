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
    # add-ons identical across packages: an extra costs its list price, less at most the growth bonus
    for k in ("squire", "prince", "king", "baron"):
        lst = R["addons"]["subs"]["price"] * (P[k]["min_units"] if P[k]["per"] else 1)
        dd = tot(dict(pkg=k, units=P[k]["min_units"], opts={"subs": 1}), r) - tot(dict(pkg=k, units=P[k]["min_units"]), r)
        assert lst - max(10, lst * 0.03) <= dd <= lst, (r, k, dd, lst)
    # bundles are deliverable sets: every one has a film or monthly clips, and carries its key-frame count
    for k, p in P.items(): assert p["kf"] >= 3 and set(p["comps"]) <= set(R["addons"]), (r, k)
B = cat["regions"]["base"]["packages"]
# base prices (owner summary 2026-11-29: deliverable bundles)
assert [B[k]["price"] for k in C.LADDER_IDS] == [600, 700, 950, 400, 1650, 2200, 3100, 4800]   # 2026-11-29 recommended mix (COUNT +subs, DUKE +logo, PRINCE +plan, KING +plan +bumper), [B[k]["price"] for k in C.LADDER_IDS]
assert [B[k]["kf"] for k in C.LADDER_IDS] == [3, 4, 4, 3, 5, 6, 8, 10]
assert B["squire"]["comps"] == dict(film30=1, mobile=1, cut15=1)               # one 20-30 s film, its mobile version, its short cut
assert B["knight"]["comps"] == dict(film30=1, mobile=1, cut15=1, kv=1, spin=3)
# 3. express / rights on the net amount, never on each other
assert tot(dict(pkg="squire", express=1, rights=1)) == 600 + 120 + 150
# 4. discounts only on items at list price, never on the package (no stacking with the bundle saving)
assert tot(dict(pkg="king")) == 4800                                               # no discount on a KING alone
assert tot(dict(pkg="king", opts={"film30": 6})) == 4800 + 3000 - 240              # extras 67 % of the package -> 8 % growth bonus, on the extras only
assert tot(dict(pkg="custom", opts={"film30": 8})) == 4000 - 200                    # EMPEROR: à la carte, ladder 5 % at 4,000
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
full = dict(film30=2, mobile=2, cut15=2, kv=1, spin=3, subs=1)                                 # COUNT
d = det(dict(pkg="count", items=full)); assert (d["mode"], d["total"], d["saving"]) == ("package", 1650, 140)
d = det(dict(pkg="count", items=dict(full, spin=5))); assert (d["mode"], d["total"]) == ("package", 1650 + 2 * 90 - 10)   # raised: package + extras, small growth bonus
d = det(dict(pkg="count", items=dict(full, spin=2))); assert (d["mode"], d["saving"]) == ("alacarte", 0) and d["total"] <= 1650   # lowered: no package bonus, never above the package
assert det(dict(pkg="count", items=dict(full)))["total"] == 1650                                                                  # restored
assert bad(dict(pkg="count", items=dict(spin=1)))                                                                                 # below the minimum order
assert bad(dict(pkg="count", items=dict(full, spin=-1))) and bad(dict(pkg="count", items=dict(full, spin=99))) and bad(dict(pkg="count", items=dict(full, zzz=1)))
assert bad(dict(pkg="count", items=dict(full, spin="x"))) and bad(dict(pkg="count", items=[1, 2]))
d = det(dict(pkg="custom", items=dict(film30=2))); assert (d["mode"], d["total"]) == ("alacarte", 1000)                          # EMPEROR
d = det(dict(pkg="baron", units=3, items=dict(mobile=1, cut15=1, spin=3, film30=1))); assert (d["mode"], d["total"]) == ("package", 1200 + 1500 - 150)   # per month extras x months, growth bonus
d = det(dict(pkg="baron", units=3, items=dict(cut15=1, spin=3))); assert d["mode"] == "alacarte"                                  # per month lowered
assert det(dict(pkg="prince", opts=dict(spin=1)))["total"] >= 3100                                                               # v3 clients (opts = extras)
print("pricing checks ok (ladder strict +10 %, deliverable bundles, no stacking, raise/lower/restore/tamper)")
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

mk("sample_hr_knight_hr.pdf", "hr", "hr", dict(pkg="knight", items=dict(C.PACKAGES["knight"]["comps"], spin=5)),
   dict(company="Primjer d.o.o.", name="Ivan Horvat", email="ivan@primjer.hr", country="Hrvatska"), "BD-OF-2026-900012")
mk("sample_bg_prince_bg.pdf", "bg", "base", dict(pkg="prince", items=dict(C.PACKAGES["prince"]["comps"])),
   dict(company="Пример ООД", name="Иван Петров", email="ivan@primer.bg", country="България"), "BD-OF-2026-900013")
# 8. v5 bonus rules (owner 2026-11-29): removing an item never raises the price, the bonus returns at the package, grows above it
def T5(pid, items, r="base"): return C.price(cat, "en", dict(pkg=pid, items=items), r, detail=True)
pk = C.PACKAGES
for r, R in cat["regions"].items():
    for pid, p in R["packages"].items():
        b = dict(p["comps"]); full = T5(pid, b, r)["total"]; prev = full
        for k in b:
            it = dict(b); it[k] -= 1
            if it[k] <= 0: del it[k]
            try: t = T5(pid, it, r)["total"]
            except C.Invalid: continue
            assert t <= full, ("removal raised the price", r, pid, k, t, full)
        for n in range(1, 10 - b.get("film30", 0) + 1):            # more extras never cost less
            t = T5(pid, dict(b, film30=b.get("film30", 0) + n), r)["total"]; assert t >= prev, (r, pid, n); prev = t
d = T5("king", dict(C.PACKAGES["king"]["comps"], film30=8)); assert d["saving"] > T5("king", dict(C.PACKAGES["king"]["comps"]))["saving"]   # bonus grows above the package
d = det(dict(pkg="prince", items=dict(hero45=1, spot15=2, clips5=2)));  assert d["total"] <= 2350 and d["saving"] == 0                       # lowered: no bonus, never above the package
COMBOS = [dict(spot15=5), dict(spot15=6), dict(hero45=4), dict(hero45=5, film30=2), dict(hero45=5, film30=6), dict(hero45=5, film30=10),
          dict(hero45=5, film30=10, factory=5, store=5), dict(hero45=5, film30=10, factory=5, store=5, timelapse=5, loop=5, recruit=3, interior=10, spot15=20)]
seen = []
for it in COMBOS:                                                                                                                          # EMPEROR ladder
    d = det(dict(pkg="custom", items=it)); lst = sum(ADD[k] * n for k, n in it.items()); pct = next((p for t, p in C.VOLUME if lst >= t), 0)
    assert d["total"] == lst - C.rh10(lst * pct / 100.0), (it, d["total"], lst, pct); seen.append((lst, pct))
assert [p for _, p in seen] == sorted(p for _, p in seen) and seen[-1][1] == 18 and seen[0][1] == 0, seen                                 # savings only ever grow
print("bonus rules ok")
