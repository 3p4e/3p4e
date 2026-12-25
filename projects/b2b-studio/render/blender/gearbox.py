"""Blender test shot (own model): a planetary gearbox assembles itself, then runs. 5 s, 24 fps, 16:9. No AI video model.

Three gates:  python gearbox.py strip|preview|final OUT_DIR [first last]      (needs: Python 3.13, pip install bpy==5.3.1)
Gears: sun 18, planets 3 x 18, fixed ring 54 teeth. The turning speeds follow from the tooth counts, so the teeth really mesh (check_mesh.py).
"""
import math, sys
from math import cos, sin, pi, radians

FPS, FRAMES = 24, 120
M, ZS, ZP, ZR, N = 0.1, 18, 18, 54, 3          # module, teeth, number of planets
CD = M * (ZS + ZP) / 2                          # centre distance
RUN_AT, RUN_RAMP, SUN_DEG_S = 3.45, 0.7, 200.0  # start of running (s), ramp (s), sun speed (deg/s)


def involute(z, internal=False, backlash=0.012, steps=7):
    """Closed outline of a 20 degree involute gear. A tooth points along +x. Internal: the outline of the hole."""
    rp, a = M * z / 2, radians(20)
    rb = rp * cos(a)
    tip, root = (rp - M, rp + 1.25 * M) if internal else (rp + M, rp - 1.25 * M)
    inv = lambda r: math.sqrt(max((r / rb) ** 2 - 1, 0)) - math.acos(min(rb / r, 1))
    half = pi / (2 * z) - backlash / (2 * rp)   # half tooth angle on the pitch circle
    # internal gear: its tooth is the space of an external gear
    ang = (lambda r: half - (inv(rp) - inv(r))) if internal else (lambda r: half + inv(rp) - inv(r))
    lo, hi = (max(tip, rb), root) if internal else (max(root, rb), tip)
    rs = [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    if not internal and root < rb: rs = [root] + rs
    if internal and tip < rb: rs = [tip] + rs
    pts = []
    for k in range(z):
        c = 2 * pi * k / z
        order = rs if not internal else rs[::-1]
        side = [(r, c - ang(max(r, rb))) for r in order] + [(r, c + ang(max(r, rb))) for r in order[::-1]]
        pts += [(r * cos(t), r * sin(t)) for r, t in side]
    return pts


def ease(t, a, b):
    x = min(max((t - a) / (b - a), 0), 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def sun_angle(t):
    """Degrees. Smooth start, then constant speed."""
    u = max(t - RUN_AT, 0)
    return SUN_DEG_S * (u * u / (2 * RUN_RAMP) if u < RUN_RAMP else u - RUN_RAMP / 2)


def pose(t):
    """Offsets along the shaft and angles (degrees) of every part at time t."""
    s = sun_angle(t); c = s * ZS / (ZS + ZR)
    return dict(carrier=(-3.0 * (1 - ease(t, .15, 1.25)), c), planets=(1.75 * (1 - ease(t, .5, 1.65)), c, c - (s - c) * ZS / ZP + 180 / ZP),
                sun=(3.3 * (1 - ease(t, 1.0, 2.15)), s), clamp=(4.5 * (1 - ease(t, 1.6, 2.65)), 0),
                screws=[(5.7 * (1 - ease(t, 2.0 + .04 * i, 3.0 + .04 * i)), 900 * (1 - ease(t, 2.0 + .04 * i, 3.0 + .04 * i))) for i in range(8)])


def build():
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    def mat(name, col, metal, rough, bump=0.0, scale=60, stretch=(1, 1, 1), turned=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
        if turned:                                   # lathe-turned finish: highlights fan out from the shaft
            tg = nt.nodes.new("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = "X"
            b.inputs["Anisotropic"].default_value = turned; nt.links.new(tg.outputs[0], b.inputs["Tangent"])
        if bump:
            co, mp, no, bu = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeBump"))
            mp.inputs["Scale"].default_value = stretch; no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 4
            bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = .01
            nt.links.new(co.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs["Vector"])
            nt.links.new(no.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
        return m
    steel = mat("ground steel", (.62, .63, .65), 1, .27, .06, 40, (6, 1, 1), .75)
    dark = mat("bearing steel", (.30, .31, .33), 1, .25, turned=.7)
    bronze = mat("bronze", (.80, .46, .17), 1, .30, .06, 45, (6, 1, 1), .6)
    alu = mat("blasted aluminium", (.66, .67, .68), 1, .42, .18, 120)
    black = mat("black oxide", (.035, .037, .042), 1, .33)
    plaster = mat("plaster", (.43, .36, .295), 0, .9, .5, 2.2)

    def empty(name, parent=None):
        o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.parent = parent; return o

    def plate(name, outlines, x0, x1, m, parent, bevel=.014):
        """Extrude outlines (first = outside, others = holes) along the shaft (x) with a small machined edge."""
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
        cu.extrude = (x1 - x0) / 2 - bevel; cu.bevel_depth = bevel; cu.offset = -bevel; cu.bevel_resolution = 2
        for pts in outlines:
            sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
            for p, (a, b) in zip(sp.points, pts): p.co = (a, b, 0, 1)
        tmp = bpy.data.objects.new(name, cu); sc.collection.objects.link(tmp)
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp)
        # outline plane (a, b) -> (y, z), thickness -> x
        mid = (x0 + x1) / 2
        for v in me.vertices: v.co = Vector((v.co.z + mid, v.co.x, v.co.y))
        me.shade_smooth(); me.set_sharp_from_angle(angle=radians(32))
        me.materials.clear(); me.materials.append(m)
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent
        return o
    circ = lambda r, n=128, cx=0, cy=0, ph=0: [(cx + r * cos(2 * pi * i / n + ph), cy + r * sin(2 * pi * i / n + ph)) for i in range(n)]
    bolts = [(3.2 * cos(2 * pi * (i + .5) / 8), 3.2 * sin(2 * pi * (i + .5) / 8)) for i in range(8)]

    P = {}
    hous = empty("housing")
    plate("ring gear", [circ(3.55, 256), involute(ZR, True)] + [circ(.09, 32, *b) for b in bolts], -.45, .45, alu, hous, .012)
    P["clamp"] = empty("clamp")
    plate("clamp ring", [circ(3.55, 256), circ(2.88, 256)] + [circ(.115, 32, *b) for b in bolts], .455, .62, steel, P["clamp"], .02)
    P["carrier"] = empty("carrier")
    plate("carrier plate", [circ(2.42, 256)] + [circ(.36, 64, 1.35 * cos(t), 1.35 * sin(t)) for t in (pi / 3, pi, 5 * pi / 3)], -.78, -.47, steel, P["carrier"], .03)
    plate("output hub", [circ(.95)], -1.0, -.77, steel, P["carrier"], .03)
    plate("output shaft", [circ(.55)], -2.3, -.98, steel, P["carrier"], .04)
    for i in range(N):
        t = 2 * pi * i / N; c = (CD * cos(t), CD * sin(t))
        plate(f"pin {i}", [circ(.40, 96, *c)], -.5, .47, dark, P["carrier"], .03)
    P["planets"] = empty("planets"); P["planet"] = []
    for i in range(N):
        t = 2 * pi * i / N; e = empty(f"planet {i}", P["planets"]); e.location = (0, CD * cos(t), CD * sin(t))
        plate(f"planet gear {i}", [involute(ZP), circ(.55, 96)], -.40, .40, bronze, e, .012)
        plate(f"bearing {i}", [circ(.545, 96), circ(.415, 96)], -.38, .42, dark, e, .012)
        P["planet"].append(e)
    P["sun"] = empty("sun")
    plate("sun gear", [involute(ZS)], -.40, .40, steel, P["sun"], .012)
    key = [(x, y) for x, y in circ(.44, 128) if not (y > 0 and abs(x) < .09)]
    j = min(range(len(key)), key=lambda q: math.hypot(key[q][0] - .10, key[q][1] - .43))
    key[j + 1:j + 1] = [(.09, .30), (-.09, .30)]
    plate("input collar", [circ(.60)], .39, .56, steel, P["sun"], .025)
    plate("input shaft", [key], .55, 1.75, steel, P["sun"], .02)
    P["screws"] = []
    for i, b in enumerate(bolts):
        e = empty(f"screw {i}"); e.location = (0, *b)
        plate(f"head {i}", [circ(.18, 48), circ(.085, 6)], .625, .80, black, e, .014)
        plate(f"socket {i}", [circ(.10, 24)], .625, .68, black, e, .005)
        plate(f"thread {i}", [circ(.085, 32)], -.05, .64, black, e, .012)
        P["screws"].append((e, b))

    # animation: one pose per frame, straight from pose()
    for f in range(1, FRAMES + 2):
        p = pose((f - 1) / FPS)
        def put(o, x, ang): o.location.x = x; o.rotation_euler.x = radians(ang); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        put(P["carrier"], *p["carrier"]); put(P["sun"], *p["sun"]); put(P["clamp"], *p["clamp"])
        off, c, spin = p["planets"]; put(P["planets"], off, c)
        for i, e in enumerate(P["planet"]): e.rotation_euler.x = radians(spin - c); e.keyframe_insert("rotation_euler", frame=f)
        for (e, b), (x, a) in zip(P["screws"], p["screws"]): put(e, x, a)

    # set: a pale plaster wall in low sun; the shadow of the parts comes together with them
    bpy.ops.mesh.primitive_plane_add(size=900, location=(-9, 0, 0), rotation=(0, pi / 2, 0)); bpy.context.object.data.materials.append(plaster)

    def aim(o, target): o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    def light(kind, name, loc, target, energy, col, size):
        d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
        if kind == "SUN": d.angle = radians(size)
        else: d.shape = "RECTANGLE"; d.size, d.size_y = size
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; aim(o, target); return o
    light("SUN", "low sun", (10, -9, 8), (0, 0, 0), 6.0, (1, .80, .58), .5)
    light("AREA", "tall window", (3, 12, 3), (0, 0, 0), 900, (.80, .89, 1), (3, 12))
    light("AREA", "overhead strip", (6, -2, 11), (1, 0, 0), 500, (1, .95, .88), (12, 1.6))
    light("AREA", "front strip", (13, -1, 5), (0, 0, 0), 1100, (1, .93, .84), (1.4, 9))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.42, .50, .62, 1); bg.inputs[1].default_value = .22

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 60; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .9
    focus = empty("focus"); cam.data.dof.focus_object = focus
    for f in range(1, FRAMES + 2):
        t = (f - 1) / FPS; k = ease(t, -.6, 4.6)
        az, el, dist, tx = radians(-62 + 30 * k), radians(17 - 5 * k), 32 - 6 * ease(t, 1.9, 4.7), 1.35 * (1 - k)
        tgt = Vector((tx, 0, -.25)); cam.location = tgt + dist * Vector((cos(el) * cos(az), cos(el) * sin(az), sin(el))); aim(cam, tgt)
        focus.location = (tx + .45, 0, 0)
        for o in (cam, focus): o.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    for a in bpy.data.actions:                       # straight lines between the per-frame keys
        for fc in (c for l in a.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    return sc


def main():
    import bpy
    mode, out = sys.argv[1], sys.argv[2]
    sc = build(); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, FRAMES
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.seed = 7; sc.cycles.use_animated_seed = True; sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = False
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w, h, spp = dict(strip=(640, 360, 24), preview=(480, 270, 6), final=(1280, 720, 28))[mode]
    sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, spp
    sc.render.use_motion_blur = mode == "final"; sc.render.motion_blur_shutter = .5
    sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"
    frames = [1, 24, 44, 62, 78, 120] if mode == "strip" else range(*(int(x) + i for i, x in enumerate(sys.argv[3:5]))) if len(sys.argv) > 4 else range(1, FRAMES + 1)
    for f in frames:
        sc.frame_set(f); sc.render.filepath = f"{out}/{mode}_{f:04d}.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
