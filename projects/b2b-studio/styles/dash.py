#!/usr/bin/env python3
"""Build the two dashboards from catalog.json and img/*.jpg:  dash.py  -> settings.html, drawing_styles.html
Pick one setting and one drawing style; the pair, its two prompt sentences and the catalog.py command are ready to copy (film rule 9)."""
import html, json, os
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f"{H}/catalog.json")); e = html.escape
CSS = """:root{--bg:#eceff1;--card:#fff;--ink:#16191c;--mut:#59636b;--line:#cfd6da;--pick:#a6261d;--pickink:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#121517;--card:#1c2124;--ink:#eef1f2;--mut:#9da8ae;--line:#333b40;--pick:#e4574b;--pickink:#160504}}
:root[data-theme=light]{--bg:#eceff1;--card:#fff;--ink:#16191c;--mut:#59636b;--line:#cfd6da;--pick:#a6261d;--pickink:#fff}
:root[data-theme=dark]{--bg:#121517;--card:#1c2124;--ink:#eef1f2;--mut:#9da8ae;--line:#333b40;--pick:#e4574b;--pickink:#160504}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,sans-serif;padding-bottom:190px}
header{max-width:1500px;margin:0 auto;padding:22px 20px 10px}nav{display:flex;gap:4px;margin-bottom:16px}nav a{padding:9px 16px;border:1px solid var(--line);color:var(--ink);text-decoration:none;background:var(--card)}nav a[aria-current]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
h1{font-size:clamp(24px,4vw,36px);line-height:1.1;margin:0 0 6px;text-wrap:balance}header p{margin:0;color:var(--mut);max-width:70ch}
input[type=search]{margin-top:14px;width:min(100%,420px);font:inherit;padding:10px 12px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
#g{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}#g button{border:1px solid var(--line);background:var(--card);padding:8px 12px;cursor:pointer}#g button[aria-pressed=true]{background:var(--ink);color:var(--bg)}#g button:focus-visible{outline:3px solid var(--pick)}
main{max-width:1500px;margin:0 auto;padding:12px 20px;display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}
button{font:inherit;color:inherit}.c{padding:0;text-align:left;border:0;background:var(--card);cursor:pointer;display:flex;flex-direction:column;outline:3px solid transparent;outline-offset:0}.c img{width:100%;aspect-ratio:1216/704;object-fit:cover;display:block;background:var(--line)}
.c div{padding:11px 14px 14px}.c b{font-size:18px;display:block}.c span{display:block;color:var(--mut);font-size:14px}.c span+span{color:var(--ink);margin-top:5px}.c[aria-pressed=true]{outline-color:var(--pick)}.c:focus-visible,a:focus-visible,input:focus-visible,#bar button:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
#none{grid-column:1/-1;color:var(--mut)}#bar{position:fixed;inset:auto 0 0;background:var(--card);border-top:1px solid var(--line);padding:12px 20px}#bar>div{max-width:1460px;margin:auto;display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center}
#pair{flex:1 1 340px;min-width:0}#pair b{color:var(--pick)}#pair small{display:block;color:var(--mut);max-height:3.9em;overflow:auto}#bar button{border:1px solid var(--line);background:var(--bg);padding:10px 15px;cursor:pointer}#bar button.go{background:var(--pick);color:var(--pickink);border-color:var(--pick)}#bar button:disabled{opacity:.45;cursor:default}
@media(max-width:560px){body{padding-bottom:230px}main,header{padding-left:14px;padding-right:14px}#pair small{max-height:2.6em}}"""
JS = """const D=__D__,K=__K__,q=s=>document.querySelector(s),get=k=>{try{return localStorage.getItem('film_'+k)}catch(e){return null}},put=(k,v)=>{try{localStorage.setItem('film_'+k,v)}catch(e){}};
const P=new URLSearchParams(location.search),pick={setting:P.get('setting')||get('setting'),style:P.get('style')||get('style')};
const text=()=>{const s=D.settings[pick.setting],d=D.styles[pick.style];return s&&d?`Setting: ${s.p}. Drawing style: ${d.p}.`:''};
function show(){const s=D.settings[pick.setting],d=D.styles[pick.style];document.querySelectorAll('.c').forEach(c=>c.setAttribute('aria-pressed',c.dataset.id===pick[K]));q('#names').textContent=(s?s.n:'no setting yet')+' + '+(d?d.n:'no drawing style yet');q('#txt').textContent=text()||(K==='setting'?'Pick a setting here, then a drawing style on the other page.':'Pick a drawing style here, then a setting on the other page.');document.querySelectorAll('#bar button').forEach(b=>b.disabled=!text());document.querySelectorAll('nav a').forEach(a=>{const u=new URLSearchParams;for(const k in pick)if(pick[k])u.set(k,pick[k]);a.href=a.dataset.h+(u.size?'?'+u:'')})}
document.addEventListener('click',async ev=>{const c=ev.target.closest('.c'),b=ev.target.closest('#bar button');if(c){pick[K]=c.dataset.id;put(K,c.dataset.id);show()}if(b){const t=b.id==='cp'?text():`python3 projects/b2b-studio/styles/catalog.py new projects/<film> ${pick.setting} ${pick.style} --approved "<your words>"`,old=b.textContent;try{await navigator.clipboard.writeText(t);b.textContent='Copied'}catch(e){q('#txt').textContent=t;b.textContent='Copy it from the text'}setTimeout(()=>b.textContent=old,1600)}});
let grp='';const filt=()=>{const w=q('#q').value.trim().toLowerCase();let n=0;document.querySelectorAll('.c').forEach(c=>{const h=(c.textContent+' '+D[K==='setting'?'settings':'styles'][c.dataset.id].p+' '+(D.settings[c.dataset.id]?.w||'')).toLowerCase().includes(w)&&(!grp||c.dataset.g===grp);c.hidden=!h;c.style.display=h?'':'none';n+=h});q('#none').hidden=n>0};q('#q').addEventListener('input',filt);q('#g').addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;grp=b.dataset.g;q('#g').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));filt()});show();"""
DATA = {"settings": {s["id"]: {"n": s["name"], "p": f"{s['name']}, {s['time']}", "w": f"{s['place']} {s['clothes']} {s['ornament']}"} for s in D["settings"]}, "styles": {s["id"]: {"n": s["name"], "p": s["prompt"]} for s in D["drawing_styles"]}}


def page(key, title, intro, rows, other, out):
    cards = "".join(f'<button class="c" type="button" data-id="{i}" data-g="{e(g)}" aria-pressed="false">{f"""<img src="img/{pre}_{i}.jpg" alt="{e(n)}" loading="lazy" width="800" height="463">""" if os.path.exists(f"{H}/img/{pre}_{i}.jpg") else ""}<div><b>{e(n)}</b><span>{e(a)}</span><span>{e(b)}</span></div></button>' for pre, i, n, a, b, g in rows)
    gs = list(dict.fromkeys(r[5] for r in rows)); chips = "".join(f'<button type="button" data-g="{e(g)}" aria-pressed="{str(not g).lower()}">{e(g) or "All"} <small>{sum(not g or r[5] == g for r in rows)}</small></button>' for g in [""] + gs)
    nav = "".join(f'<a data-h="{h}" href="{h}"{" aria-current=page" if h == out else ""}>{t}</a>' for h, t in (("settings.html", "Settings"), ("drawing_styles.html", "Drawing styles")))
    open(f"{H}/{out}", "w").write(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><meta name="claude:search" content="film {title.lower()} catalogue for AI video: pick a pair and copy its prompt"><style>{CSS}</style></head><body>'
        f'<header><nav aria-label="Dashboards">{nav}</nav><h1>{title}</h1><p>{intro}</p><input id="q" type="search" placeholder="Search {len(rows)} {other}" aria-label="Search"><div id="g" role="group" aria-label="Show only">{chips}</div></header><main>{cards}<p id="none" hidden>Nothing matches that search.</p></main>'
        f'<section id="bar" aria-label="Your pair"><div><div id="pair" aria-live="polite">Your pair: <b id="names"></b><small id="txt"></small></div><button type="button" id="cp" class="go">Copy the prompt</button><button type="button" id="cm">Copy the film command</button></div></section>'
        f'<script>{JS.replace("__D__", json.dumps(DATA)).replace("__K__", json.dumps(key))}</script></body></html>')
    print(out, len(rows), "entries,", sum(os.path.exists(f"{H}/img/{r[0]}_{r[1]}.jpg") for r in rows), "pictures")


page("setting", "Settings", "Whose world the film lives in: place, time, houses and clothes. The person, the light and the painting hand stay alike in all pictures, so you compare only the world.",
     [("set", s["id"], s["name"], s["time"], s["place"][0].upper() + s["place"][1:] + ". Good for: " + s["best"], s["group"]) for s in D["settings"]], "settings", "settings.html")
page("style", "Drawing styles", "Whose hand draws the film: a painter, a drawn, 3D or stop-motion animation look, a comic, a craft. Every picture repaints the same scene, so you compare only the hand.",
     [("sty", s["id"], s["name"], s["dates"] if s["kind"] in ("painter", "illustration", "print") else s["group"], "Good for: " + s["best"], s["group"]) for s in D["drawing_styles"]], "drawing styles", "drawing_styles.html")
