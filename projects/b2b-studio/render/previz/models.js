import * as THREE from 'three';
import { addCarDetail } from './car_detail.js';
export const PM = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .6, metalness: 0, ...o });
const rnd = (s) => { let x = Math.sin(s * 127.1) * 43758.5453; return x - Math.floor(x); };
export const noise2 = (x, y) => { // value-ish noise from sines, deterministic
  return Math.sin(x*.11+Math.sin(y*.07)*2)*.5 + Math.sin(y*.13+Math.cos(x*.05)*1.5)*.35 + Math.sin((x+y)*.23)*.15; };

// ---------- vehicle: rugged explorer rover, built along +x (front at +x), y up, z = width ----------
export function makeCar(opts = {}) {
  const g = new THREE.Group();
  const paint = PM(opts.paint || '#c4161c', { roughness: .5, metalness: .1 });
  const dark = PM('#17181c', { roughness: .8, metalness: .2 });
  const steel = PM('#9aa0a8', { roughness: .35, metalness: .9 });
  const glass = PM('#10202e', { roughness: .08, metalness: .9, transparent: false });
  const W = 2.3;                               // body width
  // side profile of the hull (x forward, y up); smooth curves
  const hull = new THREE.Shape();
  hull.moveTo(-2.5, .55); hull.lineTo(-2.46, 1.95);              // upright tailgate: the car must read as driving forward even as grey clay (a low rear read as a bonnet, 25 Dec)
  hull.bezierCurveTo(-2.45, 2.2, -2.38, 2.3, -2.15, 2.3);
  hull.lineTo(.45, 2.3);                                          // long roof
  hull.bezierCurveTo(.62, 2.3, .72, 1.98, .92, 1.62);            // short, steep windscreen
  hull.lineTo(2.35, 1.42);                                        // hood
  hull.bezierCurveTo(2.62, 1.38, 2.72, 1.25, 2.72, 1.05);        // nose
  hull.lineTo(2.72, .6); hull.lineTo(-2.5, .55);
  const hg = new THREE.ExtrudeGeometry(hull, { depth: W, bevelEnabled: true, bevelThickness: .12, bevelSize: .12, bevelSegments: 4, curveSegments: 18 });
  hg.translate(0, 0, -W/2);
  const body = new THREE.Mesh(hg, paint); body.castShadow = body.receiveShadow = true; body.position.y = .2; g.add(body);
  // glass: slightly inset shapes for windshield/side windows
  for (const p of [[[-.36, 1.62], [-.36, 2.14], [.38, 2.14], [.74, 1.62]], [[-1.32, 1.62], [-1.32, 2.14], [-.5, 2.14], [-.5, 1.62]], [[-2.2, 1.62], [-2.16, 2.14], [-1.46, 2.14], [-1.46, 1.62]]]) {   // front door, rear door, load bay
    const win = new THREE.Shape(); p.forEach(([x, y], k) => k ? win.lineTo(x, y) : win.moveTo(x, y)); const wg = new THREE.ExtrudeGeometry(win, { depth: W + .28, bevelEnabled: false }); wg.translate(0, 0, -(W + .28) / 2);
    const wm = new THREE.Mesh(wg, glass); wm.position.y = .2; g.add(wm); }
  // dark lower skirt + skid plate
  const skirt = new THREE.Mesh(new THREE.BoxGeometry(5.0, .22, W + .1), dark); skirt.position.set(.1, .62, 0); skirt.castShadow = true; g.add(skirt);
  const skid = new THREE.Mesh(new THREE.BoxGeometry(2.3, .08, 1.7), steel); skid.position.set(.2, .5, 0); g.add(skid);
  // white racing stripes along the hood and roof
  for (const z of [-.18, .18]) { const s = new THREE.Mesh(new THREE.BoxGeometry(2.2, .02, .12), PM('#f2f2f2', { roughness: .4 })); s.position.set(1.7, 1.67, z); s.rotation.z = -.07; g.add(s); }
  // fender flares and wheels
  const tire = new THREE.TorusGeometry(.46, .22, 18, 36), treadG = new THREE.BoxGeometry(.16, .09, .26);
  const wheelPos = [[1.65, .86], [-1.55, .86]];
  for (const [wx] of wheelPos) for (const sz of [-1, 1]) {
    const w = new THREE.Group(); w.position.set(wx, .68, sz * (W/2 + .1));
    const t = new THREE.Mesh(tire, PM('#26262a', { roughness: .85 })); t.castShadow = true; w.add(t);
    for (let k = 0; k < 28; k++) { const a = k / 28 * Math.PI * 2; const b = new THREE.Mesh(treadG, PM('#1c1c20', { roughness: 1 }));
      b.position.set(Math.cos(a) * .66, Math.sin(a) * .66, 0); b.rotation.z = a - Math.PI/2; b.rotation.x = 0; w.add(b); }
    const rim = new THREE.Mesh(new THREE.CylinderGeometry(.34, .34, .3, 24), steel); rim.rotation.x = Math.PI/2; w.add(rim);
    const rimDark = new THREE.Mesh(new THREE.CylinderGeometry(.25, .25, .32, 24), dark); rimDark.rotation.x = Math.PI/2; w.add(rimDark);
    for (let k = 0; k < 6; k++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(.06, .3, .05), steel); sp.position.z = sz * .17; sp.rotation.z = k / 6 * Math.PI; w.add(sp); }
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(.11, .11, .4, 12), steel); hub.rotation.x = Math.PI/2; w.add(hub);
    if (sz < 0) w.rotation.y = Math.PI;
    w.userData.spin = true; g.add(w);
    // arch flare (dark half ring over the wheel)
    const arch = new THREE.Mesh(new THREE.TorusGeometry(.78, .08, 8, 24, Math.PI), dark); arch.position.set(wx, .68, sz * (W/2 + .2)); g.add(arch);
  }
  // axles + suspension
  for (const wx of [1.65, -1.55]) { const ax = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, W + .5, 10), steel); ax.rotation.x = Math.PI/2; ax.position.set(wx, .68, 0); g.add(ax);
    for (const sz of [-.55, .55]) { const sp = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, .5, 8), PM('#d9a22a', { metalness: .6, roughness: .4 })); sp.position.set(wx, .85, sz); g.add(sp); } }
  // roof rack with crates and a spare tyre
  const rackY = 2.62;
  for (const z of [-.85, .85]) { const r = new THREE.Mesh(new THREE.BoxGeometry(2.4, .06, .06), steel); r.position.set(-.8, rackY, z); g.add(r); }
  for (const x of [-1.9, -1.25, -.6, .05]) { const r = new THREE.Mesh(new THREE.BoxGeometry(.06, .06, 1.8), steel); r.position.set(x, rackY, 0); g.add(r); }
  for (const [x, z] of [[-1.95, -.85], [-1.95, .85], [.1, -.85], [.1, .85]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(.04, .04, .35, 6), steel); p.position.set(x, rackY - .17, z); g.add(p); }
  const crate = new THREE.Mesh(new THREE.BoxGeometry(.8, .45, .9), PM('#5b6b4a', { roughness: .8 })); crate.position.set(-1.5, rackY + .27, 0); crate.castShadow = true; g.add(crate);
  const crate2 = new THREE.Mesh(new THREE.BoxGeometry(.5, .3, .6), PM('#c98a2b', { roughness: .7 })); crate2.position.set(-.65, rackY + .2, .1); g.add(crate2);
  const spare = new THREE.Mesh(new THREE.TorusGeometry(.42, .17, 12, 24), PM('#0e0e10', { roughness: .95 })); spare.position.set(-2.62, 1.45, 0); spare.rotation.y = Math.PI/2; spare.castShadow = true; g.add(spare);
  const spareRim = new THREE.Mesh(new THREE.CylinderGeometry(.32, .32, .12, 18), steel); spareRim.rotation.z = Math.PI/2; spareRim.position.set(-2.62, 1.45, 0); g.add(spareRim);
  // bull bar, light bar, headlights, taillights
  const bar = new THREE.Mesh(new THREE.TorusGeometry(.55, .06, 8, 18, Math.PI), steel); bar.rotation.set(0, Math.PI/2, 0); bar.position.set(3.1, .84, 0); g.add(bar);
  for (const z of [-.55, .55]) { const post = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .6, 8), steel); post.position.set(2.85, .75, z); g.add(post); }
  const lightBar = new THREE.Mesh(new THREE.BoxGeometry(.14, .12, 1.4), PM('#222', { emissive: '#fff6d0', emissiveIntensity: 1.3 })); lightBar.position.set(.6, 2.5, 0); g.add(lightBar);
  for (const z of [-.8, .8]) { const hh = new THREE.Mesh(new THREE.CylinderGeometry(.27, .27, .1, 22), dark); hh.rotation.z = Math.PI/2; hh.position.set(2.8, 1.02, z); g.add(hh); const hl = new THREE.Mesh(new THREE.CylinderGeometry(.2, .2, .08, 22), PM('#aebdca', { roughness: .1, metalness: .3, emissive: '#ffe2a0', emissiveIntensity: .22 })); hl.rotation.z = Math.PI/2; hl.position.set(2.85, 1.02, z); g.add(hl);
    const tl = new THREE.Mesh(new THREE.BoxGeometry(.08, .18, .42), PM('#ff2020', { emissive: '#ff1010', emissiveIntensity: 1.4 })); tl.position.set(-2.62, 1.1, z * .95); g.add(tl); }
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(.015, .03, 1.5, 6), dark); ant.position.set(-2.0, 3.15, .95); ant.rotation.z = .12; g.add(ant);
  const snork = new THREE.Mesh(new THREE.CylinderGeometry(.07, .07, 1.4, 10), steel); snork.position.set(.86, 2.05, 1.32); g.add(snork);
  const mirror = (z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(.1, .22, .3), paint); m.position.set(.8, 1.98, z * 1.45); g.add(m); }; mirror(-1); mirror(1);
  addCarDetail(g, { paint, dark, steel, glass, W });
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  const car = new THREE.Group(); g.rotation.y = Math.PI/2; car.add(g);   // front (+x) -> world -z
  car.userData.wheels = []; g.traverse(o => { if (o.userData.spin) car.userData.wheels.push(o); });
  return car;
}
