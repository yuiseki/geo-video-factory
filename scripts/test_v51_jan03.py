"""1月3日の v5.1 の 3 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import thumbnail_v51 as v51
from PIL import Image

CACHE = v51.ROOT / "tmp/.cache/loop-railways-render/layers.json"


@unittest.skipUnless(CACHE.exists(), "本編の下絵が必要")
class Jan03(unittest.TestCase):
    def test_render(self):
        import v51_jan03 as jan03
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            jan03.render(Path(folder))
            out = Path(folder) / jan03.SLUG / "thumbnails/v5.1"
            files = sorted(out.glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
                kept = v51.ROOT / "projects/_release" / jan03.SLUG / "thumbnails/v5.1" / f.name
                if kept.exists():
                    self.assertEqual(kept.read_bytes(), f.read_bytes(), f"{kept} が生成コードと違う")


if __name__ == "__main__":
    unittest.main()
