# v4 (court-rank ladder, films in 16:9 + 9:16) pricing checks + sample offer PDFs.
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
    P = R["packages"]; f = R["factor"]
    # 1. ascending ladder by films, every step >= 10 % (v4: BARON is monthly and sits outside the one-off ladder)
    L = [x for x in C.ladder_prices(cat, r) if x[1] != "baron"]
    for (r1, _, a), (r2, _, b) in zip(L, L[1:]): assert b >= a * 1.10, (r, r1, a, r2, b)
    assert [x[0] for x in C.ladder_prices(cat, r)] == C.LADDER[:-1]
    for k, p in P.items():
        # 2. v4: fixed base × region factor (round 50); SQUIRE keeps its v3 regional price; saving shown = à la carte − price, honest
        ala = sum(R["addons"][c]["price"] * n for c, n in p["comps"].items())
        assert p["alacarte"] == ala and p["price"] % 50 == 0 and p["price"] < ala, (r, k)
        assert p["price"] == (C.SQUIRE_V3[r] if k == "squire" else C.r50(C.PACKAGES[k]["base"] * f)), (r, k)
        assert p["save_pct"] == int(100 * (ala - p["price"]) / ala), (r, k)
        # 3. floor: never under €350 per film (× region factor), every film is one 16:9 + 9:16 item, no "mobile" line
        assert p["price"] / p["films"] >= C.FILM_FLOOR * f * 0.97, (r, k, p["price"], p["films"])
        assert "mobile" not in p["comps"] and p["films"] == sum(n for c, n in p["comps"].items() if c in ("film30", "hero45", "explainer")), (r, k)
        assert tot(dict(pkg=k, units=p["min_units"])) if r == "base" else True
    assert "mobile" not in R["addons"]
    # add-ons identical across packages: an extra costs its list price, less at most the growth bonus
    for k in ("squire", "prince", "king", "baron"):
        lst = R["addons"]["subs"]["price"] * (P[k]["min_units"] if P[k]["per"] else 1)
        dd = tot(dict(pkg=k, units=P[k]["min_units"], opts={"subs": 1}), r) - tot(dict(pkg=k, units=P[k]["min_units"]), r)
        assert lst - max(10, lst * 0.03) <= dd <= lst, (r, k, dd, lst)
    for k, p in P.items(): assert p["kf"] >= 3 and set(p["comps"]) <= set(R["addons"]), (r, k)
B = cat["regions"]["base"]["packages"]
# base prices (owner 2026-12-01: approved restructure, the ladder grows by films)
assert [B[k]["price"] for k in C.LADDER_IDS] == [600, 950, 1350, 750, 1850, 2500, 3300, 4800]
assert [B[k]["films"] for k in C.LADDER_IDS] == [1, 2, 3, 2, 4, 6, 8, 12]
assert [B[k]["price"] for k in ("led", "launch", "explain", "markets")] == [3750, 1450, 1500, 5850]   # v3 offsets to their ranks kept
assert [B[k]["kf"] for k in C.LADDER_IDS] == [3, 4, 4, 3, 5, 6, 8, 10]
assert B["squire"]["comps"] == dict(film30=1, cut15=1) and B["knight"]["comps"] == dict(film30=3, cut15=3, spin=3)
assert all(any("value €30" in i for i in cat["langs"]["en"]["packages"][k]["include"]) for k in B)              # stills line on every package
# 4. express / rights on the net amount, never on each other
assert tot(dict(pkg="squire", express=1, rights=1)) == 600 + 120 + 150
# 5. discounts only on items at list price, never on the package (no stacking with the bundle saving)
assert tot(dict(pkg="king")) == 4800
assert tot(dict(pkg="king", opts={"film30": 6})) == 4800 + 3420 - 270              # extras 71 % of the package -> 8 % growth bonus, on the extras only
assert tot(dict(pkg="custom", opts={"film30": 8})) == 4560 - 230                    # EMPEROR: à la carte, ladder 5 % at 4,000
# 6. BARON commitment
assert tot(dict(pkg="baron", units=3)) == 2250 and tot(dict(pkg="baron", units=6)) == 4500 - 230 and tot(dict(pkg="baron", units=12)) == 9000 - 900
# 7. tamper / validation; v3 clients that still send "mobile" are accepted (9:16 is in every film)
assert bad(dict(pkg="nope")) and bad(dict(pkg="squire", opts={"zzz": 1})) and bad(dict(pkg="squire", opts={"subs": 99}))
assert bad(dict(pkg="custom", opts={"subs": 1})) and bad(dict(pkg="baron", units=2)) and bad(dict(pkg="custom", quote_only=True, brief=" "))
assert tot(dict(pkg="custom", quote_only=True, brief="LED loops for our fair stand")) == 0
assert tot(dict(pkg="squire", items={"film30": 1, "mobile": 1, "cut15": 1})) == 600 and tot(dict(pkg="squire", opts={"mobile": 1})) == 600
assert C.price(cat, "en", dict(pkg="squire"), "nonsense")[1] == cat["regions"]["intl"]["packages"]["squire"]["price"]
assert C.resolve("p1")[0] == "squire" and C.resolve("b5")[0] == "king" and C.resolve("b2")[0] == "knight"
# 8. item-list rule: raise / lower / restore / tamper
def det(sel, r="base"): return C.price(cat, "en", sel, r, detail=True)
full = dict(hero45=1, film30=3, cut15=4, spin=3, subs=1)                                       # COUNT
d = det(dict(pkg="count", items=full)); assert (d["mode"], d["total"], d["saving"]) == ("package", 1850, 1640)
d = det(dict(pkg="count", items=dict(full, spin=5))); assert d["mode"] == "package" and 1850 + 180 - 10 <= d["total"] <= 1850 + 180   # raised: package + extras
d = det(dict(pkg="count", items=dict(full, spin=2))); assert (d["mode"], d["saving"], d["total"]) == ("alacarte", 0, 1850 - 40)     # lowered: capped under the package
assert det(dict(pkg="count", items=dict(full)))["total"] == 1850
assert bad(dict(pkg="count", items=dict(spin=1)))
assert bad(dict(pkg="count", items=dict(full, spin=-1))) and bad(dict(pkg="count", items=dict(full, spin=99))) and bad(dict(pkg="count", items=dict(full, zzz=1)))
assert bad(dict(pkg="count", items=dict(full, spin="x"))) and bad(dict(pkg="count", items=[1, 2]))
d = det(dict(pkg="custom", items=dict(film30=2))); assert (d["mode"], d["total"]) == ("alacarte", 1140)
d = det(dict(pkg="baron", units=3, items=dict(film30=3, cut15=1, spin=3))); assert (d["mode"], d["total"]) == ("package", 2250 + 1710 - 140)   # per month extras x months, growth bonus
d = det(dict(pkg="baron", units=3, items=dict(cut15=1, spin=3))); assert d["mode"] == "alacarte"
assert det(dict(pkg="prince", opts=dict(spin=1)))["total"] >= 3300
print("pricing checks ok (v4: films ladder +10 %, approved base prices, honest saving, €350/film floor, no stacking, raise/lower/restore/tamper, legacy mobile)")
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
d = T5("king", dict(C.PACKAGES["king"]["comps"], film30=C.PACKAGES["king"]["comps"]["film30"] + 4)); assert d["saving"] > T5("king", dict(C.PACKAGES["king"]["comps"]))["saving"]   # bonus grows above the package
d = det(dict(pkg="prince", items=dict(hero45=1, spot15=2, clips5=2)));  assert d["total"] <= 2350 and d["saving"] == 0                       # lowered: no bonus, never above the package
COMBOS = [dict(spot15=5), dict(spot15=6), dict(hero45=4), dict(hero45=5, film30=2), dict(hero45=5, film30=6), dict(hero45=5, film30=10),
          dict(hero45=5, film30=10, factory=5, store=5), dict(hero45=5, film30=10, factory=5, store=5, timelapse=5, loop=5, recruit=3, interior=10, spot15=20)]
seen = []
for it in COMBOS:                                                                                                                          # EMPEROR ladder
    d = det(dict(pkg="custom", items=it)); lst = sum(ADD[k] * n for k, n in it.items()); pct = next((p for t, p in C.VOLUME if lst >= t), 0)
    assert d["total"] == lst - C.rh10(lst * pct / 100.0), (it, d["total"], lst, pct); seen.append((lst, pct))
assert [p for _, p in seen] == sorted(p for _, p in seen) and seen[-1][1] == 18 and seen[0][1] == 0, seen                                 # savings only ever grow
print("bonus rules ok")
