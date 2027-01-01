// Our own dragon, built from numbers (no third-party model). Units are metres: about 24 m long, wings about 27 m across at scale 1.
// Local axes: x forward, y up, z to its right. pose() rebuilds every surface, so there is no rig and nothing can drift between frames.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), D = Math.PI / 180, mix = (a, b, k) => a + (b - a) * k;
function tube(n, m) {                                                    // n rings of m points; colours: 0 back, 1 belly
  const g = new THREE.BufferGeometry(), ix = [], uv = [], col = new Float32Array(n * (m + 1) * 3);
  for (let i = 0; i < n; i++) for (let j = 0; j <= m; j++) { uv.push(j / m * 3, i * .55); if (i < n - 1 && j < m) { const a = i * (m + 1) + j, b = a + m + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); } }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * (m + 1) * 3), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(ix);
  return { g, n, m };
}
function loft(T, P, R, up, tint, belly = [2.1, 2.2, 2.0]) {                                       // P centres, R [half height, half width]
  const a = T.g.attributes.position.array, c = T.g.attributes.color.array, t = V(), s = V(), u = V(); let q = 0;
  for (let i = 0; i < T.n; i++) {
    t.subVectors(P[Math.min(i + 1, T.n - 1)], P[Math.max(i - 1, 0)]).normalize(); s.crossVectors(t, up).normalize(); u.crossVectors(s, t).normalize();
    for (let j = 0; j <= T.m; j++) { const w = j / T.m * 2 * Math.PI, cu = Math.cos(w), cs = Math.sin(w), h = R[i][0] * cu, d = R[i][1] * cs;
      a[q] = P[i].x + u.x * h + s.x * d; a[q + 1] = P[i].y + u.y * h + s.y * d; a[q + 2] = P[i].z + u.z * h + s.z * d;
      const b = tint ? THREE.MathUtils.smoothstep(-cu, .35, .8) : 0, dk = .82 + .18 * Math.sin(i * 1.7 + j * 2.3); c[q] = mix(1, belly[0], b) * dk; c[q + 1] = mix(1, belly[1], b) * dk; c[q + 2] = mix(1, belly[2], b) * dk; q += 3; } }
  T.g.attributes.position.needsUpdate = T.g.attributes.color.needsUpdate = true; T.g.computeVertexNormals();
}
function scales() {                                                      // bump map: overlapping scales
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#555'; x.fillRect(0, 0, 256, 256);
  for (let r = 17; r >= -1; r--) for (let k = -1; k < 9; k++) { const X = k * 32 + (r & 1 ? 16 : 0), Y = r * 16, g = x.createRadialGradient(X + 16, Y + 6, 2, X + 16, Y + 10, 19); g.addColorStop(0, '#fff'); g.addColorStop(.75, '#888'); g.addColorStop(1, '#111'); x.fillStyle = g; x.beginPath(); x.ellipse(X + 16, Y + 8, 16, 17, 0, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function veins() {                                                       // wing skin of the dragon lord: thin dark net on see-through violet, gold toward the edge
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, 'rgba(52,70,170,.96)'); g.addColorStop(.55, 'rgba(150,96,214,.86)'); g.addColorStop(1, 'rgba(255,206,120,.8)'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.strokeStyle = 'rgba(22,20,62,.95)'; const R = i => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); };
  const grow = (X, Y, a, w, n, k) => { if (n < 0) return; const L = 34 + 30 * R(k), X2 = X + Math.sin(a) * L, Y2 = Y + Math.cos(a) * L; x.lineWidth = w; x.beginPath(); x.moveTo(X, Y); x.lineTo(X2, Y2); x.stroke(); grow(X2, Y2, a + (R(k + 1) - .5) * .5, w * .84, n - 1, k * 1.7 + 3); if (R(k + 2) > .35) grow(X2, Y2, a + (R(k + 4) > .5 ? .75 : -.75), w * .6, n - 2, k * 2.3 + 7); };
  for (let i = 0; i < 9; i++) grow(28 + i * 57, 0, (R(i + 5) - .5) * .3, 5, 13, i * 13 + 1); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// lord: the crowned one (sapphire skin, gold belly, veined moth wings, two feelers with lights, leaf-shaped tail); look: { skin, web, horn } colours of an ordinary dragon
export function makeDragon({ clay = false, scale = 1, lord = false, look = {} } = {}) {
  const G = new THREE.Group(); G.scale.setScalar(scale); const bump = clay ? null : scales(), mat = (c, o = {}) => new THREE.MeshStandardMaterial(clay ? { color: '#9c9c9c', roughness: 1, side: o.side } : { color: c, roughness: .62, metalness: .05, ...o });
  const phys = (c, o) => clay ? mat(c, o) : new THREE.MeshPhysicalMaterial({ color: c, ...o }), belly = lord ? (clay ? [1.2, 1.2, 1.2] : [36, 5, .3]) : undefined, skin = lord ? phys('#24508f', { vertexColors: true, bumpMap: bump, bumpScale: 1.6, roughness: .38, metalness: .12, clearcoat: .5, clearcoatRoughness: .35, iridescence: .3, iridescenceIOR: 1.6, sheen: .5, sheenColor: '#7fd8ff' }) : mat(look.skin || '#74402f', { vertexColors: true, bumpMap: bump, bumpScale: 5 }), gold = phys('#e8b23c', { roughness: .22, metalness: .55, clearcoat: 1, emissive: clay ? '#000' : '#5a3500', emissiveIntensity: .5 }), gem = clay ? mat('#fff') : new THREE.MeshStandardMaterial({ color: '#2fd6c8', emissive: '#19e0d0', emissiveIntensity: .5, roughness: .15 }), horn = lord ? phys('#d9a441', { roughness: .35, metalness: .2, clearcoat: .5 }) : mat(look.horn || '#4a423c', { roughness: .4 }), web = lord && !clay ? new THREE.MeshPhysicalMaterial({ map: veins(), transparent: true, side: THREE.DoubleSide, roughness: .4, iridescence: 1, emissive: '#7a5cff', emissiveIntensity: .1, depthWrite: true, alphaTest: .05 }) : mat(look.web || '#97462f', { side: THREE.DoubleSide, roughness: .75, vertexColors: false }), dark = mat('#1c0d0c'), tooth = mat('#d9cfb8'), eye = clay ? mat('#fff') : new THREE.MeshStandardMaterial({ color: '#ffb01f', emissive: '#ff8a00', emissiveIntensity: .9 }); if (lord && !clay) { eye.color.set('#38e6dc'); eye.emissive.set('#12d8cf'); eye.emissiveIntensity = .35; eye.color.set('#1fb8b0'); }
  const add = (g, m, p = G) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; p.add(o); return o; };
  const NT = 13, NB = 6, NN = 10, body = tube(NT + NB + NN, 18); add(body.g, skin);
  const spikes = []; for (let i = 0; i < 30; i++) spikes.push(add(new THREE.ConeGeometry(.17, 1, 5).translate(0, .42, 0), horn));
  // ---- head, fixed shape
  const H = new THREE.Group(), J = new THREE.Group(); G.add(H); H.add(J); J.position.set(.1, -.12, 0);
  const fixed = (P, R, par, m = skin, sides = 12) => { const T = tube(P.length, sides); loft(T, P.map(p => V(...p)), R, V(0, 1, 0), m === skin, belly); return add(T.g, m, par); };
  fixed([[-.75, -.02, 0], [-.3, .1, 0], [.2, .2, 0], [.65, .17, 0], [1.1, .06, 0], [1.6, .02, 0], [2.0, .02, 0], [2.18, -.02, 0]], [[.5, .46], [.55, .56], [.46, .6], [.36, .47], [.25, .35], [.22, .3], [.18, .24], [.02, .03]], H);
  fixed([[-.35, -.12, 0], [.2, -.2, 0], [.9, -.2, 0], [1.5, -.18, 0], [1.88, -.15, 0]], [[.2, .44], [.2, .46], [.14, .32], [.12, .25], [.03, .05]], J);
  fixed([[.1, .02, 0], [.8, -.06, 0], [1.6, -.08, 0]], [[.05, .3], [.04, .24], [.03, .15]], J, dark, 8);
  for (const s of [-1, 1]) {
    if (lord) { fixed([[.1, .5, s * .34], [.15, 1.3, s * .62], [-.15, 2.1, s * .95], [-.75, 2.75, s * 1.3], [-1.5, 3.1, s * 1.6], [-2.3, 3.15, s * 1.8]], [.1, .085, .07, .055, .045, .035].map(v => [v, v]), H, horn, 8); add(new THREE.SphereGeometry(.15, 12, 10), gem, H).position.set(-2.4, 3.15, s * 1.83); fixed([[-.35, .1, s * .5], [-.95, .3, s * 1.0], [-1.7, .75, s * 1.35]], [[.02, .02], [.24, .05], [.01, .01]], H, web, 8); }
    else {
    fixed([[-.25, .42, s * .34], [-.85, .78, s * .5], [-1.5, .92, s * .62], [-2.15, .78, s * .66]], [[.17, .17], [.13, .13], [.08, .08], [.01, .01]], H, horn, 8);
    fixed([[-.35, .02, s * .5], [-.85, .02, s * .82], [-1.25, .14, s * .96]], [[.11, .11], [.07, .07], [.01, .01]], H, horn, 6);
    }
    fixed([[-.05, .5, s * .34], [.4, .48, s * .42], [.8, .32, s * .32]], [[.09, .12], [.1, .13], [.02, .04]], H, horn, 6);
    const e = add(new THREE.SphereGeometry(.1, 10, 8), eye, H); e.position.set(.52, .29, s * .42); if (lord) { e.scale.set(1.25, 1.05, .8); const u = add(new THREE.SphereGeometry(.1, 10, 8), dark, H); u.scale.set(.3, .95, .45); u.position.set(.56, .29, s * .475); }
    for (let k = 0; k < 7; k++) { const x = .75 + k * .19, w = mix(.34, .17, k / 6), a = add(new THREE.ConeGeometry(.035, k === 5 ? .3 : .17, 5), tooth, H); a.rotation.x = Math.PI; a.position.set(x, -.2, s * w); const b = add(new THREE.ConeGeometry(.03, .15, 5), tooth, J); b.position.set(x - .1, -.02, s * w * .85); }
  }
  if (lord) {                                                            // the crown: band, seven points, turquoise stones
    const C = new THREE.Group(); H.add(C); C.position.set(-.12, .56, 0); C.rotation.z = .16; const r0 = .56; add(new THREE.CylinderGeometry(r0 * 1.06, r0, .2, 40, 1, true).translate(0, .1, 0), gold, C).material.side = THREE.DoubleSide; for (const [y, k] of [[0, 1], [.2, 1.06]]) add(new THREE.TorusGeometry(r0 * k, .045, 8, 48).rotateX(Math.PI / 2).translate(0, y, 0), gold, C);
    for (let i = 0; i < 7; i++) { const a = i / 7 * 2 * Math.PI, h = i ? (i === 1 || i === 6 ? .74 : .6) : .98, P = new THREE.Group(); C.add(P); P.rotation.y = -a; const o = add(new THREE.ConeGeometry(.17, h, 4).scale(.45, 1, 1), gold, P); o.position.set(r0 * 1.1, .2 + h / 2, 0); o.rotation.z = -.16; const e = add(new THREE.OctahedronGeometry(i ? .085 : .15), gem, P); e.position.set(r0 * 1.1 + .13 * h + .03, .2 + h + .06, 0); const f = add(new THREE.SphereGeometry(i ? .06 : .1, 10, 8), gem, P); f.position.set(r0 * 1.08, .1, 0); }
    G.crown = C;
  }
  const blade = lord ? new THREE.Group() : null; if (blade) { G.add(blade); for (const [a, l] of [[0, 3.1], [.5, 2.4], [-.5, 2.4]]) { const o = add(new THREE.SphereGeometry(1, 20, 10).scale(l / 2, .07, .42).translate(l / 2 - .1, 0, 0), a ? web : gold, blade); o.rotation.y = a; } }
  // ---- wings
  const W = [-1, 1].map(side => { const bones = [tube(9, 8), ...Array.from({ length: 4 }, () => tube(8, 6))]; bones.forEach((b, i) => add(b.g, i ? horn : skin));
    const A = 9, B = 12, S = [0, 1, 2, 3].map(() => { const g = new THREE.BufferGeometry(), ix = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(A * B * 3), 3)); for (let i = 0; i < A - 1; i++) for (let j = 0; j < B - 1; j++) { const p = i * B + j; ix.push(p, p + 1, p + B, p + B, p + 1, p + B + 1); } g.setIndex(ix); const uv = []; for (let i = 0; i < A; i++) for (let j = 0; j < B; j++) uv.push(i / (A - 1), 1 - j / (B - 1)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); add(g, web); return g; });
    return { side, bones, S, A, B }; });
  const L = []; for (const side of [-1, 1]) for (const hind of [1, 0]) { const T = tube(9, 10); add(T.g, skin); const foot = new THREE.Group(); G.add(foot); for (const k of [-1, 0, 1, 2]) { const back = k === 2; const c = tube(5, 6); loft(c, back ? [V(0, .1), V(-.3, .12), V(-.5, .02), V(-.62, -.12), V(-.66, -.2)] : [V(.1, .1, k * .15), V(.45, .22, k * .32), V(.8, .1, k * .46), V(1.02, -.06, k * .52), V(1.12, -.22, k * .54)], [[.2, .18], [.17, .16], [.12, .12], [.07, .07], [.01, .01]], V(0, 1, 0)); add(c.g, back ? horn : skin, foot); } L.push({ side, hind, T, foot }); }
  const OPEN = [[0, 0, 0], [3.3, -1.0, .1], [6.7, 1.9, 0], [13.6, -.9, 0], [12.4, -5.6, 0], [9.2, -7.9, 0], [5.4, -7.6, 0]], SHUT = [[0, 0, 0], [1.5, -2.5, .9], [2.1, 1.2, 2.3], [2.3, -8.6, 1.5], [2.0, -8.1, 1.1], [1.7, -7.2, .6], [1.4, -6.0, .1]];
  // neckA/neckY/tailA/tailY(k): world pitch and side angle at k = 0 (body) .. 1 (tip), so a movement can travel along neck and tail like a wave
  const BONE = OPEN.map((v, i) => { const o = [0, 0, 1, 2, 2, 2, 2][i]; return [OPEN, SHUT].map(T => Math.hypot(...T[i].map((x, q) => x - T[o][q]))); });   // bones keep their length while a wing folds
  const quat = p => new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -p.yaw * D).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), p.pitch * D)).multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), p.roll * D));
  const bend = (p, x, y, z = 0) => V(x, y + (p.arch || 0) * x * x * .16, z + (p.curl || 0) * x * x * .16);   // the trunk bends like a bow, it is not a box
  const rTail = k => mix(.86, .06, k ** .85), tailLine = p => { let c = bend(p, -2.3, .05); const o = []; for (let i = 1; i <= NT; i++) { const k = i / NT, a = (p.tailA(k) + p.pitch) * D, y = p.tailY(k) * D; c = c.clone().add(V(-Math.cos(a) * Math.cos(y), Math.sin(a), Math.sin(y) * Math.cos(a)).multiplyScalar(.9)); o.push(c); } return o; };
  G.tail = p => { const q = quat(p); return tailLine(p).map((c, i) => ({ p: c.multiplyScalar(scale).applyQuaternion(q).add(p.pos), r: rTail((i + 1) / NT) * scale })); };   // world positions, for the physics
  // p: pos, yaw, pitch, roll (deg), neck [base, top, head] and tail [base, tip] as world angles, look and swing (deg), flap, bend, fold, jaw, squash, legs(q) -> foot target
  G.pose = p => {
    const Q = quat(p); G.position.copy(p.pos); G.quaternion.copy(Q);
    const P = [], R = [], br = 1 + .02 * Math.sin(p.t * 2.6), tail = tailLine(p); let c;
    tail.reverse().forEach((q, i) => { const k = 1 - i / NT, r = rTail(k); P.push(q); R.push([r, r * .92]); });
    [[-2.3, .05, .95, .85], [-1.4, .1, 1.18, 1.06], [-.4, .02, 1.28, 1.12], [.7, .05, 1.42, 1.22], [1.7, .22, 1.3, 1.12], [2.5, .5, .98, .84]].forEach(q => { P.push(bend(p, q[0], q[1] - p.squash * .3)); R.push([q[2] * br, q[3] * br]); });
    c = bend(p, 2.5, .5 - p.squash * .3); let last = V(1, 0, 0);
    for (let i = 1; i <= NN; i++) { const k = i / NN, a = (p.neckA(k) - p.pitch) * D, y = p.neckY(k) * D; last = V(Math.cos(a) * Math.cos(y), Math.sin(a), Math.sin(y) * Math.cos(a)); c = c.clone().add(last.clone().multiplyScalar(.62)); P.push(c); const r = mix(.82, .44, k ** .7); R.push([r, r * .88]); }
    loft(body, P, R, V(0, 1, .0001), true, belly); if (blade) { const d = P[0].clone().sub(P[1]).normalize(); blade.position.copy(P[0]); blade.quaternion.setFromUnitVectors(V(1, 0, 0), d); }
    spikes.forEach((s, i) => { const f = 1.5 + i / 29 * (P.length - 4), a = Math.floor(f), k = f - a, q = P[a].clone().lerp(P[a + 1], k), t = P[a + 1].clone().sub(P[a]).normalize(), u = V().crossVectors(V().crossVectors(t, V(0, 1, 0)).normalize(), t).normalize(), r = mix(R[a][0], R[a + 1][0], k); s.position.copy(q).addScaledVector(u, r * .9); s.quaternion.setFromUnitVectors(V(0, 1, 0), u.addScaledVector(t, -.55).normalize()); const h = .35 + 1.0 * Math.sin(Math.PI * Math.min(1, (i + 2) / 31)) ; s.scale.set(1, lord ? h * .22 : h, 1); });
    H.position.copy(c).addScaledVector(last, .45); { const a = (p.head - p.pitch) * D, y = p.neckY(1) * D, x = V(Math.cos(a) * Math.cos(y), Math.sin(a), Math.sin(y) * Math.cos(a)), z = V().crossVectors(x, V(0, 1, 0)).normalize(), u = V().crossVectors(z, x); H.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, u, z)); } J.rotation.z = -p.jaw * D;
    for (const w of W) {
      const M = p.wing(w.side), at = (i, k) => OPEN[i].map((o, q) => mix(o, SHUT[i][q], k)), foldOf = i => i < 3 ? M.fold : M.hand[i - 3];
      // the wing is a bent line, not a board: every stretch has its own angle, added up from shoulder to tip, so its length never changes
      const NC = 28, LC = 14.5, CV = [[0, 0]], cs = Math.cos(M.sweep * D), sn = Math.sin(M.sweep * D); for (let i = 0; i < NC; i++) { const a = M.angle((i + .5) / NC * LC / 13.6) * D; CV.push([CV[i][0] + Math.cos(a) * LC / NC, CV[i][1] + Math.sin(a) * LC / NC]); }
      const pt = ([s0, f0, h]) => { const s = s0 * cs - f0 * sn, f = f0 * cs + s0 * sn, q = Math.max(0, Math.min(NC - 1e-6, s / LC * NC)), i = Math.floor(q), k = q - i + (s < 0 ? s / LC * NC : 0), u = Math.max(0, s / 13.6), a = M.angle(u) * D, tw = M.twist(u), off = h - f * Math.sin(tw); return bend(p, 1.75, 0).add(V(f * Math.cos(tw), .75 + CV[i][1] + (CV[i + 1][1] - CV[i][1]) * k + off * Math.cos(a), w.side * (.75 + CV[i][0] + (CV[i + 1][0] - CV[i][0]) * k - off * Math.sin(a)))); };
      const K = OPEN.map((_, i) => at(i, foldOf(i))), _ = [[1, 0], [2, 1], [3, 2], [4, 2], [5, 2], [6, 2]].reduce((A, [i, o]) => { const g = foldOf(i), d = at(i, g).map((v, q) => v - at(o, g)[q]), l = Math.hypot(...d), L = mix(BONE[i][0], BONE[i][1], g); K[i] = K[o].map((v, q) => v + d[q] / l * L); return A; }, 0), line = (a, b, k, bow) => a.map((v, i) => mix(v, b[i], k) + (i === 0 ? bow * Math.sin(Math.PI * k) : 0)), arm = k => k < .5 ? line(K[0], K[1], k * 2, 0) : line(K[1], K[2], k * 2 - 1, 0), fin = i => k => line(K[2], K[3 + i], k, (.9 - i * .25) * (1 - M.fold)), hip = [.05, -4.6, -.35], inner = k => k < .3 ? line(K[2], K[1], k / .3, 0) : k < .62 ? line(K[1], K[0], (k - .3) / .32, 0) : line(K[0], hip, (k - .62) / .38, 0);
      loft(w.bones[0], Array.from({ length: 9 }, (_, i) => pt(arm(i / 8))), Array.from({ length: 9 }, (_, i) => { const r = [.5, .42, .34, .3, .32, .27, .23, .2, .03][i]; return [r, r]; }), V(1, .01, 0));
      for (let i = 0; i < 4; i++) loft(w.bones[i + 1], Array.from({ length: 8 }, (_, k) => pt(fin(i)(k / 7))), Array.from({ length: 8 }, (_, k) => { const r = mix(.15, .03, k / 7); return [r, r]; }), V(1, .02, .3));
      for (let i = 0; i < 4; i++) { const a = fin(i), b = i < 3 ? fin(i + 1) : inner, arr = w.S[i].attributes.position.array; let q = 0;
        for (let m = 0; m < w.A; m++) for (let n = 0; n < w.B; n++) { const k = m / (w.A - 1), sc = 1 - ((lord ? .4 : .2) - .08 * M.fold) * Math.sin(Math.PI * k), z = n / (w.B - 1) * sc, c0 = a(z), c1 = b(z), s = c0.map((v, r) => mix(v, c1[r], k)); s[2] += (M.billow(s[0] / 13.6) * 1.35 + M.flutter * Math.sin(p.t * 13 - z * 6 + i * 1.7) * z) * Math.sin(Math.PI * k) * z; const o = pt(s); arr[q++] = o.x; arr[q++] = o.y; arr[q++] = o.z; }
        w.S[i].attributes.position.needsUpdate = true; w.S[i].computeVertexNormals(); }
    }
    const inv = Q.clone().invert();
    for (const l of L) { const a = bend(p, l.hind ? -1.75 : 1.95, -.35 - p.squash * .3, l.side * .92), world = p.legs(l.side, l.hind), b = world.pos.clone().sub(p.pos).applyQuaternion(inv).divideScalar(scale).lerp(V(...world.local), 1 - world.w), d = b.clone().sub(a), U = l.hind ? 2.25 : 2.1, len = Math.min(d.length(), 2 * U * .995); l.stretch = d.length() / (2 * U); if (d.length() > len) b.copy(a).addScaledVector(d.normalize(), len); d.copy(b).sub(a).normalize();
      const pole = V(l.hind ? 1 : -1, .15, l.side * .35); pole.addScaledVector(d, -pole.dot(d)).normalize(); const kn = a.clone().add(b).multiplyScalar(.5).addScaledVector(pole, Math.sqrt(Math.max(.01, U * U - len * len / 4)));
      const C = [a.clone().add(V(0, .25, -l.side * .62)), a.clone().lerp(kn, .3), a.clone().lerp(kn, .65), a.clone().lerp(kn, .92), kn, kn.clone().lerp(b, .12), kn.clone().lerp(b, .45), kn.clone().lerp(b, .8), b], r = l.hind ? [.3, .74, .55, .38, .34, .33, .28, .2, .2] : [.2, .6, .45, .32, .29, .29, .25, .18, .18]; loft(l.T, C, r.map(q => [q, q * .8]), V(.3, .02, 1), true, belly);
      l.foot.position.copy(b); const flat = inv.clone().multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), -p.yaw * D)), hang = new THREE.Quaternion().setFromAxisAngle(V(0, 0, 1), -.9); l.foot.quaternion.copy(hang).slerp(flat, world.w); l.foot.scale.setScalar(l.hind ? 1.1 : .95); }
    G.updateMatrixWorld(true);
  };
  G.magic = v => { if (clay || !lord) return; gem.emissiveIntensity = .5 + 5 * v; eye.emissiveIntensity = .35 + 2.5 * v; web.emissiveIntensity = .1 + .5 * v; };   // 0 .. 1: crown, eyes and wings glow
  G.legs = L; G.tips = () => W.map(w => { const a = w.bones[1].g.attributes.position; return V(a.getX(a.count - 1), a.getY(a.count - 1), a.getZ(a.count - 1)).applyMatrix4(G.matrixWorld); }); return G;
}
