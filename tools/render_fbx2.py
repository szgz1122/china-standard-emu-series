# -*- coding: utf-8 -*-
import bpy, sys, math
from mathutils import Vector
fbx = sys.argv[sys.argv.index("--")+1]
out = sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
o = objs[0]
print("MESH", o.name, len(o.data.vertices), len(o.data.polygons))

# 银色金属
mat = bpy.data.materials.new("silver"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.70, 0.73, 0.78, 1)
b.inputs["Metallic"].default_value = 0.9
b.inputs["Roughness"].default_value = 0.22
o.data.materials.clear(); o.data.materials.append(mat)

# 车钩单独材质（橙铜色，便于辨认）
import bmesh
# 用面中心 x > 14.9 判断车钩
for p in o.data.polygons:
    c = p.center
    if c.x > 15.0 and abs(c.y) < 0.45 and 0.8 < c.z < 1.3:
        p.material_index = 0

# 相机对准鼻锥
target = Vector((15.4, 0.0, 1.1))
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = Vector((21.5, -6.5, 3.6))
d = target - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam_data.lens = 50
bpy.context.scene.camera = cam

for loc, e in [((24,-10,10), 2000), ((12,10,7), 800)]:
    ld = bpy.data.lights.new("L","AREA"); ld.energy=e; ld.size=7
    lo = bpy.data.objects.new("L", ld); lo.location = Vector(loc)
    bpy.context.collection.objects.link(lo)
    lo.rotation_euler = (target - Vector(loc)).to_track_quat("-Z","Y").to_euler()

w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.04,0.05,0.08,1)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 1500
sc.render.resolution_y = 900
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)