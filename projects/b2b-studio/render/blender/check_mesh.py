"""Numeric check of the gearbox: do any teeth cut into each other? Run: python check_mesh.py   (needs shapely)"""
from math import cos, sin, pi
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate
from gearbox import *

sun, planet, hole = Polygon(involute(ZS)), Polygon(involute(ZP)), Polygon(involute(ZR, True))
assert sun.is_valid and planet.is_valid and hole.is_valid
ring = Polygon([(3.55 * cos(2 * pi * i / 256), 3.55 * sin(2 * pi * i / 256)) for i in range(256)]).difference(hole)
worst = gap = 0
for f in range(FRAMES * 4 + 1):                       # four checks per frame
    p = pose(f / 4 / FPS); s = p["sun"][1]; _, c, spin = p["planets"]
    S = rotate(sun, s, origin=(0, 0)); places = []
    for i in range(N):
        t = 2 * pi * i / N + c * pi / 180
        g = translate(rotate(planet, spin, origin=(0, 0)), CD * cos(t), CD * sin(t)); places.append(g)
        worst = max(worst, g.intersection(S).area, g.intersection(ring).area); gap = max(gap, g.distance(S), g.distance(ring))
    worst = max(worst, places[0].intersection(places[1]).area)
print(f"largest overlap {worst:.6f} (one tooth is about {M * pi / 2 * 2.25 * M:.4f}), largest gap between meshing gears {gap:.4f}")
raise SystemExit(worst > 1e-4 or gap > .02)
