"""公開用の試作3枚と比較用の縮小見本を確認する。"""

import unittest
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
TARGET = (
    HERE.parents[4] / "_release/2026-12/2026-12-19-shibuya-complex-valley/thumbnails/v5"
)


@unittest.skipUnless(TARGET.is_dir(), "ローカルで v5.py を実行後に検品")
class V5Test(unittest.TestCase):
    def test_candidates(self):
        names = ["1-archive.jpg", "2-observation.jpg", "3-mystery.jpg"]
        self.assertEqual(sorted(p.name for p in TARGET.glob("*.jpg")), names)
        with Image.open(HERE / "out/v5.png") as sheet:
            self.assertEqual(sheet.size, (1152, 216))
            for i, name in enumerate(names):
                path = TARGET / name
                self.assertLess(path.stat().st_size, 2_000_000)
                with Image.open(path) as im:
                    self.assertEqual(
                        (im.format, im.size, im.mode), ("JPEG", (1280, 720), "RGB")
                    )
                    small = im.resize((384, 216), Image.Resampling.LANCZOS)
                    tile = sheet.crop((384 * i, 0, 384 * (i + 1), 216))
                    self.assertIsNone(ImageChops.difference(tile, small).getbbox())
