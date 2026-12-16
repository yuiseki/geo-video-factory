"""The winter-solstice shadow of Tokyo Skytree in 3D: a PLATEAU++ scene (.blend from packages/pipeline/scene/pp_scene.py)
with PLATEAU's Skytree (a 57 m cylinder up to about 610 m) replaced by a model whose width follows
packages/pipeline/landmarks/tokyo_skytree/data/profile.csv (a triangle of side 68 m at the foot rounding into a circle by 320 m, the two decks, the
6 m gain tower and its 8 m antennas), and a sun light 0.53 degrees across, so the tower's shadow blurs with distance as the real one does.

Two layers, put together by compose.py (as tokyo-sky-view-factor's sun3d did): color.png (the textures, unlit) and
light_<i>.png (the sun alone on plain white: 0 in shadow, about 0.8 facing the sun) for each sun of sun.json.

usage: blender -b <scene.blend> -P sun3d_blender.py -- <out dir> <sun.json> <target e,n,z> <cam az,elev,dist>
           [samples] [indices e.g. 0,6,12] [lens mm]
env SUN3D_RES=<w>,<h> (default 1920,1080), SUN3D_ORTHO=<png>,<half m> (GSI photo on the ground, ortho_ground.py),
SUN3D_GROUND=<z> (the ground, when the camera looks at a point above it),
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

# the tower's width seen from the side every 5 m (packages/pipeline/landmarks/tokyo_skytree/data/profile.csv, measured on a public-domain silhouette
# and checked against the published diameters); the section is an equilateral triangle at the foot (side 68 m, one side
# running east-west on the south) that rounds into a circle by 320 m (ja.wikipedia)
PROFILE = [tuple(float(v) for v in l.split(",")) for l in
           (Path(__file__).resolve().parents[4] / "packages" / "pipeline" / "landmarks" / "tokyo_skytree" / "data" / "profile.csv").read_text().splitlines()
           if l and l[0].isdigit()]
GROUND = float(os.environ.get("SUN3D_GROUND", tz))   # the tower's foot on the ellipsoid (default: the target's z)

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

# 2. the tower: a ring of N points every 5 m, the section blended from triangle to circle and scaled to the width
bm = bmesh.new()
N = 96


def section(h, w):
    k = min(h / 320.0, 1.0)
    k = k * k * (3 - 2 * k)
    pts = []
    for j in range(N):
        th = 2 * math.pi * j / N                       # from east, anticlockwise
        # equilateral triangle, centroid at 0, apex north: distance to the edge along th (inradius 1)
        rt = min(1.0 / max(math.cos(th - a), 1e-6) for a in (math.radians(-90), math.radians(30), math.radians(150))
                 if math.cos(th - a) > 1e-6)
        r = (1 - k) * rt + k * 1.0
        pts.append((r * math.cos(th), r * math.sin(th)))
    ext = max(x for x, _ in pts) - min(x for x, _ in pts)   # east-west extent: the width seen from the south
    return [(x * w / ext, y * w / ext) for x, y in pts]


rings = []
for h, w in PROFILE + [(634.0, PROFILE[-1][1])]:
    rings.append([bm.verts.new((x, y, GROUND + h)) for x, y in section(h, w)])
for a, b in zip(rings, rings[1:]):
    for k in range(N):
        bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]))
bm.faces.new(rings[-1])
bm.faces.new(list(reversed(rings[0])))
mesh = bpy.data.meshes.new("skytree"); bm.to_mesh(mesh); bm.free()
tower = bpy.data.objects.new("skytree", mesh)
sc.collection.objects.link(tower)
tm = bpy.data.materials.new("skytree"); tm.use_nodes = True
nt = tm.node_tree
em = nt.nodes.new("ShaderNodeEmission")
# the steel lattice in the colour layer only (the shadow comes from the solid shape): two families of diagonal lines
# around the tower, darker grey on Skytree's pale blue-white (藍白), left out on the decks and the gain tower
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Object"], sep.inputs[0])
ang = nt.nodes.new("ShaderNodeMath"); ang.operation = "ARCTAN2"
nt.links.new(sep.outputs["Y"], ang.inputs[0]); nt.links.new(sep.outputs["X"], ang.inputs[1])
def lines(sign):
    # phase = angle * 24 / (2 pi) * period + sign * z / period, thin where frac(phase) < 0.08
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 24 / (2 * math.pi)
    nt.links.new(ang.outputs[0], m1.inputs[0])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = sign / 22.0
    nt.links.new(sep.outputs["Z"], m2.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(m1.outputs[0], ad.inputs[0]); nt.links.new(m2.outputs[0], ad.inputs[1])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(ad.outputs[0], fr.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.09
    nt.links.new(fr.outputs[0], lt.inputs[0])
    return lt
l1, l2 = lines(1), lines(-1)
mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
nt.links.new(l1.outputs[0], mx.inputs[0]); nt.links.new(l2.outputs[0], mx.inputs[1])
def band(z0, z1):            # 1 inside [z0, z1] metres over the foot
    g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = GROUND + z0
    l = nt.nodes.new("ShaderNodeMath"); l.operation = "LESS_THAN"; l.inputs[1].default_value = GROUND + z1
    nt.links.new(sep.outputs["Z"], g.inputs[0]); nt.links.new(sep.outputs["Z"], l.inputs[0])
    m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY"
    nt.links.new(g.outputs[0], m.inputs[0]); nt.links.new(l.outputs[0], m.inputs[1])
    return m
keep = nt.nodes.new("ShaderNodeMath"); keep.operation = "ADD"
b1, b2 = band(8, 335), band(380, 440)
nt.links.new(b1.outputs[0], keep.inputs[0]); nt.links.new(b2.outputs[0], keep.inputs[1])
mask = nt.nodes.new("ShaderNodeMath"); mask.operation = "MULTIPLY"
nt.links.new(mx.outputs[0], mask.inputs[0]); nt.links.new(keep.outputs[0], mask.inputs[1])
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
mix.inputs[6].default_value = (0.80, 0.84, 0.88, 1)
mix.inputs[7].default_value = (0.42, 0.46, 0.52, 1)
nt.links.new(mask.outputs[0], mix.inputs[0])
nt.links.new(mix.outputs[2], em.inputs["Color"])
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
    bpy.ops.mesh.primitive_plane_add(size=2 * float(half), location=(0, 0, GROUND + dz))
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
