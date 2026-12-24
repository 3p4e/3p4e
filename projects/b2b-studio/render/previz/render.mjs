// Usage: node render.mjs <shot> [clay|depth|camera|wire|wirecam]   (needs: npm i, playwright, ffmpeg)
//   (none) beauty -> out/<id> | depth: near = bright -> _depth | camera: depth, product hidden -> _depthcam
//   clay: grey playblast with product and room columns, the input for LTX-2.5 Layout-To-Render -> _clay
//   wire: visible edges, white on black -> _wire | wirecam: edges, product hidden -> _wirecam
// Writes frame_%04d.png, <id>.mp4, <id>_sheet.jpg and, if the page exposes it, camera.json (the planned camera path; ab_test.py scores against it).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const id = process.argv[2] || 'fs04', root = path.dirname(new URL(import.meta.url).pathname);
const mode = process.argv[3]; if (mode && !['clay', 'depth', 'camera', 'wire', 'wirecam'].includes(mode)) { console.error('unknown mode', mode); process.exit(2); }
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((req, res) => { const p = path.join(root, decodeURIComponent(req.url.split('?')[0]).replace(/^\/$/, '/previz.html'));
  if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res); }).listen(0);
const PAGE = JSON.parse(fs.readFileSync(path.join(root, 'shots', id + '.json'))).page || 'previz.html'; const port = srv.address().port, out = path.join(root, 'out', id + ({ clay: '_clay', depth: '_depth', camera: '_depthcam', wire: '_wire', wirecam: '_wirecam' }[process.argv[3]] || '')); fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const pg = await b.newPage(); pg.on('pageerror', e => console.log('PAGEERROR', e.message));
await pg.goto(`http://127.0.0.1:${port}/${PAGE}?shot=${id}${{ clay: '&clay=1', depth: '&depth=1', camera: '&depth=1&guide=camera', wire: '&wire=1', wirecam: '&wire=1&guide=camera' }[process.argv[3]] || ''}`); await pg.waitForFunction('window.ready === true', null, { timeout: 60000 });
if (mode && !(await pg.evaluate('window.MODES || []')).includes(mode)) { console.error(`${PAGE} has no '${mode}' mode; it would have rendered beauty frames into a guide folder`); await b.close(); srv.close(); process.exit(2); }
const S = await pg.evaluate('window.S'), camPath = [];
for (let i = 0; i < S.frames; i++) { const c = await pg.evaluate(n => { setFrame(n); return window.camState ? camState() : null; }, i); if (c) camPath.push(c); await pg.locator('canvas').screenshot({ path: path.join(out, `frame_${String(i).padStart(4, '0')}.png`) }); }
await b.close(); srv.close();
if (camPath.length) fs.writeFileSync(path.join(out, 'camera.json'), JSON.stringify({ shot: id, fps: S.fps, frames: camPath }));
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -c:v libx264 -pix_fmt yuv420p ${out}/${id}.mp4`);
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -vf "select='not(mod(n,72))',scale=426:-1,tile=4x3" -frames:v 1 ${out}/${id}_sheet.jpg`);
console.log('done', out);
