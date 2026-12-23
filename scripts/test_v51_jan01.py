"""1月1日の v5.1 の 3 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_jan01 as jan01
from PIL import Image, ImageChops

CACHE = jan01.sun.CACHE


@unittest.skipUnless(
    (CACHE / "mesh.npz").exists() and (CACHE / "photos/hatsuhi.jpg").exists(),
    "ローカルの人口、海岸線、写真が必要",
)
class Jan01(unittest.TestCase):
    def test_band_matches_chapter_4(self):
        people = jan01.sun.mesh()["pop"][jan01.minute_mask()].sum()
        self.assertAlmostEqual(float(people) / 1e4, 1620, delta=5)

    def test_line_has_not_reached_the_mainland(self):
        west, cape = 6 * 60 + 46, float(jan01.sun.sunrise(*jan01.NOSAPPU))
        self.assertLess(jan01.APPROACH, west)
        self.assertGreater(cape, west)  # 東の岬は負ける

    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            jan01.render(Path(folder))
            out = Path(folder) / jan01.SLUG / "thumbnails/v5.1"
            files = sorted(out.glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            with Image.open(out / "preview.png") as sheet:
                self.assertEqual(sheet.size, (1152, 216))
                for i, f in enumerate(files):
                    self.assertLess(f.stat().st_size, 2_000_000)
                    with Image.open(f) as im:
                        self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
                        tile = sheet.crop((384 * i, 0, 384 * (i + 1), 216))
                        small = im.resize(tile.size, Image.Resampling.LANCZOS)
                        self.assertIsNone(ImageChops.difference(tile, small).getbbox())


if __name__ == "__main__":
    unittest.main()
