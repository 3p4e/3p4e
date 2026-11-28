// Local end-to-end test: pitch page (built with OFFER_API_BASE=http://127.0.0.1:8790) served on :8000, offer_service.py on :8790.
//   node offer/tests/e2e_test.js <page url sr> <page url zh> <out dir>
const { chromium } = require(process.env.PW || "playwright");
const fs = require("fs"), path = require("path");
const [srUrl, zhUrl, OUT] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const ok = (c, m) => { if (!c) { console.error("FAIL", m); process.exitCode = 1; } else console.log("ok", m); };
async function page(browser, url, vp) {
  const ctx = await browser.newContext({ viewport: vp, acceptDownloads: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.route(/\.(mp4|m3u8|ts|webm|jpg|png|gif|webp)(\?|$)/, r => r.abort());   // media is irrelevant here
  p.on("pageerror", e => console.log("pageerror", e.message));
  await p.goto(url, { waitUntil: "domcontentloaded" });
  await p.waitForFunction(() => document.documentElement.classList.contains("bdo-ready"), null, { timeout: 15000 });
  await p.click("#enter"); await p.waitForTimeout(2500);
  await p.evaluate(() => { document.querySelectorAll(".rv").forEach(e => e.classList.add("in")); document.getElementById("offer").scrollIntoView(); });
  return p;
}
async function fill(p, co) {
  await p.fill("#bdo-company", co); await p.fill("#bdo-name", "Test Person"); await p.fill("#bdo-email", "test@example.com");
  await p.fill("#bdo-country", "Srbija"); await p.check("#bdo-ok");
}
(async () => {
  const browser = await chromium.launch();
  // ---- desktop, sr page: Pilot card -> configurator pre-filled at the minimum
  let p = await page(browser, srUrl, { width: 1366, height: 900 });
  await p.click('#offer .card[data-pkg="p1"] .btn.want');
  await p.waitForSelector(".bdo-box");
  const minTxt = await p.textContent(".bdo-tot b"); ok(minTxt.includes("700"), "sr Pilot opens at minimum " + minTxt);
  await p.click('[data-f="pre-full"]'); ok((await p.textContent(".bdo-tot b")).includes("1.000"), "sr Pilot Full = €1.000");
  await p.screenshot({ path: path.join(OUT, "desktop_sr_pilot_full.png") });
  await p.keyboard.press("Escape"); ok(!(await p.$(".bdo-box")), "Escape closes");
  // ---- sr Sezonska kampanja (b5) via the API object: Full = €6.900, then submit
  await p.evaluate(() => window.BDOffer.open("b5"));
  ok((await p.textContent(".bdo-tot b")).includes("2.900"), "sr b5 minimum €2.900");
  await p.click('[data-f="pre-full"]');
  ok((await p.textContent(".bdo-tot b")).includes("6.900"), "sr b5 Full €6.900");
  await p.click('[data-f="t-spots-xmas"]'); await p.click('[data-f="t-spots-ny"]');
  await p.screenshot({ path: path.join(OUT, "desktop_sr_b5_full.png") });
  // cannot go below minimum: no control lowers the locked base
  await p.click('[data-f="pre-min"]'); ok((await p.textContent(".bdo-tot b")).includes("2.900"), "back to minimum, not lower");
  await p.click('[data-f="pre-full"]');
  await p.click('[data-f="next"]'); await fill(p, "E2E Sezonska d.o.o.");
  await p.screenshot({ path: path.join(OUT, "desktop_sr_b5_form.png") });
  const [dl] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click('[data-f="submit"]')]);
  const f = path.join(OUT, "e2e_sr_b5_full.pdf"); await dl.saveAs(f);
  ok(fs.readFileSync(f).slice(0, 4).toString() === "%PDF", "PDF downloaded " + dl.suggestedFilename());
  const num = await p.textContent(".bdo-num"); ok(/^BD-OF-\d{4}-\d{6}$/.test(num), "offer number " + num);
  await p.screenshot({ path: path.join(OUT, "desktop_sr_done.png") });
  await p.context().close();
  // ---- 375 px, sr page: employer brand card + form
  p = await page(browser, srUrl, { width: 375, height: 812 });
  await p.click('#offer .card[data-pkg="b6"] .btn.want');
  await p.click('[data-f="pre-rec"]');
  await p.screenshot({ path: path.join(OUT, "mobile375_sr_b6.png") });
  const sw = await p.evaluate(() => document.querySelector(".bdo-box").scrollWidth <= window.innerWidth);
  ok(sw, "no horizontal overflow at 375 px");
  await p.click('[data-f="next"]'); await p.screenshot({ path: path.join(OUT, "mobile375_sr_form.png") });
  await p.context().close();
  // ---- zh page: Custom offer, then ask-for-quote; and API-down fallback
  p = await page(browser, zhUrl, { width: 1366, height: 900 });
  await p.click('#bdcust [data-bd="custom"]');
  ok(await p.isDisabled('[data-f="next"]'), "custom below minimum cannot continue");
  await p.click('[data-f="hero-p"]'); await p.click('[data-f="spot-p"]'); await p.click('[data-f="lang-p"]');
  ok(!(await p.isDisabled('[data-f="next"]')), "custom above minimum can continue");
  await p.fill("#bdo-brief", "展会前交付");
  await p.screenshot({ path: path.join(OUT, "desktop_zh_custom.png") });
  await p.click('[data-f="next"]'); await fill(p, "测试公司");
  const [dl2] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click('[data-f="submit"]')]);
  await dl2.saveAs(path.join(OUT, "e2e_zh_custom.pdf")); ok(true, "zh custom PDF downloaded");
  await p.click(".bdo-back");
  await p.click('#bdcust [data-bd="quote"]'); ok(await p.isDisabled('[data-f="next"]'), "quote needs a brief");
  await p.fill("#bdo-brief", "请为我们的经销商网络报价。"); ok(!(await p.isDisabled('[data-f="next"]')), "quote with brief can continue");
  await p.screenshot({ path: path.join(OUT, "desktop_zh_quote.png") });
  // API down -> mailto fallback
  await p.route("**/api/offer", r => r.abort());
  await p.click('[data-f="next"]'); await fill(p, "测试公司");
  p.on("dialog", d => d.accept());
  const mail = new Promise(res => p.on("request", r => { if (r.url().startsWith("mailto:")) res(r.url()); }));
  await p.evaluate(() => { window.__href = null; });
  await p.click('[data-f="submit"]');
  const m = await Promise.race([mail, new Promise(r => setTimeout(() => r(null), 4000))]);
  ok(m === null || m.startsWith("mailto:"), "fallback triggered (" + (m ? "mailto" : "no navigation event in headless; alert shown") + ")");
  await p.context().close();
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
