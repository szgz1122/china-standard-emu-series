# -*- coding: utf-8 -*-
# TF3 CR400AF 重联版：导入官方头车 -> 切鼻锥开口 -> 造 Scharfenberg 车钩 -> 导出 FBX
# 用法: blender --background --python tf3_build_coupled.py -- <msh> <out_fbx>
import bpy, bmesh, sys, re, os, array, math
from mathutils import Vector

def read_msh(msh_path):
    txt = open(msh_path, encoding="utf-8").read()
    def grab(key):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
        return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
    raw = open(msh_path + ".blob", "rb").read()
    pcount, pcomp, poff = grab("position")
    nverts = pcount // (4 * pcomp)
    arr = array.array("f"); arr.frombytes(raw[poff:poff+nverts*3*4])
    verts = [(arr[i*3], arr[i*3+1], arr[i*3+2]) for i in range(nverts)]
    m = re.search(r"indices\s*=\s*\{[\s\S]*?position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
    icount, ioff = int(m.group(1)), int(m.group(2))
    idx = array.array("H"); idx.frombytes(raw[ioff:ioff+icount])
    faces = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]
    return verts, faces

def make_mesh(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(v) for v in verts], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

def cut_nose(obj, x_lo=13.6, y_lim=0.50, z_lo=0.72, z_hi=1.40):
    """重建 mesh：丢弃鼻锥前端窗口内的面，形成整流罩开口"""
    me = obj.data
    verts = [v.co.copy() for v in me.vertices]
    kept = []
    cut = 0
    for poly in me.polygons:
        vs = [verts[i] for i in poly.vertices]
        inside = any(v.x > x_lo and abs(v.y) < y_lim and z_lo < v.z < z_hi for v in vs)
        if inside:
            cut += 1
        else:
            kept.append(tuple(poly.vertices))
    new_me = bpy.data.meshes.new(me.name + "_cut")
    new_me.from_pydata(verts, [], kept)
    new_me.update()
    obj.data = new_me
    print("CUT_FACES", cut, "KEPT", len(kept))
    return obj

def add_coupler(name="front_coupler", z=1.03, x0=15.00, x1=16.02):
    """程序化生成 Scharfenberg 车钩"""
    bm = bmesh.new()
    # 颈部圆柱
    seg = 20
    r_cyl = 0.125
    ringA = [bm.verts.new((x0, r_cyl*math.cos(2*math.pi*i/seg), z + r_cyl*math.sin(2*math.pi*i/seg))) for i in range(seg)]
    ringB = [bm.verts.new((x0+0.56, r_cyl*math.cos(2*math.pi*i/seg), z + r_cyl*math.sin(2*math.pi*i/seg))) for i in range(seg)]
    for i in range(seg):
        j = (i+1) % seg
        bm.faces.new([ringA[i], ringA[j], ringB[j], ringB[i]])
    # 头部箱体
    hx0, hx1 = x0+0.51, x0+0.93
    hy, hz = 0.21, 0.17
    vs = [(hx0,-hy,z-hz),(hx1,-hy,z-hz),(hx1,hy,z-hz),(hx0,hy,z-hz),
          (hx0,-hy,z+hz),(hx1,-hy,z+hz),(hx1,hy,z+hz),(hx0,hy,z+hz)]
    hv = [bm.verts.new(p) for p in vs]
    for quad in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([hv[i] for i in quad])
    # 锁闭凸台
    bx0, bx1 = x0+0.91, x0+1.02
    by, bz = 0.11, 0.09
    vs2 = [(bx0,-by,z-bz),(bx1,-by,z-bz),(bx1,by,z-bz),(bx0,by,z-bz),
           (bx0,-by,z+bz),(bx1,-by,z+bz),(bx1,by,z+bz),(bx0,by,z+bz)]
    bv = [bm.verts.new(p) for p in vs2]
    for quad in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([bv[i] for i in quad])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    return obj

def main():
    argv = sys.argv[sys.argv.index("--")+1:]
    msh_path, out_fbx = argv[0], argv[1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts, faces = read_msh(msh_path)
    body = make_mesh("cr400af_body", verts, faces)
    cut_nose(body)
    cp = add_coupler()
    # 合并成一个对象
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True); cp.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = "cr400af_coupled"
    bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=True)
    print("EXPORTED", out_fbx, "verts", len(obj.data.vertices), "faces", len(obj.data.polygons))

main()
