#!/usr/bin/env node
/* Render a BD scene to MP4: node render.js <scene: projector|sheen> <out.mp4> [W=1280] [H=704] [T=12] [fps=24] [frames=all]
   Chromium (Playwright, preinstalled) draws each frame from scenes.js, ffmpeg encodes (H.264, yuv420p, faststart, no audio).
   The mark path comes from ../brand/mark.svg: the real vector, never an AI redraw. */
const fs = require('fs'), path = require('path'), { spawn } = require('child_process'), { chromium } = require('playwright');
const [scene, out, W = 1280, H = 704, T = 12, FPS = 24, N] = process.argv.slice(2);
(async () => {
  const svg = fs.readFileSync(path.join(__dirname, '..', 'brand', 'mark.svg'), 'utf8'), d = svg.match(/ d="([^"]+)"/)[1];
  const b = await chromium.launch({ args: ['--no-sandbox'] }), pg = await b.newPage({ viewport: { width: +W, height: +H } });
  await pg.setContent('<body style="margin:0;background:#000"><canvas id=c></canvas></body>');
  await pg.addScriptTag({ content: fs.readFileSync(path.join(__dirname, 'scenes.js'), 'utf8') });
  await pg.evaluate(({ d, scene, W, H, T }) => {
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'), s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); p.setAttribute('d', d); s.appendChild(p); document.body.appendChild(s);
    const bb = p.getBBox(); BDScene.init(document.getElementById('c'), d, { scene, W, H, T, bbox: [bb.x, bb.y, bb.width, bb.height] }); s.remove();
  }, { d, scene, W: +W, H: +H, T: +T });
  const frames = N ? +N : +T * +FPS;
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < frames; f++) {
    await pg.evaluate(([t, f]) => BDScene.draw(t, f), [f / +FPS, f]);
    const buf = await pg.locator('#c').screenshot({ type: 'jpeg', quality: 95 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('done', out, frames, 'frames');
})();
