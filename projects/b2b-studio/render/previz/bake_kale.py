#!/usr/bin/env python3
"""Turn map and height data into kale_map.json for kale.html.
  python3 -I bake_kale.py <folder with m*.osm, t_X_Y.png (zoom 15), w_X_Y.png (zoom 11)> kale_map.json
Map: (c) OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright). Heights: AWS Terrain Tiles.
Scene frame: metres, origin = the round tower at the south-east tip, y = 0 one metre below the ground there. x/z are turned so that the wall the tail breaks lies where the performance expects it."""
import sys, glob, math, json
import xml.etree.ElementTree as ET
from PIL import Image
d, out = sys.argv[1], sys.argv[2]; LA, LO = 42.00055, 21.43325; KX, KZ = 111320 * math.cos(math.radians(LA)), 111132
N, W, R, NT = {}, {}, {}, []
for f in sorted(glob.glob(d + '/m*.osm')):
    for e in ET.parse(f).getroot():
        t = {k.get('k'): k.get('v') for k in e.findall('tag')}
        if e.tag == 'node':
            if e.get('id') not in N and t: NT.append((e.get('id'), t))
            N[e.get('id')] = ((float(e.get('lon')) - LO) * KX, -(float(e.get('lat')) - LA) * KZ)
        elif e.tag == 'way': W[e.get('id')] = ([n.get('ref') for n in e.findall('nd')], t)
        elif e.tag == 'relation': R[e.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in e.findall('member')], t)
def tiles(pre, z):
    T = {tuple(map(int, f.split('/')[-1][2:-4].split('_'))): Image.open(f).convert('RGB').load() for f in glob.glob(f'{d}/{pre}_*.png')}
    def px(i, j):
        c = T.get((i // 256, j // 256)); return None if c is None else (lambda p: p[0] * 256 + p[1] + p[2] / 256 - 32768)(c[i % 256, j % 256])
    def h(x, y):
        lo, la, n = LO + x / KX, LA - y / KZ, 2 ** z; u = (lo + 180) / 360 * n * 256 - .5; v = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n * 256 - .5
        i, j = math.floor(u), math.floor(v); q = [px(i, j), px(i + 1, j), px(i, j + 1), px(i + 1, j + 1)]
        return None if None in q else (q[0] * (1 - u + i) + q[1] * (u - i)) * (1 - v + j) + (q[2] * (1 - u + i) + q[3] * (u - i)) * (v - j)
    return h
near, far = tiles('t', 15), tiles('w', 11)
P = lambda i: [N[n] for n in W[i][0] if n in N]
def centre(p): p = p[:-1] if p[0] == p[-1] else p; return sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)
CX, CZ = centre(P('177695165')); east = P('172158102'); BL = 38.11
k = next(i for i, p in enumerate(east) if i > 5 and math.hypot(p[0] - CX, p[1] - CZ) > BL + 4)
a, b = east[k - 1], east[k]; best = min((abs(math.hypot(a[0] + (b[0] - a[0]) * s / 200 - CX, a[1] + (b[1] - a[1]) * s / 200 - CZ) - BL - 4), s) for s in range(201))[1] / 200
end = (a[0] + (b[0] - a[0]) * best, a[1] + (b[1] - a[1]) * best)
rot = math.atan2(-12.5, 36) - math.atan2(end[1] - CZ, end[0] - CX); c, s = math.cos(rot), math.sin(rot)
L = lambda p: (c * (p[0] - CX) - s * (p[1] - CZ), s * (p[0] - CX) + c * (p[1] - CZ)); U = lambda x, z: (CX + c * x + s * z, CZ - s * x + c * z)
r1 = lambda p: [round(v, 1) for q in p for v in q]
E0 = near(CX, CZ) - 1.0; print('ground at tower %.1f m, scene turned by %.1f deg; wall chord off the mapped line by at most %.1f m' % (E0 + 1, math.degrees(rot), max(abs((p[0] - CX) * math.sin(-rot + math.atan2(-12.5, 36)) - (p[1] - CZ) * math.cos(-rot + math.atan2(-12.5, 36))) for p in east[6:k])))
ring = [L(p) for p in P('474873958')]
def inside(x, z):
    r = False
    for (x0, z0), (x1, z1) in zip(ring, ring[1:]):
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0: r = not r
    return r
def dist(x, z, line):
    m = 1e9
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        dx, dz = x1 - x0, z1 - z0; t = max(0, min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz + 1e-9))); m = min(m, math.hypot(x - x0 - dx * t, z - z0 - dz * t))
    return m
sm = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a))))
def ground(x, z):  # 30 m height data cannot show the step at the wall: inside, the photos show the grass close below the battlements; kept lower where the tail comes through (our choice)
    y = near(*U(x, z)) - E0
    if abs(x) < 300 and abs(z) < 300 and inside(x, z): y += (1.2 + 2.2 * sm(math.hypot(x - 21, z + 11), 14, 32)) * sm(dist(x, z, ring), .3, 2.6) * (1 - .6 * sm(dist(x, z, ring), 15, 60))
    q = math.hypot(x, z); return y + (1 - y) * (1 - sm(q, 4.5, 9))
grid = lambda f, half, step: {'half': half, 'step': step, 'y': [round(f(i * step - half, j * step - half), 1) for j in range(2 * half // step + 1) for i in range(2 * half // step + 1)]}
def farh(x, z): v = far(*U(x, z)); return (v if v is not None else 300) - E0
def cont(p, n0):  # rest of the east wall after the part that can break
    return [L(end)] + [L(q) for q in p[n0:]]
walls = [{'k': 'east', 'h': 8.6, 'w': 2.0, 'p': r1(cont(east, k))}, {'k': 'south', 'h': 8.6, 'w': 2.0, 'p': r1([L(p) for p in P('177695166')])}, {'k': 'inner', 'h': 7.5, 'w': 2.4, 'p': r1([L(p) for p in P('34321902')])}, {'k': 'west', 'h': 9.5, 'w': 2.4, 'p': r1([L(p) for p in P('1562527600')])}, {'k': 'gate', 'h': 7.0, 'w': 1.6, 'p': r1([L(p) for p in P('177695162')])}] + [{'k': 'ruin', 'h': 1.8, 'w': 2.2, 'p': r1([L(p) for p in P(i)])} for i in ('1563505316', '1563538827', '1563505315')]
square = [r1([L(p) for p in P(i)[:-1]]) for i in ('411111578', '411111604', '411111616', '411111605', '1562208086', '1562495234', '1562208088')]
skip = {'177695165', '177695168', '411111578', '411111604', '411111616', '411111605', '1562208086', '1562495234', '1562208088', '1562495233', '1562208085'}
def num(v, z=None):
    try: return float(str(v).replace('m', '').strip())
    except ValueError: return z
def area(p): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2
bld, seen = [], set()
def building(ns, t):
    p = [L(N[n]) for n in ns if n in N]
    if len(p) < 4: return
    p = p[:-1] if p[0] == p[-1] else p; A = area(p)
    if A < 14: return
    q = (round(p[0][0]), round(p[0][1]), round(A)); 
    if q in seen: return
    seen.add(q); f = num(t.get('building:levels')); h = num(t.get('height')) or (f * 3.2 + .8 if f else (4.5 if A < 90 else 7.5 if A < 350 else 11 if A < 1200 else 14)); low = 'ruins' in t or t.get('historic') == 'ruins'
    dome = t.get('roof:shape') == 'dome' or t.get('building') == 'mosque' or t.get('tomb') == 'turbe' or t.get('bath:type') == 'hammam'
    bld.append([round(1.5 if low else h, 1), 1 if dome else 0, 1 if low else 0] + r1(p))
for i, (ns, t) in W.items():
    if t.get('building') and i not in skip: building(ns, t)
for m, t in R.values():
    if t.get('building') and 'historic' not in t:
        for ty, ref, role in m:
            if ty == 'way' and role == 'outer' and ref in W: building(W[ref][0], t)
wid = {'motorway': 16, 'trunk': 15, 'primary': 14, 'secondary': 11, 'tertiary': 9, 'residential': 6.5, 'unclassified': 6, 'service': 4, 'pedestrian': 6, 'living_street': 5, 'footway': 2.2, 'path': 1.4, 'steps': 2.2, 'track': 2.5, 'cycleway': 2.2}
flat = lambda *q: [r1([L(N[n]) for n in ns if n in N]) for ns, t in W.values() if any(t.get(a) in b for a, b in q) and len(ns) > 3 and ns[0] == ns[-1]]
roads = [[wid[t['highway']], 1 if t['highway'] in ('footway', 'path', 'steps', 'pedestrian', 'track', 'cycleway', 'living_street') else 0] + r1([L(N[n]) for n in ns if n in N]) for ns, t in W.values() if t.get('highway') in wid and not t.get('tunnel')]
data = {'credit': 'Map data (c) OpenStreetMap contributors, ODbL 1.0; heights: AWS Terrain Tiles', 'turn': round(math.degrees(rot), 2), 'fine': grid(ground, 180, 3), 'mid': grid(ground, 1200, 20), 'far': grid(farh, 14000, 280), 'ring': r1(ring), 'walls': walls, 'square': square, 'tower2': r1([L(centre(P('177695168')))]), 'bld': bld, 'roads': roads,
        'green': flat(('landuse', ('grass', 'village_green')), ('leisure', ('park', 'garden', 'common')), ('natural', ('grass', 'scrub', 'wood'))), 'water': flat(('natural', ('water',))),
        'trees': r1([L(N[i]) for i, t in NT if t.get('natural') == 'tree']), 'minaret': r1([L(N[i]) for i, t in NT if t.get('tower:type') == 'minaret' or t.get('man_made') == 'minaret'] + [L(centre(P(i))) for i, (ns, t) in W.items() if t.get('tower:type') == 'minaret' or t.get('man_made') == 'minaret'])}
json.dump(data, open(out, 'w'), separators=(',', ':'))
print('buildings', len(bld), 'roads', len(roads), 'green', len(data['green']), 'water', len(data['water']), 'trees', len(data['trees']) // 2, 'minarets', len(data['minaret']) // 2, 'second tower', data['tower2'])
for w in walls: print(w['k'], w['p'][:4], '...', w['p'][-2:])
print('sun side: north is', [round(v, 2) for v in (s, -c)])
