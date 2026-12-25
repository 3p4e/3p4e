"""ATP synthase turning, built from three measured positions (PDB 6N2Y, 6N2Z, 6N30; Guo et al. 2019, doi 10.7554/eLife.43128).

python atp_synthase.py check|strip|preview|final CIF_DIR [OUT_DIR first last]     (needs bpy==5.3.1 biotite scipy)
CIF_DIR holds 6n2y.cif.gz, 6n2z.cif.gz, 6n30.cif.gz from https://files.rcsb.org/download/

Measured: every atom position at the three rest points. Staged by us: the path between them, the speed, the colours, the empty
surroundings, and the front of the head removed so the shaft is visible. ATP, ADP, magnesium and phosphate are left out.
Direction: ATP-burning rotation is anticlockwise seen from the membrane (Noji et al. 1997, doi 10.1038/386299a0); making ATP is the reverse."""
import gzip, sys
from itertools import permutations
from math import cos, sin, pi, radians
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import biotite.structure.io.pdbx as pdbx

IDS = ("6n2y", "6n2z", "6n30"); FPS, FRAMES = 24, 144      # 6 s, one full turn, loops without a seam
KINDS = ("alpha", "beta", "gamma", "epsilon", "delta", "a", "b", "c")


def load(path):
    blk = pdbx.CIFFile.read(gzip.open(path, "rt")).block
    at = pdbx.get_structure(blk, model=1, use_author_fields=False); at = at[at.element != "H"]
    ent = dict(zip(blk["entity"]["id"].as_array(), blk["entity"]["pdbx_description"].as_array())); out = {k: [] for k in KINDS}
    for ch, e in zip(blk["struct_asym"]["id"].as_array(), blk["struct_asym"]["entity_id"].as_array()):
        d = ent[e].lower().replace(" chain", "")
        if "synthase" not in d: continue
        m = at.chain_id == ch
        out[d.split()[-1]].append(({(r, n, a): i for i, (r, n, a) in enumerate(zip(at.res_id[m], at.res_name[m], at.atom_name[m]))}, at.coord[m].astype(float), at.element[m]))
    return out


def fit(A, B):
    """Rotation R and shift t that lay A onto B."""
    ca, cb = A.mean(0), B.mean(0); U, _, V = np.linalg.svd((A - ca).T @ (B - cb)); d = np.sign(np.linalg.det(V.T @ U.T))
    R = V.T @ np.diag([1, 1, d]) @ U.T; return R, cb - R @ ca


def rms(A, B): return float(np.sqrt(((A - B) ** 2).sum(1).mean()))


def common(p, q):
    k = [x for x in p[0] if x in q[0]]; return p[1][[p[0][x] for x in k]], q[1][[q[0][x] for x in k]]


def match(folder):
    """The same atoms in all three states, in one frame. Returns [(kind, element, coords[3, n, 3])], up axis along z, unit nm."""
    st = [load(f"{folder}/{i}.cif.gz") for i in IDS]; base = st[0]; order = [{k: list(range(len(base[k]))) for k in KINDS}]
    up = np.mean([c[1].mean(0) for c in base["alpha"]], 0) - np.mean([c[1].mean(0) for c in base["c"]], 0); up /= np.linalg.norm(up)
    for s in st[1:]:
        best = None                                           # fixed frame: subunits a, b, b, delta
        for pb in permutations(range(2)):
            prs = [common(base["a"][0], s["a"][0]), common(base["delta"][0], s["delta"][0])] + [common(base["b"][i], s["b"][j]) for i, j in enumerate(pb)]
            A, B = np.concatenate([p[0] for p in prs]), np.concatenate([p[1] for p in prs]); R, t = fit(B, A); e = rms(B @ R.T + t, A)
            if best is None or e < best[0]: best = (e, R, t, pb)
        _, R, t, pb = best
        for k in KINDS: s[k] = [(i, x @ R.T + t, e) for i, x, e in s[k]]
        o = {"a": [0], "delta": [0], "gamma": [0], "epsilon": [0], "b": list(pb)}
        for k in ("alpha", "beta"): o[k] = list(min(permutations(range(3)), key=lambda p: sum(rms(*common(base[k][i], s[k][j])) for i, j in enumerate(p))))
        G = fit(*common(base["gamma"][0], s["gamma"][0]))     # the ring turns with the shaft: carry it along, take the nearest partner
        cen = np.array([c[1].mean(0) for c in s["c"]]); o["c"] = [int(np.argmin(((c[1].mean(0) @ G[0].T + G[1] - cen) ** 2).sum(1))) for c in base["c"]]
        assert sorted(o["c"]) == list(range(10)); order.append(o)
    parts = []; mid = np.mean([c[1].mean(0) for c in base["c"]], 0)
    e1 = base["b"][0][1].mean(0) - mid; e1 -= up * (e1 @ up); e1 /= -np.linalg.norm(e1); F = np.array([e1, np.cross(up, e1), up])   # outer stalk at the left
    for k in KINDS:
        for i in range(len(base[k])):
            ch = [st[s][k][order[s][k][i]] for s in range(3)]; keys = [x for x in ch[0][0] if x in ch[1][0] and x in ch[2][0]]
            parts.append((k, ch[0][2][[ch[0][0][x] for x in keys]], np.array([(c[1][[c[0][x] for x in keys]] - mid) @ F.T / 10 for c in ch])))
    return parts


class Motor:
    """Rest at a measured position, turn to the next. Rotor = one body on a screw axis; every other chain moves as a body plus its own bending."""
    def __init__(self, parts):
        self.parts = parts; self.rotor = [i for i, p in enumerate(parts) if p[0] in ("gamma", "epsilon", "c")]; self.steps = []; self.angles = []
        for s in range(3):
            n = (s + 1) % 3; A, B = (np.concatenate([parts[i][2][x] for i in self.rotor]) for x in (s, n)); R, t = fit(A, B); v = Rotation.from_matrix(R).as_rotvec()
            assert v[2] > 0; self.angles.append(np.degrees(np.linalg.norm(v))); ax = v / np.linalg.norm(v); slide = ax * (t @ ax)
            pt = np.linalg.lstsq(np.eye(3) - R, t - slide, rcond=None)[0]; mv = []
            for i, (k, _, X) in enumerate(parts):
                if i in self.rotor: r, c, d = v, pt, slide
                else: Q, _t = fit(X[s], X[n]); r, c = Rotation.from_matrix(Q).as_rotvec(), X[s].mean(0); d = X[n].mean(0) - c
                Q = Rotation.from_rotvec(r).as_matrix(); mv.append((r, c, d, (X[n] - c - d) @ Q + c - X[s]))
            self.steps.append(mv)

    def at(self, u):
        """u = 0..1 over one full turn."""
        s = int(u % 1 * 3); x = min(1, max(0, (u % 1 * 3 - s - .12) / .76)); x = x * x * x * (x * (6 * x - 15) + 10)
        return [(X[s] + x * bend - c) @ Rotation.from_rotvec(r * x).as_matrix().T + c + d * x for (_, _, X), (r, c, d, bend) in zip(self.parts, self.steps[s])]


def check(m):
    n = sum(p[2].shape[1] for p in m.parts); print("atoms used", n, "| turn per step", [round(a, 1) for a in m.angles], "sum", round(sum(m.angles), 1))
    err = max(np.abs(np.concatenate(m.at(s / 3)) - np.concatenate([p[2][s] for p in m.parts])).max() for s in range(3)); print(f"largest error at the measured positions {err:.6f} nm"); assert err < 1e-6
    head = [i for i, p in enumerate(m.parts) if p[0] in ("alpha", "beta")]; still = [i for i, p in enumerate(m.parts) if i not in m.rotor]; prev = None; jump = 0
    for f in range(0, 145, 8):
        c = m.at(f / 144); r, o = np.concatenate([c[i] for i in m.rotor]), np.concatenate([c[i] for i in still]); d = cKDTree(o).query(r)[0]
        print(f"frame {f:3d}  closest rotor atom {d.min():.3f} nm  rotor atoms under 0.25 nm: {(d < .25).sum()} of {len(r)}")
    for f in range(145):
        c = np.concatenate(m.at(f / 144)); jump = max(jump, 0 if prev is None else np.linalg.norm(c - prev, axis=1).max()); prev = c
    print(f"largest move of one atom between two frames {jump:.2f} nm")


COL = {"alpha": (.27, .31, .37), "beta": (.60, .61, .60), "gamma": (.95, .47, .06), "epsilon": (.80, .22, .05), "c": (.92, .64, .20), "mark": (.62, .07, .03), "a": (.09, .19, .24), "b": (.12, .25, .30), "delta": (.16, .29, .33)}


def render(m, mode, out, first, last):
    import bpy
    from mathutils import Vector
    w, h, spp, frames = dict(strip=(640, 360, 20, (1, 17, 25, 33, 49, 97)), preview=(480, 270, 6, range(first, last + 1)), final=(1280, 720, 28, range(first, last + 1)))[mode]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; clouds = []; n = dict.fromkeys(KINDS, 0)
    front = {k: min((i for i, p in enumerate(m.parts) if p[0] == k), key=lambda i: m.parts[i][2][0][:, 1].mean()) for k in ("alpha", "beta")}   # camera looks along +y
    mats = {}
    for name, c in COL.items():
        mats[name] = bpy.data.materials.new(name); b = next(x for x in mats[name].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .5; b.inputs["Subsurface Weight"].default_value = .1; b.inputs["Subsurface Radius"].default_value = (.3, .2, .15)
    for i, (k, el, X) in enumerate(m.parts):
        n[k] += 1
        if i in front.values(): continue
        pc = bpy.data.pointclouds.new(f"{k}{n[k]}"); pc.resize(X.shape[1]); r = np.vectorize(lambda e: {"C": .17, "N": .155, "O": .152}.get(e, .18))(el)
        (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", r.astype("f"))
        pc.materials.append(mats["mark" if k == "c" and n[k] == 1 else k]); sc.collection.objects.link(bpy.data.objects.new(pc.name, pc)); clouds.append((i, pc))

    def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()
    allp = np.concatenate([p[2][0] for p in m.parts]); lo, hi = allp.min(0), allp.max(0); mid = Vector((lo + hi) / 2)
    for kind, loc, e, col, size in (("SUN", (-12, -11, 14), 4.2, (1, .87, .72), 3), ("AREA", (16, -14, -2), 1500, (.70, .84, 1), 12), ("AREA", (3, 20, 14), 5000, (1, .9, .8), 10)):
        d = bpy.data.lights.new("l", kind); d.energy = e; d.color = col; setattr(d, "angle" if kind == "SUN" else "size", radians(size) if kind == "SUN" else size)
        o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = Vector(loc) + mid; aim(o, mid)
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.node_tree.nodes["Background"].inputs[0].default_value = (.035, .045, .05, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
    sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True
    sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    for f in frames:
        u = (f - 1) / FRAMES; pos = m.at(u); az = radians(5 * sin(2 * pi * u))          # slow sway, back at the start for the loop
        for i, pc in clouds: pc.attributes["position"].data.foreach_set("vector", pos[i].astype("f").ravel()); pc.update_tag()
        cam.location = mid + 86 * Vector((sin(az) * cos(.16), -cos(az) * cos(.16), sin(.16))); aim(cam, mid)
        sc.render.filepath = f"{out}/{mode}_{f:04d}.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    motor = Motor(match(sys.argv[2])); mode = sys.argv[1]
    if mode == "check": check(motor)
    else: render(motor, mode, sys.argv[3], *(map(int, sys.argv[4:6]) if len(sys.argv) > 5 else (1, FRAMES)))
