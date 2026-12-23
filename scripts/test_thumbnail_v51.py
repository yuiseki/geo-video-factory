"""v5.1 の決まり (大きな見出し、2 行まで、小さい字なし) を部品が守らせるか確かめる。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import thumbnail_v51 as v51
from PIL import Image, ImageChops, ImageColor

BLUE = Image.new("RGB", v51.SIZE, "#336699")


class ThumbnailV51(unittest.TestCase):
    def test_short_headlines_are_large(self):
        self.assertGreaterEqual(v51.fit("遠回り？", 860, 220), 200)
        self.assertGreaterEqual(v51.fit("名古屋は東？西？", 1200, 170), v51.MIN_HEADLINE)

    def test_long_headlines_are_refused(self):
        with self.assertRaisesRegex(ValueError, "短く"):
            v51.fit("国道12号より長い直線が", 860, 220)
        with self.assertRaisesRegex(ValueError, "4 文字"):
            v51.paper("日本で一番", "駅が遠い", BLUE)

    def test_three_lines_and_small_labels_are_refused(self):
        with self.assertRaisesRegex(ValueError, "2 行"):
            v51.observe(BLUE, "東京の", "駅まで", "何km？")
        with self.assertRaisesRegex(ValueError, "72"):
            v51.label(BLUE.copy(), 640, 600, "名古屋", size=40)

    def test_observe_keeps_the_subject_on_the_right(self):
        im = v51.observe(BLUE, "線路が", "1周？")
        right = im.crop((980, 0, 1280, 720))
        self.assertIsNone(ImageChops.difference(right, BLUE.crop((980, 0, 1280, 720))).getbbox())

    def test_emphasis_is_vivid(self):
        def has(im, colour):
            return any(c == ImageColor.getrgb(colour) for _, c in im.getcolors(1 << 24))

        self.assertTrue(has(v51.observe(BLUE, "線路が", "1周？"), "#ffe600"))
        self.assertTrue(has(v51.paper("新幹線は", "なぜ回る", BLUE), "#e60000"))
        self.assertTrue(has(v51.ask(BLUE, ("駅ゼロ？", v51.RED)), "#e60000"))

    def test_all_three_can_be_saved(self):
        images = (v51.paper("新幹線は", "なぜ回る", BLUE), v51.observe(BLUE, "線路が", "1周？"),
                  v51.ask(BLUE, ("東京に", v51.INK), ("駅ゼロ？", v51.RED)))
        self.assertEqual({i.size for i in images}, {v51.SIZE})
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            v51.save_set(Path(folder), images)
            self.assertEqual(len(list(Path(folder).glob("*.jpg"))), 3)

    def test_skill_names_the_module(self):
        skill = v51.ROOT / ".agents/skills/geo-video-thumbnail"
        self.assertIn("v5.1", (skill / "SKILL.md").read_text())
        self.assertIn("scripts/thumbnail_v51.py", (skill / "references/thumbnail-design.md").read_text())


if __name__ == "__main__":
    unittest.main()
