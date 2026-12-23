"""12月26〜29日の v5.1 の 12 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_dec26_29 as dec
from PIL import Image

RELEASE = dec.v51.ROOT / "projects/_release/2026-12"
CACHES = ("farthest-from-station", "shinkansen-detours", "straightest-road-render", "joetsu-loop")


@unittest.skipUnless(all((dec.v51.ROOT / "tmp/.cache" / c).is_dir() for c in CACHES), "計算済みのデータが必要")
class Dec26To29(unittest.TestCase):
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            dec.render(Path(folder))
            for slug in dec.SLUGS.values():
                out = Path(folder) / slug / "thumbnails/v5.1"
                files = sorted(out.glob("*.jpg"))
                self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
                for f in files:
                    self.assertLess(f.stat().st_size, 2_000_000)
                    with Image.open(f) as im:
                        self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
                    kept = RELEASE / slug / "thumbnails/v5.1" / f.name
                    if kept.exists():
                        self.assertEqual(kept.read_bytes(), f.read_bytes(), f"{kept} が生成コードと違う")
                with Image.open(out / "preview.png") as im:
                    self.assertEqual(im.size, (1152, 216))


if __name__ == "__main__":
    unittest.main()
