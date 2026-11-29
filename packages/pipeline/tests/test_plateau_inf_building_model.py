"""plateau_inf.building_model: a building's fused faces packed into one atlas and written as a textured OBJ."""
import io
import unittest

import numpy as np
from PIL import Image

from plateau_inf import building_model as bm
from plateau_inf import cutout


def box(x0, y0, x1, y1, h):
    p = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0],
                  [x0, y0, h], [x1, y0, h], [x1, y1, h], [x0, y1, h]], float)
    tris = []
    for a, b, c, d in [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]:
        tris += [[p[a], p[b], p[c]], [p[a], p[c], p[d]]]
    return np.array(tris)


class ModelTest(unittest.TestCase):
    def setUp(self):
        self.tris = box(0, 0, 4, 3, 6)
        self.faces = cutout.building_faces(self.tris, texel=0.1)
        k = 0
        shape = self.faces[k]["mask"].shape
        rgb = np.zeros(shape + (3,), np.uint8); rgb[:] = (10, 200, 30)
        self.fused = {k: {"rgb": rgb, "alpha": np.full(shape, 255, np.uint8), "quality": np.ones(shape)}}

    def test_every_triangle_is_written_with_uvs_in_the_atlas(self):
        files = bm.model_files(self.tris, self.faces, self.fused)
        obj = files["model.obj"].decode()
        self.assertEqual(sum(1 for l in obj.splitlines() if l.startswith("f ")), len(self.tris))
        vts = np.array([[float(v) for v in l.split()[1:]] for l in obj.splitlines() if l.startswith("vt ")])
        self.assertTrue(((vts >= 0) & (vts <= 1)).all())
        self.assertIn(b"map_Kd atlas.png", files["model.mtl"])

    def test_the_seen_face_carries_its_colour_and_the_rest_the_fill(self):
        files = bm.model_files(self.tris, self.faces, self.fused, fill=(128, 128, 128))
        atlas = np.asarray(Image.open(io.BytesIO(files["atlas.png"])).convert("RGB"))
        colours = {tuple(c) for c in atlas.reshape(-1, 3)}
        self.assertIn((10, 200, 30), colours)
        self.assertIn((128, 128, 128), colours)

    def test_uvs_of_the_seen_face_land_on_its_colour(self):
        files = bm.model_files(self.tris, self.faces, self.fused, fill=(128, 128, 128))
        atlas = np.asarray(Image.open(io.BytesIO(files["atlas.png"])).convert("RGB"))
        h, w = atlas.shape[:2]
        lines = files["model.obj"].decode().splitlines()
        vts = [[float(v) for v in l.split()[1:]] for l in lines if l.startswith("vt ")]
        tri_index = [int(i) for i in self.faces[0]["triangles"]]
        order = [i for f in self.faces for i in f["triangles"]]          # triangles are written face by face
        first = order.index(tri_index[0])
        uv = np.array(vts[3 * first:3 * first + 3]).mean(axis=0)          # the centroid of one of its triangles
        x, y = int(uv[0] * w), int((1 - uv[1]) * h)
        self.assertEqual(tuple(atlas[y, x]), (10, 200, 30))


if __name__ == "__main__":
    unittest.main()
