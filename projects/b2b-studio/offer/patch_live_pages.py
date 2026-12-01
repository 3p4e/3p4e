# Rolls the package configurator out to the pitch pages that are already live (run ON the India server).
# For every <site root>/<token>/index.html and zh.html (and any other *.html in the token folder that has <section id="offer">):
#   - adds data-pkg to the package cards, the Custom-offer card, and the configurator <link>/<script> (same markup as pitch_v3.build via inject.py)
#   - keeps a backup next to the file: <name>.html.bak-offer (only the first time; never overwritten)
#   - idempotent: pages that already have id="bd-offer-js" are left alone
#   python3 patch_live_pages.py /opt/stacks/ai-studio-pitch/site --dry-run [--out=/tmp/preview]
#   python3 patch_live_pages.py /opt/stacks/ai-studio-pitch/site
#   python3 patch_live_pages.py /opt/stacks/ai-studio-pitch/site --undo        (restores the v1 backups *.bak-offer)
#   python3 patch_live_pages.py /opt/stacks/ai-studio-pitch/site --undo-v4     (restores the v3 pages *.bak-offer-v3)
#   v3 pages (already carrying the configurator) are upgraded to v4: only the ?v= of configurator.js/css changes (backup *.bak-offer-v3)
#   --regions=/opt/stacks/offer/data/page_regions.json   {"<token>": "rs" | {"region": "intl", "cards": {"b5": "led", "b2": "-"}, "quote": false, "blurb": {"king": "finance_king"}, "skip": false}}
#                                                         (private, keep it out of the repo; "-" drops a card)  (v2 price level per page;
#                                                         the same file is read by the service so a page cannot ask for a cheaper region)
# Needs inject.py + catalog.json next to this file. API base: same origin (/api/offer) unless OFFER_API_BASE is set.
import os, sys, glob, shutil, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import inject

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if not args: sys.exit(__doc__ or "usage: patch_live_pages.py <site root> [--dry-run|--undo]")
    root = args[0]; dry = "--dry-run" in flags; undo = "--undo" in flags
    rf = next((a.split("=", 1)[1] for a in flags if a.startswith("--regions=")), None)
    regions = json.load(open(rf, encoding="utf-8")) if rf else {}
    out = next((a.split("=", 1)[1] for a in flags if a.startswith("--out=")), None)   # with --dry-run: write the would-be pages there for review
    files = sorted(f for f in glob.glob(os.path.join(root, "*", "*.html")) if not f.endswith("classic.html"))
    n = {"patched": 0, "already": 0, "no-offer": 0, "restored": 0}
    for f in files:
        bak = f + (".bak-offer-v3" if "--undo-v4" in flags else ".bak-offer")
        if undo or "--undo-v4" in flags:
            if os.path.exists(bak):
                if not dry: shutil.copy2(bak, f)
                n["restored"] += 1; print("restore", f)
            continue
        page = open(f, encoding="utf-8").read()
        if 'id="bd-offer-js"' in page:            # v3 page: upgrade the configurator asset version (v4), keep the cards
            new = inject.upgrade(page)
            if new == page: n["already"] += 1; continue
            print(("would upgrade" if dry else "upgrade"), f, f"v3 -> v{inject.VERSION}")
            if out:
                o = os.path.join(out, os.path.relpath(f, root)); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, "w", encoding="utf-8").write(new)
            if not dry:
                b3 = f + ".bak-offer-v3"
                if not os.path.exists(b3): shutil.copy2(f, b3)
                tmp = f + ".tmp-offer"; open(tmp, "w", encoding="utf-8").write(new); shutil.copymode(f, tmp); os.replace(tmp, f)
            n.setdefault("upgraded", 0); n["upgraded"] += 1; continue
        if '<section id="offer"' not in page: n["no-offer"] += 1; continue
        r = regions.get(os.path.basename(os.path.dirname(f))); r = r if isinstance(r, dict) else {"region": r}
        if r.get("skip"): n.setdefault("skipped", 0); n["skipped"] += 1; print("skip (custom offer page)", f); continue
        new = inject.inject(page, region=r.get("region"), cards=r.get("cards") or r.get("map"), quote_only=bool(r.get("quote")), blurb=r.get("blurb"))
        ranks = __import__("re").findall(r'data-rank="(\w+)"', new)
        print(("would patch" if dry else "patch"), f, f'region={r.get("region") or "lang default"}', ("QUOTE-ONLY " if r.get("quote") else "") + " ".join(ranks) + " +EMPEROR")
        if out: 
            o = os.path.join(out, os.path.relpath(f, root)); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, "w", encoding="utf-8").write(new)
        if not dry:
            if not os.path.exists(bak): shutil.copy2(f, bak)
            tmp = f + ".tmp-offer"; open(tmp, "w", encoding="utf-8").write(new); shutil.copymode(f, tmp); os.replace(tmp, f)
        n["patched"] += 1
    print(n)

if __name__ == "__main__":
    main()
