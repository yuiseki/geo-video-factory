"""12月23日の v5.1 の 3 枚を描き直して検査する。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_dec23 as dec23
from PIL import Image


@unittest.skipUnless((dec23.xmas.weather.CACHE / "station_year.csv").exists(), "ローカルの気象データが必要")
class Dec23(unittest.TestCase):
    def test_snow_cover_matches_the_story(self):
        points = dec23.snow_cover()

        def near(lat, lon):
            return min(points, key=lambda p: (p[0] - lat) ** 2 + (p[1] - lon) ** 2)[2]

        self.assertEqual(near(43.06, 141.33), 1)  # 札幌は毎年
        self.assertEqual(near(35.69, 139.75), 0)  # 東京は 1991〜2020 年に 0 回

    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            dec23.render(Path(folder))
            files = sorted((Path(folder) / dec23.SLUG / "thumbnails/v5.1").glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))


if __name__ == "__main__":
    unittest.main()
