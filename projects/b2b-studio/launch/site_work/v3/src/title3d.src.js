/* bigdogma v3: real-time 3D titles (WebGL, three.js) and a 2.5D hero subtitle.
   Built to v3/title3d.min.js with esbuild (see v3/src/build_title3d.sh); no CDN, everything self-hosted.

   How it works
   - One transparent full-screen canvas (fixed, pointer-events none) draws every heading that is on screen. The camera is set so
     one world unit is one CSS pixel at z = 0, and each letter's front face sits at z = 0 exactly where the browser drew the
     real letter. The real text stays in the page (search, screen readers, copy), it only turns transparent once its 3D copy
     is ready.
   - Letters are true geometry: the outlines come from the site's own font (Sofia Sans Extra Condensed, instanced at weight 900,
     v3/fonts/3d/*.ttf), parsed with opentype.js and extruded with a bevel. Faces take the CSS colour of the text (bone or gold,
     so the lamps still work); sides are dark brass; reflections come from a generated studio environment.
   - Each heading plays an entrance once when it scrolls into view (5 styles: depth, flip, assemble, hinge, rise) with a light
     sweeping across it, then rests. Afterwards it only moves in answer to the visitor: it tilts towards the pointer (or with
     scroll on touch screens). Nothing moves on its own for more than a few seconds (WCAG 2.2.2).
   - Off under prefers-reduced-motion, without WebGL, and for any heading the font has no glyphs for (Chinese): plain text then.
   - The hero title is the AI video (title_video.js) in every language; the real h1 text stays in the page as the plain-text fallback and for search. The old 3D hero title was removed 8 Dec (owner: "removed from everywhere").
   - 2.5D subtitle: the hero line below the title gets layered depth and a word-by-word entrance from depth, plus the same
     pointer tilt. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, Mesh, MeshStandardMaterial, ExtrudeGeometry, ShapePath, ShapeUtils,
  DirectionalLight, PointLight, AmbientLight, PMREMGenerator, Color, SRGBColorSpace, ACESFilmicToneMapping
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { parse as parseFont } from 'opentype.js';

const W = window, D = document, H = D.documentElement;
const V = '?v=20261205f';
const FONTS = ['latin', 'latin-ext', 'cyrillic', 'cyrillic-ext'].map(n => 'v3/fonts/3d/sofia900-' + n + '.ttf' + V);
const SEL = '.sh h2, main h1, .dossier h2, .card h2, .pm h2';   // 8 Dec (owner): the hero title is video-only (title_video.js) — never draw the old 3D copy of it
const RM = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
const COARSE = W.matchMedia && W.matchMedia('(pointer: coarse)').matches;

let fonts = [], renderer, scene, camera, env, canvas, running = false, pmx = .5, pmy = .5, sx = 0;
const heads = new Map();            // element -> state
const geoCache = new Map();         // font index + glyph index -> geometry (1 unit = 1 font unit)
const STYLES = ['depth', 'flip', 'assemble', 'hinge', 'rise'];
let styleIx = 0;

/* ---------- small helpers ---------- */
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const easeOutCubic = t => 1 - Math.pow(1 - t, 3);
const easeOutBack = t => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const rnd = (a, b) => a + Math.random() * (b - a);
const segs = s => (W.Intl && Intl.Segmenter) ? [...new Intl.Segmenter(H.lang || 'mk', { granularity: 'grapheme' }).segment(s)].map(x => x.segment) : [...s];

function glyphFor(ch) {
  for (let i = 0; i < fonts.length; i++) {
    const g = fonts[i].charToGlyph(ch);
    if (g && g.index > 0) return { f: i, g };
  }
  return null;
}

/* glyph outline (font units, y up) -> extruded, bevelled geometry with its front face at z = 0 */
function glyphGeometry(fi, g) {
  const key = fi + ':' + g.index;
  if (geoCache.has(key)) return geoCache.get(key);
  const sp = new ShapePath(), cmds = g.path.commands;
  let first = null;
  for (const c of cmds) {
    if (c.type === 'M') { sp.moveTo(c.x, c.y); if (!first) first = []; }
    else if (c.type === 'L') sp.lineTo(c.x, c.y);
    else if (c.type === 'Q') sp.quadraticCurveTo(c.x1, c.y1, c.x, c.y);
    else if (c.type === 'C') sp.bezierCurveTo(c.x1, c.y1, c.x2, c.y2, c.x, c.y);
  }
  let geo = null;
  if (sp.subPaths.length) {
    // outer contour direction decides which contours are solid and which are holes
    let big = null, area = 0;
    for (const p of sp.subPaths) { const pts = p.getPoints(4), a = Math.abs(ShapeUtils.area(pts)); if (a > area) { area = a; big = pts; } }
    const shapes = sp.toShapes(!ShapeUtils.isClockWise(big));
    const depth = 150, bt = 16, bs = 5;
    geo = new ExtrudeGeometry(shapes, { depth, bevelEnabled: true, bevelThickness: bt, bevelSize: bs, bevelOffset: -2, bevelSegments: 2, curveSegments: 6 });
    geo.translate(0, 0, -(depth + bt));
    geo.computeVertexNormals();
  }
  geoCache.set(key, geo);
  return geo;
}

const matCache = new Map();
function faceMat(css) {
  if (matCache.has(css)) return matCache.get(css);
  const c = new Color(css);
  const hsl = {}; c.getHSL(hsl);
  const gold = hsl.s > .4;   // gold/amber text gets a metal finish, bone text a satin enamel
  const m = new MeshStandardMaterial({ color: c, metalness: gold ? .82 : .25, roughness: gold ? .26 : .42, envMapIntensity: gold ? 1.25 : .8 });
  matCache.set(css, m); return m;
}
let sideMat;

/* ---------- build one heading ---------- */
function textOf(el) {
  const out = [];
  const walk = D.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentElement.closest('.tv, .tfx-sp, button') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
  let n; while ((n = walk.nextNode())) out.push(n);
  return out;
}

function build(el) {
  const st = heads.get(el);
  if (st.group) { scene.remove(st.group); st.group = null; }
  // read the real colours: a heading already drawn in 3D has transparent text
  const had = el.classList.contains('t3d'); if (had) el.classList.remove('t3d');
  try { buildInner(el, st); } finally { if (had && st.ok) el.classList.add('t3d'); }
}
function buildInner(el, st) {
  const r0 = el.getBoundingClientRect();
  if (r0.width < 2 || r0.height < 2) { st.ok = false; return; }
  const cs = getComputedStyle(el), upper = cs.textTransform === 'uppercase';
  const group = new Group(), letters = [];
  const range = D.createRange();
  for (const tn of textOf(el)) {
    const pcs = getComputedStyle(tn.parentElement), fs = parseFloat(pcs.fontSize), col = pcs.color;
    const s = tn.data; let off = 0;
    for (const ch of segs(s)) {
      const len = ch.length;
      if (ch.trim()) {
        range.setStart(tn, off); range.setEnd(tn, off + len);
        const rr = range.getClientRects()[0];
        const c2 = upper ? ch.toLocaleUpperCase(H.lang || 'mk') : ch;
        const gl = glyphFor(c2);
        if (!gl) { st.ok = false; return; }      // e.g. Chinese: keep the plain text
        if (rr && rr.width) {
          const f = fonts[gl.f], k = fs / f.unitsPerEm;
          const geo = glyphGeometry(gl.f, gl.g);
          if (geo) {
            const pivot = new Group();
            const mesh = new Mesh(geo, [faceMat(col), sideMat]);
            mesh.scale.set(k, k, k * (fs > 60 ? 1 : .8));
            // glyph origin = left edge of the advance box, on the baseline
            const base = rr.top + f.ascender * k;
            const x = rr.left - r0.left, y = base - r0.top;
            const gw = (gl.g.advanceWidth || 500) * k;
            // pivot at the letter's centre so rotations look natural; the mesh is shifted back inside it
            pivot.position.set(x + gw / 2 - r0.width / 2, -(y - fs * .35) + r0.height / 2, 0);
            mesh.position.set(-gw / 2, -fs * .35, 0);
            pivot.add(mesh);
            group.add(pivot);
            letters.push({ pivot, mesh, home: pivot.position.clone(), w: gw, fs, i: letters.length });
          }
        }
      }
      off += len;
    }
  }
  range.detach && range.detach();
  if (!letters.length) { st.ok = false; return; }
  st.group = group; st.letters = letters; st.w = r0.width; st.h = r0.height; st.ok = true;
  scene.add(group);
  pose(st, st.played ? 99999 : 0);
  if (!st.played) group.visible = false;
}

/* ---------- entrance styles: where a letter starts; it eases to its home pose ---------- */
function startPose(style, L, n) {
  const p = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1 };
  if (style === 'depth') { p.z = 900; p.ry = rnd(-1.2, 1.2); p.s = .2; }
  else if (style === 'flip') { p.rx = -Math.PI / 2; p.y = L.fs * .35; p.z = -60; }
  else if (style === 'assemble') { p.x = rnd(-500, 500); p.y = rnd(-300, 300); p.z = rnd(-400, 700); p.rx = rnd(-3, 3); p.ry = rnd(-3, 3); p.rz = rnd(-2, 2); }
  else if (style === 'hinge') { p.ry = -Math.PI * .55; p.x = -L.w * .5; p.z = -L.w * .3; }
  else { p.y = -L.fs * .9; p.z = -300; p.rx = .9; p.s = .6; }
  return p;
}
function prepEntrance(st) {
  st.style = STYLES[styleIx++ % STYLES.length];
  st.letters.forEach(L => { L.from = startPose(st.style, L, st.letters.length); });
}
const DUR = 1050, STEP = 38;
function pose(st, t) {
  let done = true;
  const n = st.letters.length;
  st.letters.forEach(L => {
    const order = st.style === 'assemble' ? L.rk || (L.rk = Math.random() * n) : L.i;
    const lt = clamp((t - order * STEP) / DUR, 0, 1);
    if (lt < 1) done = false;
    const e = st.style === 'assemble' ? easeOutCubic(lt) : easeOutBack(lt), f = L.from || {}, q = 1 - e;
    L.pivot.position.set(L.home.x + (f.x || 0) * q, L.home.y + (f.y || 0) * q, (f.z || 0) * q);
    L.pivot.rotation.set((f.rx || 0) * q, (f.ry || 0) * q, (f.rz || 0) * q);
    const s = 1 - (1 - (f.s == null ? 1 : f.s)) * q; L.pivot.scale.setScalar(Math.max(.001, s * clamp(lt * 4, 0, 1)));
  });
  return done;
}

/* ---------- frame ---------- */
let sweep, last = 0;
function frame(now) {
  if (!running) return;
  requestAnimationFrame(frame);
  const vw = innerWidth, vh = innerHeight;
  let any = false, sweepT = null;
  // pointer tilt target (or scroll on touch screens)
  const tx = COARSE ? 0 : (pmx - .5), ty = COARSE ? clamp(sx, -1, 1) * .5 : (pmy - .5);
  heads.forEach((st, el) => {
    // the video title (title_video.js, class tv-on) covers the h1: never draw the 3D copy under it (6 Dec: double title)
    if (!st.ok || !st.group || !st.vis || el.classList.contains('tv-on')) { if (st.group) st.group.visible = false; return; }
    const r = el.getBoundingClientRect();
    if (r.bottom < -50 || r.top > vh + 50) { st.group.visible = false; return; }
    any = true;
    if (!st.played) { st.played = true; st.t0 = now; prepEntrance(st); el.classList.add('t3d'); }
    st.group.visible = true;
    st.group.position.set(r.left + r.width / 2 - vw / 2, vh / 2 - (r.top + r.height / 2), 0);
    if (st.t0 != null) {
      const t = now - st.t0, done = pose(st, t);
      if (t < DUR + 600) sweepT = { st, p: t / (DUR + 600), r };
      if (done) st.t0 = null;
    }
    // tilt: smoothed, small, around the heading centre
    st.ry = (st.ry || 0) + ((tx * .32) - (st.ry || 0)) * .08;
    st.rx = (st.rx || 0) + ((ty * .22) - (st.rx || 0)) * .08;
    st.group.rotation.set(st.rx, st.ry, 0);
  });
  sx *= .92;
  // light sweep across the heading that is entering; otherwise it parks above-left
  if (sweepT) { const { p, r } = sweepT; sweep.intensity = 2.2e6 * Math.sin(Math.PI * p); sweep.position.set(r.left - vw / 2 + r.width * p * 1.2 - r.width * .1, vh / 2 - r.top + 120, 380); }
  else sweep.intensity = 0;
  if (any) renderer.render(scene, camera);
  else if (now - last > 500) { renderer.clear(); last = now; }
}

function size() {
  const vw = innerWidth, vh = innerHeight;
  renderer.setPixelRatio(Math.min(W.devicePixelRatio || 1, COARSE ? 1.5 : 2));
  renderer.setSize(vw, vh, false);
  camera.aspect = vw / vh;
  camera.fov = 30;
  camera.position.set(0, 0, (vh / 2) / Math.tan(15 * Math.PI / 180));
  camera.near = 10; camera.far = camera.position.z * 4;
  camera.updateProjectionMatrix();
}

/* ---------- headings on the page ---------- */
let io, mo, rebuildT;
function eligible(el) {
  if (el.id === 'h1' && el.classList.contains('tv-on')) return false;   // AI video title is playing
  if (el.closest('[hidden], dialog:not([open])')) return false;
  const ff = getComputedStyle(el).fontFamily || '';
  return /Sofia/i.test(ff);
}
function scan() {
  D.querySelectorAll(SEL).forEach(el => {
    if (heads.has(el)) return;
    heads.set(el, { ok: false, vis: false, played: false });
    io.observe(el);
    mo.observe(el, el.id === 'h1' ? { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ['class'] } : { childList: true, characterData: true, subtree: true });
  });
  rebuildAll();
}
function rebuildAll() {
  heads.forEach((st, el) => {
    if (!eligible(el)) { st.ok = false; if (st.group) { scene.remove(st.group); st.group = null; } el.classList.remove('t3d'); return; }
    if (el.id === 'h1' && W.BD3TFX) W.BD3TFX.stop();
    build(el);
    if (!st.ok) el.classList.remove('t3d'); else if (st.played) el.classList.add('t3d');
  });
}
function later() { clearTimeout(rebuildT); rebuildT = setTimeout(() => { scan(); }, 180); }

/* ---------- 2.5D subtitle ---------- */
function subtitle() {
  const p = D.querySelector('.hero .sub');
  if (!p || p.dataset.s25) return;
  p.dataset.s25 = '1';
  const words = p.textContent.trim().split(/\s+/);
  p.setAttribute('aria-label', p.textContent.trim());
  p.innerHTML = words.map((w, i) => '<span class="w25" aria-hidden="true" style="--i:' + i + '">' + w.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])) + '</span>').join(' ');
  p.classList.add('s25');
  requestAnimationFrame(() => requestAnimationFrame(() => p.classList.add('s25-in')));
}
function subtitleWatch() {
  const p = D.querySelector('.hero .sub');
  if (!p) return;
  new MutationObserver(() => { if (!p.querySelector('.w25')) { delete p.dataset.s25; p.classList.remove('s25', 's25-in'); subtitle(); } }).observe(p, { childList: true });
  subtitle();
}

/* ---------- start ---------- */
async function boot() {
  if (RM) return;
  const tc = D.createElement('canvas');
  const gl = tc.getContext('webgl2') || tc.getContext('webgl');
  if (!gl) return;
  subtitleWatch();
  const bufs = await Promise.all(FONTS.map(u => fetch(u).then(r => { if (!r.ok) throw new Error(u); return r.arrayBuffer(); })));
  fonts = bufs.map(b => parseFont(b));
  canvas = D.createElement('canvas'); canvas.className = 't3d-canvas'; canvas.setAttribute('aria-hidden', 'true');
  D.body.appendChild(canvas);
  renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
  renderer.outputColorSpace = SRGBColorSpace; renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);
  scene = new Scene();
  const pm = new PMREMGenerator(renderer); env = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environment = env;
  camera = new PerspectiveCamera(30, 1, 10, 10000);
  const key = new DirectionalLight(0xfff1dc, 2.2); key.position.set(-400, 600, 900); scene.add(key);
  const rim = new DirectionalLight(0x9fb6ff, .9); rim.position.set(700, -200, -300); scene.add(rim);
  scene.add(new AmbientLight(0xffffff, .25));
  sweep = new PointLight(0xffe2a8, 0, 0, 2); scene.add(sweep);
  sideMat = new MeshStandardMaterial({ color: 0x2a2219, metalness: .9, roughness: .34, envMapIntensity: 1.1 });
  size();
  io = new IntersectionObserver(es => es.forEach(e => { const st = heads.get(e.target); if (st) st.vis = e.isIntersecting && e.intersectionRatio > .12; }), { threshold: [0, .12, .5] });
  mo = new MutationObserver(later);
  W.addEventListener('resize', () => { size(); later(); });
  if (D.fonts && D.fonts.ready) D.fonts.ready.then(later);
  W.addEventListener('pointermove', e => { pmx = e.clientX / innerWidth; pmy = e.clientY / innerHeight; }, { passive: true });
  let ly = scrollY; W.addEventListener('scroll', () => { sx += (scrollY - ly) / 400; ly = scrollY; }, { passive: true });
  // page parts drawn later (language change, account panels, game) bring new headings
  new MutationObserver(later).observe(D.body, { childList: true, subtree: true });
  H.classList.add('t3d-on');
  scan();
  running = true; requestAnimationFrame(frame);
  W.BD3T3D = { rebuild: later, stop: () => { running = false; canvas.remove(); heads.forEach((s, el) => el.classList.remove('t3d')); } };
}
const go = () => boot().catch(e => { try { console.warn('3D titles off:', e && e.message); } catch (x) {} H.classList.remove('t3d-on'); D.querySelectorAll('.t3d').forEach(el => el.classList.remove('t3d')); if (canvas) canvas.remove(); });
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
