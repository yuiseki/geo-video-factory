"""1月2日の v5.1 の 3 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

import v51_jan02 as jan02
from PIL import Image, ImageChops

NEEDS = [
    jan02.v5.FLYOVER / "climb.mp4",
    jan02.v5.FLYOVER / "wall.mp4",
    jan02.v51.ROOT / "tmp/.cache/hakone-ekiden-terrain/profile.parquet",
]


@unittest.skipUnless(all(p.exists() for p in NEEDS), "ローカルの 3D の画と断面が必要")
class Jan02(unittest.TestCase):
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            jan02.render(Path(folder))
            out = Path(folder) / jan02.SLUG / "thumbnails/v5.1"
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

    def test_archive_headline_is_a_whole_question(self):
        with mock.patch.object(jan02.v51, "paper") as paper:
            jan02.archive()
        self.assertEqual(paper.call_args.args[:2], ("箱根駅伝", "なぜ壁？"))

    def test_mystery_seal_sits_on_a_light_ground(self):
        # 印 (中心 (95, 630)、幅 125) のすぐ外側が、緑の山のままだと読めない。
        im = jan02.mystery().convert("L")
        for xy in ((95, 548), (180, 630), (15, 630)):
            self.assertGreater(im.getpixel(xy), 170, xy)


if __name__ == "__main__":
    unittest.main()
