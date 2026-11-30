"""owner_fuse: one photo owns each texel, seams by graph cut where the photos agree, exposure by gains, no blending."""
import unittest

import numpy as np

from support import import_pipeline

of = import_pipeline("plateau_inf.owner_fuse")


def view(rgb, quality, alpha=None):
    rgb = np.asarray(rgb, np.uint8)
    h, w = rgb.shape[:2]
    return {"rgb": rgb, "alpha": np.full((h, w), 255, np.uint8) if alpha is None else alpha.astype(np.uint8),
            "quality": np.broadcast_to(np.asarray(quality, np.float32), (h, w)).copy()}


def sign(h=40, w=60, shift=0):
    """A wall with a high-contrast sign (stripes) in the middle, moved `shift` texels right."""
    img = np.full((h, w, 3), 120, np.uint8)
    for x in range(20, 40):
        img[10:30, x + shift] = 255 if (x // 2) % 2 else 0
    return img


class Expansion(unittest.TestCase):
    def test_without_smoothness_each_node_takes_its_cheapest_label(self):
        data = np.array([[[1, 5], [5, 1]], [[3, 0], [0, 3]]], float)     # (labels, rows, cols)
        lab = of.expand(data, lambda a, b, axis: np.zeros(data.shape[1:]), iterations=2)
        self.assertTrue(np.array_equal(lab, data.argmin(0)))

    def test_strong_smoothness_makes_one_label(self):
        data = np.zeros((2, 6, 6)); data[0, :, :2] = -1                   # label 0 a little cheaper on the left
        lab = of.expand(data, lambda a, b, axis: np.full(data.shape[1:], 100.0), iterations=3)
        self.assertEqual(len(np.unique(lab)), 1)

    def test_a_forbidden_label_is_never_chosen(self):
        data = np.zeros((2, 4, 4)); data[0] = of.FORBIDDEN; data[1, 0, 0] = of.FORBIDDEN; data[0, 0, 0] = 0
        lab = of.expand(data, lambda a, b, axis: np.ones(data.shape[1:]), iterations=2)
        self.assertEqual(lab[0, 0], 0)
        self.assertTrue((lab.ravel()[1:] == 1).all())


class Owners(unittest.TestCase):
    def test_every_texel_is_one_photo_never_a_blend(self):
        a, b = sign(), sign(shift=3)                                     # b's pose is 3 texels off
        res = of.fuse([{0: view(a, 0.9)}, {0: view(b, 0.8)}], block=2)[0]
        got = res["rgb"].astype(int)                                     # a gain within 2 % may move a level or two
        from_a = (np.abs(got - a) <= 3).all(-1)
        from_b = (np.abs(got - b) <= 3).all(-1)
        self.assertTrue((from_a | from_b).all())

    def test_the_seam_does_not_cut_through_the_sign(self):
        h, w = 40, 60
        qa = np.where(np.arange(w) < 30, 0.9, 0.5)[None].repeat(h, 0)    # a sees the left better, b the right
        qb = np.where(np.arange(w) < 30, 0.5, 0.9)[None].repeat(h, 0)
        res = of.fuse([{0: view(sign(), qa)}, {0: view(sign(shift=3), qb)}], block=2)[0]
        owner = res["owner"][10:30, 20:43]
        self.assertEqual(len(np.unique(owner)), 1)                        # the whole sign from one photo
        self.assertEqual(set(np.unique(res["owner"])), {0, 1})            # both photos still own a part

    def test_a_texel_a_photo_did_not_see_is_owned_by_one_that_did(self):
        h, w = 20, 20
        alpha = np.full((h, w), 255); alpha[:, :10] = 0
        res = of.fuse([{0: view(np.full((h, w, 3), 50), 0.9, alpha)}, {0: view(np.full((h, w, 3), 50), 0.3)}],
                      block=2)[0]
        self.assertTrue((res["owner"][:, :10] == 1).all())

    def test_exposure_is_matched_by_a_gain_not_by_mixing(self):
        base = np.random.default_rng(0).integers(60, 160, (30, 30, 3)).astype(np.uint8)
        dark = (base * 0.8).astype(np.uint8)
        h, w = base.shape[:2]
        qa = np.where(np.arange(w) < 15, 0.9, 0.2)[None].repeat(h, 0)
        res = of.fuse([{0: view(base, qa)}, {0: view(dark, 1.1 - qa)}], block=2)[0]
        g = of.gains([{0: view(base, qa)}, {0: view(dark, 1.1 - qa)}], 0)
        self.assertAlmostEqual(float(g[1].mean() / g[0].mean()), 1.25, delta=0.04)
        right = res["rgb"][:, 20:].astype(float)
        self.assertLess(np.abs(right - base[:, 20:]).mean(), 3.0)       # the dark photo brought up to the other

    def test_a_sharp_photo_of_the_wrong_building_owns_nothing_the_others_agree_on(self):
        # a photo placed a few metres off shows the glass tower behind where the wall is: it sees the face best,
        # but the other two agree with each other and not with it
        wall = sign()
        tower = np.zeros_like(wall); tower[..., 2] = 200; tower[::4] = (20, 60, 90)
        wrong = wall.copy(); wrong[:25] = tower[:25]
        res = of.fuse([{0: view(wrong, 0.95)}, {0: view(wall, 0.6)}, {0: view(sign(shift=1), 0.55)}], block=2)[0]
        self.assertFalse((res["owner"][:25] == 0).any())

    def test_a_texel_no_photo_saw_stays_transparent(self):
        alpha = np.zeros((10, 10)); alpha[:5] = 255
        res = of.fuse([{0: view(np.full((10, 10, 3), 90), 0.9, alpha)}], block=2)[0]
        self.assertTrue((res["alpha"][5:] == 0).all() and (res["alpha"][:5] == 255).all())


class Compare(unittest.TestCase):
    def test_a_ghosted_wall_scores_worse_than_one_photo_of_it(self):
        truth = sign()
        ghost = ((sign().astype(float) + sign(shift=3)) / 2).astype(np.uint8)
        seen = np.full(truth.shape[:2], 255, np.uint8)
        clean = of.compare({"rgb": truth, "alpha": seen}, {"rgb": truth, "alpha": seen})
        bad = of.compare({"rgb": ghost, "alpha": seen}, {"rgb": truth, "alpha": seen})
        self.assertGreater(clean["detail"], 0.99)
        self.assertLess(bad["detail"], clean["detail"] - 0.1)
        self.assertGreater(bad["error"], clean["error"])
        self.assertEqual(clean["texels"], truth.shape[0] * truth.shape[1])


if __name__ == "__main__":
    unittest.main()
