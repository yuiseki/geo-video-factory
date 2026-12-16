"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に描く。

    python3 thumbs.py shots      # packaging/shots/*.json を書く。続けてレンダラーで空中写真を描く (リポジトリの根で):
        node packages/renderer/dist/src/render.js projects/2026/12/16/largest-empty-circle/packaging/shots/<name>.json \
             --project projects/2026/12/16/largest-empty-circle/packaging \
             --out projects/2026/12/16/largest-empty-circle/packaging/out/<name> --stills 1 --no-voice
    python3 thumbs.py            # ../thumbnails/candidates/<id>.jpg を合成する (地図の 2 案はここで描く)

データ: REPO/tmp/.cache/largest-empty-circle/land_muni.npy (trial/01_land_raster.py)、
        国勢調査 2020 の 1 km メッシュ T001100 (行のあるマスを有人とする)、trial/out/rank.json。
答えを出さない: 地名、半径の数字、順位、どの円が 1 位かを描かない。円は日高の 1 位と岐阜の 1 位の実際の円
(中心と半径は rank.json) を使うが、どこの円かは書かない。富士の樹海の円は、樹海の中に中心を置いた実際の最大の円 (半径 2.75 km、opening/make_shots.py)。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
REPO = HERE.parents[5]
CACHE = REPO / "tmp/.cache/largest-empty-circle"
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet"
OUT = IDEA / "thumbnails" / "candidates"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 1920, 1080
TW, TH = 1280, 720
CREDIT = 34                # レンダラーの出典の帯の高さ (切り落とす)

RANK = json.loads((IDEA / "trial/out/rank.json").read_text())
HIDAKA = RANK["japan_land_1km"][0]           # 全国 1 位 (書かない)
GIFU = RANK["prefectures_land"]["21"][0]     # 岐阜の 1 位 (徳山湖の上流、書かない)
JUKAI = {"lon": 138.6453, "lat": 35.4531, "r_land_1km": 2.75}   # 樹海の中に中心を置いた最大の円 (opening/make_shots.py)
OKINOTORI = (136.0814, 20.4253)


def circle(d: dict, n: int = 180) -> list[list[float]]:
    r, lat0, lon0 = d["r_land_1km"], d["lat"], d["lon"]
    out = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        out.append([lon0 + r * math.sin(t) / (111.32 * math.cos(math.radians(lat0))),
                    lat0 + r * math.cos(t) / 110.95])
    return out


VIEWS = {
    "hidaka": ({"center": [142.74, 42.56], "zoom": 9.95, "pitch": 50, "bearing": 330},
               [{"type": "line", "coords": circle(HIDAKA), "color": "#ff2b2b", "width": 16}], 1.7),
    "fuji": ({"center": [138.66, 35.41], "zoom": 11.9, "pitch": 64, "bearing": 148},
             [{"type": "line", "coords": circle(JUKAI), "color": "#ff2b2b", "width": 14}], 1.3),
    "tokuyama": ({"center": [136.47, 35.73], "zoom": 10.6, "pitch": 50, "bearing": 340},
                 [{"type": "line", "coords": circle(GIFU), "color": "#ff2b2b", "width": 14}], 1.5),
    "okinotori": ({"center": [OKINOTORI[0] - 0.0022, OKINOTORI[1] + 0.0004], "zoom": 17.0, "pitch": 0, "bearing": 0}, [], 1.0),
}


def shots() -> None:
    (HERE / "shots").mkdir(exist_ok=True)
    base = {"width": W, "height": H, "fps": 30, "base": "seamlessphoto", "dem": "gsi",
            "hillshade": 0.3, "creditBar": True}
    for name, (cam, ov, ex) in VIEWS.items():
        spec = dict(base, exaggeration=ex, shots=[{"duration": 1, "from": cam, "to": cam, "overlays": ov}])
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec))
    print("wrote", sorted(p.name for p in (HERE / "shots").glob("*.json")))


def frame(name: str) -> Image.Image:
    fs = sorted((HERE / "out" / name / "frames").glob("*.jpg")) + sorted((HERE / "out" / name / "frames").glob("*.png"))
    return Image.open(fs[0]).convert("RGB").resize((W, H), Image.LANCZOS)


def finish(im: Image.Image, crop_credit=True) -> Image.Image:
    if crop_credit:
        im = im.crop((0, 0, W, H - CREDIT))
    return im.convert("RGB").resize((TW, TH), Image.LANCZOS)


# ---- 人の住むマスの地図 (自前のデータ) ----

def inhabited_cells():
    import duckdb
    c = np.array([int(r[0]) for r in duckdb.connect().execute(f"select KEY_CODE from '{MESH}'").fetchall()])
    sw_lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120
    sw_lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80
    return sw_lat, sw_lon


def cell_map(lat_min, lat_max, lon_min, lon_max, out_w, out_h) -> Image.Image:
    """陸 (無人) を明るく、有人の 1 km マスを朱色に、海を紺に塗った 250 m 格子を、out_w x out_h に縮める。"""
    land = np.load(CACHE / "land_muni.npy", mmap_mode="r")
    i0, i1 = int((46 - lat_max) * 480), int((46 - lat_min) * 480)
    j0, j1 = int((lon_min - 122) * 320), int((lon_max - 122) * 320)
    L = np.asarray(land[i0:i1, j0:j1]) > 0
    sw_lat, sw_lon = inhabited_cells()
    Hm = np.zeros_like(L)
    for di in range(4):
        for dj in range(4):
            ii = np.floor((lat_max - (sw_lat + (di + 0.5) / 480)) * 480).astype(int)
            jj = np.floor((sw_lon + (dj + 0.5) / 320 - lon_min) * 320).astype(int)
            ok = (ii >= 0) & (ii < Hm.shape[0]) & (jj >= 0) & (jj < Hm.shape[1])
            Hm[ii[ok], jj[ok]] = True
    img = np.empty(L.shape + (3,), np.uint8)
    img[:] = (16, 34, 66)                 # 海
    img[L] = (248, 243, 228)              # 無人の陸
    img[L & Hm] = (176, 52, 38)           # 有人
    return Image.fromarray(img).resize((out_w, out_h), Image.BOX)


def map_canvas(ext, ppd_lat, anchor_x) -> Image.Image:
    lat_min, lat_max, lon_min, lon_max = ext
    k = math.cos(math.radians((lat_min + lat_max) / 2))
    h = int((lat_max - lat_min) * ppd_lat)
    w = int((lon_max - lon_min) * ppd_lat * k)
    m = cell_map(*ext, w, h)
    can = Image.new("RGB", (W, H), (16, 34, 66))
    can.paste(m, (anchor_x, (H - h) // 2))
    return can


# ---- 文字 ----

def text(im: Image.Image, rows, xy=(44, 34), size=100, shade=True, stroke=10, shade_alpha=175) -> None:
    f = ImageFont.truetype(FONT, size, index=0)
    if shade:
        g = Image.new("L", im.size, 0)
        gd = ImageDraw.Draw(g)
        h = xy[1] + len(rows) * size * 1.2 + 70
        for yy in range(int(h)):
            gd.line((0, yy, im.width, yy), fill=int(shade_alpha * (1 - yy / h) ** 1.3))
        im.paste(Image.new("RGB", im.size, (2, 4, 10)), (0, 0), g)
    d = ImageDraw.Draw(im)
    y = xy[1]
    for row in rows:
        x = xy[0]
        for s, col in row:
            d.text((x, y), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += d.textlength(s, font=f)
        y += int(size * 1.2)


def badge(im: Image.Image, s: str, cx: int, cy: int, size=86, col=(255, 255, 255), bg=(220, 30, 30)) -> None:
    f = ImageFont.truetype(FONT, size, index=0)
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    pad = size * 0.28
    d.rounded_rectangle((cx - w / 2 - pad, cy - size * 0.62 - pad / 2, cx + w / 2 + pad, cy + size * 0.62 + pad / 2),
                        radius=int(size * 0.25), fill=bg, outline=(0, 0, 0), width=6)
    d.text((cx - w / 2, cy - size * 0.68), s, font=f, fill=col)


def tag(im: Image.Image) -> None:
    """シリーズ「地理異変探索室」の札。右上の隅 (左上は見出し、右下は再生時間の札)。全部の案で同じ位置と形。"""
    d = ImageDraw.Draw(im)
    s, size = "地理異変探索室", 30
    f = ImageFont.truetype(FONT, size, index=0)
    w = d.textlength(s, font=f)
    x1, y0 = im.width - 30, 30
    d.rounded_rectangle((x1 - w - 36, y0, x1, y0 + size + 26), 9, fill=(10, 12, 18), outline=YELLOW, width=3)
    d.text((x1 - w - 18, y0 + 9), s, font=f, fill=YELLOW)


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    tag(im)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")


WHITE, YELLOW, RED = (255, 255, 255), (255, 226, 40), (255, 70, 60)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "shots":
        shots()
        return
    only = set(sys.argv[1:])

    def want(k):
        return not only or k in only

    if want("A"):  # 日高の 1 位の円を斜めから。「この円の中、住人0人」
        a = finish(frame("hidaka"))
        text(a, [[("直径44kmの円の中、", WHITE)], [("住人 ", WHITE), ("0人", YELLOW)]], size=100)
        save(a, "A-circle-zero")

    if want("B"):  # 人の住むマスの日本全図。「日本地図の異変は、どこ？」(異変の枠の案)
        ext = (30.0, 45.6, 128.4, 146.2)
        b = map_canvas(ext, ppd_lat=(H - 20) / 15.6, anchor_x=W - 1010)
        b = finish(b, crop_credit=False)
        text(b, [[("日本地図の", WHITE)], [("異変", YELLOW), ("は、どこ？", WHITE)]],
             size=104, shade=False)
        save(b, "B-japan-cells")

    if want("C"):  # 富士山と樹海の空中写真、樹海に赤い円。「日本一の空白は、樹海？」
        c = finish(frame("fuji"))
        text(c, [[("日本一の", WHITE), ("空白", YELLOW), ("は、", WHITE)], [("樹海", YELLOW), ("？", WHITE)]], size=110)
        save(c, "C-jukai")

    if want("D"):  # 関東平野の人の住むマス。「関東平野で、誰も住まない最大の円は？」
        ext = (34.9, 36.95, 137.75, 141.75)
        dd = map_canvas(ext, ppd_lat=(H + 140) / 2.05, anchor_x=-60)
        dd = finish(dd, crop_credit=False)
        text(dd, [[("関東平野", YELLOW), ("で", WHITE)], [("誰も住まない円は？", WHITE)]], size=100,
             shade_alpha=200)
        save(dd, "D-kanto-cells")

    if want("E"):  # 徳山湖を含む岐阜の 1 位の円。「円の中に、消えた村」
        e = finish(frame("tokuyama"))
        text(e, [[("円の中に、", WHITE)], [("消えた村", YELLOW)]], size=116)
        save(e, "E-lost-village")

    if want("F"):  # 沖ノ鳥島の真上。「この島の、いちばん近い住人は？」
        f_ = finish(frame("okinotori"))
        text(f_, [[("この島から", WHITE)], [("いちばん近い", WHITE), ("人", YELLOW), ("は？", WHITE)]], size=104)
        save(f_, "F-nearest-neighbour")


if __name__ == "__main__":
    main()
