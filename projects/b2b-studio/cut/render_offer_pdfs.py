#!/usr/bin/env python3
"""Offer PDFs for every pitch page, rendered from the page's OWN offer section (so the PDF always matches the page).
  render_offer_pdfs.py <dir with <token>/index.html [+ zh.html]> [token ...]
Writes <token>/offer.pdf (and offer_zh.pdf from zh.html) next to each page. Needs: NODE_PATH=$(npm root -g) TMPDIR=/dev/shm.
Template: new_pitches.pdf_html (light, one A4 page). Used 5 Dec 2026 after the pages got the studio-style offer ladder."""
import os, re, sys, glob, subprocess, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import new_pitches as N
D = sys.argv[1]; only = set(sys.argv[2:])
JS = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--disable-dev-shm-usage']});"
      "const fs=require('fs');const jobs=fs.readFileSync(process.argv[1],'utf8').split('\\n').filter(Boolean);"
      "for(const j of jobs){const [src,out]=j.split('\\t');const p=await b.newPage();await p.goto('file://'+src);"
      "await p.pdf({path:out,format:'A4',printBackground:true});await p.close();}await b.close()})()")
def doc_for(path):
    h = open(path, encoding="utf-8", errors="replace").read()
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    name = re.sub(r"^BIG DOGMA\s*[×x·|-]\s*", "", H.unescape(t.group(1)) if t else "").strip() or "BIG DOGMA"
    lang = (re.search(r'<html[^>]*\blang="(\w+)"', h) or [None, "en"])[1]
    parts = []
    for sid in ("special", "offer"):
        m = re.search(r'<section id="%s".*?</section>' % sid, h, re.S)
        if m: parts.append(re.sub(r"<(a|button)\b[^>]*>.*?</\1>", "", m.group(0), flags=re.S))
    return N.pdf_html(lang, name, "".join(parts)) if parts else None
jobs = []; skipped = 0
for d in sorted(glob.glob(f"{D}/*/")):
    tok = os.path.basename(d.rstrip("/"))
    if only and tok not in only: continue
    for src, out in (("index.html", "offer.pdf"), ("zh.html", "offer_zh.pdf")):
        p = f"{d}{src}"
        if not os.path.exists(p): continue
        doc = doc_for(p)
        if not doc: skipped += 1; continue
        hp = f"{d}.offer_{out}.html"; open(hp, "w", encoding="utf-8").write(doc); jobs.append(f"{hp}\t{d}{out}")
lst = f"{D}/.jobs.tsv"; open(lst, "w").write("\n".join(jobs) + "\n")
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip(), TMPDIR="/dev/shm")
subprocess.run(["node", "-e", JS, lst], check=True, env=env)
for j in jobs: os.remove(j.split("\t")[0])
os.remove(lst); print("pdf", len(jobs), "skipped (no offer section)", skipped)
