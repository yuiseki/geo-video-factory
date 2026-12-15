"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に描く。

    空中写真の 3 案 (A、C、F) は、先にレンダラーで描く (リポジトリの根で):
        node packages/renderer/dist/src/render.js projects/_ideas/fuji-visible-population/packaging/shots/<name>.json \
             --project projects/_ideas/fuji-visible-population/packaging \
             --out projects/_ideas/fuji-visible-population/packaging/out/<name> --stills 1 --no-voice --layer map
        (<name> = fuji、aikawa、tokyobay)
    python thumbs.py [A B ...]  # ../thumbnails/candidates/<id>.jpg を合成する (B、D、E はここで描く)

実行 (リポジトリの根で、ホストの規則に従いメモリと CPU に上限を掛ける):
    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with numpy --with pillow --with pyarrow --with shapely \
      python -I projects/_ideas/fuji-visible-population/packaging/thumbs.py

データ:
- B: REPO/tmp/.cache/fuji-visible-population/viewshed_z11_k0.13.npz (trial/viewshed.py) の、剣ヶ峰から最遠点
  (那智勝浦町、322.3 km) へ向かう線の地面の高さ。見かけの高さ = 標高 - d^2 / (2 R_eff)、k = 0.13。
- D: REPO/tmp/.cache/gsi/dem_png/10 (trial/fetch_dem.py) の陰影。
- E: REPO/tmp/.cache/fuji-visible-population/mesh.parquet (国勢調査 2020 の 1 km メッシュ) と、
  jp-admin-2026-09 の prefectures.parquet。
答えを出さない: 見える範囲の色分け、人口の割合、どの町が見えるか (名古屋と伊勢、愛川町の答え) を描かない。
色の約束: 赤は「ここを見て」(矢印、囲み、札)、黄色は問いの言葉。
"""
from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
REPO = IDEA.parents[2]
CACHE = REPO / "tmp" / ".cache"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
OUT = IDEA / "thumbnails" / "candidates"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 1920, 1080
TW, TH = 1280, 720
WHITE, YELLOW, RED = (255, 255, 255), (255, 226, 40), (255, 50, 40)
FUJI = (138.72742, 35.36064)
FAR = (135.849, 33.694)          # 計算の最遠点 (那智勝浦町、322.3 km)
NAGOYA = (136.9066, 35.1815)     # 名古屋市役所
ISE = (136.7066, 34.4875)        # 伊勢市役所
R = 6371000.0
K = 0.13


def dist_km(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dl = math.radians(b[0] - a[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h)) / 1000


def azimuth(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1])
    dl = math.radians(b[0] - a[0])
    return math.degrees(math.atan2(math.sin(dl) * math.cos(p2),
                                   math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl))) % 360


# ---- 合成の部品 ----

MARGIN = 40                     # 画面の端から文字のインクや札の箱までの余白 (1920x1080 で)

def frame(name: str) -> Image.Image:
    fs = sorted((HERE / "out" / name / "frames").glob("*.jpg"))
    return Image.open(fs[0]).convert("RGB").resize((W, H), Image.LANCZOS)


def finish(im: Image.Image) -> Image.Image:
    """1920x1080 を 1280x720 へ。縦横の比を崩さない (空中写真は出典の帯なしで描き、出典は概要欄に書く)。"""
    assert im.size == (W, H), im.size
    return im.convert("RGB").resize((TW, TH), Image.LANCZOS)


def text(im: Image.Image, rows, size=104, x=None, y=None, shade=True, shade_alpha=170, width_frac=0.66) -> None:
    """rows = [[(文字, 色), ...], ...]。白黒の太い縁取りで左上に置く。
    x と y は、縁取りを含めたインクの左端と上端 (1 行目の上端、各行の左端)。行の間隔は基準線から基準線まで size * 1.2。"""
    x = MARGIN if x is None else x
    y = MARGIN if y is None else y
    f = ImageFont.truetype(FONT, size, index=0)
    sw = max(6, size // 11)
    lead = int(round(size * 1.2))
    d = ImageDraw.Draw(im)
    inks = [ink("".join(s for s, _ in row), f, sw) for row in rows]
    base0 = y - inks[0][1]                       # 1 行目のインクの上端が y に来る基準線
    bottom = base0 + lead * (len(rows) - 1) + inks[-1][3]
    if shade:
        g = Image.new("L", im.size, 0)
        gd = ImageDraw.Draw(g)
        gd.rectangle((0, max(0, y - 60), im.size[0] * width_frac, bottom + 60), fill=shade_alpha)
        g = g.filter(ImageFilter.GaussianBlur(60))
        im.paste(Image.new("RGB", im.size, (0, 0, 0)), (0, 0), g)
    for i, (row, k) in enumerate(zip(rows, inks)):
        cx = x - k[0]                            # 行のインクの左端が x に来る
        by = base0 + lead * i
        for s, col in row:
            d.text((cx, by), s, font=f, fill=col, anchor="ls", stroke_width=sw, stroke_fill=(0, 0, 0))
            cx += d.textlength(s, font=f)


def ink(s: str, f: ImageFont.FreeTypeFont, stroke=0):
    """文字を基準点 (0, 0)、anchor="ls" で描いたときのインクの外形 (x0, y0, x1, y1)。両端を含む整数の画素。
    書体の外形 (getbbox) ではなく、実際に描いた画素 (濃さ 128 以上) を測る。"""
    l, t, r, b = f.getbbox(s, anchor="ls", stroke_width=stroke)
    m = 8
    im = Image.new("L", (int(r - l) + 2 * m, int(b - t) + 2 * m), 0)
    ImageDraw.Draw(im).text((m - l, m - t), s, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    bb = im.point(lambda v: 255 if v >= 128 else 0).getbbox()
    ox, oy = m - l, m - t
    return bb[0] - ox, bb[1] - oy, bb[2] - 1 - ox, bb[3] - 1 - oy


def centred(d: ImageDraw.ImageDraw, s: str, f: ImageFont.FreeTypeFont, cx: float, cy: float, fill,
            stroke=0, stroke_fill=None):
    """インクの外形の中心を (cx, cy) に置く (整数の画素で)。インクの外形 (両端を含む) を返す。"""
    x0, y0, x1, y1 = ink(s, f, stroke)
    ox = int(round(cx - (x0 + x1 + 1) / 2))
    oy = int(round(cy - (y0 + y1 + 1) / 2))
    d.text((ox, oy), s, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=stroke_fill)
    return ox + x0, oy + y0, ox + x1, oy + y1


def boxed(d: ImageDraw.ImageDraw, s: str, f: ImageFont.FreeTypeFont, *, cx=None, cy=None, right=None, top=None,
          fill=(220, 30, 30), col=WHITE, outline=(0, 0, 0), ow=6, pad=0.36, radius=0.3):
    """角の丸い箱に文字を 1 行。インクの上下の余白を等しく、左右の余白も等しくする (整数の画素で)。
    pad はインクの高さに対する縦の余白の比 (横はその 1.6 倍)。right と top を渡すと、箱の右上の角をそこに合わせる。
    箱は rounded_rectangle の (x0, y0, x1, y1) で、両端の画素を含む。枠 (ow) は箱の内側に描かれる。"""
    x0, y0, x1, y1 = ink(s, f)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    py = int(round(pad * h))
    px = int(round(py * 1.6))
    bw, bh = w + 2 * (px + ow), h + 2 * (py + ow)
    if right is not None:
        cx = right - bw / 2
    if top is not None:
        cy = top + bh / 2
    rx0, ry0 = int(round(cx - bw / 2)), int(round(cy - bh / 2))
    rect = (rx0, ry0, rx0 + bw - 1, ry0 + bh - 1)
    d.rounded_rectangle(rect, radius=int(radius * bh), fill=fill, outline=outline, width=ow)
    ox, oy = rx0 + ow + px - x0, ry0 + ow + py - y0
    d.text((ox, oy), s, font=f, fill=col, anchor="ls")
    return rect


def badge(im: Image.Image, s: str, cx: int, cy: int, size=80, col=WHITE, bg=(220, 30, 30)) -> None:
    boxed(ImageDraw.Draw(im), s, ImageFont.truetype(FONT, size, index=0), cx=cx, cy=cy, fill=bg, col=col)


def label(im: Image.Image, s: str, x: int, y: int, size=64, col=WHITE, anchor="mm") -> None:
    """縁取りつきの名前や距離。anchor が "mm" ならインクの中心を (x, y) に置く。"""
    f = ImageFont.truetype(FONT, size, index=0)
    sw = max(5, size // 10)
    d = ImageDraw.Draw(im)
    if anchor == "mm":
        centred(d, s, f, x, y, col, stroke=sw, stroke_fill=(0, 0, 0))
    else:
        d.text((x, y), s, font=f, fill=col, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))


def ring(im: Image.Image, cx, cy, r, width=14, col=RED) -> None:
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=(0, 0, 0), width=width + 8)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=width)


def dashed(d: ImageDraw.ImageDraw, p0, p1, col, width, dash=34, gap=22, casing=None) -> None:
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        seg = [(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)]
        if casing:
            d.line(seg, fill=casing, width=width + 8)
        d.line(seg, fill=col, width=width)
        s += dash + gap


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")


# ---- B: 322 km の断面 (西が左、富士山が右) ----

def profile_B() -> Image.Image:
    z = np.load(CACHE / "fuji-visible-population" / "viewshed_z11_k0.13.npz")
    az_step = float(z["meta"][2])
    ia = int(round(azimuth(FUJI, FAR) / az_step)) % z["H"].shape[0]
    d = z["d"] / 1000.0                       # km
    h = z["H"][ia].astype(float) / 1000.0     # km
    reff = R / (1 - K) / 1000.0
    dmax = 330.0
    m = d <= dmax
    d, h = d[m], h[m]
    drop = d ** 2 / (2 * reff)
    app = np.maximum(h, 0) - drop             # 見かけの高さ (km)
    far_d = dist_km(FUJI, FAR)
    i_far = int(np.argmin(np.abs(d - far_d)))
    lo, hi = -8.6, 4.6
    x0, x1 = 1780, 110                        # 富士山 (d = 0) が右

    def X(dd):
        return x0 + (x1 - x0) * dd / dmax

    def Y(hh):
        return 100 + (hi - hh) / (hi - lo) * (H - 160)

    im = Image.new("RGB", (W, H))
    top, bot = np.array((70, 120, 190), float), np.array((190, 215, 240), float)
    for yy in range(H):
        t = yy / H
        ImageDraw.Draw(im).line([(0, yy), (W, yy)], fill=tuple(int(v) for v in top * (1 - t) + bot * t))
    dr = ImageDraw.Draw(im)
    sea = [(X(dd), Y(-dd ** 2 / (2 * reff))) for dd in np.linspace(0, dmax, 200)]
    dr.polygon(sea + [(X(dmax), H), (X(0), H)], fill=(25, 60, 120))
    # 陸は標高が 0 より上の区間ごとに塗る (海の区間は海の面が見える)
    on = h > 0
    i = 0
    while i < len(d):
        if not on[i]:
            i += 1
            continue
        j = i
        while j < len(d) and on[j]:
            j += 1
        seg = [(X(dd), Y(a)) for dd, a in zip(d[i:j], app[i:j])]
        base = [(X(d[j - 1]), Y(-d[j - 1] ** 2 / (2 * reff))), (X(d[i]), Y(-d[i] ** 2 / (2 * reff)))]
        if len(seg) >= 2:
            dr.polygon(seg + base, fill=(60, 82, 52))
            dr.line(seg, fill=(120, 150, 90), width=4)
        i = j
    # 平らな海面の線 (まっすぐ = 丸くない地球なら、の比べ)
    dr.line(sea, fill=(120, 170, 230), width=5)
    # 富士山の雪 (見かけ 3.0 km より上を白く)
    snow = [(X(dd), Y(a)) for dd, a in zip(d, app) if a > 3.0]
    if len(snow) >= 2:
        dr.polygon(snow + [snow[-1][:1] + (Y(3.0),), (snow[0][0], Y(3.0))], fill=(245, 245, 245))
    # 見通しの線 (剣ヶ峰から最遠点の地面へ)。終わりに「？」
    p0 = (X(0), Y(3.776))
    p1 = (X(d[i_far]), Y(app[i_far] + 0.03))
    dashed(dr, p0, p1, RED, 12, casing=(0, 0, 0))
    badge(im, "？", int(p1[0]) + 4, int(p1[1]) - 90, size=88)
    label(im, "富士山", int(X(0)) - 90, int(Y(3.776)) - 10, size=72, anchor="rm")
    label(im, "322km", int((p0[0] + p1[0]) / 2) + 40, int((p0[1] + p1[1]) / 2) + 80, size=84, col=YELLOW)
    return im


# ---- D: 中部の陰影図に、名古屋と伊勢と富士山 ----

def dem_tile(zl, x, y):
    p = CACHE / "gsi" / "dem_png" / str(zl) / str(x) / f"{y}.png"
    if not p.exists() or p.stat().st_size == 0:
        return np.zeros((256, 256), np.float32)
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    v = np.where(v >= 2 ** 23, v - 2 ** 24, v).astype(np.float32) * 0.01
    v[(a[..., 0] == 128) & (a[..., 1] == 0) & (a[..., 2] == 0)] = 0
    return np.maximum(v, 0)


def tile_xy(lon, lat, zl):
    n = 2 ** zl
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def dem_mosaic(lon0, lat0, lon1, lat1, zl=10):
    tx0, ty0 = tile_xy(lon0, lat1, zl)
    tx1, ty1 = tile_xy(lon1, lat0, zl)
    xs, ys = range(int(tx0), int(tx1) + 1), range(int(ty0), int(ty1) + 1)
    M = np.vstack([np.hstack([dem_tile(zl, x, y) for x in xs]) for y in ys])
    ox, oy = int(tx0), int(ty0)
    c0, r0 = int((tx0 - ox) * 256), int((ty0 - oy) * 256)
    c1, r1 = int((tx1 - ox) * 256), int((ty1 - oy) * 256)
    return M[r0:r1, c0:c1]


def shade(dem, px_m, z=4.0):
    gy, gx = np.gradient(dem.astype(float), px_m)
    gx, gy = gx * z, gy * z
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    return np.clip(hs, 0, 1)


def relief(lon0, lat0, lon1, lat1, out_w, out_h):
    dem = dem_mosaic(lon0, lat0, lon1, lat1)
    px_m = (lon1 - lon0) * 111320 * math.cos(math.radians((lat0 + lat1) / 2)) / dem.shape[1]
    hs = shade(dem, px_m)
    land = dem > 0
    t = np.clip(dem / 2500.0, 0, 1)[..., None]
    low, high = np.array((214, 220, 196), float), np.array((150, 132, 108), float)
    col = (low * (1 - t) + high * t) * (0.45 + 0.55 * hs[..., None])
    img = np.where(land[..., None], col, np.array((24, 50, 88), float))
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((out_w, out_h), Image.LANCZOS)
    return im


def map_D() -> Image.Image:
    lon0, lat0, lon1, lat1 = 135.55, 33.95, 139.25, 36.05
    # 1920x1080 に収まる経度幅に合わせて緯度を決める (メルカトル)
    tx0, ty0 = tile_xy(lon0, lat1, 10)
    tx1, ty1 = tile_xy(lon1, lat0, 10)
    im = relief(lon0, lat0, lon1, lat1, W, H)

    def P(p):
        x, y = tile_xy(p[0], p[1], 10)
        return ((x - tx0) / (tx1 - tx0) * W, (y - ty0) / (ty1 - ty0) * H)

    dr = ImageDraw.Draw(im)
    f, n, i = P(FUJI), P(NAGOYA), P(ISE)
    for c in (n, i):
        dashed(dr, c, f, WHITE, 10, casing=(0, 0, 0))
    for c in (n, i):
        dr.ellipse((c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22), fill=WHITE, outline=(0, 0, 0), width=7)
    dr.polygon([(f[0], f[1] - 40), (f[0] - 38, f[1] + 26), (f[0] + 38, f[1] + 26)], fill=WHITE, outline=(0, 0, 0),
               width=6)
    label(im, "富士山", int(f[0]), int(f[1]) + 80, size=70)
    label(im, "名古屋", int(n[0]) - 20, int(n[1]) - 72, size=84)
    label(im, "伊勢", int(i[0]) - 10, int(i[1]) + 82, size=84)
    dn, di = dist_km(NAGOYA, FUJI), dist_km(ISE, FUJI)
    mid_n = ((n[0] + f[0]) / 2, (n[1] + f[1]) / 2)
    mid_i = ((i[0] + f[0]) / 2, (i[1] + f[1]) / 2)
    label(im, f"{dn:.0f}km", int(mid_n[0]), int(mid_n[1]) - 50, size=64, col=YELLOW)
    label(im, f"{di:.0f}km", int(mid_i[0]) + 30, int(mid_i[1]) + 60, size=64, col=YELLOW)
    print(f"D: 名古屋 {dn:.1f} km、伊勢 {di:.1f} km")
    return im


# ---- E: 1 億 2600 万人の点と、富士山からの 100、200、300 km ----

def merc(lat):
    return np.arcsinh(np.tan(np.radians(lat)))


def map_E() -> Image.Image:
    import pyarrow.parquet as pq
    import shapely
    lon0, lon1, lat0, lat1 = 129.4, 143.0, 31.0, 41.6
    y1, y0 = float(merc(lat1)), float(merc(lat0))
    sx = (H + 40) / math.degrees(y1 - y0)       # 高さに合わせる (九州から東北まで。1 億 2600 万人の大半が入る)
    hgt = sx * math.degrees(y1 - y0)
    ox = W - (lon1 - lon0) * sx + 40            # 右に寄せ、左の海に文字
    oy = -20

    def P(lon, lat):
        return ox + (np.asarray(lon) - lon0) * sx, oy + (y1 - merc(np.asarray(lat))) / (y1 - y0) * hgt

    sea_rgb, land_rgb = (196, 214, 228), (236, 233, 226)
    im = Image.new("RGB", (W, H), sea_rgb)
    dr = ImageDraw.Draw(im)
    for g in pq.read_table(PREFS, columns=["geometry"]).column("geometry").to_pylist():
        g = shapely.from_wkb(g) if isinstance(g, (bytes, bytearray)) else g
        for p in getattr(g, "geoms", [g]):
            xs, ys = P(*np.asarray(p.exterior.coords).T)
            if len(xs) > 2:
                dr.polygon(list(zip(xs, ys)), fill=land_rgb, outline=(150, 160, 170))
    t = pq.read_table(CACHE / "fuji-visible-population" / "mesh.parquet", columns=["lon", "lat", "pop"])
    lon, lat, pop = (t.column(c).to_numpy() for c in ("lon", "lat", "pop"))
    o = np.argsort(pop)
    o = o[pop[o] > 0]
    xs, ys = P(lon[o], lat[o])
    # 点の濃さを人口で (ログ)。1 km メッシュ 1 つを 1 点
    dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    lp = np.log10(pop[o])
    for x, y, v in zip(xs, ys, lp):
        a = int(np.clip(30 + 60 * v, 30, 255))
        r = 0.7 + 0.45 * v
        dd.ellipse((x - r, y - r, x + r, y + r), fill=(20, 40, 90, a))
    im.paste(dots, (0, 0), dots)
    dr = ImageDraw.Draw(im)
    # 100、200、300 km の輪 (大円の距離)
    fx, fy = P(FUJI[0], FUJI[1])
    for km in (100, 200, 300):
        pts = []
        for b in np.linspace(0, 360, 361):
            br, dr_ = math.radians(b), km * 1000 / R
            la1, lo1 = math.radians(FUJI[1]), math.radians(FUJI[0])
            la2 = math.asin(math.sin(la1) * math.cos(dr_) + math.cos(la1) * math.sin(dr_) * math.cos(br))
            lo2 = lo1 + math.atan2(math.sin(br) * math.sin(dr_) * math.cos(la1),
                                   math.cos(dr_) - math.sin(la1) * math.sin(la2))
            x, y = P(math.degrees(lo2), math.degrees(la2))
            pts.append((float(x), float(y)))
        for a, b in zip(pts[::2], pts[1::2]):
            dr.line([a, b], fill=(210, 30, 30), width=8)
    dr.polygon([(fx, fy - 34), (fx - 30, fy + 20), (fx + 30, fy + 20)], fill=RED, outline=(0, 0, 0), width=5)
    return im


# ---- シリーズ「地理異変探索室」の印と、異変の 2 案 (G、H) ----

def series_badge(im: Image.Image) -> None:
    """右上の隅のシリーズの印 (docs/plans/monetization.md の 20: 印はサムネイルの隅の札にそろえる)。
    箱の右上の角を、画面の右端と上端から MARGIN の所に置く (見出しの左と上の余白と同じ)。"""
    boxed(ImageDraw.Draw(im), "地理異変探索室", ImageFont.truetype(FONT, 60, index=0), right=W - MARGIN, top=MARGIN,
          fill=(140, 16, 20))


def map_H() -> Image.Image:
    """中部の陰影図に、伊勢市から富士山への白い破線だけ (距離は見出しで言う)。名古屋は描かない。"""
    lon0, lat0, lon1, lat1 = 135.55, 33.95, 139.25, 36.05
    tx0, ty0 = tile_xy(lon0, lat1, 10)
    tx1, ty1 = tile_xy(lon1, lat0, 10)
    im = relief(lon0, lat0, lon1, lat1, W, H)

    def P(p):
        x, y = tile_xy(p[0], p[1], 10)
        return ((x - tx0) / (tx1 - tx0) * W, (y - ty0) / (ty1 - ty0) * H)

    dr = ImageDraw.Draw(im)
    f, i = P(FUJI), P(ISE)
    dashed(dr, i, f, WHITE, 12, casing=(0, 0, 0))
    dr.ellipse((i[0] - 26, i[1] - 26, i[0] + 26, i[1] + 26), fill=WHITE, outline=(0, 0, 0), width=7)
    dr.polygon([(f[0], f[1] - 44), (f[0] - 42, f[1] + 28), (f[0] + 42, f[1] + 28)], fill=WHITE, outline=(0, 0, 0),
               width=6)
    return im


# ---- 本体 ----

def main() -> None:
    only = set(sys.argv[1:])

    def want(k):
        return not only or k in only

    if want("A"):  # 空から見た富士山。「富士山が見える所に 住む日本人は 何割？」
        a = frame("fuji")
        text(a, [[("富士山", YELLOW), ("が見える所に", WHITE)], [("住む日本人は", WHITE)], [("何割", YELLOW), ("？", WHITE)]],
             size=104)
        save(finish(a), "A-fuji-what-share")
    if want("B"):  # 322 km の断面。「322km先から 富士山は見える？」
        b = profile_B()
        text(b, [[("322km", YELLOW), ("先から", WHITE)], [("富士山", YELLOW), ("は見える？", WHITE)]], size=112, shade=False)
        save(finish(b), "B-322km-profile")
    if want("C"):  # 愛川町から富士山へ赤い矢印。「この町から 富士山は見える？」「たった56km」
        c = frame("aikawa")
        text(c, [[("この", WHITE), ("町", YELLOW), ("から", WHITE)], [("富士山", YELLOW), ("は見える？", WHITE)]], size=110,
             width_frac=0.6)
        badge(c, "たった56km", 1360, 560, size=76)
        save(finish(c), "C-56km-town")
    if want("D"):  # 中部の陰影図。「富士山が 見えるのは どっち？」
        d = map_D()
        text(d, [[("富士山", YELLOW), ("が", WHITE)], [("見えるのは", WHITE)], [("どっち", YELLOW), ("？", WHITE)]], size=108,
             shade=True, shade_alpha=120, width_frac=0.42)
        save(finish(d), "D-nagoya-or-ise")
    if want("E"):  # 人口の点と距離の輪。「1億2600万人 富士山が見えるのは 何人？」
        e = map_E()
        text(e, [[("1億2600万人", YELLOW)], [("富士山が", WHITE)], [("見えるのは", WHITE)], [("何人", YELLOW), ("？", WHITE)]],
             size=100, shade=False)
        save(finish(e), "E-population-dots")
    if want("F"):  # 東京湾の向こうの富士山を赤い丸で。「あなたの家から 富士山は見える？」
        f = frame("tokyobay")
        ring(f, 1040, 418, 70)
        text(f, [[("あなたの", WHITE), ("家", YELLOW), ("から", WHITE)], [("富士山", YELLOW), ("は見える？", WHITE)]], size=110,
             y=24, shade_alpha=120)
        save(finish(f), "F-your-home")
    if want("G"):  # 異変の枠: 愛川町から富士山へ赤い矢印と ×。「56kmなのに 富士山が 見えない町」
        g = frame("aikawa")
        dg = ImageDraw.Draw(g)
        for sgn in (1, -1):
            seg = [(1018 - 46, 392 - 46 * sgn), (1018 + 46, 392 + 46 * sgn)]
            dg.line(seg, fill=(0, 0, 0), width=30)
            dg.line(seg, fill=RED, width=20)
        text(g, [[("56km", YELLOW), ("なのに", WHITE)], [("富士山", YELLOW), ("が", WHITE)], [("見えない町", WHITE)]],
             size=110, width_frac=0.55)
        series_badge(g)
        save(finish(g), "G-anomaly-56km")
    if want("H"):  # 異変の枠: 伊勢市から富士山へ。「208km先から 富士山が 見える町」
        h = map_H()
        text(h, [[("208km", YELLOW), ("先から", WHITE)], [("富士山", YELLOW), ("が", WHITE)], [("見える町", WHITE)]],
             size=110, shade=True, shade_alpha=120, width_frac=0.5)
        series_badge(h)
        save(finish(h), "H-anomaly-208km")


if __name__ == "__main__":
    main()
