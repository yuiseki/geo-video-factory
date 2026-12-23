"""12月31日の3枚を再生成して検査する。"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
import v5_dec31 as v5

SOURCES = [
    v5.VIEW_EPISODE / "packaging/out/chubu/frames/00000.jpg",
    v5.CACHE / "prefectures_japan.geojson",
    v5.CACHE / "gsi/gsi_japan_hill_z6.png",
    v5.PHOTOS / "inari_torii.jpg",
    v5.PHOTOS / "iwashimizu.jpg",
]


class TestRelease(unittest.TestCase):
    def test_labelled_prefectures_differ(self):
        """「県境で神様が変わる」の字を置く4県は、1位の系統がすべて違う。"""
        top = v5.top_lineage()
        self.assertEqual(len(top), 47)
        # 福井、岐阜、長野、群馬
        self.assertEqual(len({top[code] for code in (18, 21, 20, 10)}), 4)

    @unittest.skipUnless(
        all(p.exists() for p in SOURCES), "ローカルのレンダーと素材が必要"
    )
    def test_render(self):
        with TemporaryDirectory(dir=Path.home() / ".cache") as folder:
            root = Path(folder)
            v5.render(root)
            out = root / "2026-12-31-shrine-names/thumbnails/v5"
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
