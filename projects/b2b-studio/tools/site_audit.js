// Full audit of deployed pages (owner 2026-11-29). node site_audit.js <urls.txt> <out.json> [concurrency]
// Per page: HTTP status, failed requests (>=400), JS errors, horizontal overflow at 1280 and 375 px, broken images,
// leftover template text, the "studio has no city" rule, meta (title/description/lang/viewport/robots/canonical),
// a11y basics (img alt, unnamed buttons/links, duplicate ids), security headers, and every linked URL (checked afterwards).
const { chromium } = require('playwright'); const fs = require('fs');
const [list, outFile, conc] = process.argv.slice(2); const URLS = fs.readFileSync(list, 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
const CITY = /Скопје|Skopje|Скопље|Shkup|斯科普里/; const PH = /\{\{|\}\}|undefined|NaN|TODO|lorem ipsum|\[object Object\]|PITCH_PAGE|%s\b/i;
(async () => {
  const b = await chromium.launch(); const res = []; let i = 0;
  async function one(url) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } }); const p = await ctx.newPage();
    const r = { url, errs: [], bad: [], links: [] };
    p.on('pageerror', e => r.errs.push('pageerror: ' + e.message.slice(0, 200)));
    p.on('console', m => { if (m.type() === 'error') r.errs.push('console: ' + m.text().slice(0, 200)); });
    p.on('response', x => { if (x.status() >= 400 && !/favicon/.test(x.url())) r.bad.push(x.status() + ' ' + x.url()); });
    p.on('requestfailed', x => { const f = x.failure() && x.failure().errorText; if (f && !/ERR_ABORTED/.test(f)) r.bad.push('FAILED ' + f + ' ' + x.url()); });
    try {
      const resp = await p.goto(url, { waitUntil: 'load', timeout: 60000 }); r.status = resp.status(); const h = resp.headers();
      r.sec = ['strict-transport-security', 'x-content-type-options', 'x-frame-options', 'content-security-policy', 'referrer-policy'].filter(k => !h[k]);
      await p.waitForTimeout(2500);
      Object.assign(r, await p.evaluate(([CITYs, PHs]) => {
        const CITY = new RegExp(CITYs), PH = new RegExp(PHs, 'i'); const txt = document.body ? document.body.innerText : '';
        const meta = n => (document.querySelector(`meta[name="${n}"]`) || {}).content || null;
        const ids = {}; document.querySelectorAll('[id]').forEach(e => ids[e.id] = (ids[e.id] || 0) + 1);
        const vis = e => e.offsetParent !== null;
        const links = new Set(); document.querySelectorAll('a[href],img[src],video[src],video[poster],source[src],[data-src],[data-poster],link[rel=stylesheet],script[src]').forEach(e => {
          ['href', 'src', 'poster', 'data-src', 'data-poster'].forEach(a => { const v = e.getAttribute(a); if (v && !/^(#|mailto:|tel:|javascript:|data:)/.test(v)) try { links.add(new URL(v, location.href).href); } catch (x) {} }); });
        return {
          title: document.title, desc: meta('description'), robots: meta('robots'), lang: document.documentElement.lang, viewport: !!meta('viewport'),
          canonical: (document.querySelector('link[rel=canonical]') || {}).href || null,
          city: (txt.match(CITY) || document.documentElement.outerHTML.match(CITY) || [null])[0],
          placeholder: (txt.match(PH) || [null])[0],
          overflow1280: document.documentElement.scrollWidth - innerWidth,
          brokenImgs: [...document.images].filter(im => im.complete && im.naturalWidth === 0 && vis(im)).map(im => im.currentSrc || im.src).slice(0, 5),
          noAlt: [...document.images].filter(im => !im.hasAttribute('alt')).length,
          unnamed: [...document.querySelectorAll('button,a[href]')].filter(e => vis(e) && !(e.innerText.trim() || e.getAttribute('aria-label') || e.getAttribute('title') || e.querySelector('img[alt]:not([alt=""]),svg title'))).map(e => e.outerHTML.slice(0, 80)).slice(0, 4),
          dupIds: Object.keys(ids).filter(k => ids[k] > 1).slice(0, 5), h1: document.querySelectorAll('h1').length,
          cfgButtons: document.querySelectorAll('[data-bdo], .bdo-open, [data-offer]').length,
          links: [...links]
        };
      }, [CITY.source, PH.source]));
      await p.setViewportSize({ width: 375, height: 800 }); await p.waitForTimeout(800);
      r.overflow375 = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      r.wide375 = r.overflow375 > 0 ? await p.evaluate(() => [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > innerWidth + 1 && getComputedStyle(e).position !== 'fixed').slice(0, 4).map(e => e.tagName + '.' + (e.className && e.className.baseVal === undefined ? e.className : '')).join(' ')) : '';
    } catch (e) { r.fatal = String(e).slice(0, 200); }
    await ctx.close(); return r;
  }
  async function worker() { while (i < URLS.length) { const u = URLS[i++]; const r = await one(u); res.push(r); if (res.length % 20 === 0) console.error(res.length + '/' + URLS.length); } }
  await Promise.all(Array.from({ length: +(conc || 4) }, worker));
  fs.writeFileSync(outFile, JSON.stringify(res, null, 1)); await b.close(); console.error('done', res.length);
})();
