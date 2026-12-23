"""12月31日 神社の回の v5.1 サムネイル 3 案。日本一の候補、自分の県、隣の県を問う。

3 枚目の陰影は、地理院タイル (陰影起伏図) を最初の 1 回だけ取り、tmp/.cache に置く。
"""

import json
import math
import urllib.error
import urllib.request

import numpy as np
import thumbnail_v51 as v51
import v5_dec31 as v5
from PIL import Image, ImageDraw

SLUG = "2027-01-01-shrine-names"
HILL = v5.CACHE / "gsi/gsi_chubu_hill_z8.png"
Z, X0, Y0, NX, NY = 8, 223, 98, 6, 5  # 東経 133.6〜142.0 度、北緯 33.1〜38.8 度
GIFU, NAGANO = 21, 20


def hillshade():
    if not HILL.exists():
        sheet = Image.new("L", (NX * 256, NY * 256), 255)
        for i in range(NX):
            for j in range(NY):
                url = f"https://cyberjapandata.gsi.go.jp/xyz/hillshademap/{Z}/{X0 + i}/{Y0 + j}.png"
                try:
                    with urllib.request.urlopen(url, timeout=30) as r:
                        sheet.paste(Image.open(r).convert("L"), (i * 256, j * 256))
                except urllib.error.HTTPError as e:
                    if e.code != 404:  # 海だけのタイルは無い。白のままにする
                        raise
        if sheet.getextrema()[0] == 255:
            raise RuntimeError("陰影起伏図のタイルが 1 枚も取れなかった")
        sheet.save(HILL)
    return Image.open(HILL)


def archive():
    card = Image.new("RGB", (800, 668), v51.INK)
    pictures = [
        ("稲荷", "inari_torii.jpg", (0.12, 0.10, 0.95, 0.80), 0),
        ("八幡", "iwashimizu.jpg", (0.17, 0.05, 0.93, 0.72), 338),
    ]
    for word, name, crop, y in pictures:
        card.paste(v5.photo(name, crop, (800, 330)), (0, y))
        ImageDraw.Draw(card).rectangle((0, y, 236, y + 122), fill=v51.INK)
        v51.label(card, 118, y + 58, word, 100)
    return v51.paper("多い神社", "どっち？", card, seal=(1090, 446))


def observation():
    c = v5.body_common()
    japan = c.Map(lon0=110.6, lat1=45.9, k=66, inset=(1715, 480, 2.4))
    colors = {code: c.FILL[k] for code, k in v5.top_lineage().items()}
    chart = japan.paint(colors).resize(v51.SIZE, v51.LANCZOS)
    im = v51.observe(chart, "あなたの県", "何の神様？")
    # 九州と山陰の色が暗幕で沈まないように、見出しより下の陸だけ元の明るさに戻す。
    land = np.asarray(Image.fromarray((japan.land[..., 0] * 255).astype("uint8")).resize(v51.SIZE, v51.LANCZOS)).copy()
    land[:435, :900] = 0
    im.paste(chart, (0, 0), Image.fromarray(land))
    return im


def neighbours():
    c = v5.body_common()
    top = v5.top_lineage()
    left, up, zoom, ss = 134.5, 37.83, 1.16, 2

    def tile_px(lon, lat):
        n = 256 * 2**Z
        s = math.asinh(math.tan(math.radians(lat)))
        return (lon + 180) / 360 * n - X0 * 256, (1 - s / math.pi) / 2 * n - Y0 * 256

    ox, oy = tile_px(left, up)
    w, h = v51.SIZE
    hill = hillshade().crop((ox, oy, ox + w / zoom, oy + h / zoom)).resize(v51.SIZE, v51.LANCZOS)
    pid = Image.new("L", (w * ss, h * ss))
    thin, bold = Image.new("L", pid.size), Image.new("L", pid.size)
    drawn = [(pid, None), (thin, 7), (bold, 18)]
    source = json.loads((v5.CACHE / "prefectures_japan.geojson").read_text())
    for f in source["features"]:
        code, g = int(f["properties"]["pref_code"]), f["geometry"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            pts = [((x - ox) * zoom * ss, (y - oy) * zoom * ss) for x, y in (tile_px(*p[:2]) for p in poly[0])]
            for layer, width in drawn:
                d = ImageDraw.Draw(layer)
                if width is None:
                    d.polygon(pts, fill=code)
                elif layer is thin or code in (GIFU, NAGANO):
                    d.line([*pts, pts[0]], fill=255, width=width * ss, joint="curve")
    codes = np.asarray(pid.resize(v51.SIZE, Image.Resampling.NEAREST))
    # 岐阜と長野だけ本編の系統の色を濃く、ほかの県は同じ色を淡く塗る。
    lut = np.zeros((256, 3), np.float32) + (150, 196, 214)
    for code, k in top.items():
        full = np.array(c.FILL[k], np.float32)
        lut[code] = full if code in (GIFU, NAGANO) else full * 0.38 + np.array((236, 240, 236)) * 0.62
    tone = np.asarray(hill, np.float32)[..., None] / 255
    shade = np.where((codes > 0)[..., None], 0.45 + 0.6 * tone, 1)
    im = Image.fromarray(np.clip(lut[codes] * shade, 0, 255).astype("uint8"))
    for layer in (thin, bold):
        im.paste("white", (0, 0), layer.resize(v51.SIZE, v51.LANCZOS))
    im = v51.ask(im, ("隣は", v51.INK), ("別の神様", v51.RED), ("？", v51.INK), seal=(110, 420))
    for word, lon, lat in (("岐阜", 137.0, 35.72), ("長野", 138.08, 36.05)):
        x, y = tile_px(lon, lat)
        v51.label(im, (x - ox) * zoom, (y - oy) * zoom, word, 104)
    return im


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), neighbours()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2027-01")
