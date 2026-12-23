"""12月30日の v5.1 の 3 枚を描き直して検査する。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_dec30 as dec30
from PIL import Image


@unittest.skipUnless(
    all((dec30.v5.CACHE / n).exists() for n in ("joya_gsi_mesh.npz", "joya_jp_hi.json"))
    and dec30.v5.PHOTO.exists() and dec30.TOWER.exists(),
    "計算済みデータと写真が必要",
)
class Dec30(unittest.TestCase):
    def test_the_pale_hole_is_around_tokyo(self):
        view = dec30.v5.View((800, 668), 139.72, 35.74, 1.5)
        share = view.share(view.reach(), 2.2)

        def near(lat, lon):
            x, y = view.xy(lon, lat)
            return share[int(y), int(x)]

        self.assertLess(near(35.681, 139.70), 0.5)  # 新宿と渋谷のあいだ
        self.assertGreater(near(36.08, 140.11), 0.6)  # つくば

    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            dec30.render(Path(folder))
            files = sorted((Path(folder) / dec30.SLUG / "thumbnails/v5.1").glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))


if __name__ == "__main__":
    unittest.main()
