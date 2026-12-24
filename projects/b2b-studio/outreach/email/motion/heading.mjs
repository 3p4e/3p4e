// 3D heading renderer for emails: the studio's chapter-title look (Russo One, gold face, stacked-shadow extrusion, soft glow) as a transparent PNG.
// usage: node heading.mjs "<text>" <out.png> [--w 536] [--size 44] [--align left|center] [--color gold|white] [--depth 7] [--light]
// The text is never trusted as HTML. Needs playwright (PLAYWRIGHT_PATH) and the font file next to this script.
import { createRequire } from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const require = createRequire(import.meta.url); const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const here = path.dirname(new URL(import.meta.url).pathname);
const a = process.argv.slice(2), text = a[0], out = a[1];
if (!text || !out) { console.error('usage: node heading.mjs "<text>" <out.png> [--w 536] [--size 44] [--align left|center] [--color gold|white] [--depth 7]'); process.exit(2); }
const opt = (k, d) => { const i = a.indexOf('--' + k); return i > 0 ? a[i + 1] : d; };
const LIGHT = a.includes('--light');   // variant for white cards: no dark glow, deeper gold, darker extrusion
const W = +opt('w', 536), size = +opt('size', 44), align = opt('align', 'left'), color = opt('color', 'gold'), depth = +opt('depth', 7);
const face = LIGHT ? 'linear-gradient(180deg,#f0b93a 0%,#d99a1c 50%,#b97a0e 100%)' : color === 'white' ? 'linear-gradient(180deg,#ffffff 0%,#e9e6dc 55%,#bdb8a8 100%)' : 'linear-gradient(180deg,#fff0c0 0%,#f2c14e 46%,#d58f1c 100%)';
const side = LIGHT ? ['#8a5a0e', '#3a2606'] : color === 'white' ? ['#9a968a', '#4b4a45'] : ['#b4781a', '#3d2705'];
const mix = (c1, c2, t) => { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(c1), B = p(c2); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); };
const shadows = Array.from({ length: depth }, (_, i) => `${i + 1}px ${i + 1}px 0 ${mix(side[0], side[1], i / Math.max(1, depth - 1))}`).join(',');
const fontB64 = fs.readFileSync(path.join(here, 'russo.ttf')).toString('base64');   // embedded: file:// fonts are blocked in setContent pages
const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:DogmaRusso;src:url(data:font/ttf;base64,${fontB64}) format('truetype')}
html,body{margin:0;background:transparent}
#w{width:${W}px;padding:${depth + 10}px ${depth + 14}px ${depth + 14}px 0;box-sizing:border-box;text-align:${align}}
.t{position:relative;display:inline-block;font:400 ${size}px/1.12 DogmaRusso,'Russo One',sans-serif;letter-spacing:.01em}
.b{position:absolute;left:0;top:0;width:100%;color:${side[0]};text-shadow:${shadows}${LIGHT ? '' : `,0 0 ${size * .6}px rgba(242,193,78,.35),0 ${size * .2}px ${size * .5}px rgba(0,0,0,.6)`}}
.f{position:relative;background:${face};-webkit-background-clip:text;background-clip:text;color:transparent}
</style><div id="w"><div class="t"><div class="b" id="b"></div><div class="f" id="f"></div></div></div>`;
const br = await chromium.launch({ args: ['--no-sandbox'] });
const pg = await br.newPage({ deviceScaleFactor: 2, viewport: { width: W, height: 400 } });
await pg.setContent(html); await pg.evaluate(t => { document.getElementById('b').textContent = t; document.getElementById('f').textContent = t; }, text);
await pg.evaluate(() => document.fonts.ready);
const box = await (await pg.$('#w')).boundingBox();
await pg.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: W, height: Math.ceil(box.height) } });
await br.close(); console.log('heading ->', out);
