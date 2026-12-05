"""Patch the live pitch pages in place with the studio offer ladder (run ON the Mumbai server, 5 Dec 2026).
For every <token>/index.html (and zh.html): replaces only #offer with the ladder for the page market and language (table built by
cut/ladder_page.py), adds the ladder style block, makes sure the configurator tags exist with the right data-region, and points the closing
"I WANT IT!" at #offer (a mailto does nothing without a mail program). Needs /opt/bd_work/ladder_table.json and ladder_regions.json.
  python3 patch_ladder_pages.py [site dir] [token ...]   (idempotent: pages that already have the ladder are skipped)"""
import json, re, os, sys, glob
TAB = json.load(open("/opt/bd_work/ladder_table.json", encoding="utf-8"))
REGION = json.load(open("/opt/bd_work/ladder_regions.json"))
SITE = sys.argv[1] if len(sys.argv) > 1 else "/opt/stacks/ai-studio-pitch/site"
ONLY = set(sys.argv[2:])
PRICE2REG = {600: "base", 700: "rs", 800: "hr", 750: "em", 1250: "west", 900: "intl"}
done = skip = err = 0; fallback = []
for d in sorted(glob.glob(f"{SITE}/*/index.html") + glob.glob(f"{SITE}/*/zh.html")):
    tok = d.split("/")[-2]
    if ONLY and tok not in ONLY: continue
    try:
        h = open(d, encoding="utf-8", errors="replace").read()
        if 'class="plans bundles ranks"' in h: skip += 1; continue   # already patched
        m = re.search(r'<html[^>]*\blang="(\w+)"', h); lang = m.group(1) if m else "en"
        if lang not in ("mk", "sr", "sq", "en", "zh"): lang = "en"
        region = REGION.get(tok)
        if not region:
            sec = re.search(r'<section id="offer".*?</section>', h, re.S)
            pm = re.search(r'class="amt">[^<]*?(\d[\d.,]*)', sec.group(0)) if sec else None
            price = int(re.sub(r"\D", "", pm.group(1))) if pm else 0
            region = PRICE2REG.get(price, "west"); fallback.append((tok, price, region))
        new = TAB["sections"][region][lang]
        h2, n = re.subn(r'<section id="offer".*?</section>', lambda _: new, h, count=1, flags=re.S)
        if n == 0: err += 1; print("NO OFFER SECTION", tok); continue
        if 'id="sl-css"' not in h2: h2 = h2.replace("</head>", '<style id="sl-css">' + TAB["css"] + "</style></head>", 1)
        css, js = TAB["tags"][region]
        if 'id="bd-offer-css"' not in h2: h2 = h2.replace("</head>", css + "</head>", 1)
        if 'id="bd-offer-js"' not in h2: h2 = h2.replace("</body>", js + "</body>", 1)
        else: h2 = re.sub(r'(<script[^>]*id="bd-offer-js"[^>]*?)data-region="\w+"', r'\1data-region="' + region + '"', h2, count=1)
        # closing "I WANT IT!": a plain mailto does nothing without a mail program; take the visitor to the offer cards instead
        h2 = re.sub(r'(<section class="end">.*?<a class="btn a want" href=")mailto:[^"]*(")', r"\1#offer\2", h2, count=1, flags=re.S)
        open(d, "w", encoding="utf-8").write(h2); done += 1
    except Exception as e:
        err += 1; print("ERR", tok, e)
print("patched", done, "already", skip, "errors", err, "market-from-price", len(fallback))
json.dump(fallback, open("/opt/bd_work/ladder_fallback.json", "w"))
