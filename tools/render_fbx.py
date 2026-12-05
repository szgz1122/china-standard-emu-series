# -*- coding: utf-8 -*-
import bpy, sys, math
fbx = sys.argv[sys.argv.index("--")+1]
out = sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
print("MESH_OBJS", len(objs))
o = objs[0]

# 材质：金属银
mat = bpy.data.materials.new("silver"); mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.72, 0.75, 0.80, 1)
bsdf.inputs["Metallic"].default_value = 0.85
bsdf.inputs["Roughness"].default_value = 0.28
o.data.materials.append(mat)

# 相机：斜前方看鼻锥
cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (22.0, -7.5, 4.2)
cam.rotation_euler = (math.radians(74), 0, math.radians(60))
cam_data.lens = 42
bpy.context.scene.camera = cam

# 灯光
for loc, energy in [((25,-12,12), 3000), ((10,12,8), 1200)]:
    ld = bpy.data.lights.new("L", "AREA"); ld.energy = energy; ld.size = 8
    lo = bpy.data.objects.new("L", ld); lo.location = loc
    bpy.context.collection.objects.link(lo)
    d = [cam.location[i]-loc[i] for i in range(3)]
    lo.rotation_euler = (math.atan2(math.hypot(d[0],d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi/2)

# 世界背景
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.09, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 1600
sc.render.resolution_y = 900
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)