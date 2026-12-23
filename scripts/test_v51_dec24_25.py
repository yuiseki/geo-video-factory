"""12月24日と 25日の v5.1 を描き直して検査する。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_dec24_25 as v
from PIL import Image


class Release(unittest.TestCase):
    def check(self, slug):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            v.render(Path(folder), (slug,))
            files = sorted((Path(folder) / slug / "thumbnails/v5.1").glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))

    @unittest.skipUnless((v.v51.ROOT / "tmp/.cache/santa-route/route.csv").exists(), "ローカルの道のデータが必要")
    def test_santa(self):
        self.check(v.SANTA)

    def test_dates(self):
        self.check(v.DATES)

    def test_25th_is_pure_red(self):
        colours = {c for _, c in v.page(25, 250).getcolors(1 << 24)}
        self.assertIn((255, 0, 0, 255), colours)


if __name__ == "__main__":
    unittest.main()
