// Fill the Dongfeng global contact form (COLLABORATE) and take a screenshot. Does NOT press SUBMIT unless run with SUBMIT=1.
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1400, height: 1100 } });
  await p.goto('https://www.dongfeng-global.com/contact', { waitUntil: 'networkidle', timeout: 90000 }); await p.waitForTimeout(2000);
  await p.evaluate(() => document.querySelectorAll('[class*=cookie]').forEach(e => { if (e.className.toString().includes('mask')) e.style.display = 'none'; }));
  const pick = async (i, text, typed) => {
    const s = (await p.$$('.el-select'))[i]; await s.click(); await p.waitForTimeout(600);
    if (typed) { await p.keyboard.type(typed); await p.waitForTimeout(800); }
    await p.locator('.el-select-dropdown__item:visible', { hasText: text }).first().click(); await p.waitForTimeout(400);
  };
  await pick(0, 'COLLABORATE'); await pick(1, 'DONGFENG(PV)');
  await p.fill('input[placeholder="Please Enter Your Name"]', 'Blagoj N. (BIG DOGMA · AI STUDIO | MK)');
  await pick(2, 'North Macedonia', 'North Mace');
  await p.fill('input[placeholder="Please Enter Your E-mail"]', 'inf.unit@bigdogma.tech');
  await p.locator('.el-radio', { hasText: 'Mr' }).first().click();
  await p.fill('textarea', fs.readFileSync('content.txt', 'utf8'));
  await p.waitForTimeout(500);
  const box = await p.locator('textarea').boundingBox();
  await p.screenshot({ path: 'filled.png', fullPage: true });
  if (process.env.SUBMIT === '1') { await p.click('.contact-form__submit'); await p.waitForTimeout(4000); await p.screenshot({ path: 'submitted.png', fullPage: true }); console.log('SUBMITTED'); }
  else console.log('filled; NOT submitted');
  await b.close();
})();
