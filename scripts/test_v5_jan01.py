"""1月1日の3枚を再生成して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
import v5_jan01 as v5

READY = (v5.sun.CACHE / "mesh.npz").exists() and (
    v5.sun.CACHE / "photos/hatsuhi.jpg"
).exists()


@unittest.skipUnless(READY, "ローカルの人口、海岸線、写真が必要")
class TestRelease(unittest.TestCase):
    def test_minute_matches_chapter_4(self):
        people = v5.sun.mesh()["pop"][v5.minute_mask()].sum()
        self.assertAlmostEqual(float(people) / 1e4, 1620, delta=5)

    def test_cape_loses_to_a_western_coast(self):
        cape = float(v5.sun.sunrise(*v5.NOSAPPU))
        west = float(v5.sun.sunrise(35.7078, 140.8689))
        self.assertAlmostEqual(cape - west, 3, delta=0.3)

    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            root = Path(folder)
            v5.render(root)
            out = root / "2027-01-01-first-sunrise/thumbnails/v5"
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


if __name__ == "__main__":
    unittest.main()
