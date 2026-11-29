"""plateau_inf.inf_building: placed photos -> one building's observations in the store -> a published revision."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

from plateau_inf import inf_building as ib
from plateau_inf import store as st

CC0 = {"license": "CC0 1.0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/"}


def box(x0, y0, x1, y1, h):
    p = np.array([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0],
                  [x0, y0, h], [x1, y0, h], [x1, y1, h], [x0, y1, h]], float)
    tris = []
    for a, b, c, d in [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]:
        tris += [[p[a], p[b], p[c]], [p[a], p[c], p[d]]]
    return np.array(tris)


def camera(eye, target, photo, w=200, h=150, f=150.0):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    return {"photo": str(photo), "eye": eye.tolist(), "Rw": [right.tolist(), np.cross(fwd, right).tolist(), fwd.tolist()],
            "params": [f, f, w / 2, h / 2], "width": w, "height": h}


class InfBuildingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        p = mock.patch.dict(os.environ, {"GEO_VIDEO_CACHE": self.tmp.name}); p.start(); self.addCleanup(p.stop)
        d = Path(self.tmp.name)
        self.target = box(-5, 20, 5, 30, 12)
        self.scene = np.concatenate([self.target, box(30, 30, 40, 40, 5)])
        self.cams, self.meta = {}, {}
        for i, (x, colour) in enumerate([(-2, (200, 0, 0)), (2, (210, 0, 0)), (40, (0, 0, 200))]):
            img = d / f"p{i}.png"; Image.new("RGB", (200, 150), colour).save(img)
            look = [0, 20, 6] if x != 40 else [80, 0, 2]            # the third looks away from the target
            self.cams[f"k{i}"] = camera([x, 0, 1.6], look, img)
            self.meta[f"k{i}"] = {**CC0, "taken": f"2026-11-29T14:0{i}:00", "photo_ref": f"test:{i}"}

    def test_photos_that_see_the_building_become_observations_and_a_revision(self):
        b = st.Store().building("bldg_t")
        report = ib.build(b, self.target, self.scene, self.cams, self.meta, layer="day", pose_id="p1", texel=0.25)
        self.assertEqual(sorted(report["observed"]), ["k0", "k1"])
        self.assertEqual(report["skipped"]["k2"], "does not see the building")
        self.assertEqual(len(b.observations("day")), 2)
        cur = b.current("day")
        self.assertTrue((cur / "model.obj").exists() and (cur / "atlas.png").exists())
        atlas = np.asarray(Image.open(cur / "atlas.png").convert("RGB"))
        self.assertTrue(((atlas[..., 0] > 190) & (atlas[..., 2] < 20)).any())
        self.assertEqual(b.base()["faces"][0]["shape"], list(report["faces"][0]))

    def test_a_photo_that_may_not_be_painted_is_skipped_not_kept(self):
        self.meta["k1"] = {**self.meta["k1"], "license": "CC BY 4.0", "license_url": ""}
        b = st.Store().building("bldg_t")
        report = ib.build(b, self.target, self.scene, self.cams, self.meta, layer="day", pose_id="p1", texel=0.25)
        self.assertIn("CC BY", report["skipped"]["k1"])
        self.assertEqual(len(b.observations("day")), 1)

    def test_a_building_mask_of_nothing_keeps_the_photo_out(self):
        masks = Path(self.tmp.name) / "masks"; masks.mkdir()
        Image.new("L", (200, 150), 0).save(masks / "k0.png")
        b = st.Store().building("bldg_t")
        report = ib.build(b, self.target, self.scene, self.cams, self.meta, layer="day", pose_id="p1", texel=0.25,
                          masks_dir=masks)
        self.assertEqual(report["skipped"]["k0"], "nothing left after the masks")
        self.assertEqual(sorted(report["observed"]), ["k1"])


if __name__ == "__main__":
    unittest.main()
