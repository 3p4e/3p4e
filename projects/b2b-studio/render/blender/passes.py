"""Guide clips and a protected-object layer from the exact Blender gearbox scene (no AI model, no GPU needed).

  python passes.py OUT MODE [first last] [WxH]        (Python 3.13, bpy==5.3.1, numpy; frames 1-121 = 8n+1 for LTX)
Modes
  clay    grey model, soft light, same camera and motion: guide for LTX-2.5 Layout-To-Render
  depth   near = bright, fixed range for the whole clip
  normal  surface direction seen from the camera
  id      one flat colour per part: masks, and the count of parts
  object  finished look, gearbox and its shadow on transparent: laid over a background made by AI, so no model redraws the gearbox
  wall=IMAGE  finished film with a picture (for example one made by AI) on the real wall behind the gearbox: shadow and perspective are right by construction
  edges   white lines on black, made from normal + id + depth, or from what is there (run those first)
The clip is made with ffmpeg from the pictures; see README.md."""
import colorsys, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gearbox as G
FRAMES = 121


def gpu(bpy, sc):
    pr = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try: pr.compute_device_type = kind
        except TypeError: continue
        pr.get_devices()
        if any(d.type == kind for d in pr.devices):
            for d in pr.devices: d.use = d.type == kind
            sc.cycles.device = "GPU"; return


def edges(out):
    import cv2, numpy as np
    os.makedirs(f"{out}/edges", exist_ok=True)
    for p in sorted(glob.glob(f"{out}/id/*.png")):
        n = os.path.basename(p); have = [(m, t) for m, t in (("normal", .22), ("id", .10), ("depth", .05)) if os.path.exists(f"{out}/{m}/{n}")]; a = [cv2.imread(f"{out}/{m}/{n}").astype("f") / 255 for m, _ in have]
        e = np.zeros(a[0].shape[:2], "f")
        for im, th in zip(a, [t for _, t in have]):
            dx = np.abs(np.diff(im, axis=1, prepend=im[:, :1])).max(2); dy = np.abs(np.diff(im, axis=0, prepend=im[:1])).max(2)
            e = np.maximum(e, (np.maximum(dx, dy) > th))
        cv2.imwrite(f"{out}/edges/{n}", (cv2.GaussianBlur(e, (3, 3), 0) * 255).clip(0, 255).astype("uint8"))


def emission(bpy, name, colour=None, build=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em, o = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0])
    if colour: em.inputs[0].default_value = (*colour, 1)
    if build: build(nt, em)
    return m


def render(out, mode, first, last, w, h):
    import bpy
    mode, _, image = mode.partition("=")
    sc = G.build(); r = sc.render; vl = sc.view_layers[0]
    parts = [o for o in sc.objects if o.type == "MESH" and o.data.materials]
    wall = next(o for o in parts if o.data.materials[0].name == "plaster"); parts.remove(wall)
    r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.seed = 7; sc.cycles.use_denoising = False; gpu(bpy, sc)
    r.resolution_x, r.resolution_y, r.fps = w, h, G.FPS; r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.use_motion_blur = False
    sc.view_settings.view_transform = "Raw" if mode in ("depth", "normal", "id") else "AgX"
    if mode not in ("object", "wall"): sc.camera.data.dof.use_dof = False
    sc.cycles.samples = 1
    if mode in ("depth", "normal", "id"): r.filter_size = .01; sc.cycles.max_bounces = 0
    if mode == "clay":
        m = bpy.data.materials.new("clay"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (.5, .5, .5, 1); b.inputs["Roughness"].default_value = .9
        vl.material_override = m; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
        for o in sc.objects:                                   # one neutral light colour; light belongs to the keyframe, not to the guide
            if o.type == "LIGHT": o.data.color = (1, 1, 1); o.data.energy *= .55 if o.data.type == "SUN" else 1
    elif mode == "depth":
        def f(nt, em):
            c, mp = nt.nodes.new("ShaderNodeCameraData"), nt.nodes.new("ShaderNodeMapRange")
            for i, v in zip((1, 2, 3, 4), (22, 42, 1, 0)): mp.inputs[i].default_value = v
            nt.links.new(c.outputs["View Z Depth"], mp.inputs[0]); nt.links.new(mp.outputs[0], em.inputs[0])
        vl.material_override = emission(bpy, "depth", build=f)
    elif mode == "normal":
        def f(nt, em):
            g, t, ma = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeVectorTransform", "ShaderNodeVectorMath"))
            t.vector_type = "NORMAL"; t.convert_from, t.convert_to = "WORLD", "CAMERA"; ma.operation = "MULTIPLY_ADD"
            ma.inputs[1].default_value = (.5, .5, -.5); ma.inputs[2].default_value = (.5, .5, .5)
            nt.links.new(g.outputs["Normal"], t.inputs[0]); nt.links.new(t.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], em.inputs[0])
        vl.material_override = emission(bpy, "normal", build=f)
    elif mode == "id":
        wall.data.materials[0] = emission(bpy, "id wall", (0, 0, 0))
        names = {}
        for i, o in enumerate(sorted(parts, key=lambda o: o.name)):
            names[o.name] = colorsys.hsv_to_rgb(i * .618 % 1, .55 + .45 * (i % 2), 1 - .22 * (i % 3)); o.data.materials[0] = emission(bpy, f"id {o.name}", names[o.name])
        os.makedirs(out, exist_ok=True); json.dump({k: [round(255 * x) for x in c] for k, c in names.items()}, open(f"{out}/parts.json", "w"), indent=0)
    elif mode == "wall":
        nt = wall.data.materials[0].node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); g, mp, tx = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeMapping", "ShaderNodeTexImage"))
        tx.image = bpy.data.images.load(os.path.abspath(image)); tx.extension = "MIRROR"; W, H = 80, 45; mp.inputs["Rotation"].default_value = (0, 0, 0)
        cx, sp = nt.nodes.new("ShaderNodeCombineXYZ"), nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0]); nt.links.new(sp.outputs[1], cx.inputs[0]); nt.links.new(sp.outputs[2], cx.inputs[1])
        mp.inputs["Scale"].default_value = (1 / W, 1 / H, 1); mp.inputs["Location"].default_value = (.5 - 10 / W, .5, 0); nt.links.new(cx.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], b.inputs["Base Color"])
        sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.samples = 28; sc.cycles.max_bounces = 6; sc.cycles.use_animated_seed = True; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; r.use_motion_blur = True; r.motion_blur_shutter = .5
    elif mode == "object":
        wall.is_shadow_catcher = True; r.film_transparent = True; r.image_settings.color_mode = "RGBA"
        sc.view_settings.look = "AgX - Medium High Contrast"; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    for f in range(first, last + 1):
        sc.frame_set(f); r.filepath = f"{out}/{mode}/{f:04d}.png"; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]; out, mode = a[0], a[1]; size = next((x for x in a[2:] if "x" in x and x[0].isdigit()), "1280x704"); n = [int(x) for x in a[2:] if x.isdigit()]
    if mode == "edges": edges(out)
    else: render(out, mode, *(n if n else (1, FRAMES)), *map(int, size.split("x")))
