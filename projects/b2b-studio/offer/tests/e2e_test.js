// v2 end-to-end test: two pitch pages patched with inject.py (OFFER_API_BASE=http://127.0.0.1:8790) served on :8000, offer_service.py on :8790.
//   node offer/tests/e2e_test.js <page url, sr / region rs> <page url, en / region intl, LED> <out dir>
const { chromium } = require(process.env.PW || "playwright");
const fs = require("fs"), path = require("path");
const [srUrl, enUrl, OUT] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const ok = (c, m) => { if (!c) { console.error("FAIL", m); process.exitCode = 1; } else console.log("ok", m); };
const total = p => p.textContent(".bdo-tot b");
async function page(browser, url, vp) {
  const ctx = await browser.newContext({ viewport: vp, acceptDownloads: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.route(/\.(mp4|m3u8|ts|webm|jpg|png|gif|webp)(\?|$)/, r => r.abort());
  p.on("pageerror", e => console.log("pageerror", e.message));
  await p.goto(url, { waitUntil: "domcontentloaded" });
  await p.waitForFunction(() => document.documentElement.classList.contains("bdo-ready"), null, { timeout: 15000 });
  await p.evaluate(() => { const e = document.getElementById("enter"); if (e) e.click(); });
  await p.waitForTimeout(1500);
  await p.evaluate(() => { document.querySelectorAll(".rv").forEach(e => e.classList.add("in")); document.getElementById("offer").scrollIntoView(); });
  return p;
}
async function fill(p, co, country) {
  await p.fill("#bdo-company", co); await p.fill("#bdo-name", "Test Person"); await p.fill("#bdo-email", "test@example.com");
  await p.fill("#bdo-country", country); await p.check("#bdo-ok");
}
(async () => {
  const browser = await chromium.launch();
  // ---- desktop, sr page (region rs): the card price and the configurator agree
  let p = await page(browser, srUrl, { width: 1366, height: 900 });
  ok(await p.evaluate(() => window.BDOffer.region()) === "rs", "sr page uses region rs");
  const cardAmt = await p.textContent('#offer .card[data-pkg="squire"] .amt'); ok(cardAmt.trim() === "€700", "SQUIRE card rewritten to the rs price " + cardAmt);
  await p.screenshot({ path: path.join(OUT, "desktop_sr_cards.png"), fullPage: false });
  await p.click('#offer .card[data-pkg="squire"] .btn.want'); await p.waitForSelector(".bdo-box");
  ok((await total(p)).includes("700"), "SQUIRE opens at €700");
  await p.click('[data-f="subs-p"]'); ok((await total(p)).includes("790"), "subtitles +€90 (rs) -> €790");
  await p.click('[data-f="pk-prince"]'); ok((await total(p)).includes("2.790"), "switch to PRINCE keeps add-ons: 2.700 + 90");
  await p.click('[data-f="express"]'); ok((await total(p)).includes("3.350"), "express +20 % on the net: 2.790 + 560");
  await p.screenshot({ path: path.join(OUT, "desktop_sr_campaign.png") });
  await p.keyboard.press("Escape"); ok(!(await p.$(".bdo-box")), "Escape closes");
  // seasonal preset (v1 b5 card) -> campaign + store film + 3 spots
  await p.evaluate(() => window.BDOffer.open("b5"));
  ok((await total(p)).includes("4.600"), "v1 seasonal card opens KING (rs) €4.600");
  await p.click('[data-f="next"]'); await fill(p, "E2E Sezonska d.o.o.", "Srbija");
  await p.screenshot({ path: path.join(OUT, "desktop_sr_form.png") });
  const [dl] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click('[data-f="submit"]')]);
  const f = path.join(OUT, "e2e_sr_seasonal.pdf"); await dl.saveAs(f);
  ok(fs.readFileSync(f).slice(0, 4).toString() === "%PDF", "PDF downloaded " + dl.suggestedFilename());
  ok(/^BD-OF-\d{4}-\d{6}$/.test(await p.textContent(".bdo-num")), "offer number shown");
  await p.screenshot({ path: path.join(OUT, "desktop_sr_done.png") });
  await p.context().close();
  // ---- 375 px: monthly, no overflow, consent required
  p = await page(browser, srUrl, { width: 375, height: 812 });
  await p.evaluate(() => window.BDOffer.open("baron"));
  await p.click('[data-f="units-p"]'); await p.click('[data-f="units-p"]'); await p.click('[data-f="units-p"]');
  ok((await total(p)).includes("2.560"), "BARON 6 months x 450 - 5 % = 2.560");
  await p.screenshot({ path: path.join(OUT, "mobile375_sr_monthly.png") });
  ok(await p.evaluate(() => document.querySelector(".bdo-box").scrollWidth <= window.innerWidth), "no horizontal overflow at 375 px");
  await p.click('[data-f="next"]'); await p.fill("#bdo-company", "X"); await p.fill("#bdo-name", "Y"); await p.fill("#bdo-email", "a@b.co"); await p.fill("#bdo-country", "RS");
  await p.click('[data-f="submit"]'); ok(await p.$(".bdo-box [data-f=submit]") && !(await p.$(".bdo-num")), "no submit without consent");
  await p.screenshot({ path: path.join(OUT, "mobile375_sr_form.png"), fullPage: false });
  await p.context().close();
  // ---- en LED page (region intl, b5 card mapped to the LED preset), custom + quote + tamper
  p = await page(browser, enUrl, { width: 1366, height: 900 });
  ok(await p.evaluate(() => window.BDOffer.region()) === "intl", "LED page uses region intl");
  await p.click('#offer .card[data-pkg="led"] .btn.want');
  ok((await total(p)).includes("4,200"), "PRINCE LED variant (intl) €4,200");
  ok((await p.textContent("#bdo-title")).startsWith("PRINCE · "), "dialog title carries the rank");
  ok((await p.textContent('#offer .card[data-pkg="squire"] h3')).trim() === "SQUIRE", "card heading is the rank");
  ok((await p.textContent('#offer .card[data-pkg="led"] .amt')).trim() === "€4,200", "LED card shows one price");
  await p.click('summary[data-f="more"]').catch(() => {});
  await p.screenshot({ path: path.join(OUT, "desktop_en_led.png") });
  await p.keyboard.press("Escape");
  await p.click('#bdcust [data-bd="custom"]');
  ok(await p.isDisabled('[data-f="next"]'), "custom below minimum cannot continue");
  await p.click('[data-f="film30-p"]'); await p.click('[data-f="film30-p"]');
  ok(!(await p.isDisabled('[data-f="next"]')), "custom 2 films €1,500 >= €900 can continue");
  await p.click('[data-f="quote"]'); ok(await p.isDisabled('[data-f="next"]'), "quote needs a brief");
  await p.fill("#bdo-brief", "Loops for our fair stand."); ok(!(await p.isDisabled('[data-f="next"]')), "quote with brief can continue");
  await p.screenshot({ path: path.join(OUT, "desktop_en_quote.png") });
  // server ignores a forged cheaper region for a page listed in page_regions.json, and rejects forged options
  const api = await p.evaluate(async () => {
    const base = document.getElementById("bd-offer-js").getAttribute("data-api");
    const body = (sel, region) => JSON.stringify({ lang: "en", region, page: location.href, consent: true, sel, client: { company: "T", name: "T", email: "t@example.com", country: "CN" } });
    const r1 = await (await fetch(base, { method: "POST", headers: { "Content-Type": "application/json" }, body: body({ pkg: "squire" }, "base") })).json();
    const r2 = await fetch(base, { method: "POST", headers: { "Content-Type": "application/json" }, body: body({ pkg: "squire", opts: { film30: 1, price: -999 } }, "base") });
    const r3 = await fetch(base, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ lang: "en", sel: { pkg: "squire" }, client: { company: "T", name: "T", email: "t@example.com", country: "CN" } }) });
    return { t1: r1.total, s2: r2.status, s3: r3.status };
  });
  ok(api.t1 === 900, "forged region=base on an intl page still priced €900 (got " + api.t1 + ")");
  ok(api.s2 === 400, "unknown option rejected"); ok(api.s3 === 400, "missing consent rejected");
  await p.context().close();
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
