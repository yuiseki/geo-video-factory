"""1月3日の v6 の 3 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v6_jan03 as v6
from PIL import Image

CACHE = v6.v51.ROOT / "tmp/.cache/towns-growth-render/data.json"


@unittest.skipUnless(CACHE.exists(), "計算済みのデータが必要")
class Jan03(unittest.TestCase):
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            v6.render(Path(folder))
            files = sorted((Path(folder) / v6.SLUG / "thumbnails/v6").glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-fields", "2-village", "3-dots"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
                kept = v6.v51.ROOT / "projects/_release" / v6.SLUG / "thumbnails/v6" / f.name
                if kept.exists():
                    self.assertEqual(kept.read_bytes(), f.read_bytes(), f"{kept} が生成コードと違う")


if __name__ == "__main__":
    unittest.main()
