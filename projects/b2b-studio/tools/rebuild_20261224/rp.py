#!/usr/bin/env python3
"""Remove the listed files' cards from the pitch pages. usage: rp.py [--dry] rm_pages.json  (page -> [relative file paths])."""
import json,os,re,shutil,sys
DRY="--dry" in sys.argv; T=json.load(open([a for a in sys.argv[1:] if not a.startswith("--")][0]))
SITE="/opt/stacks/ai-studio-pitch/site"; BK="/opt/bd_work/backup_retire_20261224b"
touched=0; items=0; empty=[]; left=[]
for pg,files in T.items():
    idx=f"{SITE}/{pg}/index.html"
    if not os.path.exists(idx): continue
    h0=h=open(idx,encoding="utf-8").read(); grid=0
    for f in files:
        q=re.escape(f)
        while True:
            m=re.search(r'(href|data-play|data-src)="'+q+'"',h)
            if not m: break
            a=h.rfind("<li",0,m.start()); e=h.find("</li>",m.start())
            if a<0 or e<0 or "</li>" in h[a:m.start()]: left.append((pg,f)); break
            tag=h[a:h.find(">",a)+1]; h=h[:a]+h[e+5:]; items+=1; grid+="fc" in tag
        h=re.sub(r'\s+data-vp?="'+re.escape(f[:-4])+r'\.(?:mp4|jpg)"',"",h)
        for pat in (f'"{f}", ',f', "{f}"',f'"{f}"'):
            if f'="{f}"' not in h: h=h.replace(pat,"")
        if f in h: left.append((pg,f))
    if grid: h=re.sub(r'(<h2 class="sh rv">)(\d+)( films\b)',lambda m:m.group(1)+str(max(0,int(m.group(2))-grid))+m.group(3),h,count=1)
    if h!=h0:
        touched+=1
        if ".mp4" not in h: empty.append(pg)
        if not DRY:
            os.makedirs(f"{BK}/{pg}",exist_ok=True); b=f"{BK}/{pg}/index.html"
            if not os.path.exists(b): shutil.copy2(idx,b)
            open(idx+".new","w",encoding="utf-8").write(h); os.replace(idx+".new",idx)
print("pages changed",touched,"cards removed",items,"pages with no video left",len(empty),empty[:5],"still referenced",len(left),left[:6])
