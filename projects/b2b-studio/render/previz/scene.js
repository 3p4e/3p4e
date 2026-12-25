import * as THREE from 'three';
import { PM, noise2 } from './models.js';
import { rnd, FM, n3, fbm, ridge, displace, merge, tf, boulder, hewn, leaf, fern, tuft, trunk, instanced } from './detail.js';
const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t*t*(3-2*t); };
const PZ = -40;                                              // portal z
export const groundY = (x, z) => {
  const corridor = sstep(7, 26, Math.abs(x));                // flat road for the vehicle
  const dunes = noise2(x * .9, z * .9) * 2.6 + noise2(x * .35 + 40, z * .35) * 5.5;
  const hills = Math.max(0, noise2(x * .5 - 20, z * .5)) * 8 * sstep(-48, -75, z);
  return (dunes * .7 + hills) * corridor + Math.sin(x * .8 + z * .6) * .06 * corridor;
};
export function buildWorld(sc, renderer) {
  const world = new THREE.Group(); sc.add(world);
  // ---- terrain with vertex colours: desert sand/strata -> jungle moss
  const geo = new THREE.PlaneGeometry(360, 300, 560, 470); geo.rotateX(-Math.PI/2);
  const pos = geo.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x0 = pos.getX(i), z0 = pos.getZ(i) - 70, x = x0 + (n3(x0 * 3, 0, z0 * 3) - .5) * .45, z = z0 + (n3(x0 * 3, 9, z0 * 3) - .5) * .45;   // jittered grid: irregular facets
    const off = sstep(1.6, 5, Math.abs(x)), rip = (Math.sin(z * 1.9 + n3(x * .2, 0, z * .2) * 9) * .09 + (n3(x * .9, 3, z * .9) - .5) * .32) * off - (Math.abs(Math.abs(x) - 1.25) < .5 && z > -38 ? .07 : 0);
    const y = groundY(x, z) + rip; pos.setXYZ(i, x, y, z);
    const jungle = sstep(-41, -47, z), n = noise2(x * 2.3, z * 2.3) * .5 + .5;
    const sand = c.set('#d9985a').lerp(new THREE.Color('#b8693a'), sstep(.3, .9, n) * .6).lerp(new THREE.Color('#f0c48a'), sstep(2, 6, y) * .7).clone();
    const moss = new THREE.Color('#2f7a35').lerp(new THREE.Color('#1c5427'), n).lerp(new THREE.Color('#6a8f3c'), sstep(1.5, 6, y) * .6);
    sand.lerp(moss, jungle); col.set([sand.r, sand.g, sand.b], i * 3);
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true })); ground.receiveShadow = true; world.add(ground);
  // ---- rocks (displaced icospheres) + alien spires
  const rocks = [1, 7, 13, 21, 34, 55].map(k => boulder(k)), R3 = rocks.map(() => [[], []]), DES = ['#b5673c', '#8f4f31', '#c57a48', '#a35a36'], MOS = ['#56674a', '#465a3e', '#66755a'];
  const addRock = (i, x, z, s, sink = .2) => { const j = z < -44; R3[i % 6][j ? 1 : 0].push({ p: [x, groundY(x, z) + s * sink, z], s: [s * (1 + rnd(i+3) * .5), s * (.75 + rnd(i+5) * .8), s], r: [0, rnd(i + 11) * 6.28, 0], c: (j ? MOS : DES)[i % (j ? 3 : 4)] }); };
  for (let i = 0; i < 90; i++) { const x = (rnd(i) - .5) * 220, z = 20 - rnd(i + 99) * 150; if (Math.abs(x) < 14 || (x > 8 && x < 32 && z < -12 && z > -34)) continue;
    const s = 1.2 + rnd(i + 7) * 5.5; addRock(i, x, z, s); for (let k = 0; k < 7; k++) { const a = rnd(i * 9 + k) * 6.28, r = s * (1.2 + rnd(i * 9 + k + 4) * .9); if (Math.abs(x + Math.cos(a) * r) > 6) addRock(i * 9 + k, x + Math.cos(a) * r, z + Math.sin(a) * r, s * (.08 + rnd(i * 9 + k + 2) * .22), .15); } }
  R3.forEach((g, i) => g.forEach(l => l.length && world.add(instanced(rocks[i], FM('#ffffff'), l))));
  const peb = [], tuf = []; for (let i = 0; i < 5200; i++) { const x = (rnd(i + 2000) - .5) * (i % 2 ? 50 : 130), z = 34 - rnd(i + 7001) * 150, s = .05 + Math.pow(rnd(i + 5003), 4) * .42; if (Math.abs(x) < 2.6 && s > .12) continue; peb.push({ p: [x, groundY(x, z) + s * .3, z], s: [s * 1.3, s * .8, s], r: [rnd(i) * 3, rnd(i + 1) * 6, 0], c: (z < -44 ? MOS : DES)[i % 3] }); }
  world.add(instanced(boulder(3, 1), FM('#ffffff'), peb));
  for (let i = 0; i < 420; i++) { const x = (rnd(i + 3100) - .5) * 100, z = 30 - rnd(i + 3700) * 68; if (Math.abs(x) < 4 || (x > 0 && x < 13)) continue; tuf.push({ p: [x, groundY(x, z), z], s: .7 + rnd(i) * 1.2, r: [0, rnd(i + 2) * 6, 0], c: ['#a9823f', '#8c6a3a', '#c09a55'][i % 3] }); }
  world.add(instanced(tuft(5, 14), FM('#ffffff', { side: THREE.DoubleSide }), tuf));
  for (let i = 0; i < 26; i++) { const x = (rnd(i + 300) < .5 ? -1 : 1) * (14 + rnd(i + 301) * 40), z = 15 - rnd(i + 302) * 52; if (x > 8 && x < 32 && z < -12) continue; // alien stalks: ringed stem, faceted glowing bulb in a cup of sepals, tendrils at the root
    const h = 3 + rnd(i + 303) * 6, curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, -.4, 0), new THREE.Vector3(.5, h * .4, .2), new THREE.Vector3(-.3, h * .75, .4), new THREE.Vector3(.2, h, 0)]), L = [new THREE.TubeGeometry(curve, 40, .17, 9)];
    for (let k = 1; k < 13; k++) { const q = curve.getPoint(k / 13.5); L.push(tf(new THREE.TorusGeometry(.2 - k * .004, .05, 5, 9), q.x, q.y, q.z, Math.PI/2)); }
    for (let k = 0; k < 7; k++) { L.push(tf(leaf(.32, 1.0), .2, h - .3, 0, .75, k / 7 * 6.283)); L.push(tf(leaf(.35, 1.7), 0, .05, 0, 1.0, k / 7 * 6.283 + .3)); }
    L.forEach((g, k) => { if (g.parameters?.path === undefined && k > 12) g.computeVertexNormals(); });
    const e = groundY(x, z), stem = new THREE.Mesh(merge(L), FM('#6f3d5a', { side: THREE.DoubleSide })); stem.position.set(x, e, z); stem.castShadow = stem.receiveShadow = true; world.add(stem);
    const bulb = new THREE.Mesh(new THREE.IcosahedronGeometry(.52, 2), FM('#1de0c8', { emissive: '#12d8c0', emissiveIntensity: .75 })); bulb.position.set(x + .2, e + h + .35, z); world.add(bulb); }
  // ---- far mountains, desert and jungle
  const mount = (x, z, r, h, col, seed) => { const jung = z < -100, g = displace(new THREE.ConeGeometry(r, h, 130, 76, true), v => { const a = Math.atan2(v.z, v.x), t = (v.y + h/2) / h, cx = Math.cos(a) * 3, cz = Math.sin(a) * 3;
      const st = jung ? t : (Math.floor(t * 11) + Math.min(1, (t * 11 % 1) * 2.6)) / 11 * .75 + t * .25, k = (r * (1 - st)) / Math.max(.01, r * (1 - t)) * (jung ? .55 + ridge(cx * 1.6 + seed, t * 2.6, cz * 1.6, 5) * .62 : .78 + ridge(cx + seed, t * 1.6, cz, 4) * .5);   // strata terraces in the desert, ridges in the jungle
      v.x *= Math.min(k, 3.2); v.z *= Math.min(k, 3.2); v.y += (fbm(cx * 3, t * 6, cz * 3 + seed) - .45) * h * .05; });
    const m = new THREE.Mesh(g, FM(col, { roughness: 1, side: THREE.DoubleSide })); m.position.set(x, h/2 - 2, z); world.add(m); };
  for (let i = 0; i < 12; i++) { const side = i % 2 ? 1 : -1; mount(side * (95 + rnd(i + 70) * 70), 25 - rnd(i) * 85, 30 + rnd(i + 1) * 18, 40 + rnd(i + 2) * 40, '#9a5a3a', i * 3); }
  for (let i = 0; i < 6; i++) mount(-90 + i * 36, 120 + rnd(i + 90) * 40, 40 + rnd(i + 91) * 15, 50 + rnd(i + 92) * 40, '#b0704a', i * 7);
  for (let i = 0; i < 8; i++) mount(-130 + i * 38, -188 - rnd(i + 40) * 20, 36 + rnd(i + 41) * 16, 70 + rnd(i + 42) * 45, '#3d6b45', i * 5);
  // ---- jungle: instanced trunks + foliage blobs + ferns
  const NT = 150, TK = [1, 2, 3].map(k => trunk(k * 4.7)), tl = [[], [], []], lv = [], core = [], vine = [], fr = [], GR = ['#2f8b3c', '#3c9c44', '#23713a', '#58a63f', '#1f6236'], up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < NT; i++) { let x = (rnd(i + 500) - .5) * 150, z = -50 - rnd(i + 501) * 95; if (Math.abs(x) < 12) x += x < 0 ? -16 : 16;
    const h = 7 + rnd(i + 502) * 10, y = groundY(x, z), w = .8 + rnd(i + 505) * .5; tl[i % 3].push({ p: [x, y - .2, z], s: [w, h / 12, w], r: [(rnd(i+503)-.5) * .12, rnd(i) * 6.28, (rnd(i+504)-.5) * .12], c: ['#5b3d24', '#6a4a2e', '#4c3520'][i % 3] });
    for (let k = 0; k < 5; k++) { const r = 1.9 + rnd(i * 5 + k + 600) * 1.9, c = [x + (rnd(i*5+k+610)-.5) * 4.6, y + h - .8 + k * .85, z + (rnd(i*5+k+620)-.5) * 4.6]; core.push({ p: c, s: [r * .8, r * .5, r * .8], r: [0, rnd(i + k) * 6, 0], c: '#174a27' });
      const N = 74; for (let j = 0; j < N; j++) { const q = i * 997 + k * 131 + j, a = rnd(q) * 6.283, v = rnd(q + .37) * 1.7 - .7, m = Math.sqrt(Math.max(0, 1 - v * v)), n = new THREE.Vector3(Math.cos(a) * m, v, Math.sin(a) * m), rr = r * (.78 + rnd(q + .71) * .3);
        const dir = n.clone().multiplyScalar(1).add(new THREE.Vector3(0, -.25, 0)).normalize(); lv.push({ p: [c[0] + n.x * rr, c[1] + n.y * rr * .66, c[2] + n.z * rr], s: .75 + rnd(q + .13) * .75, q: new THREE.Quaternion().setFromUnitVectors(up, dir).multiply(new THREE.Quaternion().setFromAxisAngle(up, rnd(q + .5) * 6)), c: GR[(i + (j % 3)) % 5] }); } }
    for (let k = 0; k < 2; k++) { const l = 2 + rnd(i * 2 + k + 70) * 4; vine.push({ p: [x + (rnd(i*2+k+71)-.5) * 4, y + h - l/2 - .5, z + (rnd(i*2+k+72)-.5) * 4], s: [1, l, 1], c: '#3c6b34' }); } }
  tl.forEach((l, k) => world.add(instanced(TK[k], FM('#ffffff', { side: THREE.DoubleSide }), l)));
  world.add(instanced(leaf(.95, 1.25), FM('#ffffff', { side: THREE.DoubleSide }), lv), instanced(boulder(9, 4), FM('#ffffff'), core), instanced(new THREE.CylinderGeometry(.035, .05, 1, 5), FM('#ffffff'), vine));
  for (let i = 0; i < 1100; i++) { const x = (rnd(i + 800) - .5) * 110, z = -45 - rnd(i + 801) * 80; if (Math.abs(x) < 5.5 || (x < 0 && x > -13 && z > -68)) continue; fr.push({ p: [x, groundY(x, z) - .05, z], s: .7 + rnd(i + 802) * 1.5, r: [0, rnd(i + 803) * 6, 0], c: GR[i % 5] }); }
  world.add(instanced(fern(2), FM('#ffffff', { side: THREE.DoubleSide }), fr.filter((_, i) => i % 2)), instanced(fern(31, 6), FM('#ffffff', { side: THREE.DoubleSide }), fr.filter((_, i) => !(i % 2))));
  const gr = []; for (let i = 0; i < 5200; i++) { const x = (rnd(i + 9100) - .5) * 64, z = -44.5 - rnd(i + 9900) * 62, on = Math.abs(Math.abs(x) - 1.25) < .55; if (on) continue; gr.push({ p: [x, groundY(x, z) - .03, z], s: (.35 + rnd(i) * .6) * (Math.abs(x) < 2.5 ? .5 : 1), r: [0, rnd(i + 2) * 6, 0], c: GR[i % 5] }); }
  world.add(instanced(tuft(8, 11), FM('#ffffff', { side: THREE.DoubleSide }), gr, false));
  // ---- waterfalls on cliffs (animated shader) + mist
  const wfMat = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { t: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec2 vUv; uniform float t; void main(){ float s = sin(vUv.x*60.+sin(vUv.y*8.)*1.5)*.5+.5; float f = fract(vUv.y*4.+t*1.6+sin(vUv.x*37.)*.3); float a = (.55+.35*s)*(.6+.4*f); float edge = smoothstep(0.,.18,vUv.x)*smoothstep(1.,.82,vUv.x); gl_FragColor = vec4(mix(vec3(.55,.8,.95),vec3(1.), s*f), a*edge); }' });
  const falls = [], mists = [];
  for (const [x, z, h, w] of [[-38, -105, 60, 9], [26, -112, 70, 11], [-8, -128, 85, 13], [56, -96, 45, 7], [-62, -92, 50, 8]]) {
    const cw = w + 14, ch = h + 10, cg = displace(new THREE.BoxGeometry(cw, ch, 14, 56, 120, 14), v => { if (v.z < 0) return; const inF = Math.abs(v.x) < w/2 + .4, wx = v.x + x, wy = v.y;
        const col = ridge(wx * .13, wy * .03, z, 4) * 5.2 + fbm(wx * .22, wy * .16, z, 3) * 3.2; v.z += inF ? -1.1 : (col - 3.4) * Math.min(1, (Math.abs(v.x) - w/2) * .5) + (n3(wx * .9, wy * .7, z) - .5) * 1.3; v.y += (n3(wx * 1.7, wy * 1.3, z + 5) - .5) * .7; v.x += (n3(wx * 1.3, wy * 1.9, z + 9) - .5) * (inF ? 0 : .3) + Math.abs(v.x) > cw/2 - .1 ? (n3(wy * .3, z, 2) - .5) * 3 : 0; });
    const cliff = new THREE.Mesh(cg, FM('#5d6f56', { roughness: 1 })); cliff.position.set(x, h/2, z - 7); world.add(cliff);
    const fall = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 1, 1), wfMat); fall.position.set(x, h/2 + 2, z + .1); world.add(fall); falls.push(fall);
    const mist = new THREE.Mesh(new THREE.SphereGeometry(w * .8, 12, 10), new THREE.MeshBasicMaterial({ color: '#dff3ff', transparent: true, opacity: .28, fog: true })); mist.scale.set(1.2, .5, 1); mist.position.set(x, 3, z + 3); world.add(mist); mists.push(mist);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(w * 1.1, 28), PM('#3aa4c8', { roughness: .15, metalness: .2 })); pool.rotation.x = -Math.PI/2; pool.position.set(x, .25, z + w * .7); world.add(pool); }
  // ---- the ancient portal: stone arch of weathered blocks, plinth, obelisks, glyphs, energy disc
  const portal = new THREE.Group(); portal.position.set(0, 0, PZ); world.add(portal);
  const stone = FM('#8d8890'), stone2 = FM('#716d76'), stone3 = FM('#5a5760');
  const CY = 7.6, R = 7.9, NB = 22, glyphs = [];
  const add = (g, m, x, y, z, rz = 0, rx = 0, ry = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; portal.add(o); return o; };
  const carve = seed => { const L = []; for (let k = 0; k < 6; k++) { const v = rnd(seed + k) < .5; L.push(tf(new THREE.BoxGeometry(v ? .12 : .4 + rnd(seed + k + 9) * .5, v ? .4 + rnd(seed + k + 7) * .6 : .12, .14), (rnd(seed + k + 3) - .5) * 1.3, (rnd(seed + k + 5) - .5) * 1.3, 0, 0, 0, rnd(seed + k + 6) < .25 ? .78 : 0)); }
    for (const q of [-1, 1]) { L.push(tf(new THREE.BoxGeometry(1.9, .1, .12), 0, q * .92, 0), tf(new THREE.BoxGeometry(.1, 1.9, .12), q * .92, 0, 0)); } return merge(L); };
  for (let i = 0; i < NB; i++) { const a = i / NB * Math.PI * 2, y = CY + Math.sin(a) * R; if (y < 2.4) continue;
    add(hewn(2.5 + rnd(i) * .35, 2.5, 2.8 + rnd(i + 1) * .5, i, 12), i % 2 ? stone : stone2, Math.cos(a) * R, y, 0, a + Math.PI/2 + (rnd(i + 2) - .5) * .05, (rnd(i + 3) - .5) * .05);
    for (const f of [1, -1]) add(carve(i * 13), stone3, Math.cos(a) * R, y, f * 1.5, a + Math.PI/2);
    const gl = new THREE.Mesh(new THREE.BoxGeometry(.18, .9, .1), PM('#0a2a4a', { emissive: '#2a9bff', emissiveIntensity: 0 })); gl.position.set(Math.cos(a) * R, y, 1.6); gl.rotation.z = a; portal.add(gl); glyphs.push(gl); }
  const teeth = []; for (let i = 0; i < 110; i++) { const a = i / 110 * 6.283, y = CY + Math.sin(a) * (R - 1.32); if (y < 3.3) continue; for (const f of [-.95, 0, .95]) teeth.push({ p: [Math.cos(a) * (R - 1.32), y, f], s: [.26, .3, .5], r: [0, 0, a] }); }
  portal.add(instanced(hewn(1, 1, 1, 4, 3), stone3, teeth));
  for (const sx of [-1, 1]) { const X = sx * (R + 1.4); for (let k = 0; k < 4; k++) { const W = 3.6 - k * .35, D = 5 - k * .5; for (const q of [-1, 1]) for (const e of [-1, 1]) add(hewn(W / 2 - .04, 1.17, D / 2 - .04, k * 7 + q + e * 3 + sx, 9), (k + q) % 2 ? stone : stone2, X + q * W / 4, .6 + k * 1.2, e * D / 4); add(hewn(W + .2, .2, D + .2, k, 8), stone3, X, 1.16 + k * 1.2, 0); }
    for (let k = 0; k < 6; k++) { const w = 2.1 - k * .13; add(hewn(w, 1.46, w, 40 + k + sx, 10), k % 2 ? stone2 : stone, X, 5.85 + k * 1.5, 0); if (k % 2 === 0) for (const f of [1, -1]) add(tf(carve(200 + k + sx * 5), 0, 0, 0, 0, 0, 0, w / 2.7), stone3, X, 5.85 + k * 1.5, f * (w / 2 + .02)); add(hewn(w + .14, .14, w + .14, k, 6), stone3, X, 6.58 + k * 1.5, 0); }
    add(displace(new THREE.ConeGeometry(1.2, 2.6, 4, 12), v => { const n = (n3(v.x * 4, v.y * 4, v.z * 4) - .5) * .14; v.x += n; v.z += n; }), stone2, X, 16, 0, 0, 0, Math.PI/4); }
  for (let i = 0; i < 8; i++) for (let k = 0; k < 4; k++) add(hewn(1.96, .5, 1.72, i * 5 + k, 8), (i + k) % 3 ? stone2 : stone, -7 + i * 2, .15 + (rnd(i * 5 + k) - .5) * .03, -2.6 + k * 1.75);                    // paved slab
  for (let s = 0; s < 2; s++) for (let i = 0; i < 7; i++) add(hewn(1.9, .22, .9, 90 + i + s, 6), s ? stone : stone2, -6 + i * 2, .09 - s * .06, 4.05 + s * .9);
  const rub = []; for (let i = 0; i < 90; i++) { const a = rnd(i + 40) * 6.28, r = 9.5 + rnd(i + 41) * 6, s = .12 + Math.pow(rnd(i + 42), 3) * .9, x = Math.cos(a) * r, z = Math.sin(a) * r * .6; if (Math.abs(x) < 4) continue; rub.push({ p: [x, s * .3 + groundY(x, z + PZ), z], s, r: [rnd(i) * 3, rnd(i + 5) * 6, 0], c: i % 2 ? '#8a8790' : '#6a6870' }); }
  portal.add(instanced(hewn(1.3, .9, 1.1, 77, 7), FM('#ffffff'), rub));
  const ivy = []; for (let i = 0; i < 900; i++) { const st = i % 18, a0 = .5 + rnd(st + 60) * 2.2, u = Math.floor(i / 18) / 50, x = Math.cos(a0) * (R + .4) + (rnd(i) - .5) * .5, y = CY + Math.sin(a0) * (R + 1) - u * (2.5 + rnd(st + 9) * 4); ivy.push({ p: [x, y, -(1.45 + rnd(i + 1) * .4) + (u < .12 ? u * 20 : 0)], s: .3 + rnd(i + 2) * .3, r: [-2.4 + rnd(i + 5), rnd(i + 3) * 6, rnd(i + 4) - .5], c: GR[i % 5] }); }
  portal.add(instanced(leaf(.9, 1), FM('#ffffff', { side: THREE.DoubleSide }), ivy));
  const runeRing = new THREE.Mesh(new THREE.TorusGeometry(R - 1.55, .12, 10, 90, Math.PI * 2 - 1.7), PM('#0a2a4a', { emissive: '#35a6ff', emissiveIntensity: 0 })); runeRing.position.set(0, CY, 0); runeRing.rotation.z = -Math.PI/2 + .85;   // open at the foot, so the vehicle drives through a clear gap
  portal.add(runeRing);
  const discMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, k: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec2 vUv; uniform float t,k; void main(){ vec2 p = vUv-.5; float r = length(p)*2.; float a = atan(p.y,p.x); float sw = sin(a*5.+r*14.-t*3.)*.5+.5; float rings = sin(r*30.-t*5.)*.5+.5; float core = smoothstep(1.,.0,r); vec3 col = mix(vec3(.05,.35,1.), vec3(.6,.95,1.), sw*rings*.7+core*.5); float edge = smoothstep(1.,.88,r); gl_FragColor = vec4(col, (.16+.28*sw)*edge*min(k,1.4)); }' });
  const disc = new THREE.Mesh(new THREE.CircleGeometry(R - 1.45, 64), discMat); disc.position.set(0, CY, 0); portal.add(disc);
  const portalLight = new THREE.PointLight('#3aa0ff', 0, 60, 1.5); portalLight.position.set(0, CY, 3); portal.add(portalLight);
  const sparkG = new THREE.BufferGeometry(), sp = new Float32Array(400 * 3); for (let i = 0; i < 400; i++) { const a = rnd(i) * 6.28, rr = (R - 1.4) * Math.sqrt(rnd(i + 1)); sp.set([Math.cos(a) * rr, CY + Math.sin(a) * rr, (rnd(i + 2) - .5) * 5], i * 3); }
  sparkG.setAttribute('position', new THREE.BufferAttribute(sp, 3)); const sparks = new THREE.Points(sparkG, new THREE.PointsMaterial({ color: '#9fe0ff', size: .16, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); portal.add(sparks);
  // ---- sky dome, biome-blended
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { j: { value: 0 } },
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 v; uniform float j; void main(){ float h = clamp(v.y,0.,1.); vec3 dTop=vec3(.95,.62,.4), dHor=vec3(.99,.84,.6), jTop=vec3(.22,.52,.9), jHor=vec3(.78,.9,.98); vec3 top=mix(dTop,jTop,j), hor=mix(dHor,jHor,j); vec3 c = mix(hor, top, pow(h,.55)); vec3 sd = normalize(vec3(.5,.35,-.8)); float s = max(dot(v,sd),0.); c += vec3(1.,.85,.6)*pow(s,60.)*.9 + vec3(1.,.8,.5)*pow(s,6.)*.18; gl_FragColor = vec4(pow(min(c, 1.), vec3(2.2)) * 1.25, 1.); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), skyMat); sc.add(sky);
  // ---- dust puffs (instanced), driven by car history
  const NP = 260, puffs = new THREE.InstancedMesh(boulder(6, 2), new THREE.MeshStandardMaterial({ color: '#e0b88a', transparent: true, opacity: .5, roughness: 1, depthWrite: false, flatShading: true }), NP); puffs.frustumCulled = false; sc.add(puffs);
  // fx: everything that is light, dust or glow, not solid geometry. The guide modes hide it (the prompt and keyframe carry the look).
  return { groundY, PZ, falls, fx: [sky, puffs, sparks, disc, runeRing, ...mists], update(t, camera, carPos, carZ) {
    wfMat.uniforms.t.value = t; discMat.uniforms.t.value = t; sparks.rotation.z = t * .2;
    const act = Math.min(1, Math.max(0, (t - 12) / 4)), flare = Math.max(0, 1 - Math.abs(t - 22.5) / 1.2) * .5;       // portal activation, flare as the car crosses
    discMat.uniforms.k.value = act * (1 + flare); portalLight.intensity = act * 160 * (1 + flare);
    for (const gl of glyphs) gl.material.emissiveIntensity = act * 2.2; runeRing.material.emissiveIntensity = act * 2.5; sparks.material.opacity = act * .9;
    const jmix = sstep(-38, -48, camera.position.z); skyMat.uniforms.j.value = jmix;
    sc.fog.density = .0085 + (.0032 - .0085) * jmix; sc.fog.color.setRGB(.98 + (.78 - .98) * jmix, .78 + (.9 - .78) * jmix, .58 + (.98 - .58) * jmix);
    const moving = carZ(t) > -41 ? 1 : 0; const m = new THREE.Matrix4(), q = new THREE.Quaternion(), pp = new THREE.Vector3(), ss = new THREE.Vector3();
    for (let i = 0; i < NP; i++) { const age = i * .0155, z = carZ(Math.max(0, t - age)), life = i / NP;
      pp.set((rnd(i + 900) - .5) * (1 + life * 5), .6 + life * 3 * rnd(i + 901), z + 2.8 + (rnd(i + 902) - .5) * 2); let sc2 = (.14 + life * .75) * (.5 + rnd(i + 77)) * moving * (t > .3 ? 1 : 0); if (pp.distanceTo(camera.position) < 9) sc2 = 0; ss.set(sc2, sc2 * .7, sc2); m.compose(pp, q, ss); puffs.setMatrixAt(i, m); }
    puffs.instanceMatrix.needsUpdate = true; puffs.material.opacity = .34;
  } };
}
