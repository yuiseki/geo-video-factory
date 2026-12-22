"""サムネイル 6 案と公開枠の 3 枚を作り直して、大きさ、形式、縮小見本、色の決まりを確かめる。

    python3 -m unittest discover -s projects/2026/12/18/christmas-timezone/packaging -p test_thumbs.py
"""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbs  # noqa: E402


class TestThumbs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory(dir=Path.home() / ".cache")
        cls.root = Path(cls.tmp.name)
        thumbs.render(cls.root / "candidates", cls.root / "v5")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def check(self, path):
        self.assertLess(path.stat().st_size, 2000000)
        with Image.open(path) as im:
            self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))

    def test_six_candidates(self):
        images = sorted((self.root / "candidates").glob("*.jpg"))
        self.assertEqual([p.stem for p in images], [name for name, _ in thumbs.CASES])
        for p in images:
            self.check(p)
        with Image.open(self.root / "candidates/_small.png") as sheet:
            self.assertEqual(sheet.size, (1920, 720))

    def test_release_three(self):
        out = self.root / "v5"
        images = sorted(out.glob("*.jpg"))
        self.assertEqual([p.stem for p in images], ["1-archive", "2-observation", "3-mystery"])
        with Image.open(out / "preview.png") as sheet:
            self.assertEqual(sheet.size, (1152, 216))
            for i, p in enumerate(images):
                self.check(p)
                with Image.open(p) as im:
                    tile = sheet.crop((384 * i, 0, 384 * (i + 1), 216))
                    self.assertIsNone(ImageChops.difference(tile, im.resize(tile.size, Image.Resampling.LANCZOS)).getbbox())

    def test_no_mustard(self):
        """マスタード色 (HSV の色相 32〜52 度、彩度 35 % 以上、明度 40 % 以上) は 1.5 % 以下。"""
        for p in sorted((self.root / "candidates").glob("*.jpg")):
            a = np.asarray(Image.open(p).convert("RGB").resize((320, 180)), dtype=np.float32) / 255
            mx, mn = a.max(2), a.min(2)
            df = np.where(mx - mn > 1e-6, mx - mn, 1)
            r, g, b = a[..., 0], a[..., 1], a[..., 2]
            h = np.where(mx == r, (60 * (g - b) / df) % 360, np.where(mx == g, 60 * (b - r) / df + 120, 60 * (r - g) / df + 240))
            s = np.where(mx > 0, (mx - mn) / np.where(mx > 0, mx, 1), 0)
            mustard = (mx - mn > 1e-6) & (h >= 32) & (h <= 52) & (s >= 0.35) & (mx >= 0.40)
            self.assertLessEqual(mustard.mean() * 100, 1.5, p.name)

    def test_date_colours(self):
        """札の帯の色は、24 日が青、25 日が赤、26 日が緑。"""
        for day, want in [(24, (0, 85, 255)), (25, (217, 20, 30)), (26, (28, 138, 92))]:
            self.assertEqual(thumbs.page(day, 200).convert("RGB").getpixel((100, 40)), want)


if __name__ == "__main__":
    unittest.main()
