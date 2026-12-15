"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に描く。

    python thumbs.py shots      # packaging/shots/*.json を書く。続けてレンダラーで空中写真を描く (リポジトリの根で):
        node packages/renderer/dist/src/render.js projects/_ideas/watershed-japan/packaging/shots/<name>.json \
             --project projects/_ideas/watershed-japan/packaging \
             --out projects/_ideas/watershed-japan/packaging/out/<name> --stills 1 --no-voice
    python thumbs.py [A B ...]  # ../thumbnails/candidates/<id>.jpg を合成する (地図の 2 案 E、F はここで描く)

実行: uv run --no-project --with numpy --with pillow --with scipy --with scikit-image --with duckdb --with shapely
      python -I thumbs.py ...  (ホストの規則に従い、メモリと CPU に上限を掛ける)

データ: REPO/tmp/.cache/watershed-japan/*_z10.npz (trial/watershed.py)、jp-admin-2026-09 の municipalities.parquet。
分水界の線: 海の画素を最寄りの陸の値で埋めてから、日本海側と太平洋側 (mode="side") か、5 つの海ごと (mode="sea") の
境の等値線を引き、海の上に出た部分を切り捨てる。trial/divide.py と同じ境を線にしたもの。
色の約束: 分水界は黄色に黒の縁 (1 色 1 意味、本編でも同じ)、赤い矢印は「ここを見て」。
答えを出さない: 人口の割合、日本一低い峠の場所 (千歳)、長野の答え、町の名前を描かない。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
from skimage import measure

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
sys.path.insert(0, str(IDEA / "trial"))
from lookup import Region, region_of  # noqa: E402

MUNI = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
OUT = IDEA / "thumbnails" / "candidates"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 1920, 1080
TW, TH = 1280, 720
CREDIT = 34                     # レンダラーの出典の帯の高さ (切り落とす)
SIDE_LUT = np.array([0, 2, 1, 2, 1, 2], np.uint8)   # 1 = 日本海側 (日本海、東シナ海)、2 = 太平洋側
DIVIDE = "#ffd400"
ARROW = "#ff2b2b"

_REG: dict[str, Region] = {}


def reg(name: str) -> Region:
    if name not in _REG:
        _REG[name] = Region(name)
    return _REG[name]


# ---- 分水界の線 (自前の流域) ----

def divide_lines(region: str, bbox, mode="side", step=1, min_pts=12) -> list[list[list[float]]]:
    """bbox = (lon0, lat0, lon1, lat1) の中の分水界を [[lon, lat], ...] の折れ線の並びで返す。"""
    R = reg(region)
    r1, c0 = R.rc(bbox[0], bbox[1])
    r0, c1 = R.rc(bbox[2], bbox[3])
    h, w = R.shape
    r0, r1 = max(int(r0), 0), min(int(r1) + 1, h)
    c0, c1 = max(int(c0), 0), min(int(c1) + 1, w)
    sea = R.sea[r0:r1, c0:c1]
    land = sea > 0
    _, (ii, jj) = ndi.distance_transform_edt(~land, return_indices=True)
    filled = sea[ii, jj]
    if mode == "side":
        filled = SIDE_LUT[filled]
        codes = [1]
    else:
        codes = [k for k in np.unique(filled) if k > 0]
    lines = []
    for k in codes:
        for cnt in measure.find_contours((filled == k).astype(float), 0.5):
            # 海の上の点で切る (海峡や湾を横切る見かけの線を捨てる)
            rr = np.clip(np.round(cnt[:, 0]).astype(int), 0, land.shape[0] - 1)
            cc = np.clip(np.round(cnt[:, 1]).astype(int), 0, land.shape[1] - 1)
            on = land[rr, cc]
            # 4 近傍がすべて陸の所だけを残す (海岸沿いの境も捨てる)
            on &= ndi.binary_erosion(land, iterations=2)[rr, cc]
            seg = []
            for p, ok in zip(cnt, on):
                if ok:
                    seg.append(p)
                elif seg:
                    lines.append(seg)
                    seg = []
            if seg:
                lines.append(seg)
    out = []
    for seg in lines:
        if len(seg) < min_pts:
            continue
        a = np.array(seg[::step] + [seg[-1]])
        lon, lat = R.lonlat(a[:, 0] + r0, a[:, 1] + c0)
        out.append([[round(float(x), 5), round(float(y), 5)] for x, y in zip(lon, lat)])
    return out


def line_ovs(lines, width=10, color=DIVIDE):
    return [{"type": "line", "coords": ln, "color": color, "width": width} for ln in lines]


def arrow(p0, p1, color=ARROW, width=14, head_km=1.2):
    """地上に描く矢印 (軸と、先の 2 本)。"""
    lon0, lat0 = p0
    lon1, lat1 = p1
    kx = 111.32 * math.cos(math.radians(lat1))
    dx, dy = (lon1 - lon0) * kx, (lat1 - lat0) * 110.95
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    heads = []
    for s in (1, -1):
        a = math.radians(150 * s)
        hx = ux * math.cos(a) - uy * math.sin(a)
        hy = ux * math.sin(a) + uy * math.cos(a)
        heads.append([[lon1 + hx * head_km / kx, lat1 + hy * head_km / 110.95], [lon1, lat1]])
    return [{"type": "line", "coords": [list(p0), list(p1)], "color": color, "width": width}] + \
           [{"type": "line", "coords": h, "color": color, "width": width} for h in heads]


# 地点 (research/findings.md)
BIWA_RIM = (136.136, 35.671)     # 琵琶湖の流域の北の縁 (敦賀湾まで 4.9 km)
TSURUGA = (136.085, 35.700)      # 敦賀湾の海岸の近く (矢印の先)
ISHIU = (135.061, 35.150)        # 丹波市石生の峠 (データ 95.9 m)
TAKAMORI = (131.12, 32.82)       # 高森町のあたり (阿蘇の南)


def views():
    v = {}
    # A: 空から見た日本列島に、分水界の 1 本の線
    lines = []
    for rg, bb in (("hokkaido", (139.3, 41.3, 146.0, 45.6)),
                   ("main_e", (135.5, 33.4, 142.2, 41.6)),
                   ("main_w", (129.5, 30.9, 135.5, 36.0))):
        lines += divide_lines(rg, bb, "side", step=3, min_pts=30)
    v["japan"] = ({"center": [137.6, 37.7], "zoom": 5.05, "pitch": 30, "bearing": -12}, line_ovs(lines, 6), 1.0)
    # B: 琵琶湖の北と敦賀湾。南から北を見る
    lines = divide_lines("main_e", (135.85, 35.35, 136.45, 35.85), "side", step=1)
    v["biwa"] = ({"center": [136.16, 35.60], "zoom": 11.3, "pitch": 50, "bearing": -15},
                 line_ovs(lines, 10) + arrow(BIWA_RIM, TSURUGA, width=22, head_km=1.1), 1.5)
    # C: 阿蘇の南。雨が 3 つの海に分かれる
    lines = divide_lines("main_w", (130.9, 32.6, 131.45, 33.05), "sea", step=1)
    v["aso"] = ({"center": [131.12, 32.86], "zoom": 10.75, "pitch": 58, "bearing": 20}, line_ovs(lines, 10), 1.6)
    # D: 丹波市石生の谷の中の分水界
    lines = divide_lines("main_w", (134.9, 35.03, 135.25, 35.28), "side", step=1)
    v["ishiu"] = ({"center": [135.035, 35.135], "zoom": 12.6, "pitch": 55, "bearing": 0},
                  line_ovs(lines, 12) + arrow((ISHIU[0], ISHIU[1] - 0.022), ISHIU, width=22, head_km=0.6), 1.8)
    # G: the series' anomaly, the divide across the north end of New Chitose airport (not named)
    lines = divide_lines("hokkaido", (141.55, 42.70, 141.90, 42.95), "side", step=1)
    pt = (141.70715, 42.80397)
    ov = line_ovs(lines, 12)
    for tip in ((pt[0] - 0.030, pt[1] + 0.022), (pt[0] + 0.030, pt[1] - 0.022)):
        ov += arrow(pt, tip, width=20, head_km=0.6)
    v["airport"] = ({"center": [141.685, 42.80], "zoom": 12.3, "pitch": 0, "bearing": 0}, ov, 1.0)   # straight above at one zoom (photo vintages mix otherwise)
    return v


def shots() -> None:
    (HERE / "shots").mkdir(exist_ok=True)
    base = {"width": W, "height": H, "fps": 30, "base": "seamlessphoto", "dem": "gsi",
            "hillshade": 0.3, "creditBar": True}
    for name, (cam, ov, ex) in views().items():
        spec = dict(base, exaggeration=ex, shots=[{"duration": 1, "from": cam, "to": cam, "overlays": ov}])
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec))
        print(name, len(ov), "overlays")


# ---- 合成 ----

def frame(name: str) -> Image.Image:
    d = HERE / "out" / name / "frames"
    fs = sorted(d.glob("*.jpg")) + sorted(d.glob("*.png"))
    return Image.open(fs[0]).convert("RGB").resize((W, H), Image.LANCZOS)


def finish(im: Image.Image, crop_credit=True) -> Image.Image:
    if crop_credit:
        im = im.crop((0, 0, W, H - CREDIT))
    return im.convert("RGB").resize((TW, TH), Image.LANCZOS)


def text(im: Image.Image, rows, size=104, x=48, y=40, shade=True, shade_alpha=170) -> None:
    """rows = [[(文字, 色), ...], ...]。白黒の太い縁取りで左上に置く。"""
    f = ImageFont.truetype(FONT, size, index=0)
    if shade:
        g = Image.new("L", im.size, 0)
        gd = ImageDraw.Draw(g)
        gd.rectangle((0, max(0, y - 60), im.size[0] * 0.62, y + len(rows) * size * 1.25 + 30), fill=shade_alpha)
        g = g.filter(ImageFilter.GaussianBlur(60))
        im.paste(Image.new("RGB", im.size, (0, 0, 0)), (0, 0), g)
    d = ImageDraw.Draw(im)
    for row in rows:
        cx = x
        for s, col in row:
            d.text((cx, y), s, font=f, fill=col, stroke_width=max(6, size // 11), stroke_fill=(0, 0, 0))
            cx += d.textlength(s, font=f)
        y += int(size * 1.2)


def badge(im: Image.Image, s: str, cx: int, cy: int, size=80, col=(255, 255, 255), bg=(220, 30, 30)) -> None:
    f = ImageFont.truetype(FONT, size, index=0)
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    pad = size * 0.28
    d.rounded_rectangle((cx - w / 2 - pad, cy - size * 0.62 - pad / 2, cx + w / 2 + pad, cy + size * 0.62 + pad / 2),
                        radius=int(size * 0.25), fill=bg, outline=(0, 0, 0), width=6)
    d.text((cx - w / 2, cy - size * 0.68), s, font=f, fill=col)


def series_tag(im: Image.Image, s: str) -> None:
    """シリーズの印。左上の隅の札 (右下は再生時間の札と重なるので避ける)。全部の案に付けられる形にしてある。"""
    f = ImageFont.truetype(FONT, 34, index=0)
    d = ImageDraw.Draw(im)
    w = d.textlength(s, font=f)
    d.rectangle((0, 0, w + 44, 56), fill=(200, 24, 24))
    d.text((22, 6), s, font=f, fill=(255, 255, 255))


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")


# ---- 自前の地図 (E、F) ----

def merc_y(lat):
    return np.arcsinh(np.tan(np.radians(lat)))


def grid(lon0, lon1, lat0, lat1, width):
    """メルカトルで等間隔の格子 (経度 width 画素)。"""
    lons = np.linspace(lon0, lon1, width)
    ky = (merc_y(lat1) - merc_y(lat0)) / math.radians(lon1 - lon0)
    hgt = int(round(width * ky))
    ys = np.linspace(merc_y(lat1), merc_y(lat0), hgt)
    lats = np.degrees(np.arctan(np.sinh(ys)))
    return np.meshgrid(lons, lats)


def sample(LON, LAT):
    """格子の各点の海コード (0 = 海) と標高。"""
    sea = np.zeros(LON.size, np.uint8)
    dem = np.zeros(LON.size, np.float32)
    names = region_of(LON.ravel(), LAT.ravel())
    for name in ("hokkaido", "main_w", "main_e", "nansei"):
        m = np.nonzero(names == name)[0]
        if not len(m):
            continue
        R = reg(name)
        rr, cc = R.rc(LON.ravel()[m], LAT.ravel()[m])
        h, w = R.shape
        ok = (rr >= 0) & (rr < h) & (cc >= 0) & (cc < w)
        sea[m[ok]] = R.sea[rr[ok], cc[ok]]
        dem[m[ok]] = R.dem[rr[ok], cc[ok]]
    return sea.reshape(LON.shape), dem.reshape(LON.shape)


def hillshade(dem, px_km):
    gy, gx = np.gradient(np.nan_to_num(dem.astype(float)), px_km * 1000)
    gx, gy = gx * 6, gy * 6
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(hs, 0, 1)


def japan_map(width, lon0=128.6, lon1=146.0, lat0=30.9, lat1=45.6, land_rgb=(236, 232, 220), sea_rgb=(22, 44, 78)):
    LON, LAT = grid(lon0, lon1, lat0, lat1, width)
    sea, dem = sample(LON, LAT)
    land = sea > 0
    hs = hillshade(dem, (lon1 - lon0) * 111.32 * math.cos(math.radians(37)) / width)
    img = np.empty(sea.shape + (3,), np.float32)
    img[:] = sea_rgb
    shade = 0.55 + 0.45 * hs
    for k in range(3):
        img[..., k] = np.where(land, land_rgb[k] * shade, img[..., k])
    return img, LON, LAT, sea, land


def map_F() -> Image.Image:
    """日本列島の地形に、分水界の線だけ。両側を塗らない。"""
    img, LON, LAT, sea, land = japan_map(1180)
    side = SIDE_LUT[sea]
    edge = (ndi.grey_dilation(side, size=3) != ndi.grey_erosion(side, size=3)) & (ndi.grey_erosion(side, size=3) > 0)
    edge &= ndi.binary_erosion(land, iterations=2)
    img[ndi.binary_dilation(edge, iterations=4)] = (0, 0, 0)
    img[ndi.binary_dilation(edge, iterations=2)] = (255, 212, 0)
    m = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    canvas = Image.new("RGB", (W, H), (22, 44, 78))
    s = (H + 60) / m.size[1]
    m = m.resize((int(m.size[0] * s), int(m.size[1] * s)), Image.LANCZOS)
    canvas.paste(m, (W - m.size[0] + 40, -20))
    return canvas


def map_E() -> Image.Image:
    """日本列島の地形の上で、長野県だけを黄色に。分水界は描かない。"""
    import duckdb
    from shapely import wkb
    con = duckdb.connect()
    q = f"SELECT geometry FROM '{MUNI}' WHERE pref = '長野県' AND (ward IS NULL OR ward = '')"
    rows = con.execute(q).fetchall()
    width = 1500
    lon0, lon1, lat0, lat1 = 131.0, 143.6, 32.6, 42.2   # 本州の形が分かる範囲で、長野県を大きく
    img, LON, LAT, sea, land = japan_map(width, lon0, lon1, lat0, lat1, land_rgb=(214, 212, 204))
    hgt = img.shape[0]
    mask = Image.new("L", (width, hgt), 0)
    md = ImageDraw.Draw(mask)
    y1, y0 = merc_y(lat1), merc_y(lat0)

    def px(x, y):
        return ((x - lon0) / (lon1 - lon0) * (width - 1), (y1 - merc_y(y)) / (y1 - y0) * (hgt - 1))
    for (g,) in rows:
        geom = wkb.loads(bytes(g)) if not hasattr(g, "geom_type") else g
        polys = getattr(geom, "geoms", [geom])
        for p in polys:
            md.polygon([px(x, y) for x, y in p.exterior.coords], fill=255)
    M = np.asarray(mask) > 0
    hs = img / np.maximum(np.array((214, 212, 204), np.float32), 1)
    yel = np.array((255, 205, 0), np.float32)
    for k in range(3):
        img[..., k] = np.where(M & land, yel[k] * (0.75 + 0.25 * hs[..., k]), img[..., k])
    edge = M ^ ndi.binary_erosion(M, iterations=2)
    img[edge] = (0, 0, 0)
    m = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    canvas = Image.new("RGB", (W, H), (22, 44, 78))
    s = (H + 60) / m.size[1]
    m = m.resize((int(m.size[0] * s), int(m.size[1] * s)), Image.LANCZOS)
    canvas.paste(m, (W - m.size[0] + 160, -40))
    return canvas


WHITE, YELLOW, RED = (255, 255, 255), (255, 226, 40), (255, 70, 60)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "shots":
        shots()
        return
    only = set(sys.argv[1:])

    def want(k):
        return not only or k in only

    if want("A"):  # 空から見た日本列島と 1 本の線。「あなたの家の雨は どっちの海へ？」
        a = finish(frame("japan"))
        text(a, [[("あなたの家の", WHITE), ("雨", YELLOW), ("は", WHITE)], [("どっちの", WHITE), ("海", YELLOW), ("へ？", WHITE)]],
             size=100)
        save(a, "A-japan-line")

    if want("B"):  # 琵琶湖の北の縁から敦賀湾へ赤い矢印。「たった5km」「この雨は 日本海へ？」
        b = finish(frame("biwa"))
        text(b, [[("この", WHITE), ("雨", YELLOW), ("は", WHITE)], [("日本海", YELLOW), ("へ？", WHITE)]], size=116, y=400)
        badge(b, "たった5km", 1040, 120, size=72)
        save(b, "B-biwa-5km")

    if want("C"):  # 阿蘇の南の 3 本の境。「雨が 3つの海に 分かれる町？」
        c = finish(frame("aso"))
        text(c, [[("雨", YELLOW), ("が", WHITE), ("3つの海", YELLOW), ("に", WHITE)], [("分かれる町？", WHITE)]], size=108)
        save(c, "C-three-seas-town")

    if want("D"):  # 石生の谷の中の線。「日本一低い 分水界は ここ？」
        d = finish(frame("ishiu"))
        text(d, [[("日本一低い", YELLOW), ("分水界は", WHITE)], [("ここ", YELLOW), ("？", WHITE)]], size=108)
        save(d, "D-lowest-here")

    if want("E"):  # 長野県だけ黄色の日本地図。「長野の雨は 日本海？太平洋？」
        e = finish(map_E(), crop_credit=False)
        text(e, [[("長野", YELLOW), ("の", WHITE), ("雨", YELLOW), ("は", WHITE)], [("日本海？", WHITE)], [("太平洋？", WHITE)]],
             size=108, shade=False)
        save(e, "E-nagano")

    if want("G"):  # シリーズの異変の枠。空港の北の端の分水界と 2 本の矢印。「雨が2つの海に 分かれる異変」、隅にシリーズの札
        g = finish(frame("airport"))
        text(g, [[("雨", YELLOW), ("が", WHITE), ("2つの海", YELLOW), ("に", WHITE)], [("分かれる", WHITE), ("異変", RED)]],
             size=108, y=430)
        series_tag(g, "地理異変探索室")
        save(g, "G-airport-anomaly")

    if want("F"):  # 自前の地形図と分水界。「日本海側と太平洋側 住む人は半々？」
        f_ = finish(map_F(), crop_credit=False)
        text(f_, [[("日本海側", WHITE), ("と", WHITE)], [("太平洋側", WHITE)], [("住む人は", WHITE), ("半々", YELLOW), ("？", WHITE)]],
             size=100, shade=False)
        save(f_, "F-half-half")


if __name__ == "__main__":
    main()
