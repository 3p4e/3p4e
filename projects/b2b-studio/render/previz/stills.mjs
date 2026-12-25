// node stills.mjs portal2 12 100 190 300  -> out/<id>/still_<frame>.png (quick look without the full render)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url); const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const [id, ...fr] = process.argv.slice(2), root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((req, res) => { const p = path.join(root, decodeURIComponent(req.url.split('?')[0])); if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res); }).listen(0);
const S = JSON.parse(fs.readFileSync(path.join(root, 'shots', id + '.json'))); const out = path.join(root, 'out', id); fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] }); const pg = await b.newPage(); pg.on('pageerror', e => console.log('PAGEERROR', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); });
await pg.goto(`http://127.0.0.1:${srv.address().port}/${S.page}?shot=${id}${process.env.Q || ''}`); await pg.waitForFunction('window.ready === true', null, { timeout: 120000 });
for (const f of fr) { const t0 = Date.now(); await pg.evaluate(n => setFrame(n), +f); await pg.locator('canvas').screenshot({ path: path.join(out, `still_${f}${process.env.TAG || ''}.png`) }); console.log('frame', f, Date.now() - t0, 'ms'); }
await b.close(); srv.close();
