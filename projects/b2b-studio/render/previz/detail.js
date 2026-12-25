// Geometry kit for high-detail low-poly previz: every surface is faceted (flat shading) but built from many small facets.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const FM = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .9, metalness: 0, flatShading: true, ...o });
const h3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
export const n3 = (x, y, z) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - X), v = f(y - Y), w = f(z - Z), L = (a, b, t) => a + (b - a) * t;
  return L(L(L(h3(X, Y, Z), h3(X+1, Y, Z), u), L(h3(X, Y+1, Z), h3(X+1, Y+1, Z), u), v), L(L(h3(X, Y, Z+1), h3(X+1, Y, Z+1), u), L(h3(X, Y+1, Z+1), h3(X+1, Y+1, Z+1), u), v), w); };
export const fbm = (x, y, z, o = 4) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * n3(x, y, z); x *= 2.03; y *= 2.03; z *= 2.03; a *= .5; } return s; };
export const ridge = (x, y, z, o = 4) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * (1 - Math.abs(2 * n3(x, y, z) - 1)); x *= 2.1; y *= 2.1; z *= 2.1; a *= .5; } return s; };
const map = (g, fn) => { const p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); fn(v); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; };
export const displace = map;
const strip = g => { const q = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(q.attributes)) if (k !== 'position' && k !== 'normal') q.deleteAttribute(k); return q; };
export const merge = l => mergeGeometries(l.map(strip));
export const tf = (g, x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => { const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(s, s, s)); return g.clone().applyMatrix4(m); };
// boulder: sphere chiselled by random planes, then cracked
export const boulder = (seed, detail = 13) => { const cuts = []; for (let i = 0; i < 26; i++) { const a = rnd(seed * 31 + i) * 6.283, y = rnd(seed * 17 + i + 50) * 2 - 1, r = Math.sqrt(1 - y * y); cuts.push([new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r), .68 + rnd(seed * 7 + i + 90) * .3]); }
  return map(new THREE.IcosahedronGeometry(1, detail), v => { v.normalize(); v.multiplyScalar(.9 + fbm(v.x * 1.4 + seed, v.y * 1.4, v.z * 1.4) * .35); for (const [n, d] of cuts) { const o = v.dot(n) - d; if (o > 0) v.addScaledVector(n, -o * .95); }
    v.multiplyScalar(1 - Math.max(0, ridge(v.x * 2.6 + seed, v.y * 3.6, v.z * 2.6, 2) - .62) * .45 + (n3(v.x * 9, v.y * 9, v.z * 9 + seed) - .5) * .025); }); };
// hewn stone block with chipped edges
export const hewn = (w, h, d, seed, seg = 9) => map(new THREE.BoxGeometry(w, h, d, seg, seg, seg), v => { const X = Math.abs(v.x) / (w/2), Y = Math.abs(v.y) / (h/2), Z = Math.abs(v.z) / (d/2);
  const e = Math.max(X + Y, Y + Z, X + Z) - 1.86, k = e > 0 ? e * (.25 + n3(v.x * 2 + seed, v.y * 2, v.z * 2) * 1.0) : 0; v.multiplyScalar(1 - k); const n = (n3(v.x * 3.1 + seed, v.y * 3.1, v.z * 3.1 + seed) - .5) * .13; v.x += n * X; v.y += n * Y; v.z += n * Z; });
// a leaf: folded 4-facet blade, tip along +y
export const leaf = (w = .5, l = 1) => { const g = new THREE.BufferGeometry(), a = [0,0,0], t = [0,l,-.18*l], L = [-w/2,l*.45,.14*l], R = [w/2,l*.45,.14*l], m = [0,l*.5,0]; g.setAttribute('position', new THREE.Float32BufferAttribute([...a,...m,...L, ...a,...R,...m, ...L,...m,...t, ...m,...R,...t], 3)); g.computeVertexNormals(); return g; };
// arching frond with leaflets
export const frond = (len = 1.6, n = 9) => { const L = []; for (let i = 1; i <= n; i++) { const t = i / n, y = Math.sin(t * 1.9) * len * .55, z = t * len; for (const s of [-1, 1]) L.push(tf(leaf(.085 * len, .38 * len * (1.15 - t * .8)), 0, y, z, 1.0, 0, 0).applyMatrix4(new THREE.Matrix4().makeTranslation(0, -y, -z)).applyMatrix4(new THREE.Matrix4().makeRotationY(s * 1.05)).applyMatrix4(new THREE.Matrix4().makeTranslation(0, y, z))); }
  return merge(L); };
export const fern = (seed, k = 8) => { const L = []; for (let i = 0; i < k; i++) L.push(tf(frond(1.1 + rnd(seed + i) * .7, 11), 0, 0, 0, -(.05 + rnd(seed + i + 20) * .35), i / k * 6.283 + rnd(seed + i + 9) * .5, 0)); return merge(L); };
export const tuft = (seed, k = 9) => { const L = []; for (let i = 0; i < k; i++) { const c = new THREE.ConeGeometry(.045, .5 + rnd(seed + i) * .6, 3, 1); L.push(tf(tf(c, 0, .3, 0), (rnd(seed+i+3)-.5)*.35, 0, (rnd(seed+i+5)-.5)*.35, (rnd(seed+i+7)-.5)*1.1, 0, (rnd(seed+i+8)-.5)*1.1)); } return merge(L); };
// tree trunk: tapered, fluted, buttress roots, forked limbs. Height 1 = scaled by caller, so built at real height h
export const trunk = (seed, h = 12) => { const g = map(new THREE.CylinderGeometry(.34, .62, h, 14, 22, true), v => { const t = (v.y + h/2) / h, a = Math.atan2(v.z, v.x), k = 1 + (1 - Math.min(1, t * 6)) * (1 + .75 * Math.sin(a * 5 + seed)) * .9 + .13 * Math.sin(a * 7 + t * 9 + seed) + (n3(v.x * 5, v.y * 1.4, v.z * 5 + seed) - .5) * .25; v.x = v.x * k + Math.sin(t * 3 + seed) * .35 * t; v.z = v.z * k + Math.cos(t * 2.4 + seed) * .35 * t; v.y += h/2; });
  const L = [g]; for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283 + rnd(seed + i), l = 2.2 + rnd(seed + i + 4) * 1.6, y = h * (.72 + rnd(seed + i + 8) * .24), b = new THREE.CylinderGeometry(.06, .17, l, 7, 4); L.push(tf(tf(b, 0, l/2, 0), Math.sin(3 * y/h + seed) * .35, y, Math.cos(2.4 * y/h + seed) * .35, 0, 0, 0).applyMatrix4(new THREE.Matrix4().makeTranslation(0, -y, 0)).applyMatrix4(new THREE.Matrix4().makeRotationZ(-.95)).applyMatrix4(new THREE.Matrix4().makeRotationY(a)).applyMatrix4(new THREE.Matrix4().makeTranslation(0, y, 0))); }
  return merge(L); };
export const instanced = (geo, mat, list, cast = true) => { const m = new THREE.InstancedMesh(geo, mat, Math.max(1, list.length)), d = new THREE.Object3D(), c = new THREE.Color(); d.rotation.order = 'YXZ';
  list.forEach((o, i) => { d.position.set(...o.p); d.rotation.set(...(o.r || [0,0,0])); Array.isArray(o.s) ? d.scale.set(...o.s) : d.scale.setScalar(o.s ?? 1); if (o.q) d.quaternion.copy(o.q); d.updateMatrix(); m.setMatrixAt(i, d.matrix); if (o.c) m.setColorAt(i, c.set(o.c)); });
  m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; return m; };
