// Extra parts for the explorer vehicle (front = +x). The hull side face is at |z| = W/2 + .12.
import * as THREE from 'three';
export function addCarDetail(g, { paint, dark, steel, glass, W }) {
  const S = W / 2 + .12, tan = new THREE.MeshStandardMaterial({ color: '#b08a55', roughness: .95, flatShading: true }), olive = new THREE.MeshStandardMaterial({ color: '#56624a', roughness: .85, flatShading: true }), cut = new THREE.MeshStandardMaterial({ color: '#3a070a', roughness: .8 });
  const put = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.receiveShadow = true; g.add(o); return o; };
  const box = (w, h, d, ...a) => put(new THREE.BoxGeometry(w, h, d), ...a), rod = (r, l, ...a) => put(new THREE.CylinderGeometry(r, r, l, 10), ...a), H = Math.PI / 2;
  for (const s of [-1, 1]) { const z = s * S;
    box(.025, .95, .02, cut, -.42, 1.3, z); box(.025, .95, .02, cut, .72, 1.3, z); box(1.14, .025, .02, cut, .15, .84, z);                 // door shut lines
    box(.2, .05, .06, steel, -.24, 1.52, z + s * .02); box(.26, .1, .012, dark, -.24, 1.52, z);                                              // handle
    box(1.9, .05, .05, dark, .42, 1.8, z + s * .13); box(.1, .62, .05, paint, .26, 2.07, z + s * .14);                                       // belt line, B pillar
    for (const [x, r] of [[-.42, .27], [1.22, -.62]]) box(.08, .62, .05, dark, x, 2.05, z + s * .14, 0, 0, -r);
    for (let k = 0; k < 4; k++) box(.24, .035, .03, dark, 1.0, 1.36 - k * .08, z);                                                           // fender vent
    rod(.055, 2.3, steel, .05, .62, z + s * .16, 0, 0, H); for (const x of [-.8, 0, .85]) rod(.035, .24, steel, x, .66, z + s * .06, H);      // rock slider
    for (const x of [-.35, .55]) box(.42, .03, .16, steel, x, .68, z + s * .15);                                                            // steps
    for (const x of [1.65, -1.55]) { for (let k = 0; k <= 10; k++) { const a = k / 10 * Math.PI; rod(.022, .05, steel, x + Math.cos(a) * .86, .68 + Math.sin(a) * .86, z + s * .02, H); }   // flare bolts
      put(new THREE.TorusGeometry(.86, .05, 6, 28, Math.PI), dark, x, .68, z + s * .01); box(.03, .34, .34, dark, x - .86, .5, s * (W/2 + .02)); }                                    // mud flaps
    box(.55, .62, .2, olive, -2.05, 1.42, z + s * .1); for (const q of [-.17, 0, .17]) box(.03, .5, .02, dark, -2.05 + q, 1.42, z + s * .21); box(.62, .04, .23, steel, -2.05, 1.5, z + s * .1); rod(.05, .08, dark, -1.88, 1.76, z + s * .1);   // jerry can
    rod(.03, 1.6, steel, 2.0, 1.72, s * .88, 0, 0, H + .1); rod(.03, .16, steel, 2.7, 1.62, s * .88); rod(.03, .16, steel, 1.45, 1.78, s * .88);                                        // hood rails
    box(.14, .1, .06, dark, 2.45, 1.63, s * .75); put(new THREE.TorusGeometry(.09, .03, 6, 12), new THREE.MeshStandardMaterial({ color: '#d08a20', roughness: .5 }), 3.06, .72, s * .82, 0, H);
    put(new THREE.TorusGeometry(.24, .035, 8, 24), steel, 2.87, 1.02, s * .8, 0, H); for (const q of [-.09, .09]) { box(.02, .4, .015, steel, 2.93, 1.02, s * .8 + q); }                 // lamp guards
    box(.5, .03, .04, dark, 1.46, 2.08, s * .45, .5 * s, 0, .6);                                                                          // wipers
  }
  box(.07, .72, 2.1, dark, 1.33, 2.2, 0, 0, 0, .6); box(.08, .62, .96, glass, 1.345, 2.21, .5, 0, 0, .6); box(.08, .62, .96, glass, 1.345, 2.21, -.5, 0, 0, .6);           // split windscreen
  box(.07, .62, 1.9, dark, -.56, 2.08, 0, 0, 0, -.46); box(.08, .52, 1.75, glass, -.575, 2.09, 0, 0, 0, -.46);                               // rear window
  for (let k = -4; k <= 4; k++) box(.06, .34, .055, k % 2 ? dark : steel, 2.88, 1.12, k * .105); box(.05, .42, 1.04, dark, 2.85, 1.12, 0);   // grille
  box(.3, .24, 2.5, dark, 2.98, .72, 0); box(.32, .05, 2.54, steel, 2.98, .86, 0); rod(.1, .5, steel, 3.02, .95, 0, H); box(.26, .26, .1, dark, 3.02, .97, .32); box(.26, .26, .1, dark, 3.02, .97, -.32);  // bumper + winch
  for (let k = 0; k < 7; k++) put(new THREE.TorusGeometry(.105, .014, 5, 14), tan, 3.02, .95, -.2 + k * .066);
  box(.7, .09, .62, paint, 1.95, 1.72, 0, 0, 0, -.09); for (let k = 0; k < 3; k++) box(.03, .05, .5, dark, 2.2 - k * .1, 1.76 + k * .008, 0);   // hood scoop
  for (const z of [-1.05, 1.05]) box(1.5, .015, .02, cut, 1.75, 1.72, z * .92, 0, 0, -.1);
  for (let k = 0; k < 5; k++) { put(new THREE.CylinderGeometry(.11, .09, .12, 14), dark, 1.36, 2.5, -.6 + k * .3, 0, 0, H); put(new THREE.CylinderGeometry(.09, .09, .02, 14), new THREE.MeshStandardMaterial({ color: '#fff3cf', emissive: '#ffe9b0', emissiveIntensity: .6 }), 1.43, 2.5, -.6 + k * .3, 0, 0, H); }   // spot lights
  // roof load: rack mesh, crates with straps and lids, bed roll, shovel, traction boards
  for (let k = 0; k < 11; k++) box(.02, .02, 1.8, steel, -.75 + k * .2, 2.64, 0); for (const z of [-.88, .88]) rod(.028, 2.45, steel, .33, 2.84, z, 0, 0, H); for (const x of [-.85, 1.5]) rod(.028, 1.76, steel, x, 2.84, 0, H);
  for (const x of [-.85, -.25, .35, .95, 1.5]) for (const z of [-.88, .88]) rod(.02, .24, steel, x, 2.73, z);
  for (const q of [-.22, .22]) box(.06, .49, .94, dark, -.35 + q, 2.89, 0); box(.84, .04, .94, olive, -.35, 3.13, 0); for (const z of [-.3, .3]) box(.03, .1, .08, steel, .07, 3.02, z);
  rod(.17, 1.3, tan, 1.05, 2.86, 0, H); for (const z of [-.4, 0, .4]) put(new THREE.TorusGeometry(.175, .02, 6, 16), dark, 1.05, 2.86, z);
  rod(.025, 1.5, tan, .3, 2.92, -.74, 0, 0, H); box(.3, .03, .22, steel, 1.12, 2.92, -.74); for (const y of [2.72, 2.79]) box(1.3, .05, .3, new THREE.MeshStandardMaterial({ color: '#d8871e', roughness: .8 }), .2, y, .62); for (let k = 0; k < 9; k++) box(.05, .02, .26, dark, -.35 + k * .14, 2.825, .62);
  // rear: door lines, ladder, exhaust
  for (const z of [.72, 1.02]) rod(.025, 1.5, steel, -2.7, 1.6, z); for (let k = 0; k < 5; k++) rod(.02, .3, steel, -2.7, 1.0 + k * .28, .87, H); box(.02, .9, 1.9, cut, -2.625, 1.3, 0);
  rod(.06, .5, steel, -2.6, .55, -.7, 0, 0, H); box(.2, .2, 2.4, dark, -2.72, .74, 0);
  // interior silhouettes behind the glass
  for (const z of [-.5, .5]) { box(.16, .7, .5, dark, -.1, 1.75, z); box(.14, .2, .28, dark, -.12, 2.2, z); }
}
