// Usage: node render.mjs fs04 [depth]   (depth = grey depth-map guide for IC-LoRA, near = bright; out/<id>_depth)
// (old usage) node render.mjs fs04   (needs: npm i, playwright, ffmpeg). Writes out/<id>/frame_%04d.png, <id>.mp4, <id>_sheet.jpg
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const id = process.argv[2] || 'fs04', root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((req, res) => { const p = path.join(root, decodeURIComponent(req.url.split('?')[0]).replace(/^\/$/, '/previz.html'));
  if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res); }).listen(0);
const PAGE = JSON.parse(fs.readFileSync(path.join(root, 'shots', id + '.json'))).page || 'previz.html'; const port = srv.address().port, out = path.join(root, 'out', id + (process.argv[3] === 'depth' ? '_depth' : '')); fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const pg = await b.newPage(); pg.on('pageerror', e => console.log('PAGEERROR', e.message));
await pg.goto(`http://127.0.0.1:${port}/${PAGE}?shot=${id}${process.argv[3] === 'depth' ? '&depth=1' : ''}`); await pg.waitForFunction('window.ready === true', null, { timeout: 60000 });
const S = await pg.evaluate('window.S');
for (let i = 0; i < S.frames; i++) { await pg.evaluate(n => setFrame(n), i); await pg.locator('canvas').screenshot({ path: path.join(out, `frame_${String(i).padStart(4, '0')}.png`) }); }
await b.close(); srv.close();
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -c:v libx264 -pix_fmt yuv420p ${out}/${id}.mp4`);
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -vf "select='not(mod(n,72))',scale=426:-1,tile=4x3" -frames:v 1 ${out}/${id}_sheet.jpg`);
console.log('done', out);
