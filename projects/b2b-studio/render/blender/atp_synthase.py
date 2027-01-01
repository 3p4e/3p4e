"""ATP synthase at work in its membrane, built from three measured positions (PDB 6N2Y, 6N2Z, 6N30; Guo et al. 2019, doi 10.7554/eLife.43128).

python atp_synthase.py check|strip|preview|final DATA_DIR [OUT_DIR first last]     (needs bpy==5.3.1 biotite scipy; uses a GPU if there is one)
python atp_synthase.py clay|depth|id|plate DATA_DIR OUT_DIR first last [IMAGE]     guides for AI video, 1280x704; plate = finished film with IMAGE behind the exact model
DATA_DIR (fetch_data.sh): 6n2y.cif.gz 6n2z.cif.gz 6n30.cif.gz from files.rcsb.org, 6n2y_opm.pdb from the OPM database (membrane planes)

Measured: every protein atom at the three rest points; where ADP sits in the closed pocket. Calculated by OPM: height, tilt and thickness of the membrane.
Published: ADP and phosphate enter the open pocket, closing it makes ATP, the next opening releases it (Guo et al.); one ATP per third of a turn.
Staged by us: the path between rest points, speed, colours, glow, single lipids, how molecules fly in and out, and the front of head and membrane removed.
Left out: the permanently bound ATP in the alpha subunits, magnesium, water, protons, and the third pocket (it sits in the part cut away)."""
import gzip, sys
from itertools import permutations
from math import cos, sin, pi, radians
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import biotite.structure.io.pdbx as pdbx

IDS = ("6n2y", "6n2z", "6n30"); FPS, FRAMES = 24, 192      # 8 s, one full turn, loops without a seam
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


def membrane(folder):
    """Membrane normal (towards the head) and middle, in the frame of the 6N2Y file."""
    blk = pdbx.CIFFile.read(gzip.open(f"{folder}/6n2y.cif.gz", "rt")).block; at = pdbx.get_structure(blk, model=1, use_author_fields=False); at = at[at.atom_name == "CA"]
    raw = {(str(c), int(r)): x for c, r, x in zip(at.chain_id, at.res_id, at.coord)}; P, Q = [], []
    for l in open(f"{folder}/6n2y_opm.pdb"):
        if l[:4] == "ATOM" and l[12:16] == " CA " and (l[21], int(l[22:26])) in raw: P.append([float(l[a:a + 8]) for a in (30, 38, 46)]); Q.append(raw[l[21], int(l[22:26])])
    P, Q = np.array(P), np.array(Q, float); R, t = fit(P, Q); assert len(P) > 4000 and rms(P @ R.T + t, Q) < .01
    n = R @ np.array([0, 0, 1.0]); head = Q.mean(0) - t; return (n if n @ head > 0 else -n), t


def match(folder):
    """The same atoms in all three states, in one frame. Returns [(kind, element, coords[3, n, 3])], up axis along z, unit nm."""
    st = [load(f"{folder}/{i}.cif.gz") for i in IDS]; base = st[0]; order = [{k: list(range(len(base[k]))) for k in KINDS}]
    up, middle = membrane(folder)
    for s in st[1:]:
        best = None                                           # which b is which: fit on a, b, b, delta
        for pb in permutations(range(2)):
            prs = [common(base["a"][0], s["a"][0]), common(base["delta"][0], s["delta"][0])] + [common(base["b"][i], s["b"][j]) for i, j in enumerate(pb)]
            A, B = np.concatenate([p[0] for p in prs]), np.concatenate([p[1] for p in prs]); R, t = fit(B, A); e = rms(B @ R.T + t, A)
            if best is None or e < best[0]: best = (e, R, t, pb)
        pb = best[3]; R, t = fit(*common(s["a"][0], base["a"][0]))      # fixed frame: subunit a, which sits in the membrane
        for k in KINDS: s[k] = [(i, x @ R.T + t, e) for i, x, e in s[k]]
        o = {"a": [0], "delta": [0], "gamma": [0], "epsilon": [0], "b": list(pb)}
        for k in ("alpha", "beta"): o[k] = list(min(permutations(range(3)), key=lambda p: sum(rms(*common(base[k][i], s[k][j])) for i, j in enumerate(p))))
        G = fit(*common(base["gamma"][0], s["gamma"][0]))     # the ring turns with the shaft: carry it along, take the nearest partner
        cen = np.array([c[1].mean(0) for c in s["c"]]); o["c"] = [int(np.argmin(((c[1].mean(0) @ G[0].T + G[1] - cen) ** 2).sum(1))) for c in base["c"]]
        assert sorted(o["c"]) == list(range(10)); order.append(o)
    parts = []; mid = np.mean([c[1].mean(0) for c in base["c"]], 0); mid += up * ((middle - mid) @ up)
    e1 = base["b"][0][1].mean(0) - mid; e1 -= up * (e1 @ up); e1 /= -np.linalg.norm(e1); F = np.array([e1, np.cross(up, e1), up])   # outer stalk at the left
    for k in KINDS:
        for i in range(len(base[k])):
            ch = [st[s][k][order[s][k][i]] for s in range(3)]; keys = [x for x in ch[0][0] if x in ch[1][0] and x in ch[2][0]]
            parts.append([k, ch[0][2][[ch[0][0][x] for x in keys]], np.array([(c[1][[c[0][x] for x in keys]] - mid) @ F.T / 10 for c in ch]), keys])
    return parts, lambda x: (x - mid) @ F.T / 10


class Ligands:
    """ADP + phosphate fly into the open pocket, become ATP while it closes, and leave when it opens again. One schedule per pocket, a third of a turn apart."""
    def __init__(self, folder, m, scene):
        blk = pdbx.CIFFile.read(gzip.open(f"{folder}/6n2y.cif.gz", "rt")).block; at = pdbx.get_structure(blk, model=1, use_author_fields=False); at = at[at.element != "H"]
        adp = at[at.res_name == "ADP"]; atp = at[at.res_name == "ATP"]; atp = atp[atp.chain_id == atp.chain_id[0]]
        A, B = (dict(zip(x.atom_name, x.coord.astype(float))) for x in (atp, adp)); k = [n for n in B if n in A]
        Q, q = fit(np.array([A[n] for n in k]), np.array([B[n] for n in k]))          # whole ATP laid on the measured ADP
        self.m, self.element = m, atp.element; self.X = scene(atp.coord @ Q.T + q); self.gamma = np.isin(atp.atom_name, ["PG", "O1G", "O2G", "O3G"]); assert self.gamma.sum() == 4
        b = [i for i, p in enumerate(m.parts) if p[0] == "beta"]; ref = m.parts[b[2]]; d = cKDTree(self.X).query(ref[2][0])[0] < .9
        keys = [x for x, y in zip(ref[3], d) if y and all(x in m.parts[i][3] for i in b)]; self.ix = [(i, [m.parts[i][3].index(x) for x in keys]) for i in b]
        self.ref = ref[2][0][self.ix[2][1]]; assert len(keys) > 60

    def at(self, u, pos):
        """For every pocket: atom positions (or None while out of the picture) and glow 0..1."""
        out = []; S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
        for n, (i, ix) in enumerate(self.ix):
            f = (3 * u - n) % 3                                # 0 open and loaded, 1 closed, 2 open and empty
            R, t = fit(self.ref, pos[i][ix]); X = self.X @ R.T + t; c = X.mean(0); away = c * (1, 1, 0); away /= np.linalg.norm(away)
            way = away + (.7 * np.sign(c[0]), -.25, 0); way /= np.linalg.norm(way)
            if 1.95 < f < 2.1: out.append((None, 0)); continue
            if f >= 2.1: q = 1 - S(2.1, 2.97, f); rise = np.array([5.0, -4.0])                                  # ADP from above, phosphate from below
            else: q = (max(0, f - 1.35) / .6) ** 2; rise = np.array([3.0, 3.0])                                 # ATP leaves
            join = S(.3, .7, f) if f < 2 else 0; Y = np.empty_like(X)
            for g, m in ((0, ~self.gamma), (1, self.gamma)):
                cc = X[m].mean(0) if f >= 2 else c; T = Rotation.from_rotvec(np.array([1.2, .7, 2.0]) * q * (2 if g else 1.4)).as_matrix()
                Y[m] = (X[m] - cc) @ T.T + cc + way * (30 * q + (.35 * (1 - join) if g else 0)) + (0, 0, rise[g] * q)
            out.append((Y, join if f < 2 else 0))
        return out


class Motor:
    """Rest at a measured position, turn to the next. Rotor = one body on a screw axis; every other chain moves as a body plus its own bending."""
    def __init__(self, parts):
        self.parts = parts; self.rotor = [i for i, p in enumerate(parts) if p[0] in ("gamma", "epsilon", "c")]; self.steps = []; self.angles = []
        for s in range(3):
            n = (s + 1) % 3; A, B = (np.concatenate([parts[i][2][x] for i in self.rotor]) for x in (s, n)); R, t = fit(A, B); v = Rotation.from_matrix(R).as_rotvec()
            assert v[2] > 0; self.angles.append(np.degrees(np.linalg.norm(v))); ax = v / np.linalg.norm(v); slide = ax * (t @ ax)
            pt = np.linalg.lstsq(np.eye(3) - R, t - slide, rcond=None)[0]; mv = []
            for i, (k, _, X, _) in enumerate(parts):
                if i in self.rotor: r, c, d = v, pt, slide
                else: Q, _t = fit(X[s], X[n]); r, c = Rotation.from_matrix(Q).as_rotvec(), X[s].mean(0); d = X[n].mean(0) - c
                Q = Rotation.from_rotvec(r).as_matrix(); mv.append((r, c, d, (X[n] - c - d) @ Q + c - X[s]))
            self.steps.append(mv)

    def at(self, u):
        """u = 0..1 over one full turn."""
        s = int(u % 1 * 3); x = min(1, max(0, (u % 1 * 3 - s - .12) / .76)); x = x * x * x * (x * (6 * x - 15) + 10)
        return [(X[s] + x * bend - c) @ Rotation.from_rotvec(r * x).as_matrix().T + c + d * x for (_, _, X, _), (r, c, d, bend) in zip(self.parts, self.steps[s])]


def check(m, lig):
    n = sum(p[2].shape[1] for p in m.parts); print("atoms used", n, "| turn per step", [round(a, 1) for a in m.angles], "sum", round(sum(m.angles), 1))
    err = max(np.abs(np.concatenate(m.at(s / 3)) - np.concatenate([p[2][s] for p in m.parts])).max() for s in range(3)); print(f"largest error at the measured positions {err:.6f} nm"); assert err < 1e-6
    head = [i for i, p in enumerate(m.parts) if p[0] in ("alpha", "beta")]; still = [i for i, p in enumerate(m.parts) if i not in m.rotor]; prev = None; jump = 0
    for f in range(0, FRAMES + 1, 8):
        c = m.at(f / FRAMES); r, o = np.concatenate([c[i] for i in m.rotor]), np.concatenate([c[i] for i in still]); d = cKDTree(o).query(r)[0]
        L = lig.at(f / FRAMES, c); near = [None if y is None else round(float(cKDTree(np.concatenate(c)).query(y)[0].min()), 2) for y, _ in L]
        print(f"frame {f:3d}  rotor atoms under 0.25 nm: {(d < .25).sum()} of {len(r)}  ATP/ADP to nearest protein atom (nm): {near}  glow {[round(g, 2) for _, g in L]}")
    for f in range(FRAMES + 1):
        c = np.concatenate(m.at(f / FRAMES)); jump = max(jump, 0 if prev is None else np.linalg.norm(c - prev, axis=1).max()); prev = c
    top = [np.concatenate([m.at(f / FRAMES)[i] for i in head]).mean(0) for f in range(0, FRAMES, 4)]
    print(f"largest move of one atom between two frames {jump:.2f} nm, head sways {np.ptp(top, axis=0).round(2)} nm")


def lipids(m, x=36, back=42, front=1.2, half=1.53, seed=5):
    """Two layers of simplified lipids (head + two tails) at the published height and thickness, kept clear of the protein over the whole turn."""
    rng = np.random.default_rng(seed); swept = np.concatenate([np.concatenate(m.at(u)) for u in np.linspace(0, 1, 25)[:-1]]); swept = swept[abs(swept[:, 2]) < half + .9]; tree = cKDTree(swept)
    g = .80; gx, gy = np.meshgrid(np.arange(-x, x, g), np.arange(-front, back, g * .866)); gx[1::2] += g / 2; P = np.stack([gx.ravel(), gy.ravel()], 1); atoms, tag, owner = [], [], []
    for side in (1, -1):
        for p in P + rng.normal(0, .09, P.shape):
            h = half + rng.normal(0, .06); pts, kind = [], []
            for d in ((0, 0, .42), (.13, .05, .47), (-.12, .06, .45), (.02, -.13, .40), (.05, .04, .58), (.10, .10, .70), (.0, .12, .80), (.1, 0, .22), (-.1, .02, .20), (0, .1, .10)): pts.append(np.array(d) + rng.normal(0, .03, 3)); kind.append(0)
            for leg in (-.22, .22):
                a = rng.uniform(0, 2 * pi); q = np.array([leg * cos(a), leg * sin(a), 0.0]); lean = rng.normal(0, .25, 2); n = rng.integers(13, 16)
                for c in range(n): lean = lean * .8 + rng.normal(0, .16, 2); q = q + (lean[0] * .1, lean[1] * .1, -(h - .05) / n); pts.append(q + (.045 * (-1) ** c, 0, 0)); kind.append(1)
            a = rng.uniform(0, 2 * pi); pts = np.array(pts) @ np.array([[cos(a), sin(a), 0], [-sin(a), cos(a), 0], [0, 0, 1]]) + (0, 0, h); pts[:, 2] *= side; pts[:, :2] += p
            if abs(p[0]) < 10 and p[1] < 10 and tree.query(pts)[0].min() < .30: continue
            atoms.append(pts); tag.append(kind); owner.append(np.full(len(pts), len(atoms) - 1))
    n = len(atoms); return np.concatenate(atoms), np.concatenate(tag), np.concatenate(owner), (rng.uniform(0, 2 * pi, (n, 3)), rng.integers(1, 4, (n, 3)), n)


def wobble(own, w, u):
    """Heat motion of the lipids: small, different for each one, back at the start after one loop."""
    return (np.sin(2 * pi * w[1] * u + w[0]) * (.09, .09, .05))[own]


COL = {"alpha": (.27, .31, .37), "beta": (.60, .61, .60), "gamma": (.95, .47, .06), "epsilon": (.80, .22, .05), "c": (.92, .64, .20), "mark": (.62, .07, .03), "a": (.09, .19, .24), "b": (.12, .25, .30), "delta": (.16, .29, .33), "lipid head": (.30, .19, .23), "lipid tail": (.50, .43, .34)}; MINT = (.04, .72, .30)


def guides(bpy, sc, mode, out, chains, fats, mol):
    """Turn the finished scene into a guide: grey clay, distance, or one flat colour per chain (lipids black: they are not checked)."""
    import colorsys, json, os
    sc.camera.data.dof.use_dof = False; vl = sc.view_layers[0]; sc.view_settings.look = "None"

    def flat(name, colour=None):
        mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); em, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0])
        if colour: em.inputs[0].default_value = (*colour, 1)
        else:
            c, mp = nt.nodes.new("ShaderNodeCameraData"), nt.nodes.new("ShaderNodeMapRange")
            for i, v in zip((1, 2, 3, 4), (66, 126, 1, 0)): mp.inputs[i].default_value = v
            nt.links.new(c.outputs["View Z Depth"], mp.inputs[0]); nt.links.new(mp.outputs[0], em.inputs[0])
        return mt
    bg = sc.world.node_tree.nodes["Background"].inputs[0]
    if mode == "clay":
        mt = bpy.data.materials.new("clay"); b = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.5, .5, .5, 1); b.inputs["Roughness"].default_value = .9; vl.material_override = mt
        bg.default_value = (.12, .12, .12, 1)
        for o in sc.objects:
            if o.type == "LIGHT": o.data.color = (1, 1, 1)
        return
    sc.view_settings.view_transform = "Raw"; sc.render.filter_size = .01; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; bg.default_value = (0, 0, 0, 1)
    if mode == "depth": vl.material_override = flat("depth"); return
    names = {}
    for i, (n, pc) in enumerate(chains + mol): names[n] = colorsys.hsv_to_rgb(i * .618 % 1, .55 + .45 * (i % 2), 1 - .22 * (i % 3)); pc.materials[0] = flat(f"id {n}", names[n])
    for pc in fats: pc.materials[0] = flat("id lipid", (0, 0, 0))
    os.makedirs(out, exist_ok=True); json.dump({k: [round(255 * x) for x in c] for k, c in names.items()}, open(f"{out}/parts.json", "w"), indent=0)


def render(m, lig, mode, out, first, last, image=None):
    import bpy
    from mathutils import Vector
    w, h, spp, frames = dict(strip=(640, 360, 20, (1, 33, 65, 96, 112, 125, 136, 145, 158)), preview=(480, 270, 6, range(first, last + 1)), final=(1280, 720, 28, range(first, last + 1)),
                             clay=(1280, 704, 16, range(first, last + 1)), depth=(1280, 704, 1, range(first, last + 1)), id=(1280, 704, 1, range(first, last + 1)), plate=(1280, 704, 28, range(first, last + 1)))[mode]; guide = mode in ("clay", "depth", "id")
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; clouds = []; n = dict.fromkeys(KINDS, 0)
    front = {k: min((i for i, p in enumerate(m.parts) if p[0] == k), key=lambda i: m.parts[i][2][0][:, 1].mean()) for k in ("alpha", "beta")}   # camera looks along +y
    RAD = {"C": .17, "N": .155, "O": .152}; mats = {}

    def cloud(name, rad, mat):
        pc = bpy.data.pointclouds.new(name); pc.resize(len(rad)); (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", rad.astype("f"))
        pc.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new(name, pc)); return pc

    def put(pc, x): pc.attributes["position"].data.foreach_set("vector", x.astype("f").ravel()); pc.update_tag()

    for name, c in COL.items():
        mats[name] = bpy.data.materials.new(name); b = next(x for x in mats[name].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .5; b.inputs["Subsurface Weight"].default_value = .1; b.inputs["Subsurface Radius"].default_value = (.3, .2, .15)
    for i, (k, el, X, _) in enumerate(m.parts):
        n[k] += 1
        if i in front.values(): continue
        clouds.append((i, cloud(f"{k}{n[k]}", np.vectorize(lambda e: RAD.get(e, .18))(el), mats["mark" if k == "c" and n[k] == 3 else k])))
    fat, kind, own, wob = lipids(m); fats = [(kind == j, cloud(f"lipid{j}", np.full((kind == j).sum(), .19 if j == 0 else .17), mats[("lipid head", "lipid tail")[j]])) for j in (0, 1)]
    print("lipids", wob[2], "lipid atoms", len(fat)); bg = (.035, .045, .05, 1)
    for name in ("lipid head", "lipid tail"):                                   # far membrane fades into the dark background
        nt = mats[name].node_tree; ob = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); sh = ob.inputs[0].links[0].from_socket
        cd, mr, em, mx = (nt.nodes.new(x) for x in ("ShaderNodeCameraData", "ShaderNodeMapRange", "ShaderNodeEmission", "ShaderNodeMixShader")); em.inputs[0].default_value = bg
        mr.inputs[1].default_value = 88; mr.inputs[2].default_value = 122; mr.interpolation_type = "SMOOTHSTEP"; nt.links.new(cd.outputs["View Distance"], mr.inputs[0])
        nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(sh, mx.inputs[1]); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new((tr if image else em).outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ob.inputs[0])
    mol = []; betas = [i for i, p in enumerate(m.parts) if p[0] == "beta"]
    for j, i in enumerate(betas):
        if i in front.values(): continue
        mt = bpy.data.materials.new(f"atp{j}"); b = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .35
        mol.append((j, b, cloud(f"atp{j}", np.vectorize(lambda e: RAD.get(e, .19))(lig.element) * 1.12, mt)))

    def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()
    allp = np.concatenate([p[2][0] for p in m.parts]); lo, hi = allp.min(0), allp.max(0); mid = Vector((.6, 0, (lo[2] + hi[2]) / 2 - .4))
    for kind, loc, e, col, size in (("SUN", (-12, -11, 14), 4.2, (1, .87, .72), 3), ("AREA", (16, -14, -2), 1500, (.70, .84, 1), 12), ("AREA", (3, 20, 14), 5000, (1, .9, .8), 10)):
        d = bpy.data.lights.new("l", kind); d.energy = e; d.color = col; setattr(d, "angle" if kind == "SUN" else "size", radians(size) if kind == "SUN" else size)
        o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = Vector(loc) + mid; aim(o, mid)
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.node_tree.nodes["Background"].inputs[0].default_value = (.035, .045, .05, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .08; cam.data.dof.focus_distance = 80
    sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True
    pr = bpy.context.preferences.addons["cycles"].preferences                    # GPU when the machine has one
    for kind in ("OPTIX", "CUDA"):
        try: pr.compute_device_type = kind
        except TypeError: continue
        pr.get_devices(); gpu = [d for d in pr.devices if d.type == kind]
        if gpu:
            for d in pr.devices: d.use = d.type == kind
            sc.cycles.device = "GPU"; sc.cycles.denoiser = "OPTIX" if kind == "OPTIX" else "OPENIMAGEDENOISE"; break
    print("device", sc.cycles.device, sc.cycles.denoiser)
    sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    if guide: guides(bpy, sc, mode, out, [(pc.name, pc) for _, pc in clouds], [pc for _, pc in fats], [(pc.name, pc) for _, _, pc in mol])
    if image:                                       # the AI picture stands 60 nm behind the exact model, so it moves with the camera by itself
        bpy.ops.mesh.primitive_plane_add(size=1, location=mid + Vector((0, 60, -12)), rotation=(pi / 2, 0, 0)); pl = bpy.context.object; pl.scale = (112, 63, 1); pl.visible_shadow = pl.visible_diffuse = False; sc.cycles.transparent_max_bounces = 256
        mt = bpy.data.materials.new("plate"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); tx, em, o = (nt.nodes.new(x) for x in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
        tx.image = bpy.data.images.load(image); nt.links.new(tx.outputs[0], em.inputs[0]); em.inputs[1].default_value = .8; nt.links.new(em.outputs[0], o.inputs[0]); pl.data.materials.append(mt)
    for f in frames:
        u = (f - 1) / FRAMES; pos = m.at(u); az = radians(5 * sin(2 * pi * u))          # slow sway, back at the start for the loop
        for i, pc in clouds: put(pc, pos[i])
        x = fat + wobble(own, wob, u)
        for k, pc in fats: put(pc, x[k])
        for (j, b, pc), (y, glow) in ((q, lig.at(u, pos)[q[0]]) for q in mol):
            bpy.data.objects[pc.name].hide_render = y is None
            if y is None: continue
            put(pc, y); col = tuple(a + (c - a) * glow for a, c in zip((.62, .74, .66), MINT)); b.inputs["Base Color"].default_value = (*col, 1)
            b.inputs["Emission Color"].default_value = (*MINT, 1); b.inputs["Emission Strength"].default_value = .08 + .75 * glow
        cam.location = mid + 84 * Vector((sin(az) * cos(.21), -cos(az) * cos(.21), sin(.21))); aim(cam, mid)
        sc.render.filepath = f"{out}/{mode}/{f:04d}.png" if guide else f"{out}/{mode}_{f:04d}.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parts, scene = match(sys.argv[2]); motor = Motor(parts); lig = Ligands(sys.argv[2], motor, scene); mode = sys.argv[1]
    if mode == "check": check(motor, lig)
    else: render(motor, lig, mode, sys.argv[3], *(map(int, sys.argv[4:6]) if len(sys.argv) > 5 else (1, FRAMES)), *sys.argv[6:7])
