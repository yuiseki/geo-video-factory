"""Render a PLATEAU++ scene (.blend from packages/pipeline/plateau_inf/pp_scene.py) as the panorama pc_panorama.py
draws: from the local origin at <eye z> metres on the ellipsoid, azimuth 90 to 270 (east, south, west), elevation 0
to 62, 10 pixels a degree, the sky transparent.

usage: blender -b <scene.blend> -P pp_panorama_blender.py -- <out.png> <eye z> [samples]

Blender's equirectangular longitude runs counter-clockwise from the camera's forward axis, so the camera looks
south (-y) with +z up, and longitude -90..+90 spans west..east; the image is flipped left-right afterwards
(pp_panorama.py) to read east to west like the compass.
"""
import math
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
out, eye_z = argv[0], float(argv[1])
samples = int(argv[2]) if len(argv) > 2 else 32
device = argv[3] if len(argv) > 3 else "CPU"            # the GPUs on this machine are usually full of resident LLMs
LO, HI, TOP, PX = 90, 270, 62, 10

scene = bpy.context.scene
cam_data = bpy.data.cameras.new("pano")
cam_data.type = "PANO"
cam_data.panorama_type = "EQUIRECTANGULAR"
cam_data.longitude_min = math.radians(-(HI - LO) / 2)
cam_data.longitude_max = math.radians((HI - LO) / 2)
cam_data.latitude_min = 0.0
cam_data.latitude_max = math.radians(TOP)
cam = bpy.data.objects.new("pano", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.0, 0.0, eye_z)
# Blender cameras look down -z: turn it to look along -y (south) with +z up
cam.rotation_euler = (math.radians(90), 0.0, math.radians(180))
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
if device == "GPU":
  try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
  except Exception as e:  # no GPU: the CPU still renders, only slower
    print("cpu render:", e)
scene.render.film_transparent = True
scene.render.resolution_x = (HI - LO) * PX
scene.render.resolution_y = TOP * PX
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("rendered", out)
