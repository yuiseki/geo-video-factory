"""12月30日の3枚を再生成して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
import v5_dec30 as v5


class TestRelease(unittest.TestCase):
    @unittest.skipUnless(
        (v5.CACHE / "joya_gsi_mesh.npz").exists() and v5.PHOTO.exists(),
        "計算済みデータと写真が必要",
    )
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            root = Path(folder)
            v5.render(root)
            out = root / "2026-12-30-joya-no-kane/thumbnails/v5"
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
