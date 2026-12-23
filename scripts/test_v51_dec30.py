"""12月30日の v5.1 の 3 枚を描き直して検査する。"""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import v51_dec30 as dec30
from PIL import Image


class Circle(unittest.TestCase):
    def test_the_circle_is_as_wide_as_its_radius_on_the_ground(self):
        rim = dec30.circle(dec30.RADIUS)
        width = np.ptp(rim[:, 0])
        # カメラから 2,520 m 先の 536 m。幅 36 mm、焦点 50 mm のレンズで 1280 px に写す。
        self.assertAlmostEqual(width, 2 * dec30.RADIUS / dec30.CAMERA[2] * 50 / 36 * 1280, delta=4)
        self.assertTrue(0.27 < width / 1280 < 0.33)

    def test_the_circle_clears_the_headline_the_edge_and_the_clock(self):
        x, y = dec30.circle(dec30.RADIUS).T
        half = dec30.RIM_WIDTH / 2
        self.assertGreater(dec30.RIM_WIDTH, 17)
        self.assertLess(x.max() + half, 1270)
        self.assertLess(y.max() + half, 625)
        self.assertGreater(x.min() - half, 840)


@unittest.skipUnless(
    all((dec30.v5.CACHE / n).exists() for n in ("joya_gsi_mesh.npz", "joya_jp_hi.json"))
    and dec30.v5.PHOTO.exists()
    and dec30.CITY.exists(),
    "計算済みデータと写真が必要",
)
class Dec30(unittest.TestCase):
    def test_the_pale_hole_is_around_tokyo(self):
        view = dec30.v5.View((800, 668), 139.72, 35.74, 1.5)
        share = view.share(view.reach(), 2.2)

        def near(lat, lon):
            x, y = view.xy(lon, lat)
            return share[int(y), int(x)]

        self.assertLess(near(35.681, 139.70), 0.5)  # 新宿と渋谷のあいだ
        self.assertGreater(near(36.08, 140.11), 0.6)  # つくば

    def test_the_radius_and_the_map_use_the_computed_reach(self):
        reach = json.loads((dec30.v5.CACHE / "joya_stats.json").read_text(encoding="utf-8"))["reach_m"]
        self.assertEqual(dec30.RADIUS, round(reach["out95"][3]))
        # 届くマスのうち寺から最も遠いのは、田舎で 90 dB の距離まで。古い計算の地図ではない。
        mesh = dec30.v5.data("joya_gsi_mesh.npz")
        self.assertAlmostEqual(mesh["dist"][mesh["ok_out"]].max(), reach["out90"][0], delta=5)

    def test_the_centre_is_a_temple_among_dense_buildings(self):
        temples = dec30.v5.data("joya_gsi_temples.npz")
        east, north = (temples["lon"] - dec30.TEMPLE[0]) * 90400, (temples["lat"] - dec30.TEMPLE[1]) * 111000
        self.assertLess(np.hypot(east, north).min(), 2)
        mesh = dec30.v5.data("joya_gsi_mesh.npz")
        east, north = (mesh["lon"] - dec30.TEMPLE[0]) * 90400, (mesh["lat"] - dec30.TEMPLE[1]) * 111000
        self.assertGreaterEqual(mesh["pop"][np.hypot(east, north) < 330].min() / 0.0625, 10000)

    def test_the_drawn_ground_matches_the_circle(self):
        """Blender が描いた地面の位置と、円の投影が同じ縮尺である。"""
        with np.load(dec30.CITY) as city:
            pos, hit = city["pos"], city["hit"]
        rows, cols = np.nonzero(hit == 2)
        pick = np.random.default_rng(0).integers(0, len(rows), 4000)
        rows, cols = rows[pick], cols[pick]
        ground = pos[rows, cols]
        near = np.hypot(ground[:, 0], ground[:, 1]) < 800
        x, y = dec30.project(ground[near]).T
        off = np.hypot(x - (cols[near] + 0.5) / 2, y - (rows[near] + 0.5) / 2)
        self.assertGreater(near.sum(), 200)
        self.assertLess(np.median(off), 0.5)

    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            dec30.render(Path(folder))
            files = sorted((Path(folder) / dec30.SLUG / "thumbnails/v5.1").glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))


if __name__ == "__main__":
    unittest.main()
