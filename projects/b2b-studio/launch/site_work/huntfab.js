/* Floating "Start Slop Hunt" button on the studio pages (owner, 5 Dec 2026: "the start slop hunt game button must be visible wherever the user
   has scrolled; it must float here all the time"). Bottom left (the chat button is bottom right), above the page content, hidden while a
   film is open in the lightbox or the mobile menu is open, and on the game page itself. Goes to slophunt.html?play=1: a logged-in visitor
   gets a random film at once, anyone else logs in first and comes back to the game. Language follows <html lang>. */
(function () {
  if (/slophunt\.html/.test(location.pathname)) return;
  var T = { en: ['Slop Hunt', 'Find the AI mistake · win up to 3 %'], mk: ['Slop Hunt', 'Најди ја АИ грешката · до 3 % попуст'],
    sr: ['Slop Hunt', 'Pronađi AI grešku · do 3 % popusta'], hr: ['Slop Hunt', 'Pronađi AI pogrešku · do 3 % popusta'],
    sl: ['Slop Hunt', 'Najdi napako AI · do 3 % popusta'], sq: ['Slop Hunt', 'Gjej gabimin AI · deri 3 % zbritje'],
    bg: ['Slop Hunt', 'Открий грешката на ИИ · до 3 % отстъпка'], zh: ['Slop Hunt', '找出 AI 瑕疵 · 最高 3 % 折扣'] };
  // owner 5 Dec: "way too big; much smaller, it can expand on mouse over": a 40 px round icon that slides open on hover / keyboard focus
  var css = '#bdfab{position:fixed;left:14px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:2147482990;display:flex;align-items:center;' +
    'height:40px;max-width:40px;overflow:hidden;white-space:nowrap;padding:0;border-radius:999px;background:linear-gradient(135deg,#f2c14e,#ff8a3d);' +
    'color:#141414;text-decoration:none;font:800 13px/1.1 Manrope,Inter,system-ui,sans-serif;box-shadow:0 6px 18px rgba(0,0,0,.45);' +
    'transition:max-width .35s cubic-bezier(.2,.8,.2,1),opacity .25s,transform .2s;animation:bdfabP 3s infinite}' +
    '#bdfab:hover,#bdfab:focus-visible{max-width:300px;animation:none}#bdfab:focus-visible{outline:2px solid #fff;outline-offset:3px}' +
    '#bdfab .ic{width:40px;height:40px;display:grid;place-items:center;flex:none}' +
    '#bdfab .ic i{width:16px;height:16px;border:2.5px solid #141414;border-radius:50%;position:relative}#bdfab .ic i:after{content:"";position:absolute;inset:3px;background:#d8322a;border-radius:50%}' +
    '#bdfab .lb{padding:0 16px 0 2px;opacity:0;transition:opacity .2s .08s}#bdfab:hover .lb,#bdfab:focus-visible .lb{opacity:1}' +
    '#bdfab small{display:block;font:600 11px/1.2 Manrope,Inter,system-ui,sans-serif;opacity:.8;margin-top:1px}' +
    '#bdfab.off{opacity:0;pointer-events:none;transform:translateY(10px)}' +
    '@keyframes bdfabP{0%,100%{box-shadow:0 6px 18px rgba(0,0,0,.45),0 0 0 0 rgba(242,193,78,.5)}60%{box-shadow:0 6px 18px rgba(0,0,0,.45),0 0 0 10px rgba(242,193,78,0)}}' +
    '@media(prefers-reduced-motion:reduce){#bdfab{animation:none;transition:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  // on the company pitch pages (pitch.bigdogma.tech) the game lives on the studio site
  var BASE = /(^|\.)bigdogma\.tech$/.test(location.hostname) && location.hostname !== 'bigdogma.tech' ? 'https://bigdogma.tech/' : '';
  var a = document.createElement('a'); a.id = 'bdfab'; a.href = BASE + 'slophunt.html?play=1';
  a.innerHTML = '<span class="ic" aria-hidden="true"><i></i></span><span class="lb"><b></b><small></small></span>'; a.title = 'Slop Hunt';
  function lang() { var l = (document.documentElement.lang || 'en').slice(0, 2); return T[l] ? l : 'en'; }
  function paint() { var l = lang(), x = T[l]; a.querySelector('b').textContent = x[0]; a.querySelector('small').textContent = x[1];
    a.setAttribute('aria-label', x[0] + ': ' + x[1]); a.href = BASE + 'slophunt.html?play=1&lang=' + l; }
  function vis() { var b = document.body; a.classList.toggle('off', b.classList.contains('lb-open') || b.classList.contains('menu-open') || !!document.querySelector('dialog[open]')); }
  function add() { document.body.appendChild(a); paint(); vis();
    new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    new MutationObserver(vis).observe(document.body, { attributes: true, attributeFilter: ['class'], subtree: false });
    document.addEventListener('close', vis, true); document.addEventListener('click', function () { setTimeout(vis, 50); }, true); }
  if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
})();
