"""The winter-solstice shadow of Tokyo Skytree in 3D: a PLATEAU++ scene (.blend from packages/pipeline/scene/pp_scene.py)
with PLATEAU's Skytree (a 57 m cylinder up to about 610 m) replaced by a turned model whose width follows
trial/shadow.py's TOWER_WIDTH (60 m at the foot to 3 m at the tip, an assumption checked only at the foot), and a sun
light 0.53 degrees across, so the tower's shadow blurs with distance as the real one does.

Two layers, put together by compose.py (as tokyo-sky-view-factor's sun3d did): color.png (the textures, unlit) and
light_<i>.png (the sun alone on plain white: 0 in shadow, about 0.8 facing the sun) for each sun of sun.json.

usage: blender -b <scene.blend> -P sun3d_blender.py -- <out dir> <sun.json> <target e,n,z> <cam az,elev,dist>
           [samples] [indices e.g. 0,6,12] [lens mm]
env SUN3D_RES=<w>,<h> (default 1920,1080), SUN3D_ORTHO=<png>,<half m> (GSI photo on the ground, ortho_ground.py),
SUN3D_FAR=<png>,<half m> (a wider, coarser photo beneath),
SUN3D_POINTS=<json of [e, n, z]> (written as points_px.json in image pixels).
Rendered on the CPU (the GPUs hold resident LLMs).
"""
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
out = Path(argv[0]); out.mkdir(parents=True, exist_ok=True)
sun = json.loads(Path(argv[1]).read_text())
tx, ty, tz = (float(v) for v in argv[2].split(","))
caz, cel, cdist = (float(v) for v in argv[3].split(","))
samples = int(argv[4]) if len(argv) > 4 else 32
which = [int(v) for v in argv[5].split(",")] if len(argv) > 5 and argv[5] else list(range(len(sun["az"])))
lens = float(argv[6]) if len(argv) > 6 and argv[6] else 35.0

# trial/shadow.py TOWER_WIDTH (height m, apparent width m): keep the two in step
TOWER_WIDTH = [(0, 60.0), (100, 52.0), (200, 45.0), (300, 40.0), (350, 40.0), (450, 34.0), (495, 18.0), (500, 8.0), (634, 3.0)]
GROUND = tz                                    # the tower's foot on the ellipsoid, as the scene's frame

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
RW, RH = (int(v) for v in os.environ.get("SUN3D_RES", "1920,1080").split(","))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RW, RH, 100
sc.render.image_settings.file_format = "PNG"
sc.render.film_transparent = False

# 1. PLATEAU's Skytree out: every vertex within 75 m of the tower's axis and above 45 m over its foot (the low
#    buildings of Tokyo Solamachi around the foot stay)
for o in list(sc.objects):
    if o.type != "MESH":
        continue
    mw = o.matrix_world
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [v for v in bm.verts if (lambda p: math.hypot(p.x, p.y) < 75 and p.z > GROUND + 45)(mw @ v.co)]
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(o.data)
        print("tower faces removed from", o.name, len(kill))
    bm.free()

# 2. the turned tower: rings every few metres, radius = width / 2
bm = bmesh.new()
hs = sorted(set([h for h, _ in TOWER_WIDTH] + list(range(0, 635, 10))))
def width(h):
    for (h0, w0), (h1, w1) in zip(TOWER_WIDTH, TOWER_WIDTH[1:]):
        if h0 <= h <= h1:
            return w0 + (w1 - w0) * (h - h0) / (h1 - h0)
    return TOWER_WIDTH[-1][1]
N = 48
rings = []
for h in hs:
    r = width(h) / 2
    rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), GROUND + h)) for k in range(N)])
for a, b in zip(rings, rings[1:]):
    for k in range(N):
        bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]))
bm.faces.new(rings[-1])
mesh = bpy.data.meshes.new("skytree"); bm.to_mesh(mesh); bm.free()
tower = bpy.data.objects.new("skytree", mesh)
sc.collection.objects.link(tower)
tm = bpy.data.materials.new("skytree"); tm.use_nodes = True
nt = tm.node_tree
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.78, 0.82, 0.86, 1)       # Skytree's pale blue-white (藍白), unlit like PLATEAU++
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
mesh.materials.append(tm)

# camera
a, e = math.radians(caz), math.radians(cel)
target = Vector((tx, ty, tz))
pos = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * cdist
cam = bpy.data.objects.new("cam3d", bpy.data.cameras.new("cam3d"))
cam.data.lens = lens
cam.data.clip_end = 30000
cam.location = pos
cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
for o in list(sc.objects):
    if o.type == "LIGHT":
        o.hide_render = True

def photo_plane(spec, dz):
    png, half = spec.rsplit(",", 1)
    bpy.ops.mesh.primitive_plane_add(size=2 * float(half), location=(0, 0, tz + dz))
    plane = bpy.context.object
    m = bpy.data.materials.new("ortho"); m.use_nodes = True
    n2 = m.node_tree
    tex = n2.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(png); tex.interpolation = "Cubic"
    em2 = n2.nodes.new("ShaderNodeEmission"); em2.inputs["Strength"].default_value = float(os.environ.get("SUN3D_ORTHO_GAIN", 1.0))
    n2.links.new(tex.outputs["Color"], em2.inputs["Color"])
    n2.links.new(em2.outputs[0], n2.nodes["Material Output"].inputs["Surface"])
    plane.data.materials.append(m)


if os.environ.get("SUN3D_ORTHO"):
    photo_plane(os.environ["SUN3D_ORTHO"], -0.2)
if os.environ.get("SUN3D_FAR"):            # the wide, coarse photo under the sharp one (far_ground.py)
    photo_plane(os.environ["SUN3D_FAR"], -1.5)

# points of the scene in image pixels (env SUN3D_POINTS=<json [[e, n, z], ...]>), for compose.py's marks
if os.environ.get("SUN3D_POINTS"):
    from bpy_extras.object_utils import world_to_camera_view
    pts = json.loads(Path(os.environ["SUN3D_POINTS"]).read_text())
    px = []
    for q in pts:
        v = world_to_camera_view(sc, cam, Vector(q))
        px.append([v.x * RW, (1 - v.y) * RH])
    (out / "points_px.json").write_text(json.dumps(px))

if not (out / "color.png").exists():
    sc.render.film_transparent = True        # alpha 0 = sky, painted by compose.py
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(out / "color.png")
    bpy.ops.render.render(write_still=True)

white = bpy.data.materials.new("white"); white.use_nodes = True
bsdf = white.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
bsdf.inputs["Roughness"].default_value = 1.0
sc.render.film_transparent = False
sc.render.image_settings.color_mode = "BW"
sc.view_layers[0].material_override = white
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
if bgn is not None:
    bgn.inputs["Strength"].default_value = 0.0
light = bpy.data.objects.new("solstice", bpy.data.lights.new("solstice", "SUN"))
light.data.energy = 3.14159
light.data.angle = math.radians(0.533)        # the sun's disc: what makes a thin shadow fade
light.data.use_shadow = True
sc.collection.objects.link(light)
sc.view_settings.view_transform = "Standard"
for i in which:
    p = out / f"light_{i:03d}.png"
    if p.exists():
        continue
    az, el = math.radians(sun["az"][i]), math.radians(sun["el"][i])
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    light.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
    sc.render.filepath = str(p)
    bpy.ops.render.render(write_still=True)
print("== sun3d done ==", out)
