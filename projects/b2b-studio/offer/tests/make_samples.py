# Renders the sample offer PDFs and checks the preset totals in every language.
#   python3 offer/tests/make_samples.py <out dir>      (needs reportlab)
import os, sys, json, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import catalog as C, offer_pdf
out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
cat = C.build()
# every package, every language: Minimum = bottom of range, Full = top of range (x units minimum for per-unit packages)
for l, L in cat["langs"].items():
    for pid, pk in L["packages"].items():
        if pid == "custom": continue
        n = pk["units"]["min"] if pk["units"] else 1; base = dict(pkg=pid, units=n)
        assert C.price(cat, l, dict(base, opts={}))[1] == pk["min"] * n
        assert C.price(cat, l, dict(base, opts=pk["presets"]["full"]))[1] == pk["max"] * n
        assert pk["min"] * n <= C.price(cat, l, dict(base, opts=pk["presets"]["rec"]))[1] <= pk["max"] * n, (l, pid)
print("presets ok in", ", ".join(cat["langs"]))
today = datetime.date.today()
def mk(fn, lang, sel, client, number, brief="", page="https://pitch.bigdogma.tech/sample/"):
    lines, total, q = C.price(cat, lang, sel); pk = cat["langs"][lang]["packages"][sel["pkg"]]
    offer_pdf.render(os.path.join(out, fn), cat, lang, dict(number=number, issued=today, pkg_name=pk["name"], include=pk["include"], lines=lines, total=total,
                     quote_only=q, client=client, brief=brief, page_url=page))
    print(fn, lang, sel["pkg"], total); return total
b5 = cat["langs"]["sr"]["packages"]["b5"]
assert mk("sample_sr_sezonska_minimum.pdf", "sr", dict(pkg="b5", opts={}), dict(company="Primer d.o.o.", name="Marko Marković", email="marko@primer.rs", country="Srbija"), "BD-OF-2026-900001") == 2900
assert mk("sample_sr_sezonska_full.pdf", "sr", dict(pkg="b5", opts=b5["presets"]["full"], tags={"spots": ["ny", "xmas", "easter"]}),
          dict(company="Primer d.o.o.", name="Marko Marković", email="marko@primer.rs", country="Srbija", address="Bulevar 1", vat="100000000", phone="+381 11 000 000"), "BD-OF-2026-900002") == 6900
mk("sample_zh_custom.pdf", "zh", dict(pkg="custom", opts={"hero": 1, "spot": 3, "lang": 2, "subs": 2}),
   dict(company="示例科技有限公司", name="王先生", email="wang@example.cn", country="中国", notes="希望在展会前交付。"), "BD-OF-2026-900003", brief="为新款LED透明屏制作一部主片和三支展会广告片，英文和中文配音。")
mk("sample_mk_pilot.pdf", "mk", dict(pkg="p1", opts={"len": "45", "formats": 1}), dict(company="Пример ДООЕЛ", name="Петар Петровски", email="petar@primer.mk", country="Северна Македонија"), "BD-OF-2026-900004")
