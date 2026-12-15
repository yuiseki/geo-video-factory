"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に描く。

    python3 thumbs.py shots      # packaging/shots/*.json を書く。続けてレンダラーで空中写真を描く:
        node packages/renderer/dist/src/render.js <slug>/packaging/shots/<name>.json --project <slug>/packaging \
             --out <slug>/packaging/out/<name> --stills 1 --no-voice
    python3 thumbs.py            # ../thumbnails/candidates/<id>.jpg を合成する

データ: REPO/tmp/.cache/east-west-lines/ の line_geoms.geojson と land.geojson (trial/05_line_geoms.py)、
        mesh_muni.parquet (trial/01_mesh_assign.py、2020 年国勢調査 1 km メッシュ)。
答えを出さない: どの線が何の線か (凡例)、名古屋が東か西か、人口を半分に分ける線の位置、帯の人口は描かない。
線は 11 本を少しずつ横にずらして描く (同じ県境に重なる線を見分けるための模式図)。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
CACHE = REPO / "tmp/.cache/east-west-lines"
OUT = HERE.parent / "thumbnails" / "candidates"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 1920, 1080          # レンダラーの画、この上で線を描いてから 1280x720 に縮める
TW, TH = 1280, 720
CREDIT = 34                # レンダラーの出典の帯の高さ (切り落とす)

# 11 本の線の色 (1 色 1 本)。凡例は出さない
COLOURS = {
    "freq": "#ffd60a", "istl": "#ff453a", "dialect": "#32d74b", "ntt": "#0a84ff", "meti": "#64d2ff",
    "jma": "#ff9f0a", "donbei": "#ff375f", "zoni": "#ffffff", "sangen": "#bf5af2", "escalator": "#d4f75c",
    "beef": "#ffb0c8",
}
ORDER = list(COLOURS)

# カメラ (真上から、pitch 0)
VIEWS = {
    "japan": {"center": [136.4, 38.9], "zoom": 5.3},
    "chubu": {"center": [137.0, 35.45], "zoom": 7.0},
}
NAGOYA = (136.906, 35.181)
SEKIGAHARA = (136.467, 35.365)


def merc(lon, lat):
    x = (np.asarray(lon) + 180) / 360
    s = np.sin(np.radians(np.asarray(lat)))
    y = 0.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)
    return x, y


def to_px(view, lon, lat):
    ws = 512 * 2 ** view["zoom"]
    cx, cy = merc(*view["center"])
    x, y = merc(lon, lat)
    return (x - cx) * ws + W / 2, (y - cy) * ws + H / 2


def shots() -> None:
    (HERE / "shots").mkdir(exist_ok=True)
    base = {"width": W, "height": H, "fps": 30, "base": "seamlessphoto", "dem": "gsi",
            "hillshade": 0.3, "creditBar": True}
    for name, v in VIEWS.items():
        cam = {"center": v["center"], "zoom": v["zoom"], "pitch": 0, "bearing": 0}
        spec = dict(base, shots=[{"duration": 1, "from": cam, "to": cam, "overlays": []}])
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec))
    # 関ヶ原を東から西へ見下ろす斜めの画。谷を横切る赤い破線 (「境目は関ヶ原」という素朴な説)
    cam = {"center": [136.455, 35.36], "zoom": 12.5, "pitch": 52, "bearing": 262}
    line = [[136.468, 35.45], [136.466, 35.40], [136.462, 35.365], [136.455, 35.33], [136.45, 35.29]]
    ov = [{"type": "line", "coords": line, "color": "#ff2b2b", "width": 30}]
    spec = dict(base, exaggeration=1.8, shots=[{"duration": 1, "from": cam, "to": cam, "overlays": ov}])
    (HERE / "shots" / "sekigahara.json").write_text(json.dumps(spec))
    print("wrote", sorted(p.name for p in (HERE / "shots").glob("*.json")))


def frame(name: str) -> Image.Image:
    fs = sorted((HERE / "out" / name / "frames").glob("*.jpg")) + sorted((HERE / "out" / name / "frames").glob("*.png"))
    return Image.open(fs[0]).convert("RGB").resize((W, H), Image.LANCZOS)


def finish(im: Image.Image) -> Image.Image:
    """出典の帯を切り落とし、1280x720 にする。"""
    return im.crop((0, 0, W, H - CREDIT)).resize((TW, TH), Image.LANCZOS)


def lines_layer(view, width=7, spread=4.0, glow=True) -> Image.Image:
    gj = json.loads((CACHE / "line_geoms.geojson").read_text())
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for f in gj["features"]:
        lid = f["properties"]["id"]
        i = ORDER.index(lid)
        dx = (i - (len(ORDER) - 1) / 2) * spread
        g = f["geometry"]
        parts = []
        if g["type"] == "LineString":
            parts = [g["coordinates"]]
        elif g["type"] == "MultiLineString":
            parts = g["coordinates"]
        elif g["type"] == "GeometryCollection":
            for gg in g["geometries"]:
                parts += [gg["coordinates"]] if gg["type"] == "LineString" else gg.get("coordinates", []) if gg["type"] == "MultiLineString" else []
        for p in parts:
            if len(p) < 2:
                continue
            a = np.asarray(p)
            x, y = to_px(view, a[:, 0], a[:, 1])
            d.line(list(zip((x + dx).tolist(), y.tolist())), fill=COLOURS[lid], width=width, joint="curve")
    if glow:
        halo = lay.copy().filter(ImageFilter.GaussianBlur(6))
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dark.paste((0, 0, 0, 200), (0, 0), halo.split()[3])
        dark.alpha_composite(lay)
        lay = dark
    return lay


def population(view) -> Image.Image:
    """1 km メッシュの人口を夜景のように光らせた画 (暗い陸の上)。"""
    import duckdb
    lon, lat, pop = duckdb.connect().execute(
        f"select lon, lat, pop from '{CACHE / 'mesh_muni.parquet'}'").fetchnumpy().values()
    x, y = to_px(view, lon, lat)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W), np.float64)
    np.add.at(acc, (y[ok].astype(int), x[ok].astype(int)), pop[ok])
    v = np.log1p(acc) / np.log1p(40000)
    core = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8))
    glow = np.asarray(core.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    wide = np.asarray(core.filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
    c = np.asarray(core, np.float32) / 255
    light = np.clip(c * 1.0 + glow * 1.2 + wide * 0.8, 0, 1.6)
    # 陸の形 (暗い紺)
    land = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(land)
    gj = json.loads((CACHE / "land.geojson").read_text())
    for f in gj["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
        for poly in polys:
            a = np.asarray(poly[0])
            px, py = to_px(view, a[:, 0], a[:, 1])
            if px.max() < 0 or px.min() > W or py.max() < 0 or py.min() > H:
                continue
            ld.polygon(list(zip(px.tolist(), py.tolist())), fill=255)
    lm = np.asarray(land, np.float32)[..., None] / 255
    bg = np.array([6, 10, 22], np.float32)
    landc = np.array([22, 30, 52], np.float32)
    warm = np.array([255, 196, 110], np.float32)
    white = np.array([255, 246, 225], np.float32)
    L_ = light[..., None]
    img = bg + lm * (landc - bg) + np.clip(L_, 0, 1) * warm * 0.85 + np.clip(L_ - 0.8, 0, 1) * (white - warm)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def text(im: Image.Image, rows: list[list[tuple[str, tuple]]], xy=(44, 34), size=100, shade=True,
         stroke=10) -> None:
    """rows: 行ごとに (文字, 色) の並び。左上に置き、上から暗い帯を敷く。"""
    f = ImageFont.truetype(FONT, size, index=0)
    if shade:
        g = Image.new("L", im.size, 0)
        gd = ImageDraw.Draw(g)
        h = xy[1] + len(rows) * size * 1.2 + 70
        for yy in range(int(h)):
            gd.line((0, yy, im.width, yy), fill=int(175 * (1 - yy / h) ** 1.3))
        im.paste(Image.new("RGB", im.size, (2, 4, 10)), (0, 0), g)
    d = ImageDraw.Draw(im)
    y = xy[1]
    for row in rows:
        x = xy[0]
        for s, col in row:
            d.text((x, y), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += d.textlength(s, font=f)
        y += int(size * 1.2)


def ring(d: ImageDraw.ImageDraw, x, y, r, col=(255, 40, 40), w=9):
    d.ellipse((x - r, y - r, x + r, y + r), outline=(0, 0, 0), width=w + 6)
    d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=w)


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")


WHITE, YELLOW, RED = (255, 255, 255), (255, 226, 40), (255, 70, 60)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "shots":
        shots()
        return
    jp, cb = VIEWS["japan"], VIEWS["chubu"]

    # A 空中写真の列島に 11 本の線 (定番の型: 空から見た地形 + 2 色の問い)
    a = frame("japan").convert("RGBA")
    a.alpha_composite(lines_layer(jp, width=6, spread=3.2))
    a = finish(a)
    text(a, [[("東日本と西日本の", WHITE)], [("境目", YELLOW), ("は、どこ？", WHITE)]], size=96)
    save(a, "A-photo-lines")

    # B 人口の夜景の列島に 11 本の線 (自前のデータ: 1 km メッシュ)。「11本 重ねてみた」
    pop_jp = population(jp)
    b = pop_jp.convert("RGBA")
    b.alpha_composite(lines_layer(jp, width=6, spread=3.2))
    b = finish(b)
    text(b, [[("境目の線を", WHITE)], [("11本", YELLOW), (" 重ねてみた", WHITE)]], size=104)
    save(b, "B-night-11lines")

    # C 名古屋の周りの空中写真に線、名古屋を赤い丸で
    c = frame("chubu").convert("RGBA")
    c.alpha_composite(lines_layer(cb, width=9, spread=6))
    d = ImageDraw.Draw(c)
    nx, ny = to_px(cb, *NAGOYA)
    ring(d, float(nx), float(ny), 70, w=12)
    c = finish(c)
    text(c, [[("名古屋", YELLOW), ("は、", WHITE)], [("東日本？西日本？", WHITE)]], size=100)
    save(c, "C-nagoya")

    # D 人口の夜景だけ。線は描かない。「日本人を半分に分ける線は？」
    dd = pop_jp.copy()
    dd = finish(dd)
    text(dd, [[("日本人を", WHITE), ("半分", YELLOW), ("に", WHITE)], [("分ける線は、どこ？", WHITE)]], size=96)
    save(dd, "D-night-half")

    # E 関ヶ原を斜めに見下ろす空中写真と赤い線。「境目は、本当に関ヶ原？」
    e = finish(frame("sekigahara"))
    text(e, [[("境目", YELLOW), ("は、本当に", WHITE)], [("関ヶ原", YELLOW), ("？", WHITE)]], size=110)
    save(e, "E-sekigahara")

    # F 中部の人口の夜景に線、「あなたの町は、東日本？西日本？」
    f_ = population(cb).convert("RGBA")
    f_.alpha_composite(lines_layer(cb, width=9, spread=6))
    f_ = finish(f_)
    text(f_, [[("あなたの町", YELLOW), ("は、", WHITE)], [("東日本？西日本？", WHITE)]], size=100)
    save(f_, "F-your-town")


if __name__ == "__main__":
    main()
