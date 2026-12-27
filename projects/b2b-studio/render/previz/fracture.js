// Masonry that can break. Walls are cut into uneven stones that share their corners, so nothing shows before the hit. Falling, bouncing and piling up is
// computed once with a physics engine (Rapier, Apache-2.0) before the first picture, then only replayed: every run and every camera gets the same collapse.
import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const FACES = [[[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], [[1, 0, 0], [0, 0, 0], [0, 1, 0], [1, 1, 0]], [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]], [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]], [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]];
// q(i,j,k) -> [along, height, depth] in metres; map -> world. Texture follows the wall, so neighbouring stones match.
export function stoneCell(q, map) {
  const P = [], N = [], T = [], c = V(), a = V(), b = V(), n = V(), pts = []; for (const i of [0, 1]) for (const j of [0, 1]) for (const k of [0, 1]) { const p = map(q(i, j, k)); pts.push(p); c.addScaledVector(p, 1 / 8); }
  FACES.forEach((f, w) => { const Q = f.map(([i, j, k]) => q(i, j, k)), W = Q.map(map); n.crossVectors(a.subVectors(W[2], W[0]), b.subVectors(W[3], W[1])).normalize();
    for (const v of [0, 1, 2, 0, 2, 3]) { P.push(W[v].x - c.x, W[v].y - c.y, W[v].z - c.z); if (w < 2) { const [s, y, d] = Q[v], o = map([s, y, d + .1]).sub(map([s, y, d])).normalize().multiplyScalar(w ? -1 : 1); N.push(o.x, o.y, o.z); } else N.push(n.x, n.y, n.z); const [s, y, d] = Q[v]; T.push((w === 2 || w === 3 ? s + d : s) / 9, (w > 3 ? y + d : y) / 8 + .375); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.addGroup(0, 12, 0); g.addGroup(12, 24, 1);   // faces keep their masonry, broken sides show rubble
  return { g, c, hull: new Float32Array(pts.flatMap(p => p.clone().sub(c).multiplyScalar(.96).toArray())), size: pts[0].distanceTo(pts[7]) };
}
// cells: {g,c,hull,below:[index],may:bool}. plan(t, dt) returns releases [{i, v}] and tail balls [{p,r}]. Result: positions of every loose piece for every frame.
export async function collapse({ cells, grit, frames, fps, hill, solids, still = [], plan, sub = 4 }) {
  await RAPIER.init(); const w = new RAPIER.World({ x: 0, y: -9.81, z: 0 }), dt = 1 / fps / sub; w.timestep = dt;
  { const n = 70, s = 2.5, v = [], ix = []; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const x = (i - n / 2) * s, z = (j - n / 2) * s; v.push(x, hill(x, z), z); if (i < n && j < n) { const a = j * (n + 1) + i; ix.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } } w.createCollider(RAPIER.ColliderDesc.trimesh(new Float32Array(v), new Uint32Array(ix)).setFriction(1.4).setRestitution(.05)); }
  for (const s of solids) w.createCollider(RAPIER.ColliderDesc.cylinder(s.h / 2, s.r).setTranslation(s.x, s.y, s.z).setFriction(.8));
  for (const c of still) w.createCollider(RAPIER.ColliderDesc.convexHull(c.hull).setTranslation(c.c.x, c.c.y, c.c.z).setFriction(.8));
  const body = cells.map(c => { const b = w.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(c.c.x, c.c.y, c.c.z)); b.setAngularDamping(1.8); b.setLinearDamping(.12); w.createCollider(RAPIER.ColliderDesc.convexHull(c.hull).setDensity(2.3).setFriction(.8).setRestitution(.12), b); return b; });
  const small = grit.map(g => { const b = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, -500, 0).setEnabled(false)); w.createCollider(RAPIER.ColliderDesc.ball(g.r).setDensity(2.3).setFriction(1).setRestitution(.2).setCollisionGroups(0x00020001), b); b.setAngularDamping(1.5); return b; });
  let balls = null; const loose = new Float32Array(cells.length).fill(1e9), due = [], puffs = [], n = cells.length + small.length, rec = new Float32Array(frames * n * 7), above = cells.map(() => []), vy = new Float32Array(n); cells.forEach((c, i) => (c.below || []).forEach(b => above[b].push(i)));
  let gi = 0, seed = 1; const R = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const free = (i, t, v) => { if (loose[i] < 1e8 || cells[i].may === false) return; loose[i] = t; const b = body[i]; b.setBodyType(RAPIER.RigidBodyType.Dynamic, true); b.setLinvel({ x: v.x + (R() - .5) * 1.4, y: v.y + (R() - .3) * 1.2, z: v.z + (R() - .5) * 1.4 }, true); b.setAngvel({ x: (R() - .5) * 5, y: (R() - .5) * 5, z: (R() - .5) * 5 }, true);
    if (R() < .75) puffs.push({ t: t + R() * .08, p: cells[i].c.clone(), v: v.clone().multiplyScalar(.45), s: 1.3 + R() * 1.7 });
    for (let k = 0; k < 2 && gi < small.length; k++) { const s = small[gi++]; s.setEnabled(true); s.setTranslation({ x: cells[i].c.x + (R() - .5), y: cells[i].c.y + (R() - .5) * .8, z: cells[i].c.z + (R() - .5) }, true); s.setLinvel({ x: v.x * 1.25 + (R() - .5) * 4, y: v.y + R() * 3.5, z: v.z * 1.25 + (R() - .5) * 4 }, true); }
    for (const a of above[i]) due.push({ i: a, t: t + .05 + R() * .28, v: v.clone().multiplyScalar(.25) }); };
  for (let f = 0; f < frames; f++) for (let k = 0; k < sub; k++) {
    if (k === 0) { [...body, ...small].forEach((b, i) => { const p = b.translation(), q = b.rotation(); rec.set([p.x, p.y, p.z, q.x, q.y, q.z, q.w], (f * n + i) * 7); }); }
    const t = f / fps + k * dt, pl = plan(t, loose); for (const r of pl.hits) { free(r.i, t, r.v); if (cells[r.i].wall) cells.forEach((c, i) => { const d = c.wall && loose[i] > 1e8 ? c.c.distanceTo(cells[r.i].c) : 9; if (d < 3 && c.c.y > cells[r.i].c.y - .6 && R() < .16 * (1 - d / 3.2)) due.push({ i, t: t + .08 + d * .12 + R() * .5, v: r.v.clone().multiplyScalar(.22) }); }); }   /* the edges of the hole crumble after the hit */
    for (let j = due.length - 1; j >= 0; j--) if (due[j].t <= t) { const d = due.splice(j, 1)[0]; free(d.i, t, d.v); }
    if (pl.balls) { balls ??= pl.balls.map(o => { const b = w.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased().setTranslation(o.p.x, o.p.y, o.p.z)); w.createCollider(RAPIER.ColliderDesc.ball(o.r).setFriction(.5), b); return b; }); pl.balls.forEach((o, j) => balls[j].setNextKinematicTranslation(o.p)); }
    w.step(); small.forEach(b => { const v = b.linvel(); if (v.y > 5) b.setLinvel({ x: v.x, y: 5, z: v.z }, true); }); body.forEach((b, i) => { if (loose[i] > 1e8) return; const L = b.linvel(), y = L.y; { const p = b.translation(); if (p.y - hill(p.x, p.z) < .8) { b.setLinearDamping(1.5); b.setAngularDamping(4); } }   /* grass and soil brake a stone */ if (y > 3.5) b.setLinvel({ x: L.x, y: 3.5, z: L.z }, true); if (vy[i] < -5 && y > -2) { const p = b.translation(); if (p.y - hill(p.x, p.z) < 1.5) puffs.push({ t, p: V(p.x, p.y, p.z), v: V((R() - .5) * 2, .8, (R() - .5) * 2), s: 1 + R() * 1.4 }); } vy[i] = y; });
  }
  return { rec, n, loose, puffs, gritFrom: cells.length, used: gi };
}
