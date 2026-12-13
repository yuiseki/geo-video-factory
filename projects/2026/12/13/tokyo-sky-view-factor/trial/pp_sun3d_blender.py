"""A PLATEAU++ scene (.blend from packages/pipeline/plateau_inf/pp_scene.py) from above, in two layers that are put
together later (sun3d.py): the textures once (color.png; PLATEAU++ is drawn unlit, so it casts no shadow), and the
winter-solstice sun alone on plain white buildings, one image per time (light_<i>.png, grey: 0 in shadow, 1 facing the
sun), with the cast shadows.

usage: blender -b <scene.blend> -P pp_sun3d_blender.py -- <out dir> <sun.json> <target e,n,z> <cam az,elev,dist>
           [samples] [indices e.g. 0,6,12] [lens mm] [eyes.json]

eyes.json: [[east, north], ...] in the scene's frame. Each eye is dropped onto whatever is below it (a ray from 300 m
up: the street, or a deck over it) plus 0.3 m, and written to eyes_px.json as [x, y, seen] in image pixels (y down),
seen = 0 when a building stands between it and the camera.

env SUN3D_RES=<w>,<h> sets the image size (default 1920,1080).
env SUN3D_ORTHO=<png>,<half m> lays ortho_ground.py's GSI photo under the buildings (2 cm over the road plane).

sun.json: {"az": [...], "el": [...]} in degrees (azimuth clockwise from north), as skylines.npz keeps them.
The camera stands at azimuth `cam az` (from the target, clockwise from north), `elev` degrees above the horizon,
`dist` metres away, and looks at the target. Rendered on the CPU (the GPUs are usually full of resident LLMs).
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[0]); out.mkdir(parents=True, exist_ok=True)
sun = json.loads(Path(argv[1]).read_text())
tx, ty, tz = (float(v) for v in argv[2].split(","))
caz, cel, cdist = (float(v) for v in argv[3].split(","))
samples = int(argv[4]) if len(argv) > 4 else 16
which = [int(v) for v in argv[5].split(",")] if len(argv) > 5 and argv[5] else list(range(len(sun["az"])))
lens = float(argv[6]) if len(argv) > 6 and argv[6] else 35.0
eyes_file = Path(argv[7]) if len(argv) > 7 else None

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
RW, RH = (int(v) for v in os.environ.get("SUN3D_RES", "1920,1080").split(","))   # e.g. 960,1080 for a half of a split screen
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RW, RH, 100
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False

a, e = math.radians(caz), math.radians(cel)
target = Vector((tx, ty, tz))
pos = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * cdist
cam = bpy.data.objects.new("cam3d", bpy.data.cameras.new("cam3d"))
cam.data.lens = lens
cam.data.clip_end = 5000
cam.location = pos
cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam

for o in list(sc.objects):                    # pp_scene's own sun and lamps: the solstice sun replaces them
    if o.type == "LIGHT":
        o.hide_render = True

# the GSI photo on the ground instead of pp_scene's grey road plane (env SUN3D_ORTHO=<png from ortho_ground.py>,<half m>)
if os.environ.get("SUN3D_ORTHO"):
    png, half = os.environ["SUN3D_ORTHO"].rsplit(",", 1)
    bpy.ops.mesh.primitive_plane_add(size=2 * float(half), location=(0, 0, tz - 0.2))
    plane = bpy.context.object
    plane.name = "ortho"
    m = bpy.data.materials.new("ortho"); m.use_nodes = True
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(png); tex.interpolation = "Cubic"
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = float(os.environ.get("SUN3D_ORTHO_GAIN", 1.0))
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    plane.data.materials.append(m)

# 1. the textures, as pp_scene draws them
if not (out / "color.png").exists():
    sc.render.filepath = str(out / "color.png")
    bpy.ops.render.render(write_still=True)

# the walkway eyes in the image
if eyes_file is not None and not (out / "eyes_px.json").exists():
    from bpy_extras.object_utils import world_to_camera_view
    dg = bpy.context.evaluated_depsgraph_get()
    px = []
    for ex, ey in json.loads(eyes_file.read_text()):
        hit, loc, *_ = sc.ray_cast(dg, Vector((ex, ey, tz + 300)), Vector((0, 0, -1)))
        p = (loc if hit else Vector((ex, ey, tz))) + Vector((0, 0, 0.3))
        v = world_to_camera_view(sc, cam, p)
        d = p - cam.location
        h2, loc2, *_ = sc.ray_cast(dg, cam.location, d.normalized(), distance=d.length - 0.5)
        px.append([v.x * RW, (1 - v.y) * RH, 0 if h2 else 1])
    (out / "eyes_px.json").write_text(json.dumps(px))

# 2. the sun alone on white
white = bpy.data.materials.new("white")
white.use_nodes = True
bsdf = white.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
bsdf.inputs["Roughness"].default_value = 1.0
sc.view_layers[0].material_override = white
w = sc.world or bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
if bg is not None:
    bg.inputs["Strength"].default_value = 0.0         # no sky light: what is not lit by the sun is 0
light = bpy.data.objects.new("solstice", bpy.data.lights.new("solstice", "SUN"))
light.data.energy = 3.14159                           # white diffuse 0.8 facing the sun comes out near 0.8
light.data.angle = math.radians(0.53)
light.data.use_shadow = True
sc.collection.objects.link(light)
sc.view_settings.view_transform = "Standard"
for i in which:
    az, el = math.radians(sun["az"][i]), math.radians(sun["el"][i])
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    light.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()   # a sun light shines along its -Z
    sc.render.filepath = str(out / f"light_{i:02d}.png")
    bpy.ops.render.render(write_still=True)
print("done", out)
