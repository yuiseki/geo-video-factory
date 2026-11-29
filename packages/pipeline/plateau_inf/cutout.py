"""One building's faces cut out of one placed photo: PLATEAU Infinite's observation of that building.

The building's shape is given (PLATEAU++ triangles), so the cut runs from the surface, as surface_atlas does for a
whole atlas: every face of the building becomes a chart of texels at a fixed size, every texel is projected into the
photo, and it is kept only where the photo really saw that building there:

- inside the frame and on a face turned towards the camera,
- not behind any other triangle of the scene (the depth buffer of the whole scene, the target included),
- inside the building's own mask when one is given (SAM's cut of the building, prompted by target_mask/prompt:
  where the city model's outline is a metre off, the mask keeps the sky and the next building off the walls),
- not where `blocked` is set (people, cars, trees).

    building_faces   the building's triangles -> planar faces as charts (points, mask, normal, corners)
    target_mask      where the camera sees the building in front of everything else (the depth buffers compared)
    prompt           a point and a box inside that mask, for SAM
    cut              one photo -> {face: rgb, alpha, quality} for the faces it saw
    observation_files  the cut as PNGs (face_<k>.png RGBA, face_<k>_q.png quality 0..255) for plateau_inf.store

Cameras are the world_camera / build_atlas ones: x_cam = Rw @ (x - eye), x right, y down, z forward,
params = [fx, fy, cx, cy]. Lengths are metres in a local frame with z up.
"""
from __future__ import annotations

import io

import numpy as np
from PIL import Image

from plateau_inf import surface_atlas as sa


def building_faces(tris, texel=0.05):
    """[{points (rows, cols, 3), mask (rows, cols), normal (3,), corners, triangles}] for each planar face."""
    tris = np.asarray(tris, float)
    faces = []
    for group in sa.planar_faces(tris):
        points, mask, normal, corners = sa.chart(tris[group], texel)
        faces.append({"points": points, "mask": mask, "normal": normal, "corners": corners,
                      "triangles": group, "texel": texel})
    return faces


def target_mask(cam, target_tris, scene_tris, scale=0.25, tol=0.05):
    """(h, w) at `scale` of the photo: True where the target is the nearest thing the camera sees."""
    target = sa.depth_buffer(np.asarray(target_tris, float), cam, scale=scale)
    scene = sa.depth_buffer(np.asarray(scene_tris, float), cam, scale=scale)
    return np.isfinite(target) & (target <= scene + tol + 0.002 * target)


def prompt(mask, scale=0.25):
    """{point: (x, y), box: (x0, y0, x1, y1)} in full photo pixels for a mask made at `scale`, or None if empty.
    The point is the mask's pixel farthest from its edge, so it lies inside even for an L-shaped view."""
    if not mask.any():
        return None
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    y, x = np.unravel_index(np.argmax(dist), dist.shape)
    ys, xs = np.nonzero(mask)
    return {"point": ((x + 0.5) / scale, (y + 0.5) / scale),
            "box": (xs.min() / scale, ys.min() / scale, (xs.max() + 1) / scale, (ys.max() + 1) / scale)}


def cut(image, cam, faces, scene_tris, building_mask=None, blocked=None, scale=0.25):
    """{face index: {rgb (rows, cols, 3) uint8, alpha (rows, cols) uint8, quality (rows, cols) 0..1, weight}} of the
    faces this photo saw. building_mask and blocked are (h, w) at the photo's full size."""
    image = np.asarray(image)
    depth = sa.depth_buffer(np.asarray(scene_tris, float), cam, scale=scale)
    stop = np.zeros(image.shape[:2], bool) if blocked is None else np.asarray(blocked, bool).copy()
    if building_mask is not None:
        stop |= ~np.asarray(building_mask, bool)
    out = {}
    for k, f in enumerate(faces):
        colours, weight = sa.observe(image, f["points"], f["normal"], cam, depth, scale=scale, blocked=stop)
        weight = np.where(f["mask"], weight, 0.0)
        seen = weight > 0
        if not seen.any():
            continue
        out[k] = {"rgb": np.clip(colours, 0, 255).astype(np.uint8),
                  "alpha": np.where(seen, 255, 0).astype(np.uint8),
                  "quality": sa.texel_quality(weight[..., None], f["texel"]),
                  "weight": weight}
    return out


def _png(array, mode):
    buf = io.BytesIO()
    Image.fromarray(array, mode).save(buf, format="PNG")
    return buf.getvalue()


def observation_files(result):
    """{file name: PNG bytes} of a cut, the files of one observation in plateau_inf.store."""
    files = {}
    for k, face in sorted(result.items()):
        files[f"face_{k}.png"] = _png(np.dstack([face["rgb"], face["alpha"]]), "RGBA")
        files[f"face_{k}_q.png"] = _png((face["quality"] * 255).round().astype(np.uint8), "L")
    return files
