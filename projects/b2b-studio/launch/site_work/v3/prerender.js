#!/usr/bin/env node
/* v3 pre-render: writes the films, prices, FAQ and contact block into the HTML, so search engines and readers without
   script get the content. Run it after every content change on the classic page (new films, prices, FAQ).

     python3 v3/dev_server.py &          # local preview server, port 8733
     node v3/prerender.js                # reads the content page through that server

   In:   v3.html (the boxes between <!--pre:ID--> markers are refilled; the rest is left as written)
   Out:  v3.html              preview: noindex, reads its content from index.html
         v3/dist/index.html   go-live candidate: indexable, SEO head copied from the classic page, reads classic.html
   The page still redraws these boxes from the live content page on load (v3/home.js), so the pre-render can lag
   behind without visitors seeing old films or prices. It changes nothing on the server. */
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..'), TPL = path.join(ROOT, 'v3.html'), DIST = path.join(__dirname, 'dist');
const BASE = process.env.BD3_BASE || 'http://localhost:8733';
const IDS = ['bar', 'foot', 'fchips', 'grid', 'cchips', 'cgrid', 'stabs', 'spanel', 'pairs', 'btabs', 'bview', 'ranks', 'faqs', 'ways', 'qfw'];
const LIVE_HOME = './', LIVE_CONTENT = 'classic.html';

const between = (s, id, v) => {
  const a = `<!--pre:${id}-->`, b = `<!--/pre:${id}-->`, i = s.indexOf(a), j = s.indexOf(b);
  if (i < 0 || j < 0) throw new Error('marker missing: ' + id);
  return s.slice(0, i + a.length) + v + s.slice(j);
};
const seo = (s, v) => { const a = '<!--seo-->', b = '<!--/seo-->', i = s.indexOf(a), j = s.indexOf(b); if (i < 0 || j < 0) throw new Error('seo marker missing'); return s.slice(0, i + a.length) + v + s.slice(j); };

(async () => {
  let tpl = fs.readFileSync(TPL, 'utf8');
  const src = (tpl.match(/<meta name="bd3-content" content="([^"]+)"/) || [])[1] || 'index.html';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, locale: 'mk-MK' });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  // prices depend on the visitor's market, so they are never baked in: the cards go out with the same placeholder as the classic page
  await page.route('**/configurator.js*', r => r.abort());
  await page.route('**/title3d.min.js*', r => r.abort());   // 3D titles draw at run time; keep the saved page free of the canvas and the split subtitle
  await page.goto(`${BASE}/v3.html?noboot&lang=mk`, { waitUntil: 'load' });
  await page.waitForSelector('#grid .unit', { timeout: 30000 });
  await page.waitForSelector('#ranks article', { timeout: 30000 });
  const out = await page.evaluate(ids => {
    const r = {};
    ids.forEach(id => {
      const e = document.getElementById(id); if (!e) return; const c = e.cloneNode(true);
      c.querySelectorAll('video').forEach(v => { v.removeAttribute('src'); v.removeAttribute('autoplay'); v.setAttribute('preload', 'none'); v.innerHTML = ''; });
      c.querySelectorAll('[style]').forEach(x => { if (!/--/.test(x.getAttribute('style'))) x.removeAttribute('style'); });
      c.querySelectorAll('.in,.on,.live').forEach(x => x.classList.remove('in', 'on', 'live'));
      c.querySelectorAll('script,link,canvas').forEach(x => x.remove());
      c.querySelectorAll('[aria-expanded="true"]').forEach(x => x.setAttribute('aria-expanded', 'false'));
      c.querySelectorAll('img').forEach(i => { i.setAttribute('loading', 'lazy'); i.setAttribute('decoding', 'async'); });
      r[id] = c.innerHTML;
    });
    return r;
  }, IDS);
  // SEO head of the classic page, for the go-live file
  const html = await (await page.request.get(`${BASE}/${src}`)).text();
  await browser.close();
  if (errs.length) throw new Error('page errors: ' + errs.join(' | '));
  const head = html.slice(0, html.indexOf('</head>'));
  const keep = [];
  const re = /<meta\s+(?:name="(?:twitter:[^"]+|author|keywords|google-site-verification)"|property="og:[^"]+")[^>]*>|<link\s+rel="(?:canonical|alternate)"[^>]*>|<script type="application\/ld\+json">[\s\S]*?<\/script>/g;
  // robots is set here, never copied: the classic page is noindex since the go-live
  keep.push('<meta name="robots" content="index,follow,max-image-preview:large">');
  let m; while ((m = re.exec(head))) keep.push(m[0]);
  if (!keep.some(k => /rel="canonical"/.test(k))) keep.push('<link rel="canonical" href="https://bigdogma.tech/">');

  let n = 0; IDS.forEach(id => { if (out[id] == null) throw new Error('box not rendered: ' + id); tpl = between(tpl, id, out[id]); n += out[id].length; });
  const preview = seo(tpl, '<meta name="robots" content="noindex,nofollow">');
  fs.writeFileSync(TPL, preview);
  let live = seo(tpl, '\n' + keep.join('\n') + '\n')
    .replace(/<meta name="bd3-home" content="[^"]*">/, `<meta name="bd3-home" content="${LIVE_HOME}">`)
    .replace(/<meta name="bd3-content" content="[^"]*">/, `<meta name="bd3-content" content="${LIVE_CONTENT}">`)
    .replace(/<!-- v3 "command deck" preview[^>]*-->\n?/, '');
  fs.mkdirSync(DIST, { recursive: true }); fs.writeFileSync(path.join(DIST, 'index.html'), live);
  const films = (out.grid.match(/class="unit"/g) || []).length + (out.cgrid.match(/class="unit"/g) || []).length;
  console.log(`pre-rendered ${IDS.length} boxes, ${Math.round(n / 1024)} KB, ${films} film cards, ${(out.ranks.match(/<article/g) || []).length} price cards, ${(out.faqs.match(/<details/g) || []).length} FAQ items, ${keep.length} SEO tags`);
})().catch(e => { console.error(e.message || e); process.exit(1); });
