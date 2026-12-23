"""12月31日 神社の回。日本一の食い違い・自分の県・県境の3つの問いを描く。"""

import csv
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from thumbnail_v5 import (
    ROOT,
    SIZE,
    INK,
    RED,
    SANS,
    LANCZOS,
    module,
    stamp,
    text,
    paper,
    fade,
    bright,
    save_set,
)

EPISODE = ROOT / "projects/2026/12/15/shrine-names"
CACHE = ROOT / "tmp/.cache/shrine-names"
PHOTOS = CACHE / "photos"
# 中部地方の空中写真は 12月22日の回のレンダーと投影を使う。
VIEW_EPISODE = ROOT / "projects/2026/12/15/east-west-lines"


def top_lineage():
    """都道府県コードから、名前の付いた神社でいちばん多い系統を引く。"""
    path = EPISODE / "research/data/pref_top_lineage.csv"
    with path.open(encoding="utf-8") as f:
        return {int(r["pref_code"]): r["top1"] for r in csv.DictReader(f)}


def body_common():
    """本編の地図と系統の色。読むだけで、書き込みはしない。"""
    sys.dont_write_bytecode = True
    return module(EPISODE / "body/common.py")


def photo(name, crop, size):
    im = Image.open(PHOTOS / name).convert("RGB")
    w, h = im.size
    box = tuple(int(v * s) for v, s in zip(crop, (w, h, w, h)))
    return ImageOps.fit(im.crop(box), size, LANCZOS)


def archive():
    im = paper("日本一多い", "神社は？")
    d = ImageDraw.Draw(im)
    pictures = [
        ("稲荷", "inari_torii.jpg", (0.12, 0.10, 0.95, 0.76), 46),
        ("八幡", "iwashimizu.jpg", (0.17, 0.10, 0.93, 0.72), 364),
    ]
    for word, name, crop, y in pictures:
        im.paste(photo(name, crop, (774, 309)), (458, y))
        d.rectangle((458, y, 1231, y + 308), outline=INK, width=2)
        d.rectangle((458, y, 650, y + 96), fill=INK)
        text(im, 478, y + 13, word, 74, "white", SANS)
    return im


def observation():
    c = body_common()
    japan = c.Map(lon0=110.9, lat1=45.9, k=66, inset=(1715, 470, 2.4))
    colors = {code: c.FILL[k] for code, k in top_lineage().items()}
    chart = japan.paint(colors).resize(SIZE, LANCZOS)
    im = fade(chart)
    # 九州と山陰の色が左の暗幕で沈まないように、陸だけは元の明るさに戻す。
    land = Image.fromarray((japan.land[..., 0] * 255).astype("uint8"))
    im.paste(chart, (0, 0), land.resize(SIZE, LANCZOS))
    text(im, 51, 49, "地理異変探索室　／　日本の神社", 30, "white", SANS)
    text(im, 43, 150, "あなたの県は", 112, "white")
    text(im, 39, 290, "何の神様", 140, "#ff6452")
    text(im, 599, 290, "？", 140, "white")
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    return im


def border():
    maps = module(VIEW_EPISODE / "packaging/thumbs.py")
    view = maps.VIEWS["chubu"]
    c = body_common()
    top = top_lineage()
    pid = Image.new("L", (maps.W, maps.H))
    edge = Image.new("L", pid.size)
    dp, de = ImageDraw.Draw(pid), ImageDraw.Draw(edge)
    source = json.loads((CACHE / "prefectures_japan.geojson").read_text())
    for f in source["features"]:
        g = f["geometry"]
        many = g["type"] == "MultiPolygon"
        for poly in g["coordinates"] if many else [g["coordinates"]]:
            ring = np.asarray(poly[0])
            x, y = maps.to_px(view, ring[:, 0], ring[:, 1])
            pts = list(zip(x.tolist(), y.tolist()))
            dp.polygon(pts, fill=int(f["properties"]["pref_code"]))
            de.line([*pts, pts[0]], fill=255, width=5, joint="curve")
    base = maps.frame("chubu")
    codes = np.asarray(pid)
    lut = np.zeros((256, 3), np.float32)
    for code, k in top.items():
        lut[code] = c.FILL[k]
    # 写真の明暗を残して系統の色を重ねる。海は写真のまま。
    shade = ImageOps.autocontrast(ImageOps.grayscale(base), cutoff=1)
    tone = np.asarray(shade, np.float32)[..., None] / 255
    land = (lut[codes] * 0.8 + 26) * (0.58 + 0.75 * tone)
    sea = np.asarray(base, np.float32) * 1.3
    arr = np.where((codes > 0)[..., None], land, sea)
    im = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    im.paste("white", (0, 0), edge.filter(ImageFilter.GaussianBlur(0.8)))
    # 出典の帯より上を切り出す。
    x0, y0, w = 420, 10, 1330
    h = w * SIZE[1] / SIZE[0]
    im = im.crop((x0, y0, x0 + w, int(y0 + h))).resize(SIZE, LANCZOS)
    # 2段の見出しの下端まで明るくする。
    y = np.arange(SIZE[1])[:, None]
    veil = np.broadcast_to(np.clip((268 - y) / 90, 0, 0.9), SIZE[::-1])
    im.paste("#fbfaf4", (0, 0), Image.fromarray((veil * 255).astype("uint8")))
    im = bright(im, "日本の神社")
    text(im, 45, 98, "県境で", 128, RED, SANS)
    text(im, 438, 106, "神様が変わる？", 114, INK, SANS)
    d = ImageDraw.Draw(im)
    for word, lon, lat in [
        ("福井", 136.35, 35.95),
        ("岐阜", 137.1, 35.72),
        ("長野", 138.05, 36.05),
        ("群馬", 139.0, 36.45),
    ]:
        x, y = maps.to_px(view, lon, lat)
        x, y = (x - x0) * SIZE[0] / w, (y - y0) * SIZE[0] / w
        d.text(
            (x, y),
            word,
            font=ImageFont.truetype(SANS, 64),
            anchor="mm",
            fill="white",
            stroke_width=4,
            stroke_fill=INK,
        )
    return im


def render(root):
    save_set(
        root / "2027-01-01-shrine-names/thumbnails/v5",
        (archive(), observation(), border()),
    )


if __name__ == "__main__":
    render(ROOT / "projects/_release/2027-01")
