# Structural checks for the French sector-pitch variant. No private leads, media or network access.
#   python3 offer/tests/fr_pitch_test.py
import datetime
import importlib
import importlib.util
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "offer"))
sys.path.insert(0, os.path.join(ROOT, "cut"))
sys.path.insert(0, os.path.join(ROOT, "outreach", "email"))

import catalog as C
import inject as I
import ai_line as AIL

_pdf_spec = importlib.util.spec_from_file_location("bd_offer_pdf", os.path.join(ROOT, "offer", "offer_pdf.py"))
PDF = importlib.util.module_from_spec(_pdf_spec)
_pdf_spec.loader.exec_module(PDF)


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def shape(x):
    if isinstance(x, dict):
        return {k: shape(v) for k, v in x.items()}
    if isinstance(x, list):
        return [shape(v) for v in x]
    return type(x).__name__


en = load("cut/pitch_v3_data/strings_en.json")
fr = load("cut/pitch_v3_data/strings_fr.json")
assert shape(en) == shape(fr), "French base strings must match the English key structure"
assert fr["cta"] == "JE LE VEUX !" and "autorisation écrite" in fr["legal"]
gallery = load("cut/pitch_v3_data/gallery_fr.json")
sys.path.insert(0, os.path.join(ROOT, "logo_ai"))
import bd_titles as BDT
for fid in BDT.FILMS:
    assert gallery.get(f"bd_{fid}.t", "").startswith("BD · "), fid
for fid in BDT.FX:
    assert gallery.get(f"bdx_{fid}.t", "").startswith("BD · "), fid
for film in load("catfilms/plan/product_launch.json")["films"]:
    assert gallery.get(film["id"] + ".t") and gallery.get(film["id"] + ".l"), film["id"]

cat = C.build()
assert cat["lang_region"]["fr"] == "west" and C.region_of_country("FR") == "west"
assert cat["regions"]["west"]["packages"]["squire"]["price"] == 1250
assert shape(cat["langs"]["en"]) == shape(cat["langs"]["fr"])
assert C.fmt(1250, "fr") == "1\u202f250 €" and C.fmt(-1250, "fr") == "−1\u202f250 €"
assert C.fmt(1250, "en") == "€1,250" and C.fmt(1250, "sr") == "€1.250"
assert I.money(1250, "fr") == "1\u202f250 €"
assert PDF.money(1250, "fr") == "1\u202f250 €"
assert PDF.dfmt(datetime.date(2026, 12, 9), "fr") == "09/12/2026"
assert PDF.dfmt(datetime.date(2026, 12, 9), "en") == "09 Dec 2026"

# Every source string that must be localized differs from English; a short list of
# identical French words, court ranks and labels is intentional.
def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, path + "/" + k)
    elif isinstance(x, list):
        for n, v in enumerate(x):
            yield from leaves(v, path + "/" + str(n))
    else:
        yield path, x


english = dict(leaves(cat["langs"]["en"]))
same_as_english = []
for path, value in leaves(cat["langs"]["fr"]):
    if isinstance(value, str) and value == english[path]:
        same_as_english.append(path)
allowed = {"/ui/total", "/ui/email", "/pdf/date", "/pdf/page", "/pdf/desc", "/pdf/total", "/pdf/dt"}
assert all(p in allowed or p.endswith("/rank") for p in same_as_english), same_as_english

# Import the data definitions without the private page renderer or media store.
pv = types.ModuleType("pitch_v3")
pv.build = lambda key, out: None
pv.COMPANIES = {}
sys.modules["pitch_v3"] = pv
N = importlib.import_module("new_pitches")
SP = importlib.import_module("sector_pitch")
assert set(SP.SETS) == set(SP.SW["fr"]), "Every sector needs French email vocabulary"
for sector, films in SP.SETS.items():
    assert len(films) == 3, sector
    for fid in films:
        assert SP.F[fid][1].get("fr"), (sector, fid, "description")
        if fid.startswith(("sec_", "sector_", "timelapse_")):
            assert SP.TT.get(fid, {}).get("fr"), (sector, fid, "title")
        assert SP.F[fid][1]["fr"] != SP.F[fid][1].get("en"), (sector, fid, "English fallback")
assert set(SP.E["en"]) == set(SP.E["fr"])
assert "vous" in SP.E["fr"]["p3"].lower() and "{pr}" in SP.E["fr"]["p3"]
assert set(SP.UI["en"]) == set(SP.UI["fr"])
assert "fr" in N.OFFER_TXT and "fr" in N.PRICES and "fr" in AIL.AI
films, page_lang = SP.setup("__fr_fixture", ("Maison Exemple (fixture)", "FR", "nobody@example.invalid", "", "fr", "fr", "jewellery", 1, ""))
fixture = N.CO.pop("__fr_fixture")
assert page_lang == "fr" and len(films) == 3
assert "1\u202f250 €" in fixture["paras"][2] and "haute joaillerie" in fixture["paras"][0]
assert all(isinstance(line, str) and line for _, _, _, line in fixture["films"])
assert fixture["_cc"] == "FR" and fixture["_ui"] is SP.UI["fr"]

# The legacy French prices must still map to the same v4 rank cards.
section = N.offer_section({"lang": "fr", "pk": ["b5"]})
upgraded = I.annotate_offer(section, "fr", "west")
assert 'lang="fr"' not in upgraded  # annotate_offer returns a section, not a document
assert 'data-pkg="squire"' in upgraded and 'data-pkg="prince"' in upgraded
assert 'data-pkg="baron"' in upgraded and 'data-pkg="custom"' in upgraded
assert "1\u202f250 €" in upgraded and "Prix sur demande" not in upgraded
assert "Livraison sous 7–10 jours ouvrés" in upgraded
assert "Film de marque 45 s" in I.card_blurb("king", "fr", "finance_king")
assert I._rng(N.PRICES["fr"]["p1.a"]) == "900-1500"
assert I._rng(N.PRICES["fr"]["p3.a"]) == "900-1800"

print("French pitch checks OK: page strings, 30 sector vocabularies, film titles/descriptions, formal-vous drafts,")
print("catalogue coverage, west pricing, legacy-card mapping, currency/date formatting and AI disclosure.")
