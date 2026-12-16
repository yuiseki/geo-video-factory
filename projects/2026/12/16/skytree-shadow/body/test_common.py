"""Checks of the body's shared furniture: run before the chapters are handed out (python3 -m unittest test_common)."""
import unittest

import common as C


class TestCommon(unittest.TestCase):
    def test_colours_are_distinct(self):
        cols = [C.WHITE, C.YELLOW, C.RED, C.SUN, C.SHADOW, C.PEN, C.CYAN, C.GREY]
        self.assertEqual(len(set(cols)), len(cols))

    def test_every_chapter_has_its_voice(self):
        total = 0
        for n in range(1, 11):
            ch = C.Chapter(n)
            self.assertGreater(ch.total, 30)
            self.assertEqual(len(ch.lines), len(ch.phrases))
            total += ch.total
        self.assertGreater(total, 600)          # the body is over 10 minutes

    def test_phrase_lookup(self):
        ch = C.Chapter(8)
        self.assertLess(ch.at(0), ch.at(0, "スカイツリ"))

    def test_places_the_script_names(self):
        for k in ["ときがわ町の尾根", "毛呂駅", "志木駅", "飛鳥山駅", "西ケ原駅", "田端駅", "台東区", "葛飾区", "松戸市", "市川市",
                  "北国分駅", "元山駅", "柏市", "我孫子市", "行方市の端", "十条駅のあたり", "矢切駅のあたり"]:
            self.assertIn(k, C.PLACES)

    def test_research_numbers(self):
        self.assertAlmostEqual(C.SUMMARY["winter"]["noon_len_634"], 1060, delta=1)
        self.assertAlmostEqual(C.PATH_AREA["shade_grid"]["1000"]["max_min_50pct"], 13.3, delta=0.1)

    def test_proof_tag_clear_of_subtitles(self):
        from PIL import Image, ImageDraw
        im = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        C.proof_tag(ImageDraw.Draw(im), 2)
        x0, y0, x1, y1 = im.getbbox()
        self.assertLess(y1, 200)
        self.assertGreater(x0, C.W / 2)

    def test_proof_tag_lines_do_not_overlap(self):
        from PIL import Image, ImageDraw
        import numpy as np
        im = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        C.proof_tag(ImageDraw.Draw(im), 1)
        a = np.asarray(im)[..., :3].astype(int)
        red = (a[..., 0] > 200) & (a[..., 1] < 80)                  # 理由 1/2 (and the pips)
        pale = (abs(a[..., 0] - 205) < 25) & (abs(a[..., 2] - 232) < 25) & (a[..., 1] > 180)   # the reason's name
        ry = np.nonzero(red[:, :C.W - 120].any(axis=1))[0]
        py = np.nonzero(pale.any(axis=1))[0]
        self.assertLess(ry.max(), py.min())

    def test_seen_shadow_reaches_about_10km_in_the_morning(self):
        K = C.kanto()
        bg, P, mpp = K.view(C.SKYTREE, 40)
        from PIL import Image, ImageDraw
        lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
        end = C.seen_shadow(ImageDraw.Draw(lay), P, 7 * 60 + 1)
        from math import cos, hypot, radians
        dx = (end[0] - C.SKYTREE[0]) * 111.32 * cos(radians(35.71)); dy = (end[1] - C.SKYTREE[1]) * 110.95
        self.assertAlmostEqual(hypot(dx, dy), 10.0, delta=0.4)


if __name__ == "__main__":
    unittest.main()
