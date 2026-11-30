"""face_align: each photo's cut-out of a face moved by a smooth, bounded field onto the others' consensus."""
import unittest

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from support import import_pipeline

fa = import_pipeline("plateau_inf.face_align")


def texture(h=160, w=200, seed=0):
    g = gaussian_filter(np.random.default_rng(seed).normal(0, 1, (h, w)), 1.5)
    g = (g - g.min()) / (g.max() - g.min()) * 200 + 25
    return np.repeat(g[..., None], 3, -1)


def moved(img, dy, dx):
    """img seen through a pose that puts each point (dy, dx) texels further: out(y, x) = img(y - dy, x - dx)."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    dy = np.broadcast_to(dy, (h, w)); dx = np.broadcast_to(dx, (h, w))
    out = np.stack([map_coordinates(img[..., c], [yy - dy, xx - dx], order=1, mode="nearest") for c in range(3)], -1)
    return out


def view(rgb, alpha=None):
    h, w = rgb.shape[:2]
    return {"rgb": np.clip(rgb, 0, 255).astype(np.uint8),
            "alpha": np.full((h, w), 255, np.uint8) if alpha is None else alpha.astype(np.uint8),
            "quality": np.full((h, w), 0.8, np.float32)}


def err(a, b, m=8):
    return np.abs(a[m:-m, m:-m].astype(float) - b[m:-m, m:-m].astype(float)).mean()


class Align(unittest.TestCase):
    def test_a_shifted_photo_is_moved_back_onto_the_reference(self):
        ref = texture()
        v = view(moved(ref, 3, -5))
        out, field = fa.align_view(v, ref.mean(-1))
        self.assertLess(err(out["rgb"], ref, 12), err(v["rgb"], ref, 12) / 4)
        self.assertAlmostEqual(float(np.median(field[0])), 3, delta=0.6)
        self.assertAlmostEqual(float(np.median(field[1])), -5, delta=0.6)

    def test_a_shift_that_grows_across_the_face_is_followed(self):
        ref = texture(seed=1)
        w = ref.shape[1]
        dx = np.linspace(0, 6, w)[None].repeat(ref.shape[0], 0)
        v = view(moved(ref, 0, dx))
        out, field = fa.align_view(v, ref.mean(-1))
        self.assertLess(err(out["rgb"], ref, 16), err(v["rgb"], ref, 16) / 2)
        self.assertGreater(field[1][:, -30:].mean() - field[1][:, :30].mean(), 3)

    def test_a_plain_wall_gives_no_reason_to_move(self):
        flat = np.full((120, 120, 3), 128.0)
        out, field = fa.align_view(view(flat), flat.mean(-1))
        self.assertEqual(float(np.abs(field).max()), 0.0)

    def test_the_move_is_bounded_by_the_search(self):
        ref = texture(seed=2)
        out, field = fa.align_view(view(moved(ref, 0, 30)), ref.mean(-1), search=8)
        self.assertLessEqual(float(np.abs(field).max()), 8.0 + 1e-6)

    def test_what_the_photo_did_not_see_stays_unseen(self):
        ref = texture(seed=3)
        alpha = np.full(ref.shape[:2], 255); alpha[:, 120:] = 0
        out, _ = fa.align_view(view(moved(ref, 0, 2), alpha), ref.mean(-1))
        self.assertTrue((out["alpha"][:, 125:] == 0).all())
        self.assertTrue((out["alpha"][:, 10:100] == 255).all())


class AlignAll(unittest.TestCase):
    def test_photos_off_in_different_directions_meet_in_the_middle(self):
        ref = texture(seed=4)
        views = [{0: view(moved(ref, 0, s))} for s in (-4, 0, 4, 1)]
        out = fa.align(views, 0)
        a, b = out[0][0]["rgb"], out[2][0]["rgb"]
        self.assertLess(err(a, b, 14), err(views[0][0]["rgb"], views[2][0]["rgb"], 14) / 3)

    def test_faces_and_views_without_the_face_pass_through(self):
        ref = texture(seed=5)
        views = [{0: view(ref), 1: view(ref)}, {1: view(ref)}]
        out = fa.align(views, 0)
        self.assertIs(out[1][1], views[1][1])
        self.assertIs(out[0][1], views[0][1])


if __name__ == "__main__":
    unittest.main()
