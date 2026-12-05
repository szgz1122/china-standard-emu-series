# -*- coding: utf-8 -*-
import bpy, sys, re, os, array

def read_msh(msh_path):
    txt = open(msh_path, encoding="utf-8").read()
    def grab(key):
        m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
        return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
    raw = open(msh_path + ".blob", "rb").read()
    pos = grab("position")
    if not pos: raise RuntimeError("no position")
    pcount, pcomp, poff = pos
    nverts = pcount // (4 * pcomp)
    arr = array.array("f"); arr.frombytes(raw[poff:poff+nverts*3*4])
    verts = [(arr[i*3], arr[i*3+1], arr[i*3+2]) for i in range(nverts)]
    m = re.search(r"indices\s*=\s*\{[\s\S]*?position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
    icount, ioff = int(m.group(1)), int(m.group(2))
    idx = array.array("H"); idx.frombytes(raw[ioff:ioff+icount])
    faces = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]
    return verts, faces

def main():
    argv = sys.argv[sys.argv.index("--")+1:]
    msh_path, out_fbx = argv[0], argv[1]
    verts, faces = read_msh(msh_path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new("tf3_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("tf3_object", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.export_scene.fbx(filepath=out_fbx, use_selection=False)
    print("EXPORTED", out_fbx, "verts", len(verts), "faces", len(faces))

main()
