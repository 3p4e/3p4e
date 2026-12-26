"""Proof still: a real protein structure from the Protein Data Bank in Blender. One ball per atom, one colour per protein type.
python protein_still.py FILE.cif.gz OUT.png     (needs: pip install bpy==5.3.1 biotite)
Moving part (rotor) in gold tones, fixed part (stator) in greys. Roles come from the names in the file, not from us."""
import gzip, sys
from math import radians
import numpy as np, bpy
import biotite.structure.io.pdbx as pdbx
from mathutils import Vector

f = pdbx.CIFFile.read(gzip.open(sys.argv[1], "rt")); blk = f.block
at = pdbx.get_structure(f, model=1, use_author_fields=False); at = at[(at.element != "H") & (at.res_name != "HOH")]
ent = {}
for e, d in zip(blk["entity"]["id"].as_array(), blk["entity"]["pdbx_description"].as_array()): ent[e] = d.lower()
chain = {a: ent[e] for a, e in zip(blk["struct_asym"]["id"].as_array(), blk["struct_asym"]["entity_id"].as_array())}
for d in sorted(set(chain.values())): print(sum(v == d for v in chain.values()), "x", d)


def role(d):
    if "gamma" in d: return "gamma", (.95, .50, .07)
    if "epsilon" in d: return "epsilon", (.85, .27, .06)
    if "subunit c" in d: return "c ring", (.95, .68, .22)
    if "alpha" in d: return "alpha", (.30, .33, .38)
    if "beta" in d: return "beta", (.62, .63, .62)
    if "subunit" in d: return "stator", (.13, .20, .25)
    return "small molecule", (.55, .08, .05)


xyz = at.coord - at.coord.mean(0)
ax = np.linalg.eigh(np.cov(xyz.T))[1][:, ::-1]; ax[:, 2] = np.cross(ax[:, 0], ax[:, 1]); xyz = (xyz @ ax)[:, [1, 2, 0]] / 10   # long axis up, unit = nm
roles = np.array([role(chain[c])[0] for c in at.chain_id])
if xyz[roles == "c ring", 2].mean() > 0: xyz *= (1, -1, -1)        # membrane part down (a turn, not a mirror)
xyz -= (xyz.max(0) + xyz.min(0)) / 2
rad = np.vectorize(lambda e: {"C": .17, "N": .155, "O": .152, "S": .18, "P": .18}.get(e, .16))(at.element)

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for name in dict.fromkeys(roles):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = next(role(d)[1] for d in chain.values() if role(d)[0] == name)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = .55; b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.3, .2, .15)
    k = roles == name; pc = bpy.data.pointclouds.new(name); pc.resize(int(k.sum())) if hasattr(pc, "resize") else None
    pc.attributes["position"].data.foreach_set("vector", xyz[k].astype("f").ravel())
    (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", rad[k].astype("f"))
    pc.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(name, pc))


def aim(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat("-Z", "Y").to_euler()
def light(kind, loc, energy, col, size):
    d = bpy.data.lights.new("l", kind); d.energy = energy; d.color = col
    if kind == "SUN": d.angle = radians(size)
    else: d.size = size
    o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = loc; aim(o, (0, 0, 0))
light("SUN", (-14, -9, 12), 4.5, (1, .86, .70), 3); light("AREA", (18, -10, 2), 1800, (.70, .84, 1), 12); light("AREA", (4, 22, 14), 5000, (1, .9, .8), 10)
w = bpy.data.worlds.new("w"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .045, .05, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 70; cam.location = (0, -80, 6); aim(cam, (0, 0, .2))
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.filepath = sys.argv[2]
bpy.ops.render.render(write_still=True)
