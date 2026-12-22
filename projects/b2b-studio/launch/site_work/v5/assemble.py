import re, pathlib
h = pathlib.Path(__file__).parent
s = (h / 'index_v4_base.html').read_text(encoding='utf-8')

def cut(a, b, new='', incl_b=False):
    global s
    i = s.index(a); j = s.index(b, i) + (len(b) if incl_b else 0)
    s = s[:i] + new + s[j:]

# ---------- head ----------
s = s.replace('Big Dogma makes 20–30 second films with no camera, no crew and no location. Scroll to play one.','Big Dogma makes 20–30 second films with no camera, no crew and no location. Browse every film, see how it is made, and order a pilot.')
s = re.sub(r'<link rel="preload" href="frames/d/f001.webp"[^\n]*\n', '', s)

# ---------- CSS: replace the film block with hero + background player ----------
CSS_NEW = r'''/* ---------- background film player: every clip, shuffled, independent of the scroll ---------- */
#bg{position:fixed;inset:0;z-index:0;background:var(--ground) url(/media/hero.jpg) center/cover no-repeat;overflow:hidden}
#bg video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1.1s ease}
#bg video.on{opacity:1}
#bg::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgb(8 9 11 / .9) 0%,rgb(8 9 11 / .35) 45%,rgb(8 9 11 / .5) 100%)}
main,footer{position:relative;z-index:1}
.stage{position:relative}
.pin{position:sticky;top:0;height:100svh;overflow:clip}
.reelpin,.routepin{background:rgb(8 9 11 / .9)}
.sec,.close{background:rgb(8 9 11 / .86)}
.sec.clear{background:rgb(8 9 11 / .72)}

/* hero */
.hero{min-height:100svh;display:flex;flex-direction:column;justify-content:flex-end;padding:0 clamp(1.1rem,6vw,5.5rem) clamp(2.2rem,9svh,6rem)}
h1,h2,h3{font-weight:600;line-height:1;letter-spacing:-.035em;margin:0}
h1{font-size:clamp(2.5rem,8vw,6.5rem);max-width:12ch;line-height:.95;letter-spacing:-.04em;text-shadow:0 2px 30px rgb(0 0 0 / .45)}
h2{font-size:clamp(2rem,5vw,4rem);max-width:16ch}
.serif{font-family:var(--font-serif);font-style:italic;font-weight:400;letter-spacing:-.01em}
h1 .serif{font-size:1.06em}
.lede{font-size:clamp(1rem,1.5vw,1.2rem);color:rgb(236 233 226 / .8);max-width:46ch;margin:1.25rem 0 0}
.hero__cta{display:flex;flex-wrap:wrap;gap:.8rem;margin-top:1.8rem}
.hero__bar{display:flex;flex-wrap:wrap;align-items:center;gap:1rem 1.6rem;margin-top:2.4rem;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.hero__bar .now b{font-weight:400;color:var(--text);font-variant-numeric:tabular-nums}
.pbtn{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;gap:.5rem;padding:.4rem .8rem;border:1px solid var(--line);border-radius:999px;color:var(--text);background:rgb(8 9 11 / .55)}
.pbtn:hover{border-color:rgb(255 255 255 / .35)}
.pbtn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.pbtn svg{width:.8rem;height:.8rem;fill:currentColor}
.scrollcue{display:flex;align-items:center;gap:.8rem}
.scrollcue i{display:block;width:3rem;height:1px;background:var(--dim);transform-origin:left;animation:cue 2.4s var(--ease-out) infinite}
@keyframes cue{0%{transform:scaleX(0)}60%{transform:scaleX(1)}100%{transform:scaleX(1);opacity:0}}
'''
cut('/* film */', '/* ordinary sections */', CSS_NEW + '\n')
s = s.replace('.scrollcue i{animation:none}', '.scrollcue i{animation:none}\n  #bg video{transition:none}')

CSS_MORE = r'''
/* ---------- gallery ---------- */
.sh-row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:1.5rem 3rem;margin-bottom:2.2rem}
.sh-row p{color:var(--dim);max-width:46ch;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 2rem;padding:0;list-style:none}
.chip{all:unset;box-sizing:border-box;cursor:pointer;font-size:.82rem;padding:.4rem .85rem;border:1px solid var(--line);border-radius:999px;color:var(--dim);display:inline-flex;gap:.45rem;align-items:center;transition:color .2s,border-color .2s,background .2s}
.chip b{font-weight:400;font-family:var(--font-mono);font-size:.7rem;opacity:.7}
.chip:hover{color:var(--text);border-color:rgb(255 255 255 / .3)}
.chip[aria-pressed="true"]{background:var(--text);color:var(--ground);border-color:var(--text)}
.chip:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.vgrid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17.5rem),1fr));gap:1.4rem}
.vcard{all:unset;box-sizing:border-box;display:block;cursor:pointer;width:100%}
.vcard:focus-visible{outline:2px solid var(--accent);outline-offset:4px;border-radius:6px}
.vcard .im{position:relative;display:block;aspect-ratio:16/9;overflow:hidden;border-radius:6px;background:var(--raise)}
.vcard img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .6s var(--ease-out)}
.vcard:hover img{transform:scale(1.04)}
.vcard .du{position:absolute;right:.5rem;bottom:.5rem;font-family:var(--font-mono);font-size:.7rem;padding:.15rem .45rem;border-radius:4px;background:rgb(8 9 11 / .75)}
.vcard .pl{position:absolute;left:.7rem;bottom:.7rem;width:2.2rem;height:2.2rem;border-radius:50%;background:var(--accent);display:grid;place-items:center}
.vcard .pl::after{content:"";border-left:.7rem solid #16110a;border-top:.45rem solid transparent;border-bottom:.45rem solid transparent;margin-left:.15rem}
.vcard .tx{display:block;margin-top:.8rem}
.vcard .ty{display:block;font-family:var(--font-mono);font-size:.68rem;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);margin-bottom:.25rem}
.vcard .t{display:block;font-weight:600;letter-spacing:-.015em;line-height:1.25}
.vcard .l{display:block;color:var(--dim);font-size:.9rem;margin-top:.2rem}
.moreRow{margin-top:2.2rem;display:flex;align-items:center;gap:1.2rem;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.12em;color:var(--dim);text-transform:uppercase}
.lb{position:fixed;inset:0;z-index:80;background:rgb(4 5 6 / .94);display:none;align-items:center;justify-content:center;padding:clamp(.8rem,3vw,2.5rem);flex-direction:column;gap:1rem}
.lb.open{display:flex}
.lb video{max-width:100%;max-height:78svh;border-radius:6px;background:#000}
.lb h3{font-size:clamp(1.1rem,2vw,1.5rem);text-align:center;max-width:40ch}
.lb .x{position:absolute;top:1rem;right:1rem}

/* ---------- how it's made ---------- */
.how h3.sub{font-size:clamp(1.4rem,2.6vw,2rem);margin:0 0 .8rem}
.how .lead{color:var(--dim);max-width:60ch;margin:0 0 2.2rem}
.pairs{list-style:none;margin:0 0 clamp(4rem,8vw,7rem);padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,26rem),1fr));gap:2.2rem 2rem}
.pair .pp{display:grid;grid-template-columns:1fr auto 1fr;gap:.7rem;align-items:center}
.pair figure{margin:0;position:relative;aspect-ratio:960/528;border-radius:6px;overflow:hidden;background:var(--raise)}
.pair figure img,.pair figure video{width:100%;height:100%;object-fit:cover;display:block}
.pair figcaption{position:absolute;left:.5rem;top:.5rem;font-family:var(--font-mono);font-size:.62rem;letter-spacing:.12em;text-transform:uppercase;padding:.15rem .4rem;border-radius:3px;background:rgb(8 9 11 / .75)}
.pair .arr{width:1.4rem;height:1px;background:var(--accent);position:relative}
.pair .arr::after{content:"";position:absolute;right:0;top:-4px;border-left:7px solid var(--accent);border-top:4px solid transparent;border-bottom:4px solid transparent}
.pair .pc{margin-top:.9rem}.pair .pc b{display:block;font-weight:600;letter-spacing:-.015em}
.pair .pc small{font-family:var(--font-mono);font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;color:var(--accent)}
.pair .pc p{margin:.25rem 0 0;color:var(--dim);font-size:.92rem}
.btabs{display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 1.4rem}
.bstage{position:relative;aspect-ratio:960/528;max-height:70svh;width:100%;border-radius:8px;overflow:hidden;background:var(--raise)}
.bstage img,.bstage video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.bstage video{opacity:0;transition:opacity .5s}.bstage video.on{opacity:1}
.bstage .bn{position:absolute;left:1rem;top:1rem;font-family:var(--font-mono);font-size:.75rem;letter-spacing:.12em;padding:.2rem .5rem;border-radius:4px;background:rgb(8 9 11 / .75)}
.bstage .bl{position:absolute;left:1rem;bottom:1rem;font-weight:600;font-size:clamp(1rem,2vw,1.4rem);text-shadow:0 1px 12px #000}
.bstage .bp{position:absolute;right:1rem;bottom:1rem}
.bprog{position:absolute;left:0;right:0;bottom:0;height:3px;background:rgb(255 255 255 / .12)}
.bprog i{display:block;height:100%;background:var(--accent);transform-origin:left;transform:scaleX(0)}
.bsteps{list-style:none;margin:1rem 0 0;padding:0;display:grid;grid-auto-flow:column;grid-auto-columns:minmax(7.5rem,1fr);gap:.6rem;overflow-x:auto;padding-bottom:.4rem;scrollbar-width:thin}
.bsteps button{all:unset;box-sizing:border-box;cursor:pointer;display:block;width:100%;opacity:.6;transition:opacity .2s}
.bsteps button:hover,.bsteps button[aria-current="step"]{opacity:1}
.bsteps button:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}
.bsteps img{width:100%;height:auto;aspect-ratio:320/176;object-fit:cover;border-radius:4px;display:block;border:1px solid transparent}
.bsteps button[aria-current="step"] img{border-color:var(--accent)}
.bsteps span{display:block;font-size:.78rem;margin-top:.35rem;color:var(--dim)}
.bsteps i{font-style:normal;font-family:var(--font-mono);color:var(--accent);margin-right:.3rem}

/* ---------- packages (same hooks the live offer configurator uses) ---------- */
.mkt{color:var(--dim);margin:1.6rem 0 1.6rem;font-family:var(--font-mono);font-size:.78rem;letter-spacing:.1em;text-transform:uppercase}
.ranks,#pricing{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr));gap:1.2rem}
.rk{border:1px solid var(--line);border-radius:10px;padding:1.5rem 1.4rem;display:flex;flex-direction:column;background:rgb(16 18 22 / .72)}
.rk h3.rkn{font-family:var(--font-serif);font-style:italic;font-weight:400;font-size:2rem;letter-spacing:-.01em}
.rk .rks{color:var(--dim);margin:.25rem 0 1rem}
.rk .amt{font-size:1.5rem;font-weight:600;letter-spacing:-.02em;min-height:2.2rem;margin-bottom:1rem}
.rk .amt .ph{font-size:.8rem;font-weight:400;color:var(--dim)}
.rk ul{list-style:none;margin:0 0 1.4rem;padding:0;display:grid;gap:.5rem;font-size:.92rem;color:rgb(236 233 226 / .85)}
.rk li{display:flex;gap:.55rem}.rk li svg{flex:none;margin-top:.2rem;color:var(--accent)}
.rk .btn{margin-top:auto;justify-content:center}
.terms{color:var(--dim);font-size:.82rem;max-width:90ch;margin:1.4rem 0 0}
.faq{max-width:56rem}
.faq details{border-bottom:1px solid var(--line);padding:1.1rem 0}
.faq summary{cursor:pointer;list-style:none;font-weight:600;font-size:1.1rem;letter-spacing:-.015em;display:flex;justify-content:space-between;gap:1rem}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";font-family:var(--font-mono);color:var(--accent)}
.faq details[open] summary::after{content:"–"}
.faq summary:focus-visible{outline:2px solid var(--accent);outline-offset:4px}
.faq p{color:var(--dim);margin:.7rem 0 0;max-width:62ch}
.ai-note{color:var(--dim);font-size:.82rem;margin:2.4rem 0 0}
'''
s = s.replace('/* reveals: hidden only once JS is running */', CSS_MORE + '\n/* reveals: hidden only once JS is running */')

# ---------- nav ----------
cut('<nav class="links" aria-label="Sections">', '</nav>', '''<nav class="links" aria-label="Sections">
    <a href="#films" data-t="nav.work">Films</a>
    <a href="#how" data-t="nav.how">How it’s made</a>
    <a href="#packages" data-t="nav.price">Prices</a>
    <a href="#faq" data-t="nav.faq">FAQ</a>
  ''', incl_b=False)
s = s.replace('<a class="mark" href="#film"', '<a class="mark" href="#top"')
s = s.replace('<a class="skip" href="#deliver" data-i="skip">Skip the film</a>', '<a class="skip" href="#deliver" data-i="skip">Skip the film</a>')

# ---------- HTML: hero replaces the pinned film ----------
HERO = '''<div id="bg" aria-hidden="true"><video id="bgA" muted playsinline preload="auto"></video><video id="bgB" muted playsinline preload="auto"></video></div>
<main id="top">
<!-- ============ hero: all the studio's light clips, shuffled, playing behind the page ============ -->
<section class="hero" id="hero" aria-labelledby="h1">
  <h1 id="h1"><span data-i="h1a">Every frame is</span> <span class="serif" data-i="h1b">generated.</span></h1>
  <p class="lede" data-i="lede">None of these clips was filmed.</p>
  <div class="hero__cta">
    <a class="btn" href="#packages" data-i="finale.cta">Order a pilot film</a>
    <a class="btn ghost" href="#films" data-i="hero.films">Watch all films</a>
  </div>
  <div class="hero__bar">
    <span class="now"><span data-i="bg.now">Now playing</span> <b id="bgcount">01 / 124</b></span>
    <button class="pbtn" id="bgpause" type="button" aria-pressed="false"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 0h3v10H1zM6 0h3v10H6z"/></svg><span data-i="bg.pause">Pause background films</span></button>
    <button class="pbtn" id="bgnext" type="button"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M0 0l6 5-6 5zM7 0h2v10H7z"/></svg><span data-i="bg.next">Next film</span></button>
    <span class="scrollcue" aria-hidden="true"><i></i><span data-i="cue">Scroll</span></span>
  </div>
</section>
'''
cut('<main id="top">', '<!-- ============ what you get ============ -->', HERO + '\n')

# deliver copy tweak: no longer "the film you just scrolled through"
s = s.replace('class="sec" id="deliver"', 'class="sec clear" id="deliver"')

NEW_SECTIONS = '''
<!-- ============ film gallery ============ -->
<section class="sec" id="films" aria-labelledby="films-h">
  <div class="sh-row">
    <div>
      <p class="eyebrow rv" data-t="work.e">Demo films</p>
      <h2 id="films-h" class="rv" style="--d:1" data-t="work.h">A film for every sector</h2>
    </div>
    <p class="rv" data-t="work.p"></p>
  </div>
  <ul class="chips" id="chips" aria-label="Sectors"></ul>
  <ul class="vgrid" id="vgrid"></ul>
  <div class="moreRow"><button class="chip" id="gmore" type="button" hidden><span data-i="g.more">Show more</span></button><span id="gcount"></span></div>
  <p class="ai-note" data-t="ai.note">AI-generated video.</p>
</section>

<!-- ============ how it is made ============ -->
<section class="sec clear how" id="how" aria-labelledby="how-h">
  <p class="eyebrow rv" data-i="hm.eye">How it’s made</p>
  <h2 id="how-h" class="rv" style="--d:1"><span data-i="hm.h1">Made,</span> <span class="serif" data-i="hm.h2">not filmed.</span></h2>
  <div style="height:clamp(2.5rem,5vw,4rem)"></div>
  <h3 class="sub" data-t="i2v.h">From one image to living video</h3>
  <p class="lead" data-t="i2v.p"></p>
  <ul class="pairs" id="pairs"></ul>
  <h3 class="sub" data-t="bu.h">Stage by stage, from zero to the keys</h3>
  <p class="lead" data-t="bu.p"></p>
  <div class="btabs" id="btabs" role="tablist"></div>
  <div class="bstage" id="bstage"><img id="bkf" alt="" width="960" height="528" decoding="async"><video id="bvid" muted playsinline preload="none" aria-hidden="true"></video>
    <span class="bn" id="bnum" aria-hidden="true"></span><span class="bl" id="blab" aria-live="polite"></span>
    <button class="pbtn bp" id="bpp" type="button"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 0h3v10H1zM6 0h3v10H6z"/></svg><span id="bpplab"></span></button>
    <div class="bprog" aria-hidden="true"><i id="bprog"></i></div></div>
  <ol class="bsteps" id="bsteps"></ol>
  <p class="ai-note" data-t="ai.note">AI-generated video.</p>
</section>

'''
s = s.replace('<!-- ============ sector reel ============ -->', NEW_SECTIONS + '<!-- ============ sector reel ============ -->')

# packages + faq
cut('<!-- ============ packages ============ -->', '</main>', '''<!-- ============ packages (rank cards use the same hooks as the live offer configurator) ============ -->
<section class="sec" id="packages" aria-labelledby="pk-h">
  <p class="eyebrow rv" data-t="price.e">Prices</p>
  <h2 id="pk-h" class="rv" style="--d:1" data-t="price.h">Clear packages, no surprises</h2>
  <p class="lede rv" data-t="price.p"></p>
  <p class="mkt rv" data-bd-market><span data-t="rk.market">Prices for your market, in euros</span></p>
  <div class="ranks" id="pricing"><div class="ranks" id="ranks" style="display:contents"></div></div>
  <p class="terms" data-t="rk.std"></p>
  <p class="terms" data-t="price.terms"></p>
</section>

<!-- ============ faq ============ -->
<section class="sec clear" id="faq" aria-labelledby="faq-h">
  <p class="eyebrow rv" data-t="faq.e">Questions</p>
  <h2 id="faq-h" class="rv" style="--d:1" data-t="faq.h">Frequently asked questions</h2>
  <div class="faq" id="faqs" style="margin-top:2.4rem"></div>
  <p class="lede" style="margin-top:2rem"><span data-i="faq.cta">Still have a question?</span> <a class="mail" href="mailto:inf.unit@bigdogma.tech" style="font-size:1rem">inf.unit@bigdogma.tech</a></p>
</section>
''')
s = s.replace('</main>', '</main>\n<div class="lb" id="lb" role="dialog" aria-modal="true" aria-labelledby="lbt"><button class="pbtn x" id="lbx" type="button"><span data-i="g.close">Close</span></button><video id="lbv" controls playsinline preload="none"></video><h3 id="lbt"></h3></div>', 1)

# ---------- scripts ----------
s = s.replace('<script src="i18n4.js?v=20261221b"></script>', '<script src="i18n4.js?v=20261221b"></script>\n<script src="i18n5.js?v=20261222a"></script>')
cut('const SHOTS={', 'const STEPS={', '')
s = s.replace("Object.assign(DICT,BD4.DICT); Object.assign(SHOTS,BD4.SHOTS); Object.assign(SHOT_SUB,BD4.SHOT_SUB); Object.assign(STEPS,BD4.STEPS);",
              "Object.assign(DICT,BD4.DICT); Object.assign(STEPS,BD4.STEPS); for(const l in BD5) Object.assign(DICT[l],BD5[l]);")
cut('/* ================= film ================= */', '/* ================= reel ================= */', '/*__BG_AND_SECTIONS__*/\n')
s = s.replace("  shotIdx=-1; stepIdx=-1; // force caption refresh\n}\nlet shotIdx=-1, stepIdx=-1;", "  stepIdx=-1; // force caption refresh\n  window.dispatchEvent(new CustomEvent('bd-lang',{detail:l}));\n}\nlet stepIdx=-1;")
# .want must not trigger the smooth-scroll handler
s = s.replace("const a=e.target.closest('a[href^=\"#\"]'); if(!a) return;", "const a=e.target.closest('a[href^=\"#\"]:not(.want)'); if(!a||a.getAttribute('href')==='#') return;")
s = s.replace('<a class="btn sm" href="#contact" data-i="nav.cta">','<a class="btn sm" href="#packages" data-i="nav.cta">')
s = s.replace('/*__BG_AND_SECTIONS__*/', (h / 'app5.js').read_text(encoding='utf-8'))
(h / 'index.html').write_text(s, encoding='utf-8')
print('index.html', len(s))
