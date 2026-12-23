"""除夜の鐘のサムネイル v5.1 の 2 枚目の下地を描く。都心の PLATEAU++ の建物を、斜め上から見た層に分けて保存する。

    blender -b --factory-startup -P scripts/v51_dec30_city.py -- <出力の .npz> <寺の経度,緯度> <方位,見下ろす角度,距離 m> <円の中心の画面の位置 x,y>

方位は、円の中心から見たカメラの向き (北から時計回りの度)。円の中心をカメラが見つめ、レンズのずらしで画面の位置へ動かす。
出力の層 (どれも 2560 x 1440): pos (円の中心からの東、北、上の m)、albedo (昼の壁と屋根の色)、windows (窓の明かり)、
normal、hit (建物が 1、地面が 2、空が 0)。夜の色、光の円、見出しは v51_dec30.py が重ねる。
"""
import math
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "packages/pipeline"))
import json  # noqa: E402

from scene import blender_geo as bg  # noqa: E402
from scene import glb_local  # noqa: E402

BOXES = ("43790afd0c2c21be", "c413b9f9bfec6cd6")     # PLATEAU++ v0.3.0 の、神田から日本橋、隅田川までの 2 範囲
STORE = REPO / "tmp/.cache/plateau-pp/v0.3.0/boxes"
GROUND = 40.0        # 地面の楕円体高 (m)。この一帯の PLATEAU のタイルの底は 36〜41 m
LENS, SENSOR = 50.0, 36.0
W, H = 2560, 1440
TEXTURE = 384        # 画面の 1 画素は約 0.8 m なので、写真は小さくてよい (メモリの節約)

out, origin, camera, spot = sys.argv[sys.argv.index("--") + 1:][:4]
ORIGIN = tuple(float(v) for v in origin.split(","))
azimuth, elevation, distance = (float(v) for v in camera.split(","))
spot_x, spot_y = (float(v) for v in spot.split(","))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

a, e = math.radians(azimuth), math.radians(elevation)
target = Vector((0, 0, GROUND))
eye = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * distance
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens, cam.data.sensor_width, cam.data.clip_end = LENS, SENSOR, 30000
cam.data.shift_x = -(spot_x - 640) / 1280
cam.data.shift_y = (spot_y - 360) / 1280
cam.location = eye
cam.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
sc.collection.objects.link(cam)
sc.camera = cam
bpy.context.view_layer.update()


def seen(x, y, margin):
    """画面の近くに写る場所か (写らないタイルは読まない)。"""
    p = cam.matrix_world.inverted() @ Vector((x, y, GROUND))
    if p.z > -1:
        return math.hypot(x - eye.x, y - eye.y) < margin
    f = LENS / SENSOR
    u, v = p.x / -p.z * f - cam.data.shift_x, p.y / -p.z * f - cam.data.shift_y
    m = margin / -p.z * f
    return abs(u) < 0.5 + m and abs(v) < 0.29 + m + 0.1


def aov(nt, name, socket):
    node = nt.nodes.new("ShaderNodeOutputAOV")
    node.aov_name = name
    if socket is not None:
        nt.links.new(socket, node.inputs["Color"])
    return node


def split(mat):
    """焼き込まれた壁の色を発光の色に、窓の明かりを別の層 (AOV) にする。"""
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    end = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    if bsdf is not None and bsdf.inputs["Base Color"].is_linked:
        nt.links.new(bsdf.inputs["Base Color"].links[0].from_socket, em.inputs["Color"])
    elif bsdf is not None:
        em.inputs["Color"].default_value = bsdf.inputs["Base Color"].default_value
    glow = bsdf.inputs.get("Emission Color") if bsdf is not None else None
    aov(nt, "windows", glow.links[0].from_socket if glow is not None and glow.is_linked else None)
    nt.links.new(em.outputs[0], end.inputs["Surface"])


cache = Path(tempfile.mkdtemp(prefix="joya-city-", dir=Path(out).parent))
done, scaled = set(), set()
for box in BOXES:
    manifest = json.loads((STORE / box / "manifest.json").read_text())
    for tile in manifest["tiles"]:
        if tile.get("kind") == "city-shadow" or tile["sha256"] in done:
            continue
        m = bg.plateau_tile_matrix(tile["rtc"], ORIGIN, 0.0)
        region = tile.get("region")
        if region:
            x0, y0 = bg.local_meters((math.degrees(region[0]), math.degrees(region[1])), ORIGIN)
            x1, y1 = bg.local_meters((math.degrees(region[2]), math.degrees(region[3])), ORIGIN)
            x, y, half = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2
        else:
            x, y, half = m[0][3], m[1][3], 420
        if not seen(x, y, half):
            continue
        done.add(tile["sha256"])
        path = cache / Path(tile["glb"]).name
        path.write_bytes(glb_local.localised_glb(bg.strict_glb((STORE / box / tile["glb"]).read_bytes()), m))
        before = set(bpy.data.materials)
        bpy.ops.import_scene.gltf(filepath=str(path))
        path.unlink()
        for mat in set(bpy.data.materials) - before:
            if mat.use_nodes:
                split(mat)
        for image in bpy.data.images:
            if image.name not in scaled and image.size[0] > TEXTURE:
                image.scale(TEXTURE, max(1, TEXTURE * image.size[1] // image.size[0]))
                image.pack()
            scaled.add(image.name)
cache.rmdir()
print("tiles", len(done), flush=True)
for o in sc.objects:
    o.pass_index = 1

bpy.ops.mesh.primitive_plane_add(size=40000, location=(0, 0, GROUND - 0.5))
bpy.context.object.pass_index = 2
ground = bpy.data.materials.new("ground")
ground.use_nodes = True
split(ground)
bpy.context.object.data.materials.append(ground)

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.view_settings.view_transform = "Raw"
layer = bpy.context.view_layer
layer.use_pass_position = layer.use_pass_normal = layer.use_pass_object_index = True
layer.aovs.add().name = "windows"
sc.render.image_settings.media_type = "MULTI_LAYER_IMAGE"
sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
sc.render.image_settings.color_depth = "32"
exr = Path(out).with_suffix(".exr")
sc.render.filepath = str(exr)
bpy.ops.render.render(write_still=True)

import OpenEXR  # noqa: E402

channels = {}
for part in OpenEXR.File(str(exr), separate_channels=True).parts:
    for name, c in part.channels.items():
        channels[name if "." in name else f"{part.name()}.{name}"] = c.pixels
print(sorted(channels), flush=True)


def stack(key, axes):
    pick = [next(v for k, v in channels.items() if f"{key}." in k and k.endswith("." + x)) for x in axes]
    return np.stack(pick, -1).astype(np.float32)


position = stack("Position", "XYZ") - np.array([0, 0, GROUND], np.float32)
np.savez(out, pos=position, albedo=stack("Combined", "RGB"), windows=stack("windows", "RGB"), normal=stack("Normal", "XYZ"),
         hit=np.rint(stack("Object Index", "X")[..., 0]).astype(np.uint8), camera=np.array([azimuth, elevation, distance, spot_x, spot_y]),
         origin=np.array(ORIGIN))
exr.unlink()
