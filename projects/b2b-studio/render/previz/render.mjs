// Usage: node render.mjs <shot> [clay|depth|camera|wire|wirecam|beauty] [n] [boxes 1|2]   (needs: npm i, playwright, ffmpeg)
//   n: one shot of a multi-shot film as its own 73-frame clip (portal2) -> out/<id>_s<n>...
//   boxes (portal2 clay only): plain stand-ins, 1 = one box per thing, 2 = blocky car -> _clay_box1 / _clay_box2
//   (none) beauty -> out/<id> | depth: near = bright -> _depth | camera: depth, product hidden -> _depthcam
//   clay: grey playblast with product and room columns, the input for LTX-2.5 Layout-To-Render -> _clay
//   wire: visible edges, white on black -> _wire | wirecam: edges, product hidden -> _wirecam
// PART=1/4 (environment) renders every 4th frame starting at 1, so several copies can share the work; PART=join builds the video from the frames.
// HD=1 and MB=4 (environment, kale only): 1920x1056 with motion blur -> _hd
// Writes frame_%04d.png, <id>.mp4, <id>_sheet.jpg and, if the page exposes it, camera.json (the planned camera path; ab_test.py scores against it).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { execSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
const id = process.argv[2] || 'fs04', root = path.dirname(new URL(import.meta.url).pathname);
const mode = process.argv[3] === 'beauty' ? undefined : process.argv[3], only = process.argv[4], boxes = +(process.argv[5] || 0); if (boxes && (mode !== 'clay' || id !== 'portal2')) { console.error('boxes work only with portal2 clay'); process.exit(2); } if (mode && !['clay', 'depth', 'camera', 'wire', 'wirecam'].includes(mode)) { console.error('unknown mode', mode); process.exit(2); }
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json' };
const srv = http.createServer((req, res) => { const p = path.join(root, decodeURIComponent(req.url.split('?')[0]).replace(/^\/$/, '/previz.html'));
  if (!p.startsWith(root) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res); }).listen(0);
const PAGE = JSON.parse(fs.readFileSync(path.join(root, 'shots', id + '.json'))).page || 'previz.html'; const port = srv.address().port, out = path.join(root, 'out', id + (only ? '_s' + only.padStart(2, '0') : '') + ({ clay: '_clay', depth: '_depth', camera: '_depthcam', wire: '_wire', wirecam: '_wirecam' }[mode] || '') + (boxes ? '_box' + boxes : '') + (process.env.HD ? '_hd' : '')); fs.mkdirSync(out, { recursive: true }); const PART = process.env.PART, [pa, pn] = PART && PART !== 'join' ? PART.split('/').map(Number) : [1, 1];
if (PART === 'join') { const s = JSON.parse(fs.readFileSync(path.join(root, 'shots', id + '.json'))); srv.close(); join(s); process.exit(0); }
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const pg = await b.newPage({ viewport: { width: 1920, height: 1080 } }); pg.on('pageerror', e => console.log('PAGEERROR', e.message));
await pg.goto(`http://127.0.0.1:${port}/${PAGE}?shot=${id}${{ clay: '&clay=1', depth: '&depth=1', camera: '&depth=1&guide=camera', wire: '&wire=1', wirecam: '&wire=1&guide=camera' }[mode] || ''}${only ? '&only=' + only : ''}${boxes ? '&boxes=' + boxes : ''}${process.env.HD ? '&hd=1' : ''}${process.env.MB ? '&mb=' + process.env.MB : ''}`); await pg.waitForFunction('window.ready === true', null, { timeout: 240000 });
if (mode && !(await pg.evaluate('window.MODES || []')).includes(mode)) { console.error(`${PAGE} has no '${mode}' mode; it would have rendered beauty frames into a guide folder`); await b.close(); srv.close(); process.exit(2); }
const S = await pg.evaluate('window.S');
if (only && S.frames !== 3 * S.fps + 1) { console.error(`${PAGE} cannot render single shots`); await b.close(); srv.close(); process.exit(2); }
const camPath = [];
for (let i = pa - 1; i < S.frames; i += pn) { const c = await pg.evaluate(n => { setFrame(n); return window.camState ? camState() : null; }, i); if (c) camPath.push(c); await pg.locator('canvas').screenshot({ path: path.join(out, `frame_${String(i).padStart(4, '0')}.png`) }); }
await b.close(); srv.close();
if (pn > 1) { console.log('part done', PART); process.exit(0); }
if (camPath.length) fs.writeFileSync(path.join(out, 'camera.json'), JSON.stringify({ shot: id, fps: S.fps, frames: camPath }));
join(S);
function join(S) {
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -c:v libx264 -pix_fmt yuv420p ${out}/${id}.mp4`);
execSync(`ffmpeg -y -loglevel error -framerate ${S.fps} -i ${out}/frame_%04d.png -vf "select='not(mod(n,${Math.max(1, Math.ceil(S.frames / 12))}))',scale=426:-1,tile=4x3" -frames:v 1 ${out}/${id}_sheet.jpg`);
}
console.log('done', out);
