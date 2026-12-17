"""The LOD3 Tokyo Skytree alone, turning slowly over transparency (chapter 8 of the body).

usage: blender -b --factory-startup -P turntable_blender.py -- <skytree_lod3.glb> <out dir> [frames] [samples]
Writes <out dir>/frame_0000.png ... : 1920x1080, one full turn over the frames, the camera rising a little.
"""
import math
import sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
glb, out = a[0], a[1]
frames = int(a[2]) if len(a) > 2 else 240
samples = int(a[3]) if len(a) > 3 else 24

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.film_transparent = True  # composite in sRGB after Blender's view transform
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.008023, 0.008023, 0.012286, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

bpy.ops.import_scene.gltf(filepath=glb)
COLOURS = {"steel": ((0.86, 0.89, 0.92), 0.0), "gain_solids": ((0.86, 0.89, 0.92), 0.0),
           "core": ((0.55, 0.55, 0.53), 0.0), "decks": ((0.30, 0.40, 0.50), 0.25)}
pivot = bpy.data.objects.new("pivot", None); sc.collection.objects.link(pivot)
for o in list(sc.objects):
    if o.type != "MESH":
        continue
    name = next((k for k in COLOURS if o.name.startswith(k)), "steel")
    col, emit = COLOURS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    bsdf.inputs["Roughness"].default_value = 0.45
    if emit:
        bsdf.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
    o.data.materials.clear(); o.data.materials.append(m)
    o.parent = pivot

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.0; sun.data.angle = math.radians(0.533)
sun.rotation_euler = (math.radians(55), 0, math.radians(-35)); sc.collection.objects.link(sun)
fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
fill.data.energy = 0.6; fill.rotation_euler = (math.radians(70), 0, math.radians(150)); sc.collection.objects.link(fill)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.lens = 50; cam.data.clip_end = 10000
sc.collection.objects.link(cam); sc.camera = cam
for i in range(frames):
    u = i / frames
    pivot.rotation_euler = (0, 0, 2 * math.pi * u)
    el = math.radians(6 + 6 * u)
    target = Vector((0, 0, 322))
    pos = target + Vector((0, -math.cos(el), math.sin(el))) * 1700   # the whole 634 m in frame
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}/frame_{i:04d}.png"
    import os
    if os.path.exists(sc.render.filepath):
        continue
    bpy.ops.render.render(write_still=True)
print("== turntable done ==", out)
