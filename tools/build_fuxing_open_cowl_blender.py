# -*- coding: utf-8 -*-
"""Blender 3.6 modeling script: CR400AF open-cowl prototype ("AI rebuild").

Self-built geometry, NOT copied from any other mod. Only the official CR400AF front_body
mesh is used as raw surface material and reshaped inside Blender:
  1. Create (Blender duplicate) an OUTER cowl shell from the nose surface x >= 13.35,
     removing the front cap (any triangle touching x >= 14.62) -> oval mouth.
  2. Push the kept shell radially outward progressively toward the mouth
     (factor 1.02 at the rear rim -> 1.08 at the lip; always outside the original body) around the nose axis (y=0, z=0.96).
  3. Create an INNER recess liner from the complete front tip x >= 13.3, slightly inflated
     (0.98 at the hidden rear -> about 1.024 at the mouth -> 1.042 at the tip) and assign a dark cavity material -> hides the still-closed original
     body behind the opening and gives the mouth visual depth.
  4. Export both shells as one TF3 .msh (two submeshes: official fuxing_hao.mtl outer,
     fuxing_cowl_cavity.mtl liner) with corner-unified vertex attributes, and save a .blend.

Reference only (ideas / real-world shape):
  * user's own platform photo of coupled CR400AF with opened cowls
  * Wikimedia Commons CC BY-SA photos of CR400AF couplers (N509FZ / MNXANL)
  * TF2 workshop "Fuxing Hao CR400AF-BZ" by TravelWhale (workflow reference: closed / opened
    head + separate coupler; no geometry taken from it)

Run:
  blender --background --python build_fuxing_open_cowl_blender.py -- <front_body_lod0.msh> <out.msh> <out.blend>
"""
import bpy, sys, os, re, array
import numpy as np

X_BACK = 13.35
X_LIP = 14.62
Z_AXIS = 0.96

def parse_official(path):
    txt = open(path, encoding="utf-8").read()
    raw = open(path + ".blob", "rb").read()
    head, va = txt.split("vertexAttr")
    def attr(block, key):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+)", block)
        return tuple(map(int, m.groups()))
    pools = {}
    for key in ("position", "normal", "tangent", "uv0"):
        c, nc, off = attr(va, key)
        a = np.frombuffer(raw[off:off + c], dtype=np.float32).reshape(-1, nc).copy()
        pools[key] = a
    streams = {}
    block = re.search(r"indices\s*=\s*\{(.*?)\n\s*\},\n\s*\},", head, re.S).group(1)
    for key in ("position", "normal", "tangent", "uv0"):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+)", block)
        ic, io = map(int, m.groups())
        streams[key] = np.frombuffer(raw[io:io + ic], dtype=np.uint32).reshape(-1, 3).copy()
    return pools, streams

def inflate(p, x0, x1, base, extra, power=1.4):
    t = np.clip((p[0] - x0) / (x1 - x0), 0.0, 1.0)
    f = base + extra * (t ** power)
    return np.array([p[0], p[1] * f, Z_AXIS + (p[2] - Z_AXIS) * f], dtype=np.float32)

def build_shell(pools, streams, role):
    pos, nor, tan, uv = pools["position"], pools["normal"], pools["tangent"], pools["uv0"]
    ip, ino, ita, iuv = streams["position"], streams["normal"], streams["tangent"], streams["uv0"]
    tri_pos = pos[ip]                    # (T,3,3)
    cent_x = tri_pos[:, :, 0].mean(axis=1)
    max_x = tri_pos[:, :, 0].max(axis=1)
    if role == "outer":
        keep = (cent_x >= X_BACK) & (max_x < X_LIP)
    else:
        keep = (cent_x >= 13.30)
    tri_ids = np.nonzero(keep)[0]
    V_out, tris = [], []
    for t in tri_ids:
        for k in range(3):
            pi, ni, ti, ui = int(ip[t, k]), int(ino[t, k]), int(ita[t, k]), int(iuv[t, k])
            p = pos[pi]
            if role == "outer":
                # outer coloured cowl: seamless at the rear, flares outward toward the lip
                newp = inflate(p, X_BACK, X_LIP, 1.02, 0.06, 1.4)
            else:
                # dark recess liner: slightly outside the original closed surface everywhere
                newp = inflate(p, 13.30, 15.35, 0.98, 0.062, 0.8)
            V_out.append((float(newp[0]), float(newp[1]), float(newp[2]), float(nor[ni, 0]), float(nor[ni, 1]), float(nor[ni, 2]),
                          float(tan[ti, 0]), float(tan[ti, 1]), float(tan[ti, 2]), float(tan[ti, 3]), float(uv[ui, 0]), float(uv[ui, 1])))
        tris.append((len(V_out) - 3, len(V_out) - 2, len(V_out) - 1))
    print("SHELL", role, "tris", len(tris), "corners", len(V_out))
    return V_out, tris

def export_tf3(path, outerV, outerT, linerV, linerT):
    allV = outerV + linerV
    n = len(allV)
    arr = np.array(allV, dtype=np.float32)
    normal = np.ascontiguousarray(arr[:, 3:6]); position = np.ascontiguousarray(arr[:, 0:3])
    tangent = np.ascontiguousarray(arr[:, 6:10]); uv = np.ascontiguousarray(arr[:, 10:12])
    blob = bytearray()
    meta = {}
    for name, a in [("normal", normal), ("position", position), ("tangent", tangent), ("uv0", uv)]:
        off = len(blob); blob += a.tobytes()
        meta[name] = (a.nbytes, a.shape[1], off)
    sub1 = np.array(outerT, dtype=np.uint32).ravel()
    sub2 = np.array(linerT, dtype=np.uint32).ravel() + len(outerV)
    io1 = len(blob); blob += sub1.tobytes()
    io2 = len(blob); blob += sub2.tobytes()
    def idx_block(count, off, ind=""):
        s = f"{ind}indices = {{\n"
        for key in ("normal", "position", "tangent", "uv0"):
            s += f"{ind}\t{key} = {{\n{ind}\t\tcount = {count},\n{ind}\t\toffset = {off},\n{ind}\t}},\n"
        s += f"{ind}}},\n"
        return s
    out = "function data()\nreturn {\n\tsubMeshes = {\n\t\t{\n"
    out += idx_block(len(sub1) * 4, io1, "\t\t\t")
    out += "\t\t},\n\t\t{\n" + idx_block(len(sub2) * 4, io2, "\t\t\t") + "\t\t},\n\t},\n\tvertexAttr = {\n"
    for key in ("normal", "position", "tangent", "uv0"):
        c, nc, off = meta[key]
        out += f"\t\t{key} = {{\n\t\t\tcount = {c},\n\t\t\tnumComp = {nc},\n\t\t\toffset = {off},\n\t\t}},\n"
    out += "\t},\n}\nend\n"
    open(path + ".blob", "wb").write(blob)
    open(path, "w", encoding="utf-8", newline="\n").write(out)
    print("EXPORTED_OPEN_COWL", path, "verts", n, "outer_tris", len(outerT), "liner_tris", len(linerT), "blob", len(blob))

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, out_msh, out_blend = argv[:3]
    pools, streams = parse_official(src)
    outerV, outerT = build_shell(pools, streams, "outer")
    linerV, linerT = build_shell(pools, streams, "liner")
    os.makedirs(os.path.dirname(out_msh), exist_ok=True)
    export_tf3(out_msh, outerV, outerT, linerV, linerT)

    # ---- also build the same result as a real Blender object and save .blend ----
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts = [v[:3] for v in outerV + linerV]
    faces = outerT + [tuple(i + len(outerV) for i in t) for t in linerT]
    me = bpy.data.meshes.new("fuxing_open_cowl_proto")
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 0 if p.index < len(outerT) else 1
    ob = bpy.data.objects.new("fuxing_open_cowl_proto", me); bpy.context.collection.objects.link(ob)
    for nm, col in [("official_fuxing_hao", (0.70, 0.72, 0.76, 1)), ("dark_cavity", (0.035, 0.04, 0.05, 1))]:
        m = bpy.data.materials.new(nm); m.use_nodes = True; m.diffuse_color = col
        b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = 0.55
        me.materials.append(m)
    os.makedirs(os.path.dirname(out_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print("SAVED_BLEND", out_blend)

main()
