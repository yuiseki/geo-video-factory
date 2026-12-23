"""12月26〜29日の12枚を再生成して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
import v5_dec26_29 as v5

CACHE = v5.ROOT / "tmp/.cache"
NEEDS = {
    "farthest": "farthest-from-station/body.npz",
    "shinkansen": "shinkansen-detours/base-tokai.png",
    "straightest": "straightest-road-render/layers.json",
    "joetsu": "joetsu-loop/yubiso.npz",
}


class TestRelease(unittest.TestCase):
    def check(self, key):
        if not (CACHE / NEEDS[key]).exists():
            self.skipTest("手元の計算済みデータが必要")
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            v5.render(Path(folder), [key])
            out = Path(folder) / v5.SLUGS[key] / "thumbnails/v5"
            images = sorted(out.glob("*.jpg"))
            self.assertEqual([p.stem for p in images], ["1-archive", "2-observation", "3-mystery"])
            with Image.open(out / "preview.png") as sheet:
                self.assertEqual(sheet.size, (1152, 216))
                for i, p in enumerate(images):
                    self.assertLess(p.stat().st_size, 2000000)
                    with Image.open(p) as image:
                        self.assertEqual((image.size, image.mode, image.format), ((1280, 720), "RGB", "JPEG"))
                        tile = sheet.crop((384 * i, 0, 384 * (i + 1), 216))
                        small = image.resize(tile.size, Image.Resampling.LANCZOS)
                        self.assertIsNone(ImageChops.difference(tile, small).getbbox())

    def test_farthest(self):
        self.check("farthest")

    def test_shinkansen(self):
        self.check("shinkansen")

    def test_straightest(self):
        self.check("straightest")

    def test_joetsu(self):
        self.check("joetsu")


if __name__ == "__main__":
    unittest.main()
