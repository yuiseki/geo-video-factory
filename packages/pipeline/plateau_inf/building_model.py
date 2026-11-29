"""A building's fused faces (plateau_inf.building_fuse) packed into one atlas and written as a textured OBJ.

Every planar face of the building (plateau_inf.cutout.building_faces) gets its chart's place in the atlas (shelf
packing, surface_atlas.pack); a face no photo saw, and the texels of a seen face that no photo saw, take `fill`
(the renderer can lay PLATEAU++'s own look under them). Triangles are written face by face, in the order of
`faces`, with texture coordinates from the chart corners.

    model_files   tris, faces, fused -> {"atlas.png", "model.obj", "model.mtl"} as bytes
"""
from __future__ import annotations

import io

import numpy as np
from PIL import Image

from plateau_inf import surface_atlas as sa


def model_files(tris, faces, fused, fill=(128, 128, 128), width=None):
    tris = np.asarray(tris, float)
    sizes = [f["mask"].shape for f in faces]
    width = width or max(256, min(8192, int(2 ** np.ceil(np.log2(max(c for _, c in sizes) + 2)))))
    pos, rows = sa.pack(sizes, width=width)
    atlas = np.zeros((rows, width, 3), np.uint8); atlas[:] = fill
    for k, (f, (y, x)) in enumerate(zip(faces, pos)):
        r, c = f["mask"].shape
        if k in fused:
            seen = fused[k]["alpha"] > 0
            part = atlas[y:y + r, x:x + c]
            part[seen] = fused[k]["rgb"][seen]
    lines, vt = ["mtllib model.mtl", "usemtl atlas"], 1
    for f, (y, x) in zip(faces, pos):
        for tri, uv in zip(tris[f["triangles"]], f["corners"]):
            for p, (cu, cv) in zip(tri, uv):
                lines.append("v %.4f %.4f %.4f" % tuple(p))
                lines.append("vt %.6f %.6f" % ((x + cu) / width, 1 - (y + cv) / rows))
            lines.append("f %d/%d %d/%d %d/%d" % (vt, vt, vt + 1, vt + 1, vt + 2, vt + 2))
            vt += 3
    buf = io.BytesIO()
    Image.fromarray(atlas).save(buf, format="PNG")
    return {"atlas.png": buf.getvalue(), "model.obj": ("\n".join(lines) + "\n").encode(),
            "model.mtl": b"newmtl atlas\nKd 1 1 1\nmap_Kd atlas.png\n"}
