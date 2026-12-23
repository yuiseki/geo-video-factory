"""12月31日の v5.1 の 3 枚を描き直して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import v51_dec31 as dec31
from PIL import Image

SOURCES = [
    dec31.v5.CACHE / "prefectures_japan.geojson",
    dec31.v5.CACHE / "gsi/gsi_japan_hill_z6.png",
    dec31.HILL,
    dec31.v5.PHOTOS / "inari_torii.jpg",
    dec31.v5.PHOTOS / "iwashimizu.jpg",
]


class Dec31(unittest.TestCase):
    def test_labelled_neighbours_differ(self):
        """「隣は別の神様？」で名前を出す岐阜と長野は、1 位の系統が違う。"""
        top = dec31.v5.top_lineage()
        self.assertEqual(len(top), 47)
        self.assertNotEqual(top[dec31.GIFU], top[dec31.NAGANO])

    @unittest.skipUnless(all(p.exists() for p in SOURCES), "ローカルの素材が必要")
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            dec31.render(Path(folder))
            out = Path(folder) / dec31.SLUG / "thumbnails/v5.1"
            files = sorted(out.glob("*.jpg"))
            self.assertEqual([f.stem for f in files], ["1-archive", "2-observation", "3-mystery"])
            for f in files:
                self.assertLess(f.stat().st_size, 2_000_000)
                with Image.open(f) as im:
                    self.assertEqual((im.size, im.mode, im.format), ((1280, 720), "RGB", "JPEG"))
            with Image.open(out / "preview.png") as sheet:
                self.assertEqual(sheet.size, (1152, 216))


if __name__ == "__main__":
    unittest.main()
