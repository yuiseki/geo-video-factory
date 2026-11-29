"""plateau_inf.building_fuse: a building's observations (one cut-out per photo) fused into one texture per face."""
import io
import os
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image

from plateau_inf import building_fuse as bf
from plateau_inf import cutout
from plateau_inf import store as st

CC0 = {"license": "CC0 1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/"}


def view(colour, quality, shape=(4, 6), seen=None):
    rgb = np.zeros(shape + (3,), np.uint8); rgb[:] = colour
    alpha = np.full(shape, 255, np.uint8) if seen is None else np.where(seen, 255, 0).astype(np.uint8)
    return {"rgb": rgb, "alpha": alpha, "quality": np.full(shape, quality, float)}


class FuseTest(unittest.TestCase):
    def test_the_median_of_the_best_views_drops_an_outlier(self):
        views = [{0: view((200, 0, 0), 0.9)}, {0: view((210, 0, 0), 0.8)}, {0: view((0, 0, 255), 0.85)},
                 {0: view((205, 0, 0), 0.7)}]
        out = bf.fuse(views, top=3)
        self.assertEqual(out[0]["rgb"][0, 0].tolist(), [200, 0, 0])   # median of the three best: 200, 0->?, 210
        self.assertTrue((out[0]["alpha"] == 255).all())

    def test_only_views_that_saw_a_texel_count(self):
        seen = np.zeros((4, 6), bool); seen[:, :3] = True
        views = [{0: view((10, 10, 10), 0.9, seen=seen)}, {0: view((100, 100, 100), 0.1)}]
        out = bf.fuse(views, top=1)
        self.assertEqual(out[0]["rgb"][0, 0].tolist(), [10, 10, 10])
        self.assertEqual(out[0]["rgb"][0, 5].tolist(), [100, 100, 100])

    def test_unseen_texels_stay_transparent(self):
        none = np.zeros((4, 6), bool)
        out = bf.fuse([{0: view((10, 10, 10), 0.9, seen=none)}, {1: view((1, 2, 3), 0.5)}])
        self.assertNotIn(0, out)
        self.assertEqual(sorted(out), [1])

    def test_quality_is_the_best_view_quality(self):
        out = bf.fuse([{0: view((1, 1, 1), 0.3)}, {0: view((1, 1, 1), 0.6)}])
        self.assertAlmostEqual(float(out[0]["quality"].max()), 0.6, places=2)


class StoreRoundTripTest(unittest.TestCase):
    def test_observations_read_back_and_publish(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"GEO_VIDEO_CACHE": tmp}):
            b = st.Store().building("bldg_x")
            res = {0: {**view((50, 60, 70), 0.5), "weight": np.ones((4, 6))}}
            oid = b.add_observation("p:1", {**CC0, "layer": "day", "pose": "a", "taken": "2026-11-29T14:00:00"},
                                    cutout.observation_files(res))
            obs = bf.read_observation(b.observations()[0]["dir"])
            self.assertEqual(obs[0]["rgb"][0, 0].tolist(), [50, 60, 70])
            self.assertAlmostEqual(float(obs[0]["quality"][0, 0]), 0.5, places=2)
            rev = bf.publish(b, "day", params={"top": 3})
            files = sorted(p.name for p in b.current("day").iterdir())
            self.assertIn("face_0.png", files)
            self.assertIn("manifest.json", files)
            self.assertEqual(b.revisions("day")[0]["observations"], [oid])
            self.assertEqual(bf.publish(b, "day", params={"top": 3}), rev)


if __name__ == "__main__":
    unittest.main()
