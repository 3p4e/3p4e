#!/usr/bin/env python3
"""Make gallery-preview.html from the live home page: four collections instead of 28 sector filters. usage: gallery_collections.py in.html out.html [--preview]
Run on the server's own index.html: a copy fetched through Cloudflare has rewritten e-mail addresses."""
import sys, json
s = open(sys.argv[1]).read()
def films(txt): return ['cf_' + x for x in txt.split()]
MAP = {}
for sub, ids in {'food': 'food_4_commercial beverages_2_commercial wine_3_commercial',
    'home': 'developer_4_commercial apartment_staging_2_social apartment_staging_4_commercial interior_design_3_commercial office_fitout_3_commercial store_fitout_3_commercial construction_5_story',
    'retail': 'retail_1_commercial retail_5_story retail_7_explainer textile_4_commercial beauty_1_commercial beauty_4_explainer pharma_5_story product_launch_5_story events_2_commercial',
    'tech': 'oled_1_commercial oled_2_commercial oled_3_commercial oled_5_commercial it_1_story it_5_commercial telecom_1_commercial insurance_1_commercial recruitment_5_explainer',
    'industry': 'road_3_commercial energy_3_social logistics_4_explainer',
    'travel': 'tourism_1_social tourism_4_commercial tourism_5_commercial'}.items():
    for i in films(ids): MAP[i] = ['com', sub]
for i in films('tourism_2_story tourism_7_explainer food_1_story agro_1_story recruitment_6_story apartment_staging_5_story developer_6_social developer_5_story automotive_5_story telecom_5_story industry_showreel_2_social banking_5_story energy_5_story road_5_explainer'): MAP[i] = ['sto']
for i in ('con_atp_synthase', 'con_gearbox', 'con_through_the_ring'): MAP[i] = ['sci']
L = {  # en, mk, bg, sr, hr, sl, sq, zh
 'com': ['Commercial & Marketing','Реклама и маркетинг','Реклама и маркетинг','Reklama i marketing','Oglašavanje i marketing','Oglaševanje in marketing','Reklama dhe marketing','商业与营销'],
 'sto': ['Stories of the World','Приказни од светот','Истории от света','Priče sveta','Priče svijeta','Zgodbe sveta','Histori nga bota','世界故事'],
 'sci': ['Science & Engineering','Наука и инженерство','Наука и инженерство','Nauka i inženjerstvo','Znanost i inženjerstvo','Znanost in inženirstvo','Shkencë dhe inxhinieri','科学与工程'],
 'bd': ['BD Logo Films','Филмови со логото BD','Филми с логото BD','Filmovi sa BD logotipom','Filmovi s BD logotipom','Filmi z logotipom BD','Filma me logon BD','BD 标志影片'],
 'food': ['Food & Drink','Храна и пијалаци','Храни и напитки','Hrana i piće','Hrana i piće','Hrana in pijača','Ushqim dhe pije','食品饮料'],
 'home': ['Property & Interiors','Недвижности и ентериер','Имоти и интериор','Nekretnine i enterijeri','Nekretnine i interijeri','Nepremičnine in interierji','Prona dhe interiere','地产与室内'],
 'retail': ['Retail & Lifestyle','Трговија и животен стил','Търговия и начин на живот','Trgovina i stil života','Trgovina i stil života','Trgovina in življenjski slog','Tregti dhe stil jetese','零售与生活'],
 'tech': ['Technology & Services','Технологија и услуги','Технологии и услуги','Tehnologija i usluge','Tehnologija i usluge','Tehnologija in storitve','Teknologji dhe shërbime','科技与服务'],
 'industry': ['Industry & Transport','Индустрија и транспорт','Индустрия и транспорт','Industrija i transport','Industrija i prijevoz','Industrija in promet','Industri dhe transport','工业与运输'],
 'travel': ['Travel & Hospitality','Туризам и угостителство','Туризъм и хотелиерство','Turizam i ugostiteljstvo','Turizam i ugostiteljstvo','Turizem in gostinstvo','Turizëm dhe mikpritje','旅游与酒店']}
a = s.index('function catList(){'); b = s.index('function renderGallery(){')
js = """const COLS=['com','sto','sci','bd'], SUBS=['food','home','retail','tech','industry','travel'];
const GMAP=%s;
const GL=%s, GLI={en:0,mk:1,bg:2,sr:3,hr:4,sl:5,sq:6,zh:7};
const gl=k=>GL[k][GLI[lang]??0];
const TOP=['smoke_reveal','gold_cast','laser_steel','embroidery','truck_tracks','fireworks','chalkboard','lightning','snow_reveal','lanterns'].map(n=>'bd_'+n);   // owner's ten, 27 Dec 2026
const inColl=k=>k==='bd'?TOP.map(id=>CAT.films.find(f=>f.id===id)).filter(Boolean):CAT.films.filter(f=>colOf(f)===k);
const colOf=f=>/^bdx?_/.test(f.id)?'bd':(GMAP[f.id]?GMAP[f.id][0]:'com'), subOf=f=>(GMAP[f.id]||[])[1];
const gChip=(attr,k,on,label,n)=>`<li><button class="chip" type="button" ${attr}="${k}" aria-pressed="${on}">${esc(label)} <b>${n}</b></button></li>`;
function renderChips(){
  if(!COLS.includes(G.cat)){G.cat='com'} G.sub=G.sub||'all';
  const inCol=inColl;
  $('#chips').innerHTML=COLS.map(k=>gChip('data-k',k,G.cat===k,gl(k),inCol(k).length)).join('');
  const sc=$('#subchips'); sc.hidden=G.cat!=='com';
  sc.innerHTML=G.cat!=='com'?'':gChip('data-s','all',G.sub==='all',tr('g.all'),inCol('com').length)+SUBS.map(k=>gChip('data-s',k,G.sub===k,gl(k),inCol('com').filter(f=>subOf(f)===k).length)).join('');
}
function renderGrid(){
  const fs=inColl(G.cat).filter(f=>G.cat!=='com'||G.sub==='all'||subOf(f)===G.sub), vis=fs.slice(0,G.shown);
""" % (json.dumps(MAP), json.dumps(L, ensure_ascii=False))
old = s[a:b]; body = old[old.index("  $('#vgrid').innerHTML="):]
s = s[:a] + js + body + s[b:]
def sub(x, y):
    global s
    assert s.count(x) == 1, 'not found once (already applied?): ' + x; s = s.replace(x, y)
sub('<ul class="chips" id="chips" aria-label="Sectors"></ul>', '<ul class="chips" id="chips" aria-label="Collections"></ul>\n  <ul class="chips" id="subchips" aria-label="Sectors" style="margin-top:-6px;font-size:.92em" hidden></ul>')
sub("G.cat=b.dataset.k; G.shown=PAGE; renderGallery(); const nb=$(`.chip[data-k=\"${CSS.escape(G.cat)}\"]`); nb&&nb.focus({preventScroll:true})});",
    "G.cat=b.dataset.k; G.sub='all'; G.shown=PAGE; renderGallery(); const nb=$(`.chip[data-k=\"${CSS.escape(G.cat)}\"]`); nb&&nb.focus({preventScroll:true})});\n$('#subchips').addEventListener('click',e=>{const b=e.target.closest('.chip'); if(!b) return; G.sub=b.dataset.s; G.shown=PAGE; renderGallery(); const nb=$(`.chip[data-s=\"${CSS.escape(G.sub)}\"]`); nb&&nb.focus({preventScroll:true})});")
if '--preview' in sys.argv: sub('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex,nofollow">')
open(sys.argv[2], 'w').write(s)
print('mapped', len(MAP))
