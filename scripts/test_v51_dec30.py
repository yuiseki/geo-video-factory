"""12月30日の v5.1 の 3 枚を描き直して検査する。"""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import v51_dec30 as dec30
from PIL import Image, ImageDraw, ImageFont


def ink(size, draw):
    """描いた記号を墨の枠で切り、40 px 四方の 0〜1 の濃さにする。"""
    im = Image.new("L", (size, size))
    draw(ImageDraw.Draw(im))
    return np.asarray(im.crop(im.getbbox()).resize((40, 40)), float) / 255


class MapSymbol(unittest.TestCase):
    def test_the_symbol_is_the_left_facing_manji(self):
        mark = ink(300, lambda d: dec30.manji(d, 150, 150, 200, 255))
        font = ImageFont.truetype(dec30.v5.SANS, 200)
        for char, same in (("\u534d", True), ("\u5350", False)):
            glyph = ink(300, lambda d: d.text((150, 150), char, 255, font, anchor="mm"))
            mirrored = np.abs(mark - glyph[:, ::-1]).mean()
            self.assertEqual(np.abs(mark - glyph).mean() < mirrored, same, char)
        self.assertGreater(mark[2, 10], 0.9)  # 上の腕は左へ
        self.assertLess(mark[2, 28], 0.1)


@unittest.skipUnless(
    all((dec30.v5.CACHE / n).exists() for n in ("joya_gsi_mesh.npz", "joya_jp_hi.json"))
    and dec30.v5.PHOTO.exists(),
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

    def test_symbols_stand_on_real_temples_and_clear_the_headline(self):
        picked = dec30.thin(dec30.TOKYO, dec30.MARK, dec30.CELL)
        data = dec30.v5.data("joya_gsi_temples.npz")
        real = set(zip(data["lon"].tolist(), data["lat"].tolist()))
        self.assertGreater(len(picked), 10)
        self.assertTrue(all((lon, lat) in real for lon, lat in picked.tolist()))
        x, y = (a / dec30.v5.SCALE for a in dec30.TOKYO.xy(picked[:, 0], picked[:, 1]))
        half = dec30.MARK / 2
        for x0, y0, x1, y1 in dec30.KEEP_CLEAR:
            self.assertFalse(((x + half > x0) & (x - half < x1) & (y + half > y0) & (y - half < y1)).any())
        gap = np.maximum(np.abs(x[:, None] - x), np.abs(y[:, None] - y)) + np.eye(len(x)) * 9999
        self.assertGreater(gap.min(), dec30.MARK)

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
