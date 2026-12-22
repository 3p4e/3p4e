/* ================= v5: background player, gallery, how it's made, packages, faq ================= */
const BASE=(location.protocol==='file:'||/^(localhost|127\.|0\.0\.0\.0)/.test(location.hostname))?'https://bigdogma.tech':'';
const SRC=document.querySelector('script[src*="i18n5.js"]').src;
const rel=p=>new URL(p,SRC).href;
const abs=p=>BASE+p;
const $=(s,r=document)=>r.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let CAT=null, TXT={};                       // catalogue + current language's strings
const tr=k=>TXT[k]!=null?TXT[k]:(DICT[lang]&&DICT[lang][k]!=null?DICT[lang][k]:'');
const saveData=!!(navigator.connection&&navigator.connection.saveData);

/* ---------- background films: every light clip, shuffled, independent of the scroll ---------- */
const bg={list:[],i:-1,a:$('#bgA'),b:$('#bgB'),front:null,paused:reduced||saveData,held:false,n:0};
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function bgLabel(){
  const b=$('#bgpause'); if(!b) return;
  b.setAttribute('aria-pressed',bg.paused?'true':'false');
  b.querySelector('span').textContent=tr(bg.paused?'bg.play':'bg.pause');
  b.querySelector('svg').innerHTML=bg.paused?'<path d="M1 0l8 5-8 5z"/>':'<path d="M1 0h3v10H1zM6 0h3v10H6z"/>';
}
function bgCount(){const e=$('#bgcount'); if(e&&bg.list.length) e.textContent=String(bg.n%bg.list.length+1).padStart(2,'0')+' / '+bg.list.length}
function bgLoad(v,i){v.dataset.i=i; v.src=abs(bg.list[i]); v.load()}
function bgNext(first){
  const nxt=bg.front===bg.a?bg.b:bg.a, prev=bg.front;
  bg.i=(bg.i+1)%bg.list.length; if(!first) bg.n++;
  if(!nxt.src||+nxt.dataset.i!==bg.i) bgLoad(nxt,bg.i);
  const go=()=>{
    nxt.onended=()=>{ if(!bg.held) bgNext(); };
    nxt.onerror=()=>{ bgNext(); };
    if(bg.paused){ nxt.currentTime=0; }
    else nxt.play().catch(()=>{});
    nxt.classList.add('on'); if(prev){prev.classList.remove('on'); setTimeout(()=>{ if(prev!==bg.front&&!prev.classList.contains('on')) prev.pause() },1200)}
    bg.front=nxt; bgCount();
    const ahead=prev||(nxt===bg.a?bg.b:bg.a); bgLoad(ahead,(bg.i+1)%bg.list.length);
  };
  if(nxt.readyState>=2) go(); else {let done=false; const f=()=>{if(done)return;done=true;go()}; nxt.addEventListener('loadeddata',f,{once:true}); nxt.addEventListener('error',()=>{if(!done){done=true;bgNext()}},{once:true}); setTimeout(f,4000);}
}
function bgSet(p){
  bg.paused=p; bgLabel();
  if(!bg.front) return;
  if(p) bg.front.pause(); else bg.front.play().catch(()=>{});
}
function bgHold(h){ // pause while the lightbox is open / tab hidden, remember the visitor's own choice
  if(h){bg.held=true; if(bg.front&&!bg.paused) bg.front.pause()} else {bg.held=false; if(bg.front&&!bg.paused) bg.front.play().catch(()=>{})}
}
$('#bgpause').addEventListener('click',()=>bgSet(!bg.paused));
$('#bgnext').addEventListener('click',()=>{ if(bg.list.length) {bgNext(); if(bg.paused) bgSet(true)} });
document.addEventListener('visibilitychange',()=>bgHold(document.hidden));
function bgStart(list){
  bg.list=shuffle(list); if(!bg.list.length) return;
  bgLabel(); bgNext(true);
}

/* ---------- catalogue + strings ---------- */
const cache={};
async function getJSON(u){ if(cache[u]) return cache[u]; const r=await fetch(u); if(!r.ok) throw new Error(u+' '+r.status); return cache[u]=await r.json() }
function fillT(){ document.querySelectorAll('[data-t]').forEach(el=>{const v=TXT[el.dataset.t]; if(v!=null&&v!=='') el.textContent=v}) }
let G={cat:'all',shown:24}, BU={k:null,i:0,paused:false}, rendered=false;

/* ---------- gallery ---------- */
const PAGE=24;
function catList(){
  const cs=CAT.cats.filter(c=>CAT.films.some(f=>f.c===c.k)); // only categories that really have cards
  const bd=cs.filter(c=>c.k==='bd'), rest=cs.filter(c=>c.k!=='bd');
  return rest.concat(bd);
}
function renderChips(){
  const cnt=k=>k==='all'?CAT.films.length:CAT.films.filter(f=>f.c===k).length;
  const items=[{k:'all',l:tr('g.all'),n:cnt('all')}].concat(catList().map(c=>({k:c.k,l:tr(c.i)||c.k,n:cnt(c.k)})));
  $('#chips').innerHTML=items.map(c=>`<li><button class="chip" type="button" data-k="${esc(c.k)}" aria-pressed="${G.cat===c.k}">${esc(c.l)} <b>${c.n}</b></button></li>`).join('');
}
function renderGrid(){
  const fs=CAT.films.filter(f=>G.cat==='all'||f.c===G.cat), vis=fs.slice(0,G.shown);
  $('#vgrid').innerHTML=vis.map(f=>`<li><button class="vcard" type="button" data-id="${esc(f.id)}"><span class="im"><img loading="lazy" decoding="async" width="640" height="360" alt="" src="${esc(abs(f.p))}"><span class="pl" aria-hidden="true"></span><span class="du">${esc(f.du||'')}</span></span><span class="tx"><span class="ty">${esc(tr(f.ty))}</span><span class="t">${esc(tr(f.id+'.t')||f.id)}</span><span class="l">${esc(tr(f.id+'.l'))}</span></span></button></li>`).join('');
  const more=$('#gmore'); more.hidden=vis.length>=fs.length; more.querySelector('span').textContent=tr('g.more');
  $('#gcount').textContent=vis.length+' '+tr('g.of')+' '+fs.length;
}
function renderGallery(){ renderChips(); renderGrid() }
$('#chips').addEventListener('click',e=>{const b=e.target.closest('.chip'); if(!b) return; G.cat=b.dataset.k; G.shown=PAGE; renderGallery(); const nb=$(`.chip[data-k="${CSS.escape(G.cat)}"]`); nb&&nb.focus({preventScroll:true})});
$('#gmore').addEventListener('click',()=>{G.shown+=PAGE; const last=document.querySelectorAll('#vgrid .vcard').length; renderGrid(); const n=document.querySelectorAll('#vgrid .vcard')[last]; n&&n.focus({preventScroll:true})});
/* lightbox */
const lb=$('#lb'), lbv=$('#lbv'); let lbFrom=null;
function lbOpen(id,from){
  const f=CAT.films.find(x=>x.id===id); if(!f) return;
  lbFrom=from; $('#lbt').textContent=tr(id+'.t')||id; lbv.poster=abs(f.p); lbv.src=abs(f.s);
  lb.classList.add('open'); document.body.style.overflow='hidden'; lenis&&lenis.stop(); bgHold(true);
  lbv.play().catch(()=>{}); $('#lbx').focus();
}
function lbClose(){
  if(!lb.classList.contains('open')) return;
  lbv.pause(); lbv.removeAttribute('src'); lbv.load(); lb.classList.remove('open'); document.body.style.overflow='';
  lenis&&lenis.start(); bgHold(false); lbFrom&&lbFrom.focus({preventScroll:true});
}
$('#vgrid').addEventListener('click',e=>{const b=e.target.closest('.vcard'); if(b) lbOpen(b.dataset.id,b)});
$('#lbx').addEventListener('click',lbClose);
lb.addEventListener('click',e=>{if(e.target===lb) lbClose()});
document.addEventListener('keydown',e=>{
  if(!lb.classList.contains('open')) return;
  if(e.key==='Escape') lbClose();
  else if(e.key==='Tab'){const f=[$('#lbx'),lbv]; const i=f.indexOf(document.activeElement); e.preventDefault(); f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}
});

/* ---------- how it's made ---------- */
const vio=new IntersectionObserver(es=>es.forEach(en=>{const v=en.target; if(en.isIntersecting&&!reduced&&!saveData) v.play().catch(()=>{}); else v.pause()}),{threshold:.35});
function renderPairs(){
  $('#pairs').innerHTML=CAT.pairs.map(p=>`<li class="pair"><div class="pp"><figure><img loading="lazy" decoding="async" width="960" height="528" alt="" src="${esc(abs(p.img))}"><figcaption>${esc(tr('i2v.img'))}</figcaption></figure><span class="arr" aria-hidden="true"></span><figure><video muted loop playsinline preload="none" poster="${esc(abs(p.poster))}" data-src="${esc(abs(p.vid))}" aria-hidden="true"></video><figcaption>${esc(tr('i2v.vid'))}</figcaption></figure></div><div class="pc"><b>${esc(tr(p.t))}</b><p><small>${esc(tr('i2v.prompt'))}</small> ${esc(tr(p.p))}</p></div></li>`).join('');
  document.querySelectorAll('#pairs video').forEach(v=>{v.src=v.dataset.src; v.preload='metadata'; vio.observe(v)});
}
function curBuild(){return CAT.builds.find(b=>b.k===BU.k)||CAT.builds[0]}
function renderBuild(keep){
  const bs=CAT.builds; if(!BU.k||!bs.some(b=>b.k===BU.k)){BU.k=bs[0].k;BU.i=0}
  $('#btabs').innerHTML=bs.map(b=>`<button class="chip" role="tab" type="button" data-k="${esc(b.k)}" aria-selected="${b.k===BU.k}" aria-pressed="${b.k===BU.k}">${esc(tr(b.i))}</button>`).join('');
  const b=curBuild(); const st=b.stages;
  $('#bsteps').innerHTML=st.map((s,i)=>`<li><button type="button" data-i="${i}" ${i===BU.i?'aria-current="step"':''}><img loading="lazy" decoding="async" width="320" height="176" alt="" src="${esc(abs(s.th||s.kf))}"><span><i>${i+1}</i>${esc(tr(s.i))}</span></button></li>`).join('');
  if(!keep) showStage(BU.i,true); else {$('#blab').textContent=tr(st[BU.i].i)}
  $('#bpplab').textContent=tr(BU.paused?'bu.play':'bu.pause');
}
const bvid=$('#bvid'), bkf=$('#bkf');
function showStage(i,fresh){
  const b=curBuild(), st=b.stages; BU.i=(i+st.length)%st.length; const s=st[BU.i];
  bkf.style.opacity='.35'; bkf.onload=()=>{bkf.style.opacity=''}; bkf.src=abs(s.kf); $('#bnum').textContent=String(BU.i+1).padStart(2,'0')+' / '+String(st.length).padStart(2,'0'); $('#blab').textContent=tr(s.i);
  bvid.classList.remove('on'); bvid.src=abs(s.clip); bvid.load();
  document.querySelectorAll('#bsteps button').forEach((x,k)=>{if(k===BU.i) x.setAttribute('aria-current','step'); else x.removeAttribute('aria-current')});
  $('#bprog').style.transform='scaleX(0)';
  bvid.oncanplay=()=>{ if(!BU.paused&&BU.vis) bvid.play().catch(()=>{}); bvid.classList.add('on'); };
}
bvid.addEventListener('timeupdate',()=>{ if(bvid.duration) $('#bprog').style.transform=`scaleX(${bvid.currentTime/bvid.duration})` });
bvid.addEventListener('ended',()=>{ if(!BU.paused) showStage(BU.i+1) });
$('#btabs').addEventListener('click',e=>{const b=e.target.closest('.chip'); if(!b) return; BU.k=b.dataset.k; BU.i=0; renderBuild(); $(`#btabs .chip[data-k="${CSS.escape(BU.k)}"]`).focus({preventScroll:true})});
$('#bsteps').addEventListener('click',e=>{const b=e.target.closest('button'); if(b) showStage(+b.dataset.i)});
$('#bpp').addEventListener('click',()=>{BU.paused=!BU.paused; $('#bpplab').textContent=tr(BU.paused?'bu.play':'bu.pause'); $('#bpp svg').innerHTML=BU.paused?'<path d="M1 0l8 5-8 5z"/>':'<path d="M1 0h3v10H1zM6 0h3v10H6z"/>'; if(BU.paused) bvid.pause(); else bvid.play().catch(()=>{})});
BU.vis=false; BU.paused=reduced||saveData;
new IntersectionObserver(es=>{BU.vis=es[0].isIntersecting; if(!BU.vis) bvid.pause(); else if(!BU.paused) bvid.play().catch(()=>{})},{threshold:.3}).observe($('#bstage'));

/* ---------- packages (same hooks as the live configurator) + faq ---------- */
const TICK='<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7.5l3 3 7-7.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>';
function renderRanks(){
  $('#ranks').innerHTML=CAT.ranks.map(r=>`<article class="rk" data-pkg="${esc(r.pkg)}"><h3 class="rkn">${esc(r.rank.charAt(0)+r.rank.slice(1).toLowerCase())}</h3><p class="rks">${esc(tr(r.n))}</p><div class="amt" data-price-for="${esc(r.pkg)}"><span class="ph">…</span></div><ul>${r.l.map(k=>tr(k)?`<li>${TICK}<span>${esc(tr(k))}</span></li>`:'').join('')}</ul><a class="btn want" href="mailto:inf.unit@bigdogma.tech?subject=${encodeURIComponent(r.rank)}">${esc(tr('finale.cta')||'Order')}</a></article>`).join('');
}
function renderFaq(){
  let h=''; for(let i=1;i<=CAT.faq;i++){const q=tr('q'+i),a=tr('a'+i); if(q) h+=`<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`}
  $('#faqs').innerHTML=h;
}
function loadConfigurator(){
  if(document.getElementById('bd-cfg')) return;
  const l=document.createElement('link'); l.rel='stylesheet'; l.href=abs('/api/offer/static/configurator.css?v=4'); document.head.appendChild(l);
  const s=document.createElement('script'); s.id='bd-cfg'; s.src=abs('/api/offer/static/configurator.js?v=4'); s.defer=true;
  s.setAttribute('data-api',abs('/api/offer')); s.setAttribute('data-site','1'); document.body.appendChild(s);
}

/* ---------- language: merge the per-language JSON and re-render ---------- */
let cfgWanted=false;
async function refresh(l){
  try{
    const [c,t]=await Promise.all([CAT?Promise.resolve(CAT):getJSON(rel('data/catalog.json')), getJSON(rel('data/i18n_'+l+'.json'))]);
    if(l!==lang) return;
    CAT=c; TXT=t;
  }catch(e){ console.warn('v5 data',e); if(!CAT) return }
  fillT(); bgLabel();
  document.querySelectorAll('[data-i]').forEach(el=>{const v=DICT[lang][el.dataset.i]; if(v!=null) el.textContent=v});
  renderGallery(); renderPairs(); renderBuild(rendered); renderFaq();
  if(!rendered){ renderRanks(); rendered=true; loadConfigurator(); if(!bg.list.length) bgStart(CAT.playlist) }
  else { // ranks keep the configurator's own name/price text; only the section copy changes
    document.querySelectorAll('#ranks .rk').forEach((a,i)=>{ const r=CAT.ranks[i]; a.querySelector('h3').textContent=r.rank.charAt(0)+r.rank.slice(1).toLowerCase(); const w=a.querySelector('.want'); if(w) w.textContent=tr('finale.cta')||w.textContent });
    if(window.BDOffer&&window.BDOffer.refresh) try{window.BDOffer.refresh()}catch(e){}
  }
}
window.addEventListener('bd-lang',e=>{refresh(e.detail)});
refresh(lang);
