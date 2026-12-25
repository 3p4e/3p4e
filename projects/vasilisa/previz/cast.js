// Low-poly cast for story 32 (Vasilisa and Baba Yaga). Every figure faces +z, feet at y=0; +x is the figure's own left.
// Joints: hip lean/turn, head yaw/pitch, two-bone IK arms (give hand targets in the figure's own space, metres at real size).
import * as THREE from 'three';
import { FM, merge, tf, rnd, n3, displace } from '/lib/detail.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const mesh = (g, m, cast = true) => { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; };
export const DS = { side: THREE.DoubleSide };
const lathe = (pts, seg = 16, a0 = 0, al = Math.PI * 2, fold = 0, nf = 9) => displace(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg, a0, al), v => { if (!fold) return; const a = Math.atan2(v.x, v.z), y0 = pts[0][1], y1 = pts[pts.length - 1][1], t = 1 - (v.y - y0) / (y1 - y0), k = 1 + fold * Math.sin(a * nf) * t; v.x *= k; v.z *= k; });
const HR = .13;
const headShape = v => { v.normalize(); const y = v.y, f = v.z; let x = v.x * .86, z = v.z; if (y < -.1) { const t = Math.min(1, (-.1 - y) / .9); x *= 1 - .48 * t; z *= f > 0 ? 1 - .06 * t : 1 - .35 * t; }
  const sock = Math.exp(-((Math.abs(v.x) - .4) ** 2 + (y - .1) ** 2) / .02) * (f > 0 ? 1 : 0); z -= sock * .1; if (f > 0 && Math.abs(y + .22) < .2) z += .03 * (1 - Math.abs(v.x) * 2); return v.set(x, y * 1.18, z).multiplyScalar(HR); };
const headGeo = () => displace(new THREE.IcosahedronGeometry(1, 5), headShape);
// shell around the head with the face cut out (hair, scarf)
const shell = (s, cut, dy = 0) => { const g = displace(new THREE.IcosahedronGeometry(1, 5), v => { headShape(v); v.multiplyScalar(s); v.y += dy; }).toNonIndexed(), p = g.attributes.position, out = [];
  for (let i = 0; i < p.count; i += 3) { const c = V(0, 0, 0); for (let k = 0; k < 3; k++) c.add(V(p.getX(i + k), p.getY(i + k), p.getZ(i + k))); c.multiplyScalar(1 / 3); if (cut(c)) continue; for (let k = 0; k < 3; k++) out.push(p.getX(i + k), p.getY(i + k), p.getZ(i + k)); }
  const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(out, 3)); q.computeVertexNormals(); return q; };
const chain = (pts, r0, r1, n) => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p))), L = []; for (let i = 0; i <= n; i++) { const t = i / n, q = c.getPoint(t); L.push(tf(new THREE.IcosahedronGeometry(1, 1), q.x, q.y, q.z, 0, i * .8, 0, r0 + (r1 - r0) * t)); } return merge(L); };
const hand = point => { const L = [tf(new THREE.BoxGeometry(.07, .075, .03), 0, .035, 0)]; for (let i = 0; i < 4; i++) { const ext = !point || i === 0; L.push(tf(new THREE.BoxGeometry(.015, ext ? .075 : .035, .02), -.026 + i * .0175, ext ? .105 : .08, ext ? .004 : .018, ext ? .12 : .9)); } L.push(tf(new THREE.BoxGeometry(.018, .06, .02), -.046, .05, .008, 0, 0, .5)); return merge(L); };
const seg = (m, A, B) => { const d = B.clone().sub(A), l = d.length(); m.position.copy(A); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.scale.y = l; };

export function person(o = {}) {
  const g = new THREE.Group(), P = { g, o }, H = 1.8, k = (o.h || 1.7) / H, w = o.w || 1; g.userData.person = P;
  const inner = new THREE.Group(); inner.scale.setScalar(k); g.add(inner);
  const skin = FM(o.skin || '#e9bd98', { roughness: .75 }), dress = FM(o.dress || '#a32a2a', DS), sleeve = FM(o.sleeve || o.dress || '#a32a2a', DS), trim = FM(o.trim || '#d4a23a', { roughness: .45, metalness: .35 }), hair = FM(o.hair || '#7a4a22', DS);
  // lower body
  const lower = new THREE.Group(); inner.add(lower); const sk = (o.skirt || 1) * w;
  lower.add(mesh(lathe([[.40 * sk, .03], [.385 * sk, .12], [.31 * sk, .42], [.225 * sk, .76], [.155 * w, .99]], 30, 0, Math.PI * 2, .085, 10), dress));
  lower.add(mesh(lathe([[.413 * sk, .05], [.402 * sk, .13]], 30, 0, Math.PI * 2, .085, 10), trim));
  if (o.panel) lower.add(mesh(lathe([[.418 * sk, .05], [.40 * sk, .13], [.322 * sk, .42], [.236 * sk, .76], [.165 * w, .99]], 3, -.2, .4), FM(o.panel, DS)));
  if (o.apron) lower.add(mesh(lathe([[.355 * sk, .32], [.325 * sk, .42], [.24 * sk, .76], [.17 * w, .98]], 8, -.62, 1.24), FM(o.apron, DS)));
  const boots = [-1, 1].map(s => { const b = mesh(tf(new THREE.BoxGeometry(.1, .1, .25, 2, 2, 3), s * .1, .05, .06), FM(o.boot || '#3a2418')); inner.add(b); return b; });
  // torso (pivot at the hip)
  const torso = new THREE.Group(); torso.position.y = .98; inner.add(torso); P.torso = torso;
  const tg = lathe([[.155 * w, 0], [.15 * w, .08], [.172 * w, .22], [.182 * w, .33], [.165 * w, .43], [.085, .495], [.05, .51]], 16); tg.scale(1, 1, .76); tg.computeVertexNormals(); torso.add(mesh(tg, FM(o.top || o.dress || '#a32a2a', DS)));
  torso.add(mesh(tf(new THREE.TorusGeometry(.156 * w, .016, 5, 16), 0, .01, 0, Math.PI / 2).scale(1, 1, .8), trim));
  if (o.panel) torso.add(mesh(tf(new THREE.BoxGeometry(.075, .44, .02), 0, .22, .134 * w, -.03), FM(o.panel)));
  torso.add(mesh(tf(new THREE.CylinderGeometry(.046, .055, .12, 9), 0, .54, .004), skin));
  // arms
  P.arm = {}; for (const [n, s] of [['L', 1], ['R', -1]]) { const S = V(s * .172 * w, .415, 0), up = mesh(tf(new THREE.CylinderGeometry(.052, .062, 1, 9, 2), 0, .5, 0), sleeve), lo = mesh(merge([tf(new THREE.CylinderGeometry(o.cuff || .058, .05, .86, 9, 2), 0, .43, 0)]), sleeve), cf = mesh(tf(new THREE.CylinderGeometry((o.cuff || .058) + .006, (o.cuff || .058) + .004, .1, 9), 0, .82, 0), trim), h1 = mesh(hand(false), skin), h2 = mesh(hand(true), skin); lo.add(cf); h2.visible = false;
    torso.add(mesh(tf(new THREE.IcosahedronGeometry(.075, 1), S.x, S.y - .005, 0), sleeve)); torso.add(up, lo, h1, h2); if (s > 0) { h1.scale.x = -1; h2.scale.x = -1; } P.arm[n] = { s, S, up, lo, h1, h2 }; }
  // head
  const head = new THREE.Group(); head.position.set(0, .575, .01); torso.add(head); P.head = head; const hc = new THREE.Group(); hc.position.set(0, .125, .012); hc.scale.setScalar(o.headScale || 1.06); head.add(hc); P.hc = hc;
  hc.add(mesh(headGeo(), skin)); const old = o.old || 0, nl = o.nose || 1;
  hc.add(mesh(displace(new THREE.ConeGeometry(.0185, .05, 5, 2), v => { v.z += (.025 - v.y) * .42 * nl; if (nl > 1.4 && v.y < 0) v.y -= .012 * nl; }).translate(0, -.012, .118), skin));
  if (nl > 1.4) hc.add(mesh(tf(new THREE.ConeGeometry(.017, .075, 5), 0, -.034, .15, 2.25), skin));
  P.eyes = []; P.brow = []; for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * .046, .014, .107); e.rotation.y = s * .22; e.add(mesh(new THREE.IcosahedronGeometry(.0195, 2).scale(1.18, .8, .5), FM('#f7f1e6', { roughness: .3, ...(o.eyeGlow ? { emissive: o.eyeGlow, emissiveIntensity: .7 } : {}) }), false)); e.add(mesh(new THREE.IcosahedronGeometry(.0105, 1).scale(1, 1.05, .5).translate(0, 0, .008), FM(o.eye || '#3b5b45', { roughness: .2 }), false)); e.add(mesh(new THREE.IcosahedronGeometry(.0052, 1).scale(1, 1, .5).translate(0, 0, .0125), FM('#0d0b0b'), false));
    e.add(mesh(new THREE.BoxGeometry(.05, .008, .014).translate(0, .017, .003), FM(o.lash || '#33231c'), false)); hc.add(e); P.eyes.push(e);
    const b = mesh(new THREE.BoxGeometry(.05, .0095 + old * .005, .014), FM(o.browC || o.hair || '#5a3518')); b.position.set(s * .047, .054, .115); b.rotation.set(0, s * .3, s * (o.browTilt ?? -.03)); hc.add(b); P.brow.push(b);
    hc.add(mesh(tf(new THREE.IcosahedronGeometry(.022, 1).scale(.45, 1.15, .8), s * .112, .0, -.005), skin)); if (old) hc.add(mesh(tf(new THREE.BoxGeometry(.006, .05, .008), s * .04, -.05, .108, 0, 0, s * .45), FM('#a67b5e'))); }
  P.mouth = mesh(merge([new THREE.BoxGeometry(.044, .0085, .012), tf(new THREE.BoxGeometry(.034, .009, .012), 0, -.0085, -.001)]), FM(o.lip || '#b4574f'), false); P.mouth.position.set(0, -.069, .1105); hc.add(P.mouth);
  P.corner = [-1, 1].map(s => { const c = mesh(new THREE.BoxGeometry(.016, .007, .01), FM(o.lip || '#b4574f'), false); c.position.set(s * .026, -.069, .106); hc.add(c); return c; });
  if (o.chin) hc.add(mesh(tf(new THREE.ConeGeometry(.026, .07, 5), 0, -.125, .1, 2.0), skin));
  // hair and headwear
  const face = c => c.z > .02 && c.y < .083 - Math.abs(c.x) * .35 && Math.abs(c.x) < .112;
  const hs = o.hairStyle || 'braid';
  if (hs !== 'none') hc.add(mesh(shell(1.1, face, .004), hair));
  if (hs === 'braid') { torso.add(mesh(chain([[.03, .60, -.09], [.12, .5, -.02], [.13, .37, .13], [.11, .18, .165], [.1, -.03, .17]], .037, .023, 15), hair)); torso.add(mesh(tf(new THREE.IcosahedronGeometry(.032, 1), .1, -.06, .17), FM(o.ribbon || '#c02a2a'))); }
  if (hs === 'girl') for (const s of [-1, 1]) { torso.add(mesh(chain([[s * .1, .64, -.03], [s * .15, .52, .03], [s * .14, .34, .13]], .034, .02, 9), hair)); torso.add(mesh(tf(new THREE.IcosahedronGeometry(.036, 1), s * .14, .31, .135), FM(o.ribbon || '#c02a2a'))); }
  if (hs === 'bun') hc.add(mesh(tf(new THREE.IcosahedronGeometry(.07, 2), 0, .1, -.12), hair));
  if (hs === 'loose' || hs === 'long') { const l = hs === 'long' ? .22 : .34; hc.add(mesh(displace(lathe([[.125, -l], [.135, -.1], [.12, .05]], 16, 1.15, Math.PI * 2 - 2.3), v => { v.z = v.z * .9 - .012; }), hair)); }
  if (hs === 'wild') { const L = []; for (let i = 0; i < 90; i++) { const a = 1.0 + rnd(i) * 4.28, l = .24 + rnd(i + 9) * .24, y = .11 - rnd(i + 3) * .17; L.push(tf(new THREE.ConeGeometry(.026, l, 4).translate(0, l / 2, 0), 0, 0, 0, 2.3 + rnd(i + 5) * .65, 0, 0).applyMatrix4(new THREE.Matrix4().makeRotationY(a)).translate(Math.sin(a) * .1, y, Math.cos(a) * .1)); } hc.add(mesh(merge(L), hair)); }
  if (o.scarf) { hc.add(mesh(shell(1.2, c => c.z > .03 && c.y < .088 - Math.abs(c.x) * .3 && Math.abs(c.x) < .1, .004), FM(o.scarf, DS))); hc.add(mesh(merge([tf(new THREE.IcosahedronGeometry(.032, 1), 0, -.168, .07), tf(new THREE.ConeGeometry(.034, .13, 4), .03, -.225, .085, .2, 0, .35), tf(new THREE.ConeGeometry(.034, .13, 4), -.03, -.225, .085, .2, 0, -.35)]), FM(o.scarf))); torso.add(mesh(lathe([[.225, .3], [.17, .45], [.075, .54]], 14).scale(1, 1, .86), FM(o.scarf, DS))); }
  if (o.kokoshnik) { const s = new THREE.Shape(); s.moveTo(-.135, -.02); s.quadraticCurveTo(-.185, .14, 0, .235); s.quadraticCurveTo(.185, .14, .135, -.02); s.quadraticCurveTo(0, .1, -.135, -.02); const e = new THREE.ExtrudeGeometry(s, { depth: .022, bevelEnabled: false, curveSegments: 9 }); hc.add(mesh(tf(e, 0, .055, .028, -.2), FM(o.kokoshnik))); const L = []; for (let i = 0; i <= 12; i++) { const a = Math.PI * (i / 12), x = Math.cos(a) * .148, y = .045 + Math.sin(a) * .185; L.push(tf(new THREE.IcosahedronGeometry(.0125, 0), x, y + .01, .05 - y * .18)); } hc.add(mesh(merge(L), trim)); }
  if (o.horned) { hc.add(mesh(displace(new THREE.CylinderGeometry(.15, .118, .15, 12, 3), v => { v.y += Math.abs(v.x) * .55; v.z *= .86; }).translate(0, .165, -.02), FM(o.horned, DS))); hc.add(mesh(tf(new THREE.TorusGeometry(.12, .013, 5, 14), 0, .098, -.006, Math.PI / 2 - .12), trim)); }
  if (o.furhat) { hc.add(mesh(displace(new THREE.TorusGeometry(.115, .042, 7, 16), v => v.multiplyScalar(1 + (n3(v.x * 60, v.y * 60, v.z * 60) - .5) * .16)).rotateX(Math.PI / 2 - .1).translate(0, .098, -.006), FM(o.fur || '#4a3324'))); hc.add(mesh(new THREE.SphereGeometry(.112, 10, 6, 0, 6.3, 0, 1.57).translate(0, .11, -.01), FM(o.furhat))); }
  if (o.crown) { const L = [new THREE.CylinderGeometry(.128, .12, .055, 14, 1, true)]; for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283; L.push(tf(new THREE.ConeGeometry(.026, .1, 4), Math.sin(a) * .126, .068, Math.cos(a) * .126)); L.push(tf(new THREE.IcosahedronGeometry(.015, 0), Math.sin(a) * .13, .13, Math.cos(a) * .13)); } hc.add(mesh(merge(L).translate(0, .105, -.004), FM('#e0ae3c', { roughness: .3, metalness: .6, ...DS }))); }
  if (o.beard) { const l = o.beard; hc.add(mesh(displace(new THREE.ConeGeometry(.09, l, 11, 6), v => { v.y = -v.y; const t = (v.y + l / 2) / l; v.z = v.z * .62 + (1 - t) * .02; const r = 1 + .16 * Math.sin(Math.atan2(v.x, v.z) * 7); v.x *= r; }).translate(0, -.085 - l / 2 + .035, .066), FM(o.beardC || o.hair, DS))); hc.add(mesh(merge([-1, 1].map(s => tf(new THREE.ConeGeometry(.015, .07, 5), s * .028, -.055, .122, 0, 0, s * 1.9))), FM(o.beardC || o.hair))); P.mouth.position.z += .004; }
  // outer wear
  if (o.shawl) { torso.add(mesh(displace(lathe([[.285, .1], [.275, .2], [.235, .34], [.15, .45], [.085, .535]], 22, .32, Math.PI * 2 - .64), v => { const a = Math.atan2(v.x, v.z); v.multiplyScalar(1 + .03 * Math.sin(a * 11)); v.z *= .8; if (v.y < .25) v.y -= Math.cos(a) * -.05 + .03 * Math.sin(a * 5); }), FM(o.shawl, DS))); torso.add(mesh(tf(new THREE.IcosahedronGeometry(.035, 1), 0, .36, .16), FM(o.shawl))); }
  if (o.cloak) { P.cloak = mesh(lathe([[.52 * w, .06], [.47 * w, .3], [.36 * w, .85], [.27 * w, 1.25], [.17, 1.44], [.09, 1.52]], 30, .75, Math.PI * 2 - 1.5, .06, 12).scale(1, 1, .9), FM(o.cloak, DS)); inner.add(P.cloak); }
  if (o.collar) torso.add(mesh(displace(new THREE.TorusGeometry(.13, .052, 7, 18), v => v.multiplyScalar(1 + (n3(v.x * 50, v.y * 50, v.z * 50) - .5) * .18)).rotateX(Math.PI / 2 - .12).translate(0, .47, .0), FM(o.collar)));
  if (o.veil) inner.add(mesh(lathe([[.5, .05], [.42, .5], [.3, 1.1], [.17, 1.62], [.13, 1.76]], 24, 1.35, Math.PI * 2 - 2.7, .05, 9), FM(o.veil, DS)));
  if (o.rags) { const L = []; for (let i = 0; i < 40; i++) { const a = .8 + i / 40 * 4.7, y = .16 + rnd(i + 5) * .75, r = (.545 - .2 * y) * w, l = .16 + rnd(i) * .22; L.push(new THREE.ConeGeometry(.07, l, 3).scale(1, 1, .25).rotateX(Math.PI - .15).rotateY(a).translate(Math.sin(a) * r, y, Math.cos(a) * r * .9)); } inner.add(mesh(merge(L), FM(o.rags, DS))); }
  // ---- posing
  P.st = { L: [.25, .84, .09], R: [-.25, .84, .09], lean: 0, turn: 0, side: 0, yaw: 0, pitch: 0, roll: 0, eye: 1, smile: 0, browUp: 0, pointR: 0, pointL: 0, crouch: 0, swing: 0 };
  const inv = new THREE.Matrix4();
  P.apply = () => { const s = P.st; torso.rotation.set(s.lean, s.turn, s.side); torso.position.y = .98 - s.crouch; lower.scale.y = 1 - s.crouch / .98; lower.rotation.x = s.swing * .05; if (P.cloak) { P.cloak.rotation.x = s.lean * .45 - Math.abs(s.swing) * .05; P.cloak.scale.y = 1 - s.crouch / 1.5; }
    head.rotation.set(s.pitch, s.yaw, s.roll, 'YXZ'); boots[0].position.z = s.swing * .2; boots[1].position.z = -s.swing * .2; boots.forEach((b, i) => b.position.y = Math.max(0, (i ? -1 : 1) * s.swing2 || 0) * .07);
    torso.updateMatrix(); inv.copy(torso.matrix).invert();
    for (const n of ['L', 'R']) { const a = P.arm[n], T = V(...s[n]).multiplyScalar(1 / k).applyMatrix4(inv), A = .27, B = .25, d = T.clone().sub(a.S), l = Math.min(d.length(), (A + B) * .995); d.normalize(); const x = (A * A - B * B + l * l) / (2 * l), h = Math.sqrt(Math.max(0, A * A - x * x)), pole = V(a.s * .75, -1, -.55); pole.addScaledVector(d, -pole.dot(d)).normalize();
      const E = a.S.clone().addScaledVector(d, x).addScaledVector(pole, h), W = a.S.clone().addScaledVector(d, l); seg(a.up, a.S, E); seg(a.lo, E, W); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), W.clone().sub(E).normalize()), p = s['point' + n]; a.h1.visible = !p; a.h2.visible = !!p; for (const m of [a.h1, a.h2]) { m.position.copy(W).addScaledVector(W.clone().sub(E).normalize(), -.03); m.quaternion.copy(q); } }
    P.eyes.forEach(e => e.scale.y = s.eye); P.corner.forEach(c => { c.position.y = -.069 + s.smile * .009; c.rotation.z = Math.sign(c.position.x) * s.smile * .6; }); P.brow.forEach(b => b.position.y = .054 + s.browUp * .012); };
  P.pose = a => { Object.assign(P.st, a); P.apply(); return P; }; P.at = (x, z, deg = 0, y = 0) => { g.position.set(x, y, z); g.rotation.y = deg * Math.PI / 180; return P; };
  // walk: distance travelled drives the stride, so feet do not slide
  P.walk = (dist, run = 0) => { const st = run ? 1.05 : .62, ph = dist / st * Math.PI, s = Math.sin(ph), a = run ? .3 : .16; inner.position.y = Math.abs(Math.cos(ph)) * (run ? .06 : .025); P.st.swing = s; P.st.swing2 = Math.cos(ph); return { s, armL: [.25, .9 + (run ? .16 : 0), .1 - s * a], armR: [-.25, .9 + (run ? .16 : 0), .1 + s * a] }; };
  P.apply(); return P; }

// ---- the wooden doll: 24 cm, turned wood with a painted face
export function doll() { const g = new THREE.Group(), wood = FM('#b9793c', { roughness: .6 }), red = FM('#b4282a'), glow = FM('#ffd36a', { emissive: '#ffb52e', emissiveIntensity: 1.2 });
  g.add(mesh(lathe([[.045, 0], [.058, .02], [.055, .07], [.036, .115], [.026, .135]], 14), red)); g.add(mesh(lathe([[.0585, .022], [.0575, .036]], 14), FM('#e0b04a'))); g.add(mesh(lathe([[.0385, .108], [.03, .13]], 14), FM('#e0b04a')));
  for (const s of [-1, 1]) g.add(mesh(tf(new THREE.CylinderGeometry(.011, .013, .075, 7), s * .049, .085, .008, .25, 0, s * .35), wood));
  const h = new THREE.Group(); h.position.y = .172; g.add(h); h.add(mesh(new THREE.IcosahedronGeometry(.042, 3).scale(1, 1.05, .97), wood)); h.add(mesh(displace(new THREE.SphereGeometry(.0475, 14, 10, 0, 6.3, 0, 2.2), v => { if (v.z > .018 && v.y < .022) v.z = .018; }).translate(0, .002, -.003), red)); h.add(mesh(tf(new THREE.IcosahedronGeometry(.012, 1), 0, -.045, .03), red));
  const eyes = [-1, 1].map(s => { const e = mesh(new THREE.IcosahedronGeometry(.0078, 1).scale(1, 1.2, .6), glow, false); e.position.set(s * .0155, .005, .0385); h.add(e); return e; });
  for (const s of [-1, 1]) h.add(mesh(new THREE.CylinderGeometry(.0075, .0075, .003, 8).rotateX(1.57).translate(s * .023, -.012, .0355), FM('#d9604a'), false)); h.add(mesh(new THREE.BoxGeometry(.012, .0032, .004).translate(0, -.019, .0385), FM('#8c2a22'), false));
  return { g, h, eyes, glow }; }
// ---- skull, about 24 cm; used on the fence and on the staff
export function skullGeo() { const b = displace(new THREE.IcosahedronGeometry(.12, 5), v => { const n = v.clone().normalize(); v.z *= 1.14; if (n.y < -.25) { v.x *= .72; v.y *= .78; } if (n.z > .3) { const s = Math.exp(-((Math.abs(n.x) - .4) ** 2 + (n.y + .02) ** 2) / .025); v.z -= s * .055; const no = Math.exp(-(n.x ** 2 * 3 + (n.y + .36) ** 2) / .012); v.z -= no * .035; } }); const L = [b, tf(new THREE.BoxGeometry(.105, .05, .075, 4, 1, 1), 0, -.115, .07)]; for (let i = 0; i < 6; i++) L.push(tf(new THREE.BoxGeometry(.0135, .026, .012), -.04 + i * .016, -.137, .108)); L.push(tf(new THREE.BoxGeometry(.095, .025, .07), 0, -.166, .062)); for (const s of [-1, 1]) L.push(tf(new THREE.BoxGeometry(.018, .02, .06), s * .074, -.055, .062, 0, s * .3)); return merge(L); }
export function skull(eye) { const g = new THREE.Group(); g.add(mesh(skullGeo(), FM('#e6dcc3'))); const m = eye ? FM('#eafcff', { emissive: '#bfefff', emissiveIntensity: 1.1, roughness: .1 }) : FM('#14100d'); g.eyes = [-1, 1].map(s => { const e = mesh(new THREE.OctahedronGeometry(eye ? .03 : .027, 0), m, false); e.position.set(s * .047, .0, eye ? .103 : .088); g.add(e); return e; }); g.eyeM = m; return g; }
export function staff() { const g = new THREE.Group(); g.add(mesh(displace(new THREE.CylinderGeometry(.02, .026, 1.45, 8, 16), v => { v.x += Math.sin(v.y * 6) * .012; v.z += Math.cos(v.y * 5) * .01; }).translate(0, .725, 0), FM('#4b3322'))); for (let i = 0; i < 5; i++) g.add(mesh(tf(new THREE.TorusGeometry(.027, .007, 5, 9), Math.sin((.6 + i * .035) * 6) * .01, 1.3 + i * .035, 0, 1.57), FM('#b88a3a'))); const c = []; for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283; c.push(tf(new THREE.ConeGeometry(.014, .13, 4), Math.sin(a) * .05, 1.5, Math.cos(a) * .05, Math.cos(a) * .45, 0, -Math.sin(a) * .45)); } g.add(mesh(merge(c), FM('#4b3322'))); const s = skull(true); s.position.y = 1.655; g.add(s); return { g, s, h: 1.655 }; }

// ---- wardrobe. Colours come from the story's character palettes, corrected where the old design cards were wrong (see README).
export const LOOK = {
  girl: { h: 1.22, w: .88, headScale: 1.3, dress: '#3f6d8c', top: '#efe3c6', sleeve: '#efe3c6', trim: '#d4a23a', hair: '#b06a2c', hairStyle: 'girl', eye: '#3d7a5a' },
  vasilisa: { h: 1.66, dress: '#b3242a', top: '#b3242a', sleeve: '#f1e6cc', panel: '#e2b04a', apron: 0, hair: '#b06a2c', hairStyle: 'braid', eye: '#3d7a5a', headScale: 1.12 },
  vasilisa_work: { h: 1.66, dress: '#a3343a', top: '#a3343a', sleeve: '#e8dcc0', trim: '#8a6a3a', apron: '#d9ccb0', hair: '#b06a2c', hairStyle: 'braid', eye: '#3d7a5a', headScale: 1.12 },
  vasilisa_shawl: { h: 1.66, dress: '#b3242a', top: '#b3242a', sleeve: '#f1e6cc', trim: '#d4a23a', shawl: '#d8c9a6', hair: '#b06a2c', hairStyle: 'braid', eye: '#3d7a5a', headScale: 1.12 },
  vasilisa_bride: { h: 1.66, dress: '#f6efe0', top: '#f6efe0', sleeve: '#fbf6ea', trim: '#e0ae3c', panel: '#e0ae3c', hair: '#b06a2c', hairStyle: 'braid', ribbon: '#e0ae3c', kokoshnik: '#f3e6c8', veil: '#fbf8f0', eye: '#3d7a5a', headScale: 1.12, skirt: 1.25 },
  mother: { h: 1.66, dress: '#e9e2d2', sleeve: '#f1ebdc', trim: '#b9c3cc', hair: '#c79a62', hairStyle: 'loose', skin: '#eed3bd', eye: '#5b7f95', headScale: 1.08, browTilt: -.12 },
  father: { h: 1.8, w: 1.2, skirt: .85, dress: '#6d3c17', trim: '#d4af37', panel: '#d4af37', hair: '#6a4a30', hairStyle: 'short', beard: .3, beardC: '#7d5a3c', furhat: '#8c2f22', fur: '#5a3e2a', collar: '#5a3e2a', cloak: '#4c2a12', old: .6 },
  stepmother: { h: 1.76, w: .95, dress: '#52217f', sleeve: '#3d1762', trim: '#b98a2a', cloak: '#241433', collar: '#2a1c2c', horned: '#3d1762', hair: '#17110f', hairStyle: 'bun', browTilt: .32, eye: '#6b5a1e', lip: '#7a1f2e', skin: '#e2bfa6', nose: 1.25 },
  sister_a: { h: 1.72, w: .84, dress: '#a01c55', trim: '#f0b23c', collar: '#e8dccb', kokoshnik: '#c93a72', hair: '#c98a34', hairStyle: 'braid', ribbon: '#f0b23c', browTilt: .22, eye: '#4b5a7a', nose: 1.3 },
  sister_b: { h: 1.55, w: 1.28, dress: '#d08a1e', trim: '#8c1f47', collar: '#e8dccb', kokoshnik: '#e2a33a', hair: '#5e2f1a', hairStyle: 'braid', ribbon: '#8c1f47', browTilt: .2, eye: '#5a4326', headScale: 1.16 },
  yaga: { h: 2.05, w: 1.0, dress: '#24382a', sleeve: '#2f4a30', trim: '#8c6a34', cloak: '#16211a', rags: '#2f4024', hair: '#b9b7ab', browC: '#d5d2c4', hairStyle: 'wild', nose: 2.7, chin: 1, old: 1, browTilt: .36, skin: '#b9a883', eye: '#c98a16', eyeGlow: '#4a3a10', lip: '#6d4a3a', headScale: 1.14, cuff: .085 },
  seamstress: { h: 1.52, w: 1.15, dress: '#8a3a1a', sleeve: '#efe3c6', apron: '#efe3c6', trim: '#c98a34', scarf: '#f3ead6', hair: '#d9d5cb', hairStyle: 'short', old: 1, headScale: 1.12, browTilt: -.12 },
  tsar: { h: 1.82, w: 1.12, skirt: .9, dress: '#b01c1c', trim: '#e0ae3c', panel: '#e0ae3c', cloak: '#8a1414', collar: '#f1ead9', crown: 1, hair: '#33211a', hairStyle: 'long', beard: .13, browTilt: .08, eye: '#3f5f80', cuff: .075 },
  servant_a: { h: 1.7, skirt: .72, dress: '#4b5a5e', trim: '#7d6a48', hair: '#4a3020', hairStyle: 'short', furhat: '#3e4a4e', beard: .12 },
  servant_b: { h: 1.66, dress: '#5a6e52', sleeve: '#e6dcc6', trim: '#c0a050', hair: '#6a3f22', hairStyle: 'braid', scarf: '#d9cfae' },
  guest_a: { h: 1.76, w: 1.1, skirt: .82, dress: '#1f4a5e', trim: '#d9b04a', collar: '#4a3324', furhat: '#1f4a5e', hair: '#50331f', hairStyle: 'short', beard: .2 },
  guest_b: { h: 1.66, dress: '#2f6b57', trim: '#e0b84c', kokoshnik: '#2f6b57', hair: '#7a4a22', hairStyle: 'braid' },
  guest_c: { h: 1.64, dress: '#8a3f7a', trim: '#e0b84c', kokoshnik: '#8a3f7a', hair: '#2f1f16', hairStyle: 'braid' }
};
