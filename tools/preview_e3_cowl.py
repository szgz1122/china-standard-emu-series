# -*- coding: utf-8 -*-
"""Blender preview (read-only): official CR400AF head body + E3 cowl meshes.
Does NOT write or modify any .msh/.blob. Only parses them into Blender memory and renders PNGs.
Usage: blender --background --python preview_e3_cowl.py -- <body.msh> <closed.msh> <open.msh> <out_dir> <closed_s,tx,tz> <open_s,tx,tz>
"""
import bpy, sys, re, os, array, math
from mathutils import Vector

def parse_msh(path):
    txt = open(path, encoding="utf-8").read()
    raw = open(path + ".blob", "rb").read()
    m = re.search(r"vertexAttr\s*=\s*\{[\s\S]*?position\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
    pc, nc, off = map(int, m.groups())
    nv = pc // (4 * nc)
    arr = array.array("f"); arr.frombytes(raw[off:off + nv * nc * 4])
    verts = [(arr[i * nc], arr[i * nc + 1], arr[i * nc + 2]) for i in range(nv)]
    head = txt.split("vertexAttr")[0]
    sub_faces = []
    for blk in re.findall(r"\{\s*indices\s*=\s*\{(.*?)\},\s*\}", head, re.S):
        im = re.search(r"position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", blk)
        if not im: continue
        ic, io = int(im.group(1)), int(im.group(2))
        idx = array.array("H"); idx.frombytes(raw[io:io + ic])
        faces = [(idx[i], idx[i + 1], idx[i + 2]) for i in range(0, len(idx), 3)]
        sub_faces.append(faces)
    if not sub_faces:
        m2 = re.search(r"indices\s*=\s*\{[\s\S]*?position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
        ic, io = int(m2.group(1)), int(m2.group(2))
        idx = array.array("H"); idx.frombytes(raw[io:io + ic])
        sub_faces.append([(idx[i], idx[i + 1], idx[i + 2]) for i in range(0, len(idx), 3)])
    return verts, sub_faces

def add_object(name, verts, faces_by_sub, color, s=1.0, tx=0.0, ty=0.0, tz=0.0):
    all_faces = []
    for f in faces_by_sub:
        all_faces.extend(f)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], all_faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    # material slots per submesh
    for i in range(len(faces_by_sub)):
        mat = bpy.data.materials.get(f"{name}_m{i}")
        if not mat:
            mat = bpy.data.materials.new(f"{name}_m{i}")
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            c = color[i] if isinstance(color, list) else color
            bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1)
            bsdf.inputs["Roughness"].default_value = 0.55
            bsdf.inputs["Metallic"].default_value = 0.0
            mat.diffuse_color = (c[0], c[1], c[2], 1)
        me.materials.append(mat)
    # assign material_index per polygon
    idx = 0
    for si, f in enumerate(faces_by_sub):
        for _ in f:
            me.polygons[idx].material_index = si
            idx += 1
    ob.location = (tx, ty, tz)
    ob.scale = (s, s, s)
    return ob

def render(path, cam_loc, target, lens=50, res=(1500, 900)):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd)
        bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.location = Vector(cam_loc)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    body_msh, closed_msh, open_msh, outdir = argv[0], argv[1], argv[2], argv[3]
    def parse_t(s):
        a = [float(x) for x in s.split(",")]
        return a[0], a[1], a[2]
    cs, ctx, ctz = parse_t(argv[4])
    os_, otx, otz = parse_t(argv[5])
    title0 = argv[6] if len(argv) > 6 else "both"
    state = "closed" if title0.startswith("closed") else ("open" if title0.startswith("open") else title0)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    world = bpy.data.worlds.new("W"); sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.18, 0.22, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    # lights
    for loc, e in [((20, -8, 8), 1800), ((12, 8, 6), 900), ((16, 0, 10), 900)]:
        ld = bpy.data.lights.new("L", "SUN"); ld.energy = e / 900.0; ld.use_shadow = False
        lo = bpy.data.objects.new("L", ld); bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector((14.5, 0, 1.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()

    v, f = parse_msh(body_msh)
    add_object("body", v, f, (0.62, 0.64, 0.68))
    if state in ("closed", "both"):
        v, f = parse_msh(closed_msh)
        add_object("closed", v, f, [(0.20, 0.45, 0.95), (0.95, 0.55, 0.15)], cs, 0, 0, ctz)
    if state in ("open", "both"):
        v, f = parse_msh(open_msh)
        # offset x to same frame as closed: open mesh has its own origin in mesh coords; apply same tx rule relative to own coords
        add_object("open", v, f, [(0.20, 0.45, 0.95), (0.95, 0.55, 0.15)], os_, otx, 0, otz)

    os.makedirs(outdir, exist_ok=True)
    title = argv[6] if len(argv) > 6 else "both"
    render(os.path.join(outdir, f"e3fit_{title}_side.png"), (19.5, -9.0, 3.0), (14.4, 0, 1.0), 55)
    render(os.path.join(outdir, f"e3fit_{title}_front.png"), (21.0, -4.5, 2.2), (14.8, 0, 1.0), 60)
    render(os.path.join(outdir, f"e3fit_{title}_topview.png"), (15.0, -0.01, 14.0), (15.0, 0, 1.0), 50)

main()
