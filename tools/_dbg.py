# -*- coding: utf-8 -*-
import bpy, sys, re, array
p = r"K:\TF3Data\china-standard-emu-series\reference\official\fuxing_hao\msh\front_body_lod0.msh"
txt = open(p, encoding="utf-8").read()
def grab(key):
    m = re.search(key + r"\s*=\s*\{\s*count\s*=\s*(\d+),\s*numComp\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
raw = open(p + ".blob", "rb").read()
pc, pcomp, poff = grab("position")
nv = pc // (4 * pcomp)
arr = array.array("f"); arr.frombytes(raw[poff:poff+nv*3*4])
verts = [(arr[i*3], arr[i*3+1], arr[i*3+2]) for i in range(nv)]
m = re.search(r"indices\s*=\s*\{[\s\S]*?position\s*=\s*\{\s*count\s*=\s*(\d+),\s*offset\s*=\s*(\d+),", txt)
ic, io_ = int(m.group(1)), int(m.group(2))
idx = array.array("H"); idx.frombytes(raw[io_:io_+ic])
faces = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("dbg")
me.from_pydata(verts, [], faces); me.update()
ob = bpy.data.objects.new("dbg", me); bpy.context.collection.objects.link(ob)
xs=[v.co.x for v in ob.data.vertices]; ys=[v.co.y for v in ob.data.vertices]; zs=[v.co.z for v in ob.data.vertices]
print("BBOX X %.3f..%.3f  Y %.3f..%.3f  Z %.3f..%.3f" % (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
print("VERTS", len(xs), "FACES", len(faces))
cnt = 0
for f in ob.data.polygons:
    vs = [ob.data.vertices[i].co for i in f.vertices]
    if any(v.x > 13.6 and abs(v.y) < 0.50 and 0.72 < v.z < 1.40 for v in vs):
        cnt += 1
print("FACES_IN_WINDOW", cnt)