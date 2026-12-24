import * as THREE from 'three';
import { PM, noise2 } from './models.js';
const rnd = (s) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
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
  const geo = new THREE.PlaneGeometry(360, 300, 260, 220); geo.rotateX(-Math.PI/2);
  const pos = geo.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i) - 70, y = groundY(x, z); pos.setXYZ(i, x, y, z);
    const jungle = sstep(-41, -47, z), n = noise2(x * 2.3, z * 2.3) * .5 + .5;
    const sand = c.set('#d9985a').lerp(new THREE.Color('#b8693a'), sstep(.3, .9, n) * .6).lerp(new THREE.Color('#f0c48a'), sstep(2, 6, y) * .7).clone();
    const moss = new THREE.Color('#2f7a35').lerp(new THREE.Color('#1c5427'), n).lerp(new THREE.Color('#6a8f3c'), sstep(1.5, 6, y) * .6);
    sand.lerp(moss, jungle); col.set([sand.r, sand.g, sand.b], i * 3);
  }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 })); ground.receiveShadow = true; world.add(ground);
  // ---- rocks (displaced icospheres) + alien spires
  const rockMat = PM('#a8613a', { roughness: .95 }), rockMat2 = PM('#7d4a30', { roughness: .95 }), mossRock = PM('#55624a', { roughness: 1 });
  const mkRock = (seed) => { const g = new THREE.IcosahedronGeometry(1, 3), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i).normalize(); const n = 1 + Math.sin(v.x*4.1+seed)*.22 + Math.sin(v.y*5.3+seed*2)*.18 + Math.sin(v.z*3.7+seed*3)*.2; p.setXYZ(i, v.x*n, v.y*n*.8, v.z*n); }
    g.computeVertexNormals(); return g; };
  const rocks = [mkRock(1), mkRock(7), mkRock(13), mkRock(21)];
  for (let i = 0; i < 90; i++) { const x = (rnd(i) - .5) * 220, z = 20 - rnd(i + 99) * 150; if (Math.abs(x) < 14) continue;
    const jung = z < -44; const s = 1.2 + rnd(i + 7) * 5.5; const m = new THREE.Mesh(rocks[i % 4], jung ? mossRock : (i % 3 ? rockMat : rockMat2));
    m.position.set(x, groundY(x, z) + s * .25, z); m.scale.set(s * (1 + rnd(i+3)*.6), s * (.8 + rnd(i+5)*.9), s); m.rotation.y = rnd(i + 11) * 6; m.castShadow = m.receiveShadow = true; world.add(m); }
  for (let i = 0; i < 26; i++) { const x = (rnd(i + 300) < .5 ? -1 : 1) * (14 + rnd(i + 301) * 40), z = 15 - rnd(i + 302) * 52; // alien spires with glowing bulbs
    const h = 3 + rnd(i + 303) * 6, curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0, 0), new THREE.Vector3(.5, h * .4, .2), new THREE.Vector3(-.3, h * .75, .4), new THREE.Vector3(.2, h, 0)]);
    const stem = new THREE.Mesh(new THREE.TubeGeometry(curve, 16, .22, 8), PM('#6f3d5a', { roughness: .8 })); stem.position.set(x, groundY(x, z), z); stem.castShadow = true; world.add(stem);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(.55, 14, 12), PM('#1de0c8', { emissive: '#12d8c0', emissiveIntensity: 1.2 })); bulb.position.set(x + .2, groundY(x, z) + h + .2, z); world.add(bulb); }
  // ---- far mountains, desert and jungle
  const mount = (x, z, r, h, col, seed) => { const g = new THREE.ConeGeometry(r, h, 40, 24, true), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i); const k = 1 + Math.sin(Math.atan2(v.z, v.x) * 7 + seed) * .12 + Math.sin(v.y * .35 + seed) * .09; p.setXYZ(i, v.x * k, v.y, v.z * k); }
    g.computeVertexNormals(); const m = new THREE.Mesh(g, PM(col, { roughness: 1, flatShading: false })); m.position.set(x, h/2 - 2, z); world.add(m); };
  for (let i = 0; i < 12; i++) { const side = i % 2 ? 1 : -1; mount(side * (95 + rnd(i + 70) * 70), 25 - rnd(i) * 85, 30 + rnd(i + 1) * 18, 40 + rnd(i + 2) * 40, '#9a5a3a', i * 3); }
  for (let i = 0; i < 6; i++) mount(-90 + i * 36, 120 + rnd(i + 90) * 40, 40 + rnd(i + 91) * 15, 50 + rnd(i + 92) * 40, '#b0704a', i * 7);
  for (let i = 0; i < 8; i++) mount(-130 + i * 38, -150 - rnd(i + 40) * 20, 36 + rnd(i + 41) * 16, 70 + rnd(i + 42) * 45, '#3d6b45', i * 5);
  // ---- jungle: instanced trunks + foliage blobs + ferns
  const NT = 150, trunkG = new THREE.CylinderGeometry(.35, .6, 1, 8), blobG = new THREE.IcosahedronGeometry(1, 2), fernG = new THREE.ConeGeometry(1, 1.6, 6, 1, true);
  const trunks = new THREE.InstancedMesh(trunkG, PM('#5b3d24', { roughness: 1 }), NT), blobs = new THREE.InstancedMesh(blobG, PM('#2f8b3c', { roughness: .85 }), NT * 4), ferns = new THREE.InstancedMesh(fernG, PM('#3fa04a', { roughness: .9, side: THREE.DoubleSide }), 700);
  const d = new THREE.Object3D(); let bi = 0;
  for (let i = 0; i < NT; i++) { let x = (rnd(i + 500) - .5) * 150, z = -50 - rnd(i + 501) * 95; if (Math.abs(x) < 12) x += x < 0 ? -16 : 16;
    const h = 7 + rnd(i + 502) * 10, y = groundY(x, z); d.position.set(x, y + h/2, z); d.rotation.set((rnd(i+503)-.5)*.14, 0, (rnd(i+504)-.5)*.14); d.scale.set(1 + rnd(i+505)*.6, h, 1 + rnd(i+505)*.6); d.updateMatrix(); trunks.setMatrixAt(i, d.matrix);
    for (let k = 0; k < 4; k++) { const r = 2.2 + rnd(i * 4 + k + 600) * 2.4; d.position.set(x + (rnd(i*4+k+610)-.5) * 3.5, y + h - .5 + k * .9 + (k > 2 ? 1 : 0), z + (rnd(i*4+k+620)-.5) * 3.5); d.rotation.set(0, 0, 0); d.scale.set(r, r * .75, r); d.updateMatrix(); blobs.setMatrixAt(bi++, d.matrix); } }
  for (let i = 0; i < 700; i++) { const x = (rnd(i + 800) - .5) * 120, z = -46 - rnd(i + 801) * 90; if (Math.abs(x) < 8) continue; const s = .8 + rnd(i + 802) * 1.6;
    d.position.set(x, groundY(x, z) + s * .6, z); d.rotation.set(0, rnd(i + 803) * 6, (rnd(i+804)-.5)*.5); d.scale.set(s, s, s); d.updateMatrix(); ferns.setMatrixAt(i, d.matrix); }
  for (const m of [trunks, blobs, ferns]) { m.castShadow = true; m.receiveShadow = true; world.add(m); }
  // ---- waterfalls on cliffs (animated shader) + mist
  const wfMat = new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { t: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec2 vUv; uniform float t; void main(){ float s = sin(vUv.x*60.+sin(vUv.y*8.)*1.5)*.5+.5; float f = fract(vUv.y*4.+t*1.6+sin(vUv.x*37.)*.3); float a = (.55+.35*s)*(.6+.4*f); float edge = smoothstep(0.,.18,vUv.x)*smoothstep(1.,.82,vUv.x); gl_FragColor = vec4(mix(vec3(.55,.8,.95),vec3(1.), s*f), a*edge); }' });
  const falls = [];
  for (const [x, z, h, w] of [[-38, -105, 60, 9], [26, -112, 70, 11], [-8, -128, 85, 13], [56, -96, 45, 7], [-62, -92, 50, 8]]) {
    const cliff = new THREE.Mesh(new THREE.BoxGeometry(w + 14, h + 10, 14), PM('#566a52', { roughness: 1 })); cliff.position.set(x, h/2, z - 7); world.add(cliff);
    const fall = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 1, 1), wfMat); fall.position.set(x, h/2 + 2, z + .1); world.add(fall);
    const mist = new THREE.Mesh(new THREE.SphereGeometry(w * .8, 12, 10), new THREE.MeshBasicMaterial({ color: '#dff3ff', transparent: true, opacity: .28, fog: true })); mist.scale.set(1.2, .5, 1); mist.position.set(x, 3, z + 3); world.add(mist);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(w * 1.1, 28), PM('#3aa4c8', { roughness: .15, metalness: .2 })); pool.rotation.x = -Math.PI/2; pool.position.set(x, .25, z + w * .7); world.add(pool); }
  // ---- the ancient portal: stone arch of weathered blocks, plinth, obelisks, glyphs, energy disc
  const portal = new THREE.Group(); portal.position.set(0, 0, PZ); world.add(portal);
  const stone = PM('#7c7a80', { roughness: .92 }), stone2 = PM('#615f66', { roughness: .95 });
  const CY = 7.6, R = 7.9, NB = 22, glyphs = [];
  for (let i = 0; i < NB; i++) { const a = i / NB * Math.PI * 2, y = CY + Math.sin(a) * R; if (y < 2.4) continue;
    const b = new THREE.Mesh(new THREE.BoxGeometry(2.5 + rnd(i) * .5, 2.5, 2.8 + rnd(i + 1) * .5), i % 2 ? stone : stone2);
    b.position.set(Math.cos(a) * R, y, 0); b.rotation.z = a + Math.PI/2 + (rnd(i + 2) - .5) * .05; b.rotation.x = (rnd(i + 3) - .5) * .05; b.castShadow = b.receiveShadow = true; portal.add(b);
    const gl = new THREE.Mesh(new THREE.BoxGeometry(.18, .9, .06), PM('#0a2a4a', { emissive: '#2a9bff', emissiveIntensity: 0 })); gl.position.set(Math.cos(a) * (R - 1.15), y - Math.cos(a) * 0, 1.45); gl.position.set(Math.cos(a) * R, y, 1.43); gl.rotation.z = a; portal.add(gl); glyphs.push(gl); }
  for (const sx of [-1, 1]) { for (let k = 0; k < 4; k++) { const s = new THREE.Mesh(new THREE.BoxGeometry(3.6 - k * .35, 1.2, 5 - k * .5), k % 2 ? stone : stone2); s.position.set(sx * (R + 1.4), .6 + k * 1.2, 0); s.castShadow = s.receiveShadow = true; portal.add(s); }
    const ob = new THREE.Mesh(new THREE.BoxGeometry(2, 9, 2), stone); ob.position.set(sx * (R + 1.4), 9.6, 0); ob.castShadow = true; portal.add(ob);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(1.45, 2.2, 4), stone2); tip.position.set(sx * (R + 1.4), 15.2, 0); tip.rotation.y = Math.PI/4; portal.add(tip); }
  const slab = new THREE.Mesh(new THREE.BoxGeometry(16, .5, 7), stone2); slab.position.set(0, .15, 0); slab.receiveShadow = true; portal.add(slab);
  const runeRing = new THREE.Mesh(new THREE.TorusGeometry(R - 1.55, .12, 10, 80), PM('#0a2a4a', { emissive: '#35a6ff', emissiveIntensity: 0 })); runeRing.position.set(0, CY, 0); portal.add(runeRing);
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
    fragmentShader: 'varying vec3 v; uniform float j; void main(){ float h = clamp(v.y,0.,1.); vec3 dTop=vec3(.95,.62,.4), dHor=vec3(.99,.84,.6), jTop=vec3(.22,.52,.9), jHor=vec3(.78,.9,.98); vec3 top=mix(dTop,jTop,j), hor=mix(dHor,jHor,j); vec3 c = mix(hor, top, pow(h,.55)); vec3 sd = normalize(vec3(.5,.35,-.8)); float s = max(dot(v,sd),0.); c += vec3(1.,.85,.6)*pow(s,60.)*.9 + vec3(1.,.8,.5)*pow(s,6.)*.18; gl_FragColor = vec4(c,1.); }' });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), skyMat); sc.add(sky);
  // ---- dust puffs (instanced), driven by car history
  const NP = 90, puffs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: '#e0b88a', transparent: true, opacity: .5, roughness: 1, depthWrite: false }), NP); puffs.frustumCulled = false; sc.add(puffs);
  return { groundY, PZ, update(t, camera, carPos, carZ) {
    wfMat.uniforms.t.value = t; discMat.uniforms.t.value = t; sparks.rotation.z = t * .2;
    const act = Math.min(1, Math.max(0, (t - 12) / 4)), flare = Math.max(0, 1 - Math.abs(t - 22.5) / 1.2) * .5;       // portal activation, flare as the car crosses
    discMat.uniforms.k.value = act * (1 + flare); portalLight.intensity = act * 160 * (1 + flare);
    for (const gl of glyphs) gl.material.emissiveIntensity = act * 2.2; runeRing.material.emissiveIntensity = act * 2.5; sparks.material.opacity = act * .9; runeRing.rotation.z = t * .15;
    const jmix = sstep(-38, -48, camera.position.z); skyMat.uniforms.j.value = jmix;
    sc.fog.density = .0085 + (.0032 - .0085) * jmix; sc.fog.color.setRGB(.98 + (.78 - .98) * jmix, .78 + (.9 - .78) * jmix, .58 + (.98 - .58) * jmix);
    const moving = carZ(t) > -41 ? 1 : 0; const m = new THREE.Matrix4(), q = new THREE.Quaternion(), pp = new THREE.Vector3(), ss = new THREE.Vector3();
    for (let i = 0; i < NP; i++) { const age = i * .045, z = carZ(Math.max(0, t - age)), life = i / NP;
      pp.set((rnd(i + 900) - .5) * (1 + life * 5), .6 + life * 3 * rnd(i + 901), z + 2.8 + (rnd(i + 902) - .5) * 2); let sc2 = (.35 + life * 1.8) * moving * (t > .3 ? 1 : 0); if (pp.distanceTo(camera.position) < 9) sc2 = 0; ss.set(sc2, sc2 * .7, sc2); m.compose(pp, q, ss); puffs.setMatrixAt(i, m); }
    puffs.instanceMatrix.needsUpdate = true; puffs.material.opacity = .4;
  } };
}
