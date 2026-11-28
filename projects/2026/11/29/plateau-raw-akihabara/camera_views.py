"""blender -b <scene.blend> -P camera_views.py -- <cams.json> <out dir> <key,key,...>
Render the scene from each camera of cams.json (eye, Rw world -> camera in the OpenCV convention, fov_v, width, height)."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
cams = json.loads(Path(argv[0]).read_text())
out = Path(argv[1]); out.mkdir(parents=True, exist_ok=True)
keys = argv[2].split(",")
sc = bpy.context.scene
cam = sc.camera
cam.data.clip_start, cam.data.clip_end = 0.3, 6000
for k in keys:
    c = cams[k]
    r, d, f = (Vector(row) for row in c["Rw"])
    m = Matrix((r, -d, -f)).transposed()           # columns: right, up, back
    cam.matrix_world = Matrix.Translation(Vector(c["eye"])) @ m.to_4x4()
    w, h = c["width"], c["height"]
    sc.render.resolution_x, sc.render.resolution_y = 1200, round(1200 * h / w)
    sc.render.resolution_percentage = 100
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(c["fov_v"])
    for obj in sc.objects:
        if obj.name.startswith("lamp") and obj.parent is None:
            obj.hide_render = (obj.location.xy - Vector(c["eye"][:2])).length < 6.0
            for ch in obj.children:
                ch.hide_render = obj.hide_render
    bpy.context.view_layer.update()
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(out / f"{k}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", k)
