// Transparent PNGs of the stacked lockup for video end cards and documents (make_lockup.py makes the SVGs).
const { chromium } = require('playwright'); const fs = require('fs'); const D = __dirname + '/';
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2400, height: 2400 } });
  for (const [f, w, out] of [['lockup_mark_stack.svg', 1100, 'lockup_card_h.png'], ['lockup_mark_stack_vertical.svg', 600, 'lockup_card_v.png'], ['lockup_stack.svg', 1000, 'lockup_stack_1000.png'], ['lockup_mark_stack.svg', 3000, 'lockup_mark_stack_3000.png']]) {
    const svg = fs.readFileSync(D + f, 'utf8').replace('<svg ', '<svg style="width:100%;height:auto;display:block" ');
    await p.setViewportSize({ width: w, height: 2400 }); await p.setContent(`<html><body style="margin:0;background:transparent"><div id="x" style="width:${w}px">${svg}</div></body></html>`);
    await (await p.$('#x')).screenshot({ path: D + out, omitBackground: true }); console.log(out); }
  await b.close(); })();
