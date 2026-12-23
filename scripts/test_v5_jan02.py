"""1月2日の3枚を再生成して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
import v5_jan02 as v5


class TestRelease(unittest.TestCase):
    @unittest.skipUnless(
        (v5.FLYOVER / "climb.mp4").exists()
        and (v5.FLYOVER / "wall.mp4").exists()
        and (v5.ROOT / "tmp/.cache/hakone-ekiden-terrain/profile.parquet").exists(),
        "ローカルのレンダーが必要",
    )
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            root = Path(folder)
            v5.render(root)
            out = root / "2027-01-02-hakone-ekiden-terrain/thumbnails/v5"
            images = sorted(out.glob("*.jpg"))
            self.assertEqual(
                [p.stem for p in images],
                ["1-archive", "2-observation", "3-mystery"],
            )
            with Image.open(out / "preview.png") as sheet:
                self.assertEqual(sheet.size, (1152, 216))
                for i, p in enumerate(images):
                    self.assertLess(p.stat().st_size, 2000000)
                    with Image.open(p) as image:
                        self.assertEqual(
                            (image.size, image.mode, image.format),
                            ((1280, 720), "RGB", "JPEG"),
                        )
                        tile = sheet.crop((384 * i, 0, 384 * (i + 1), 216))
                        self.assertIsNone(
                            ImageChops.difference(
                                tile,
                                image.resize(tile.size, Image.Resampling.LANCZOS),
                            ).getbbox()
                        )
