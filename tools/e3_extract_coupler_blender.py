# -*- coding: utf-8 -*-
"""Blender (3.6) script: isolate the coupler assembly from E3's open cowl+coupler mesh
and export it as a standalone TF3 .msh/.blob.

Modeling steps happen inside Blender via bmesh:
  * build the mesh from the verbatim E3 open-cover mesh
  * split/identify connected islands (bmesh vertex adjacency)
  * delete every island outside the central coupler band |y| <= 0.26 (outer cowl shell,
    inner painted cowl panels, side trims ...)
  * save a .blend containing only the coupler assembly
  * export the surviving triangles through a small TF3 mesh exporter (uint32 indices,
    original normals/positions/tangents/UVs preserved per vertex).

Run:
  blender --background --python e3_extract_coupler_blender.py -- <src.msh> <out.msh> <out.blend>
"""
import bpy, bmesh, sys, os, re, array

HALF_WIDTH_LIMIT = 0.26  # metres: coupler assembly is centred on y=0 and stays within +/-0.26

def parse_tf3_msh(path):
    txt = open(path, encoding="utf-8").read()
    raw = open(path + ".blob", "rb").read()
    head, va = txt.split("vertexAttr")
    def attr(block, key):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", block)
        return int(m.group(1)), int(m.group(2)), int(m.group(3))
    pc, nc, poff = attr(va, "position")
    nv = pc // (4 * nc)
    arr = array.array("f"); arr.frombytes(raw[poff:poff + pc])
    verts = [(arr[i * 3], arr[i * 3 + 1], arr[i * 3 + 2]) for i in range(nv)]
    subs = []
    for blk in re.findall(r"\{\s*indices\s*=\s*\{(.*?)\},\s*\}", head, re.S):
        m = re.search(r"position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", blk)
        ic, io = map(int, m.groups())
        idx = array.array("I"); idx.frombytes(raw[io:io + ic])  # TF3 (0.3) uses 32-bit indices
        tris = [(idx[i], idx[i + 1], idx[i + 2]) for i in range(0, len(idx), 3)]
        subs.append(tris)
    return raw, va, attr, verts, subs

def export_tf3_msh(path, raw, va, attr, used_old_ids, new_tris):
    """Repack selected original vertex attributes + triangles into TF3 .msh/.blob."""
    used = sorted(used_old_ids)
    remap = {old: i for i, old in enumerate(used)}
    blob = bytearray()
    offsets = {}
    order = [("normal", 12), ("position", 12), ("tangent", 16), ("uv0", 8)]
    meta = {}
    for name, stride in order:
        pc, nc, poff = attr(va, name)
        offsets[name] = (len(blob), len(used) * stride)
        meta[name] = (len(used) * stride, nc, len(blob))
        for old in used:
            blob += raw[poff + old * stride: poff + (old + 1) * stride]
    idx_bytes_off = len(blob)
    idx = array.array("I")
    for a, b, c in new_tris:
        idx.extend((remap[a], remap[b], remap[c]))
    blob += idx.tobytes()
    icount = len(new_tris) * 3 * 4
    parts = ["function data()\nreturn {\n",
             "\tsubMeshes = {\n\t\t{\n\t\t\tindices = {\n"]
    for name, _ in order:
        parts.append(f"\t\t\t\t{name} = {{\n\t\t\t\t\tcount = {icount},\n\t\t\t\t\toffset = {idx_bytes_off},\n\t\t\t\t}},\n")
    parts.append("\t\t\t},\n\t\t},\n\t},\n\tvertexAttr = {\n")
    for name, _ in order:
        c, nc, o = meta[name]
        parts.append(f"\t\t{name} = {{\n\t\t\tcount = {c},\n\t\t\tnumComp = {nc},\n\t\t\toffset = {o},\n\t\t}},\n")
    parts.append("\t},\n}\nend\n")
    with open(path + ".blob", "wb") as f:
        f.write(blob)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(parts))
    return len(used), len(new_tris), len(blob)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, out_msh, out_blend = argv[:3]
    raw, va, attr, verts, subs = parse_tf3_msh(src)

    # --- build in Blender ---
    bpy.ops.wm.read_factory_settings(use_empty=True)
    faces = []
    owner_sub = []
    for si, tris in enumerate(subs):
        faces.extend(tris)
        owner_sub.extend([si] * len(tris))
    me = bpy.data.meshes.new("e3_open_source")
    me.from_pydata(verts, [], faces); me.update()
    for poly, si in zip(me.polygons, owner_sub):
        poly.material_index = si
    ob = bpy.data.objects.new("e3_open_source", me)
    bpy.context.collection.objects.link(ob)
    for nm in ("e3k_lack_11", "e3_palette_0"):
        mat = bpy.data.materials.new(nm); mat.use_nodes = True
        if nm == "e3k_lack_11":
            mat.diffuse_color = (0.20, 0.30, 0.85, 1)
        else:
            mat.diffuse_color = (0.75, 0.72, 0.65, 1)
        me.materials.append(mat)

    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    orig_layer = bm.verts.layers.int.new("orig_index")
    for v in bm.verts:
        v[orig_layer] = v.index

    # --- connected islands via bmesh adjacency ---
    seen = set(); islands = []
    for v in bm.verts:
        if v in seen: continue
        stack = [v]; seen.add(v); comp = []
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.link_edges:
                o = e.other_vert(cur)
                if o not in seen:
                    seen.add(o); stack.append(o)
        islands.append(comp)
    print("BMESH islands:", len(islands))

    unwanted = []
    kept_old = set()
    kept_islands = 0
    for comp in islands:
        ys = [v.co.y for v in comp]
        # an island is kept only when it is wholly inside the central coupler band
        if max(abs(min(ys)), abs(max(ys))) <= HALF_WIDTH_LIMIT:
            kept_islands += 1
            for v in comp:
                kept_old.add(v[orig_layer])
        else:
            unwanted.extend(comp)
    print("KEPT islands:", kept_islands, "verts:", len(kept_old), "DELETED verts:", len(unwanted))

    # --- delete cowl islands inside Blender ---
    bmesh.ops.delete(bm, geom=unwanted, context="VERTS")
    bm.to_mesh(me); bm.free(); me.update()
    print("BLENDER mesh after delete: verts", len(me.vertices), "polys", len(me.polygons))

    # save a .blend with only the coupler assembly for inspection / further modeling
    os.makedirs(os.path.dirname(out_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print("SAVED_BLEND", out_blend)

    # --- export survivor triangles (original attributes, remapped indices) ---
    new_tris = []
    for si, tris in enumerate(subs):
        for a, b, c in tris:
            if a in kept_old and b in kept_old and c in kept_old:
                new_tris.append((a, b, c))
    nv, nt, nbytes = export_tf3_msh(out_msh, raw, va, attr, kept_old, new_tris)
    print("EXPORTED_COUPLER", out_msh, "verts", nv, "tris", nt, "blob_bytes", nbytes)

main()
