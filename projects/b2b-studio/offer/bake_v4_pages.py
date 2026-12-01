#!/usr/bin/env python3
# Bake the v4 bundles into the live pitch pages (owner 2026-12-01: "rebuild all now", "use v4 bundle names").
# Targeted: only the package cards change. Per card[data-pkg] the .bdo-sub title, the .amt price and the contents <p> get exactly
# what configurator.js fillCards renders at runtime (v4 name, region price, include[:-1] joined with " · "), so the page's HTML
# matches what visitors see with JavaScript on. Everything outside the card blocks stays byte-identical (checked per page).
# Runs ON the India server with plain python3 (no extra modules).
#   python3 bake_v4_pages.py <site root> --catalog=/opt/stacks/offer/app/catalog.json --regions=/opt/stacks/offer/data/page_regions.json
#          [--dry-run=<out dir>]   write would-be pages under <out dir>/<folder>/<file> instead of in place
#          [--export=<file.json>]  per page: folder, file, lang, region, title, baked offer section, PDF link (for the offer PDFs)
#   region = the page's own data-region (the value the configurator uses); quote pages: price stays "on request", contents updated
#   pages without the configurator (custom-offer pages) and the "custom" (EMPEROR) card are left alone.
import os, sys, re, glob, json, html as H

def opt(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(f"--{name}=")), default)

ROOT = [a for a in sys.argv[1:] if not a.startswith("--")][0]
CAT = json.load(open(opt("catalog", "/opt/stacks/offer/app/catalog.json"), encoding="utf-8"))
REG = json.load(open(opt("regions", "/opt/stacks/offer/data/page_regions.json"), encoding="utf-8")) if opt("regions") else {}
DRY = opt("dry-run"); EXPORT = opt("export")
assert str(CAT.get("version")) == "4", "catalogue is not v4"

def money(n, lang):
    s = f"{int(round(n)):,}"; return "€" + (s if lang in ("en", "zh") else s.replace(",", "."))

def price_text(pid, lang, region):
    T = CAT["langs"][lang]; U = T["ui"]; p = CAT["regions"][region]["packages"][pid]; m = money(p["price"], lang)
    if p.get("per"): return f'{m} / {T["units"]["unit"]}{U["from_"]}' if lang == "zh" else f'{U["from_"]} {m} / {T["units"]["unit"]}'
    return m

def cards(page):
    """(start, end) of every <div class="card…" data-pkg=…> block, matched by <div> depth."""
    out = []
    for m in re.finditer(r'<div class="card[^"]*"[^>]*\bdata-pkg="[^"]+"[^>]*>', page):
        depth, i = 0, m.start()
        for t in re.finditer(r"<(/?)div\b[^>]*>", page[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0: out.append((i, i + t.end())); break
    return out

def rank_to_pid(rank, entry):
    """quote cards carry data-pkg="quote" + data-rank: the ladder id of that rank, or a variant the page maps to it"""
    mapped = [v for v in ((entry or {}).get("cards") or {}).values() if v != "-" and CAT["rank"].get(v) == rank]
    if len(mapped) == 1: return mapped[0]
    ids = [k for k in CAT["ladder_ids"] if CAT["rank"][k] == rank]
    return ids[0] if len(ids) == 1 else None

def sub_inner(block, cls, new):
    """replace the inner text of the first <div class="cls"…>…</div> (no nested divs inside these)"""
    m = re.search(r'(<div class="%s"[^>]*>)(.*?)(</div>)' % cls, block, re.S)
    return (block[:m.start(2)] + new + block[m.end(2):]) if m else block

def p_inner(block, new):
    m = re.search(r"(<p>)(.*?)(</p>)", block, re.S)
    return (block[:m.start(2)] + new + block[m.end(2):]) if m else block

stats = {"pages": 0, "changed": 0, "unchanged": 0, "skipped_custom_offer": 0, "cards": 0, "quote_cards": 0, "unknown_cards": []}
exp = []
for f in sorted(glob.glob(os.path.join(ROOT, "*", "*.html"))):
    if f.endswith("classic.html"): continue
    folder, fname = f.split(os.sep)[-2], f.split(os.sep)[-1]
    page = open(f, encoding="utf-8").read(); stats["pages"] += 1
    js = re.search(r'<script[^>]*id="bd-offer-js"[^>]*>', page)
    if not js: stats["skipped_custom_offer"] += 1; continue
    lang = (re.search(r'<html[^>]*\blang="([\w-]+)"', page) or [None, "en"])[1].split("-")[0]
    lang = lang if lang in CAT["langs"] else "en"
    region = (re.search(r'data-region="(\w+)"', js.group(0)) or [None, CAT["lang_region"].get(lang, CAT["default_region"])])[1]
    entry = REG.get(folder) if isinstance(REG.get(folder), dict) else None
    T = CAT["langs"][lang]
    out, last, n = [], 0, 0
    for a, b in cards(page):
        blk = page[a:b]; pid = re.search(r'data-pkg="([^"]+)"', blk).group(1)
        if pid == "custom": continue
        quote = pid == "quote"
        if quote:
            rk = re.search(r'data-rank="(\w+)"', blk); pid = rank_to_pid(rk.group(1), entry) if rk else None
        if pid not in T["packages"] or pid not in CAT["regions"][region]["packages"]:
            stats["unknown_cards"].append(f"{folder[:6]}…/{fname}: {pid}"); continue
        P = T["packages"][pid]
        nb = sub_inner(blk, "bdo-sub", H.escape(P["name"]))
        if not quote: nb = sub_inner(nb, "amt", H.escape(price_text(pid, lang, region)))
        nb = p_inner(nb, H.escape(" · ".join(P["include"][:-1])))
        if nb != blk: n += 1; stats["quote_cards" if quote else "cards"] += 1
        out.append(page[last:a]); out.append(nb); last = b
    new = "".join(out) + page[last:]
    # everything outside the card blocks must be identical
    strip = lambda s: "".join(s[x:y] for x, y in zip([0] + [e for _, e in cards(s)], [st for st, _ in cards(s)] + [len(s)]))
    assert strip(new) == strip(page), f"outside-card change in {folder[:6]}…/{fname}"
    if new != page:
        stats["changed"] += 1
        dst = os.path.join(DRY, folder, fname) if DRY else f
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not DRY:
            tmp = f + ".bake.tmp"; open(tmp, "w", encoding="utf-8").write(new); os.replace(tmp, f)
        else: open(dst, "w", encoding="utf-8").write(new)
    else: stats["unchanged"] += 1
    if EXPORT:
        sec = re.search(r'<section id="offer".*?</section>', new, re.S)
        title = re.search(r"<title>(.*?)</title>", new, re.S)
        pdf = re.findall(r'href="(offer[^"]*\.pdf)"', new)
        exp.append(dict(folder=folder, file=fname, lang=lang, region=region, quote=bool(entry and entry.get("quote")) or 'data-pkg="quote"' in new,
                        title=H.unescape(title.group(1).strip()) if title else "", offer=sec.group(0) if sec else "", pdf=pdf[0] if pdf else None))
if EXPORT: json.dump(exp, open(EXPORT, "w", encoding="utf-8"), ensure_ascii=False)
stats["unknown_cards"] = stats["unknown_cards"][:40]
print(json.dumps(stats, ensure_ascii=False))
