# -*- coding: utf-8 -*-
"""Blender 3.6 modeling script: CR400AF open-cowl body variant v0.2 (AI rebuild).

v0.1 overlay is discarded: its dark liner was a convex dome protruding in front of the
official closed nose, so it read as a black closed nose tip. v0.2 exports a COMPLETE
alternate front_body mesh that replaces the official body while the car is coupled
(inner_forward/backward states). The closed original is hidden via inverse animation keys
in the mdl; it is shown again on end cars.

Geometry built inside Blender from the official front_body_lod0 surface only:
  * base shell (centroid x < 13.35): original triangles untouched (same UV/normal/tangent)
  * coloured OUTER cowl (0.035... lip): kept nose triangles up to the mouth:
        t = clamp((x-13.35)/(14.62-13.35), 0, 1)
        radial flare about (y=0,z=0.96): f = 1.0 + 0.10*t^1.4   (1.0 seamless at base -> 1.10 at lip)
        x pulled back slightly: x' = x - 0.06*t^1.6
  * dark INNER recess (submesh1, cavity material): front part of nose tip x>=13.50 COMPRESSED
        along x toward the rear: x' = 13.50 + (x-13.50)*0.50  (apex 15.348 -> 14.424)
        no radial swell (f = 1.0): the dark recess is the original nose surface compressed in x only, staying strictly inside the coloured cowl
    -> apex sits well behind the coloured lip (~14.5), so the hole is a real concave dark recess.
  * coupler (E3 coupler-only mesh) stays as a separate animated node in the mdl.

No geometry from any third-party mod is used. Reference ideas only; credits in CREDITS.md.

Run:
  blender --background --python build_fuxing_open_body_blender.py -- <front_body_lod0.msh> <out.msh> <out.blend>
"""
import bpy, sys, os, re
import numpy as np

X_BASE = 13.35
X_CUT = 14.62
X_LIN = 13.50
X_TIP = 15.348
Z_AXIS = 0.96
OUT_FLARE = 0.10
OUT_PULL = 0.06
IN_COMPRESS = 0.50
IN_SWELL = 0.0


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
        pools[key] = np.frombuffer(raw[off:off + c], dtype=np.float32).reshape(-1, nc).copy()
    streams = {}
    block = re.search(r"indices\s*=\s*\{(.*?)\n\s*\},\n\s*\},", head, re.S).group(1)
    for key in ("position", "normal", "tangent", "uv0"):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+)", block)
        ic, io = map(int, m.groups())
        streams[key] = np.frombuffer(raw[io:io + ic], dtype=np.uint32).reshape(-1, 3).copy()
    return pools, streams


def outer_point(p):
    t = float(np.clip((p[0] - X_BASE) / (X_CUT - X_BASE), 0.0, 1.0))
    f = 1.0 + OUT_FLARE * (t ** 1.4)
    return np.array([p[0] - OUT_PULL * (t ** 1.6), p[1] * f, Z_AXIS + (p[2] - Z_AXIS) * f], dtype=np.float32)


def inner_point(p):
    t = float(np.clip((p[0] - X_LIN) / (X_TIP - X_LIN), 0.0, 1.0))
    f = 1.0 + IN_SWELL * (t ** 0.5)
    xn = X_LIN + (p[0] - X_LIN) * IN_COMPRESS
    return np.array([xn, p[1] * f, Z_AXIS + (p[2] - Z_AXIS) * f], dtype=np.float32)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, out_msh, out_blend = argv[:3]
    pools, streams = parse_official(src)
    pos, nor, tan, uv = pools["position"], pools["normal"], pools["tangent"], pools["uv0"]
    ip, ino, ita, iuv = streams["position"], streams["normal"], streams["tangent"], streams["uv0"]
    tri_pos = pos[ip]                 # (T,3,3)
    T = len(ip)
    cent_x = tri_pos[:, :, 0].mean(axis=1)
    max_x = tri_pos[:, :, 0].max(axis=1)
    is_outer = (cent_x >= X_BASE) & (max_x < X_CUT)
    is_liner = (cent_x >= X_LIN)
    # every triangle behind the outer cowl region belongs to the coloured body, including
    # the 13.30..13.35 band that is also copied into the dark liner (fix for saw-tooth gap)
    is_base = cent_x < X_BASE

    colored_V, colored_T = [], []
    liner_V, liner_T = [], []

    def add_corner(dst, t, k, newp):
        pi, ni, ti, ui = int(ip[t, k]), int(ino[t, k]), int(ita[t, k]), int(iuv[t, k])
        dst.append((float(newp[0]), float(newp[1]), float(newp[2]),
                    float(nor[ni, 0]), float(nor[ni, 1]), float(nor[ni, 2]),
                    float(tan[ti, 0]), float(tan[ti, 1]), float(tan[ti, 2]), float(tan[ti, 3]),
                    float(uv[ui, 0]), float(uv[ui, 1])))
        return len(dst) - 1

    # submesh0: untouched base + flared coloured outer cowl
    for t in np.nonzero(is_base | is_outer)[0]:
        ids = []
        for k in range(3):
            p = pos[int(ip[t, k])]
            # continuous displacement: every coloured-shell corner past X_BASE uses the
            # same radial mapping (outer_point is identity at x<=X_BASE), so triangles of
            # the untouched base that share a boundary vertex deform consistently -> no cracks.
            newp = outer_point(p) if p[0] >= X_BASE else p
            ids.append(add_corner(colored_V, t, k, newp))
        colored_T.append(tuple(ids))
    # submesh1: dark recessed inner dome
    for t in np.nonzero(is_liner)[0]:
        ids = []
        for k in range(3):
            p = pos[int(ip[t, k])]
            ids.append(add_corner(liner_V, t, k, inner_point(p)))
        liner_T.append(tuple(ids))
    print("COUNTS base_tris", int(is_base.sum()), "outer_tris", int(is_outer.sum()), "liner_tris", int(is_liner.sum()),
          "colored_corners", len(colored_V), "liner_corners", len(liner_V))

    # ---------------- TF3 .msh export ----------------
    allV = colored_V + liner_V
    n = len(allV)
    arr = np.array(allV, dtype=np.float32)
    blob = bytearray(); meta = {}
    for name, a in [("normal", arr[:, 3:6]), ("position", arr[:, 0:3]), ("tangent", arr[:, 6:10]), ("uv0", arr[:, 10:12])]:
        off = len(blob); blob += np.ascontiguousarray(a).tobytes(); meta[name] = (a.nbytes, a.shape[1], off)
    io0 = len(blob); blob += np.array(colored_T, dtype=np.uint32).ravel().tobytes()
    io1 = len(blob); blob += (np.array(liner_T, dtype=np.uint32).ravel() + len(colored_V)).tobytes()
    def idx_block(count, off, ind=""):
        s = f"{ind}indices = {{\n"
        for key in ("normal", "position", "tangent", "uv0"):
            s += f"{ind}\t{key} = {{\n{ind}\t\tcount = {count},\n{ind}\t\toffset = {off},\n{ind}\t}},\n"
        return s + f"{ind}}},\n"
    out = "function data()\nreturn {\n\tsubMeshes = {\n\t\t{\n"
    out += idx_block(len(colored_T) * 12, io0, "\t\t\t") + "\t\t},\n\t\t{\n" + idx_block(len(liner_T) * 12, io1, "\t\t\t") + "\t\t},\n\t},\n\tvertexAttr = {\n"
    for key in ("normal", "position", "tangent", "uv0"):
        c, nc, off = meta[key]
        out += f"\t\t{key} = {{\n\t\t\tcount = {c},\n\t\t\tnumComp = {nc},\n\t\t\toffset = {off},\n\t\t}},\n"
    out += "\t},\n}\nend\n"
    os.makedirs(os.path.dirname(out_msh), exist_ok=True)
    open(out_msh + ".blob", "wb").write(blob)
    open(out_msh, "w", encoding="utf-8", newline="\n").write(out)
    print("EXPORTED_OPEN_BODY", out_msh, "verts", n, "colored_tris", len(colored_T), "liner_tris", len(liner_T), "blob", len(blob))

    # ---------------- save real Blender scene (.blend) ----------------
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("fuxing_open_body_v2")
    me.from_pydata([v[:3] for v in allV], [], colored_T + [tuple(i + len(colored_V) for i in t) for t in liner_T])
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
        poly.material_index = 0 if poly.index < len(colored_T) else 1
    ob = bpy.data.objects.new("fuxing_open_body_v2", me); bpy.context.collection.objects.link(ob)
    for nm, col in [("official_fuxing_paint", (0.76, 0.78, 0.82, 1)), ("dark_cavity", (0.035, 0.04, 0.05, 1))]:
        m = bpy.data.materials.new(nm); m.use_nodes = True; m.diffuse_color = col
        b = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = 0.55
        me.materials.append(m)
    os.makedirs(os.path.dirname(out_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print("SAVED_BLEND", out_blend)

main()
