// v4 end-to-end test: one item list per rank (package items preset), lower -> à la carte, raise -> extras, restore; EMPEROR; tamper.
//   node offer/tests/e2e_test.js <sr page (region rs)> <en LED page (region intl)> <out dir> [<public site page>]
// Pages are v3/v4 pitch pages whose data-api points at a local offer_service.py; the optional site page is the bigdogma.tech build.
const { chromium } = require(process.env.PW || "playwright");
const fs = require("fs"), path = require("path");
const [srUrl, enUrl, OUT, siteUrl] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
const ok = (c, m) => { if (!c) { console.error("FAIL", m); process.exitCode = 1; } else console.log("ok", m); };
const total = p => p.textContent(".bdo-tot b");
const qty = (p, k) => p.inputValue(`[data-f="${k}-n"]`);
async function page(browser, url, vp) {
  const ctx = await browser.newContext({ viewport: vp, acceptDownloads: true, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  await p.route(/\.(mp4|m3u8|ts|webm|jpg|png|gif|webp)(\?|$)/, r => r.abort());
  p.on("pageerror", e => console.log("pageerror", e.message));
  await p.goto(url, { waitUntil: "domcontentloaded" });
  await p.waitForFunction(() => document.documentElement.classList.contains("bdo-ready"), null, { timeout: 20000 });
  await p.evaluate(() => { const e = document.getElementById("enter"); if (e) e.click(); });
  await p.waitForTimeout(2500);
  return p;
}
async function fill(p, co, country) {
  await p.fill("#bdo-company", co); await p.fill("#bdo-name", "Test Person"); await p.fill("#bdo-email", "test@example.com");
  await p.fill("#bdo-country", country); await p.check("#bdo-ok");
}
async function shots(p, name) { await p.waitForTimeout(450); await p.screenshot({ path: path.join(OUT, name + ".png") }); }
(async () => {
  const browser = await chromium.launch();
  for (const [vp, tag] of [[{ width: 1366, height: 900 }, "desktop"], [{ width: 375, height: 812 }, "m375"]]) {
    const p = await page(browser, srUrl, vp);
    await p.evaluate(() => window.BDOffer.open("prince"));
    if (tag === "desktop") {
      ok(await qty(p, "hero45") === "1" && await qty(p, "spot15") === "3" && await qty(p, "clips5") === "2", "PRINCE items preset to their included quantity");
      ok((await total(p)).includes("2.700"), "PRINCE as package €2.700 (rs)");
    }
    await shots(p, `${tag}_prince_package`);
    await p.click('[data-f="spot15-p"]'); await p.click('[data-f="subs-p"]');
    if (tag === "desktop") ok((await total(p)).includes("3.190"), "raised: 2.700 + spot 400 + subtitles 90 = 3.190");
    await shots(p, `${tag}_prince_raised`);
    await p.click('[data-f="spot15-m"]'); await p.click('[data-f="spot15-m"]');      // 4 -> 2: below the package
    if (tag === "desktop") {
      ok(!!(await p.$(".bdo-notice")), "lowered: notice shown");
      ok((await total(p)).includes("2.720"), "lowered: à la carte 1.150 + 2×400 + 2×340 + 90 = 2.720");
    }
    await shots(p, `${tag}_prince_lowered`);
    await p.click('[data-f="restore"]');
    if (tag === "desktop") { ok(!(await p.$(".bdo-notice")) && (await total(p)).includes("2.790"), "restore: package again + subtitles = 2.790"); }
    await shots(p, `${tag}_prince_restored`);
    if (tag === "desktop") {
      ok(await p.evaluate(() => document.querySelector(".bdo-box").scrollWidth <= window.innerWidth), "no overflow desktop");
      // same selection priced by the server
      await p.click('[data-f="next"]'); await fill(p, "E2E Prince d.o.o.", "Srbija");
      const [dl] = await Promise.all([p.waitForEvent("download", { timeout: 20000 }), p.click('[data-f="submit"]')]);
      const f = path.join(OUT, "e2e_sr_prince_restored.pdf"); await dl.saveAs(f);
      ok(fs.readFileSync(f).slice(0, 4).toString() === "%PDF", "PDF downloaded " + dl.suggestedFilename());
    } else ok(await p.evaluate(() => document.querySelector(".bdo-box").scrollWidth <= window.innerWidth), "no horizontal overflow at 375 px");
    await p.context().close();
  }
  // EMPEROR (custom): everything at 0, minimum order, then above it
  for (const [vp, tag] of [[{ width: 1366, height: 900 }, "desktop"], [{ width: 375, height: 812 }, "m375"]]) {
    const p = await page(browser, enUrl, vp);
    await p.click('#bdcust [data-bd="custom"]');
    ok(await p.isDisabled('[data-f="next"]'), tag + " EMPEROR at 0 cannot continue (below the region minimum)");
    await p.click('[data-f="film30-p"]'); await p.click('[data-f="film30-p"]');
    ok(!(await p.isDisabled('[data-f="next"]')) && (await total(p)).includes("1,500"), tag + " EMPEROR 2 films €1,500 can continue");
    await shots(p, `${tag}_emperor`);
    await p.context().close();
  }
  // server agrees with the browser and rejects tampering
  {
    const p = await page(browser, enUrl, { width: 1366, height: 900 });
    const api = await p.evaluate(async () => {
      const base = document.getElementById("bd-offer-js").getAttribute("data-api");
      const post = async (sel, region) => { const r = await fetch(base, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lang: "en", region, page: location.href, consent: true, sel, client: { company: "T", name: "T", email: "t@example.com", country: "CN" } }) });
        return [r.status, (await r.json()).total]; };
      return {
        pkg: await post({ pkg: "prince", items: { hero45: 1, spot15: 3, clips5: 2 } }, "base"),
        raised: await post({ pkg: "prince", items: { hero45: 1, spot15: 4, clips5: 2 } }),
        lowered: await post({ pkg: "prince", items: { hero45: 1, spot15: 2, clips5: 2 } }),
        neg: await post({ pkg: "prince", items: { hero45: 1, spot15: -3, clips5: 2 } }),
        price: await post({ pkg: "prince", items: { hero45: 1, spot15: 3, clips5: 2 }, price: 1 }),
        below: await post({ pkg: "custom", items: { subs: 1 } }) };
    });
    ok(api.pkg[1] === 3500, "server: PRINCE package €3,500 on an intl page even when region=base is forged");
    ok(api.raised[1] === 4020, "server: raised = 3,500 + 520"); ok(api.lowered[1] === 3440, "server: lowered = à la carte 1,500 + 2×520 + 2×450 = 3,440");
    ok(api.neg[0] === 400 && api.below[0] === 400, "server: negative qty and below-minimum rejected"); ok(api.price[1] === 3500, "server ignores a client price field");
    await p.context().close();
  }
  if (siteUrl) {
    for (const [vp, tag] of [[{ width: 1366, height: 900 }, "desktop"], [{ width: 375, height: 812 }, "m375"]]) for (const l of ["mk", "en", "zh"]) {
      const p = await page(browser, siteUrl + "?lang=" + l, vp);
      await p.evaluate(() => { document.querySelectorAll(".rv").forEach(e => e.classList.add("in")); const s = document.getElementById("pricing"); s && s.scrollIntoView(); });
      await p.waitForTimeout(600);
      const pr = await p.textContent('#pricing [data-price-for="prince"]');
      ok(/€/.test(pr), `site ${l} ${tag}: PRINCE price filled for the visitor's market (${pr.trim()})`);
      await p.screenshot({ path: path.join(OUT, `site_${l}_${tag}.png`), fullPage: false });
      if (l === "en" && tag === "desktop") { await p.click('#pricing [data-pkg="king"] .btn'); await p.waitForSelector(".bdo-box"); await p.screenshot({ path: path.join(OUT, "site_en_king_dialog.png") }); }
      await p.context().close();
    }
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
