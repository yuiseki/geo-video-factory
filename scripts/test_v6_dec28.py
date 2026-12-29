"""12月28日の v6 の 4 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v6_dec28 as v6
from PIL import Image

CACHE = v6.v51.ROOT / "tmp/.cache/farthest-from-station"


@unittest.skipUnless(v6.ISLAND.exists() and CACHE.is_dir(), "計算済みのデータが必要")
class Dec28(unittest.TestCase):
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            v6.render(Path(folder))
            out = Path(folder) / v6.SLUGS["farthest"] / "thumbnails/v6"
            files = sorted(out.glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-island", "2-hole", "3-far", "4-big-city"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
                kept = v6.v51.ROOT / "projects/_release" / v6.SLUGS["farthest"] / "thumbnails/v6" / f.name
                if kept.exists():
                    self.assertEqual(kept.read_bytes(), f.read_bytes(), f"{kept} が生成コードと違う")

    def test_colour_rule(self):
        with self.assertRaises(ValueError):
            v6.words(Image.new("RGB", (1280, 720)), ("駅", "#ffd200", 200))


if __name__ == "__main__":
    unittest.main()
