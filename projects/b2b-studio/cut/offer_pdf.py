# Offer PDFs for the pages built by new_pitches.py: writes <token>/offer.html per company, then renders it to offer.pdf with Node Playwright.
#   python3 offer_pdf.py [key ...]  (default: all in page_tokens_new.json)      needs: NODE_PATH=$(npm root -g) TMPDIR=/dev/shm
import json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import new_pitches as N
def render(keys=None):
    T = json.load(open(f"{N.S}/cut/page_tokens_new.json")); keys = keys or list(T)
    JS = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--disable-dev-shm-usage']});for(const f of process.argv.slice(1)){const p=await b.newPage();await p.goto('file://'+f);await p.pdf({path:f.replace('offer.html','offer.pdf'),format:'A4',printBackground:true});}await b.close()})()"
    files = []
    for k in keys:
        c = N.CO[k]; d = f"/dev/shm/pub/{T[k]}"
        h = N.pdf_html(c["lang"], c["name"], N.offer_section(c))
        open(f"{d}/offer.html", "w", encoding="utf-8").write(h); files.append(f"{d}/offer.html")
    from playwright.sync_api import sync_playwright   # node playwright is not installed here; the python one is (chromium-1255)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-dev-shm-usage"])
        for f in files:
            p = b.new_page(); p.goto("file://" + f); p.pdf(path=f.replace("offer.html", "offer.pdf"), format="A4", print_background=True); p.close()
        b.close()
    for f in files: os.remove(f)
    print("pdf", len(files))


if __name__ == "__main__":
    render(sys.argv[1:] or None)
