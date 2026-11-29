"""plateau_inf.cutout: one building's faces cut out of one placed photo, everything in front of it left out."""
import io
import unittest

import numpy as np
from PIL import Image

from plateau_inf import cutout


def box(x0, y0, x1, y1, h):
    """Triangles of an axis-aligned box standing on z = 0 (walls and roof, outward normals)."""
    p = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0],
                  [x0, y0, h], [x1, y0, h], [x1, y1, h], [x0, y1, h]], float)
    quads = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
    tris = []
    for a, b, c, d in quads:
        tris += [[p[a], p[b], p[c]], [p[a], p[c], p[d]]]
    return np.array(tris)


def camera(eye, target, w=400, h=300, f=300.0):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    down = np.cross(fwd, right)
    return {"eye": eye.tolist(), "Rw": [right.tolist(), down.tolist(), fwd.tolist()],
            "params": [f, f, w / 2, h / 2], "width": w, "height": h}


# the target: a 10 m wide, 12 m tall box whose south wall (y = 20) faces the camera at the origin
TARGET = box(-5, 20, 5, 30, 12)
# an occluder: a low box in front of the target's left half
OCCLUDER = box(-6, 10, 0, 12, 4)
CAM = camera([0, 0, 1.6], [0, 20, 6])


class TargetMaskTest(unittest.TestCase):
    def test_visible_target_pixels_exclude_the_occluder(self):
        m = cutout.target_mask(CAM, TARGET, np.concatenate([TARGET, OCCLUDER]), scale=1.0)
        self.assertEqual(m.shape, (300, 400))
        self.assertGreater(m.sum(), 1000)
        alone = cutout.target_mask(CAM, TARGET, TARGET, scale=1.0)
        self.assertLess(m.sum(), alone.sum())                     # the occluder hides part of it
        self.assertFalse((m & ~alone).any())

    def test_prompt_is_inside_the_mask(self):
        m = cutout.target_mask(CAM, TARGET, TARGET, scale=1.0)
        p = cutout.prompt(m, scale=1.0)
        x, y = p["point"]
        self.assertTrue(m[int(y), int(x)])
        x0, y0, x1, y1 = p["box"]
        self.assertTrue(0 <= x0 < x1 <= 400 and 0 <= y0 < y1 <= 300)

    def test_prompt_of_nothing_is_none(self):
        self.assertIsNone(cutout.prompt(np.zeros((30, 40), bool), scale=0.1))


class CutTest(unittest.TestCase):
    def setUp(self):
        self.image = np.zeros((300, 400, 3), np.uint8); self.image[..., 0] = 200
        self.faces = cutout.building_faces(TARGET, texel=0.25)
        self.scene = np.concatenate([TARGET, OCCLUDER])

    def south(self, result):
        k = next(i for i, f in enumerate(self.faces) if f["normal"][1] < -0.9)
        return result.get(k), self.faces[k]

    def test_faces_are_charts_with_normals(self):
        self.assertEqual(len(self.faces), 5)
        for f in self.faces:
            self.assertEqual(f["points"].shape[:2], f["mask"].shape)

    def test_only_faces_turned_to_the_camera_are_seen(self):
        res = cutout.cut(self.image, CAM, self.faces, self.scene)
        face, chart = self.south(res)
        self.assertIsNotNone(face)
        self.assertNotIn(next(i for i, f in enumerate(self.faces) if f["normal"][1] > 0.9), res)  # the far wall

    def test_the_occluded_part_is_left_out(self):
        res = cutout.cut(self.image, CAM, self.faces, self.scene)
        face, chart = self.south(res)
        seen = face["alpha"] > 0
        pts = chart["points"]
        low_left = chart["mask"] & (pts[..., 0] < -1) & (pts[..., 2] < 1.5)    # behind the occluder from the eye
        high = chart["mask"] & (pts[..., 2] > 9)
        self.assertGreater(low_left.sum(), 20)
        self.assertFalse(seen[low_left].any())
        self.assertTrue(seen[chart["mask"] & (pts[..., 0] > 1) & (pts[..., 2] < 1.5)].any())   # the unhidden half
        self.assertGreater(seen[high].mean(), 0.9)
        self.assertTrue((face["rgb"][seen][:, 0] > 150).all())

    def test_a_building_mask_keeps_the_cut_to_it(self):
        res = cutout.cut(self.image, CAM, self.faces, self.scene, building_mask=np.zeros((300, 400), bool))
        self.assertEqual(res, {})

    def test_blocked_pixels_are_left_out(self):
        blocked = np.zeros((300, 400), bool); blocked[:, 200:] = True      # the right half of the photo
        res = cutout.cut(self.image, CAM, self.faces, self.scene, blocked=blocked)
        face, chart = self.south(res)
        seen = face["alpha"] > 0
        right = chart["mask"] & (chart["points"][..., 0] > 0.5)
        self.assertGreater(right.sum(), 20)
        self.assertFalse(seen[right].any())
        self.assertTrue(seen[chart["mask"] & (chart["points"][..., 0] < -0.5)].any())

    def test_files_are_pngs_per_face(self):
        res = cutout.cut(self.image, CAM, self.faces, self.scene)
        files = cutout.observation_files(res)
        k, _ = next(iter(res.items()))
        rgba = Image.open(io.BytesIO(files[f"face_{k}.png"]))
        self.assertEqual(rgba.mode, "RGBA")
        q = Image.open(io.BytesIO(files[f"face_{k}_q.png"]))
        self.assertEqual(q.mode, "L")
        self.assertEqual(rgba.size, q.size)


if __name__ == "__main__":
    unittest.main()
