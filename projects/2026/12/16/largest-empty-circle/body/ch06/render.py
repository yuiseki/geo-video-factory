"""Chapter 6 (平野の中の空白). Script: ../../script.md, section "6."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch06.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines; scenes draw no subtitles, the subtitles and credit bar are drawn once at the end):
  A  日本全図 (CellMap): land above 100 m darkened (elevation raster elev_z8.npy)
  B  関東平野 (CellMap): 霞ヶ浦 (a lake surface, yellow ring), a zoom to 渡良瀬遊水地 with its red circle,
     cards "33 km2 / 4県" and "1906年 谷中村", the label 旧谷中村跡
  C  羽田空港 and 夢洲: flat 地理院 photo mosaics (seamlessphoto, cached tiles) with the circle and its diameter
     (the 3D renderer shows seams and sea artefacts over Tokyo bay, so a flat photo is used)
  D  矢臼別演習場 (CellMap, 道東): circle, card 約168 km2
  E  大潟村 (the opening's aerial renderer): circle, 総合中心地 in yellow (labels follow the circle's colour in the frame)
  F  大潟富士 versus 富士山 (a chart of heights, drawn from 0)
"""
from __future__ import annotations

import argparse
import math
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageStat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text  # noqa: E402

ch = c.Chapter(6)
LOW = c.data("lowland")
YAUSU = LOW["japan"][0]                                   # 矢臼別演習場 (厚岸町)
OGATA = LOW["japan"][4]                                   # 大潟村
WATA = LOW["kanto"][2]                                    # 渡良瀬遊水地 (栃木市)
KASUMI = LOW["kanto"][0]                                  # 霞ヶ浦 (lake surface, excluded)
HANEDA = LOW["tokyo"][0]
YUME = LOW["osaka"][0]
CENTRE_SOGO = (139.96, 40.019)                            # 総合中心地 (OSM 字中央)
TILES = c.REPO / "tmp" / ".cache" / "gsi" / "seamlessphoto"
CREDIT_ELEV = "標高: 国土地理院"
CREDIT_PHOTO = "空中写真: 国土地理院 (地理院タイル)"

MAP = c.CellMap()
_view_cache: dict = {}


def cell_view(view):
    k = (round(view[0], 5), round(view[1], 5), round(view[2], 2))
    if k not in _view_cache:
        if len(_view_cache) > 3:
            _view_cache.pop(next(iter(_view_cache)))
        _view_cache[k] = MAP.view(*view)
    return _view_cache[k].copy()


def label(d, xy, s, size=40, fill=c.WHITE, anchor="mm", alpha=1.0):
    text(d, xy, s, size, fill=fill, anchor=anchor, alpha=alpha, stroke=6, bold=True)


# ---------------------------------------------------------------- A: Japan with the land above 100 m darkened
_dim: dict = {}


def japan_dim():
    """(base RGBA, darkening mask 0..1) of the JAPAN view. The mask is the CellMap's own pipeline run on a 0/1 raster of
    land above 100 m (elev_z8.npy is on the 46 N / 122 E, 1/480 x 1/320 degree grid of radius_1km.npz; the CellMap's box
    starts 192 rows and 2048 columns inside it)."""
    if not _dim:
        a = np.load(c.CACHE / "radius_1km.npz")["idx"]
        elev = np.load(c.CACHE / "elev_z8.npy")
        i, j = np.divmod(a, 32 * 320)
        i, j = i - 192, j - 2048
        ok = (i >= 0) & (j >= 0) & (i < MAP.c.shape[0]) & (j < MAP.c.shape[1]) & (elev > 100)
        g = np.zeros(MAP.c.shape, np.uint8)
        g[i[ok], j[ok]] = 1
        mv = c.CellMap(g).view(*c.JAPAN)
        m = (np.asarray(mv.convert("RGB"))[..., 0].astype(np.float32) - c.SEA[0]) / (c.EMPTY[0] - c.SEA[0])
        _dim["mask"] = np.clip(m, 0, 1)
        _dim["base"] = np.asarray(MAP.view(*c.JAPAN).convert("RGB")).astype(np.float32)
    return _dim["base"], _dim["mask"]


def scene_japan(t):
    base, mask = japan_dim()
    u = ramp(t, ch.at(0, "ヤマノ"), 1.6)
    arr = base * (1 - 0.78 * u * mask[..., None])
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, ch.at(1, "ヒョオコオ"), 0.4)
    if a > 0:
        x, y = 72, 70
        d.rounded_rectangle((x - 20, y - 18, x + 640, y + 150), 16, fill=(22, 22, 29, int(220 * a)),
                            outline=(150, 166, 200, int(255 * a)), width=2)
        d.rectangle((x, y + 8, x + 40, y + 48), fill=(70, 66, 62, int(255 * a)), outline=(0, 0, 0, int(255 * a)), width=3)
        text(d, (x + 62, y), "標高 100 m を超える土地", 38, alpha=a, bold=True)
        d.rectangle((x, y + 78, x + 40, y + 118), fill=c.EMPTY + (int(255 * a),), outline=(0, 0, 0, int(255 * a)), width=3)
        text(d, (x + 62, y + 70), "標高 100 m 以下の土地", 38, alpha=a, bold=True)
    return im


# ---------------------------------------------------------------- B: Kanto, 渡良瀬遊水地
WAT_VIEW = (WATA["lon"], WATA["lat"] - 0.003, 7600.0)
KANTO_V = (c.KANTO[0], c.KANTO[1], 585.0)
T_ZOOM0 = ch.at(2, "カントオヘエヤノ")
T_ZOOM1 = ch.at(2, "チョッケエ") + 0.8


def view_kanto(t):
    if t < T_ZOOM0:
        return (c.KANTO[0], c.KANTO[1], 520.0 + 65.0 * ease((t - 11.8) / (T_ZOOM0 - 11.8)))
    if t < T_ZOOM1:
        return c.lerp_view(KANTO_V, WAT_VIEW, (t - T_ZOOM0) / (T_ZOOM1 - T_ZOOM0))
    return (WAT_VIEW[0], WAT_VIEW[1], WAT_VIEW[2] * (1 + 0.04 * ease((t - T_ZOOM1) / 22.0)))


def scene_kanto(t):
    v = view_kanto(t)
    im = cell_view(v)
    d = ImageDraw.Draw(im, "RGBA")
    # 霞ヶ浦 is a lake surface: a yellow ring while the narration says "湖を除くと"
    a = ramp(t, ch.at(2, "ミズウミオ"), 0.4) * (1 - ramp(t, T_ZOOM0 + 0.3, 0.5))
    if a > 0:
        cx, cy = c.CellMap.px(v, KASUMI["lon"], KASUMI["lat"])
        rpx = 9.0 / 110.95 * v[2]
        d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=c.YELLOW + (int(255 * a),), width=4)
        label(d, (cx, cy + rpx + 14), "霞ヶ浦 (湖面)", 44, c.YELLOW, "ma", a)
    # the red circle of 渡良瀬遊水地 on its name, the diameter on "直径"
    ca = ramp(t, ch.at(2, "ワタラセ"), 0.5)
    if ca > 0:
        lab = "直径 3 km" if t >= ch.at(2, "チョッケエ") else None
        c.CellMap.circle(d, v, WATA["lon"], WATA["lat"], WATA["r_land_1km"], alpha=ca, width=12, label=lab, size=52)
    la = ramp(t, T_ZOOM1 - 1.5, 0.5)
    if la > 0:
        d.rounded_rectangle((52, 292, 620, 442), 16, fill=(22, 22, 29, int(220 * la)),
                            outline=(150, 166, 200, int(255 * la)), width=2)
    c.legend(d, 72, 316, alpha=la)
    a3 = ramp(t, ch.at(3, "ヨッツノ"), 0.4) * (1 - ramp(t, ch.at(4, "ヤナカムラ") - 0.3, 0.3))
    if a3 > 0:
        c.card(d, 72, 70, "33 km²", "栃木・群馬・埼玉・茨城の4県にまたがる", alpha=a3, size=96)
    a4 = ramp(t, ch.at(4, "ヤナカムラ"), 0.4)
    if a4 > 0:
        c.card(d, 72, 70, "1906年", "谷中村、廃村", alpha=a4, size=96)
        cx, cy = c.CellMap.px(v, WATA["lon"], WATA["lat"])
        label(d, (cx, cy + 14), "旧谷中村跡", 34, c.YELLOW, "mm", a4)
    na = ramp(t, ch.at(2, "ワタラセ"), 0.4)
    if na > 0 and t >= T_ZOOM0:
        cx, cy = c.CellMap.px(v, WATA["lon"], WATA["lat"])
        rpx = WATA["r_land_1km"] / 110.95 * v[2]
        label(d, (cx, cy + rpx + 50), "渡良瀬遊水地", 46, c.YELLOW, "mm", na)
    return im


# ---------------------------------------------------------------- C: flat photo mosaics (地理院 seamlessphoto)
def merc(lon, lat, z):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(z, x, y):
    f = TILES / str(z) / str(x) / f"{y}.jpg"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        time.sleep(1.0)
        req = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg",
                                     headers={"User-Agent": "geo-video-factory (research video)"})
        try:
            f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        except Exception as e:  # a missing tile stays grey
            print("tile", z, x, y, e, file=sys.stderr)
            return None
    im = Image.open(f).convert("RGB")
    st = ImageStat.Stat(im)
    if max(st.stddev) < 8 and st.mean[0] > 50:      # a few sea tiles are a flat light grey (no photo): make them sea
        im = Image.new("RGB", im.size, (23, 53, 54))
    a = np.asarray(im).astype(np.int16)             # the flat grey of a missing photo inside a mixed tile
    grey = (np.abs(a - np.array([65, 79, 85])) < 7).all(-1)
    if grey.any():
        a[grey] = (23, 53, 54)
        im = Image.fromarray(a.astype(np.uint8))
    return im


def mosaic(lon, lat, z, wpx, hpx):
    cx, cy = merc(lon, lat, z)
    x0, y0 = cx - wpx / 2, cy - hpx / 2
    im = Image.new("RGB", (int(wpx), int(hpx)), (70, 70, 77))
    for ty in range(int(y0 // 256), int((y0 + hpx) // 256) + 1):
        for tx in range(int(x0 // 256), int((x0 + wpx) // 256) + 1):
            t_ = tile(z, tx, ty)
            if t_ is not None:
                im.paste(t_, (int(tx * 256 - x0), int(ty * 256 - y0)))
    return im


def paint_sea(im, lon, lat, z, prefs):
    """Outside the N03 land polygons the photo is sea: paint it one colour (the photo's sea has tile stripes)."""
    from PIL import ImageFilter
    cx, cy = merc(lon, lat, z)
    x0, y0 = cx - im.width / 2, cy - im.height / 2
    mk = Image.new("L", im.size, 0)
    dm = ImageDraw.Draw(mk)
    for pc in prefs:
        for ring in c.pref_outline(pc):
            pts = [(merc(lo, la, z)[0] - x0, merc(lo, la, z)[1] - y0) for lo, la in ring[::2] + ring[-1:]]
            if max(x for x, _ in pts) < 0 or min(x for x, _ in pts) > im.width:
                continue
            if max(y for _, y in pts) < 0 or min(y for _, y in pts) > im.height:
                continue
            dm.polygon(pts, fill=255)
    mk = mk.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(5))
    return Image.composite(im, Image.new("RGB", im.size, (23, 53, 54)), mk)


_mos: dict = {}


def scene_photo(t, key, site, z, s, name, size_label, t_draw, t_name, prefs=()):
    """A mosaic around the circle's centre at tile zoom z, shown at scale s (screen px per mosaic px) with a slow push."""
    if key not in _mos:
        _mos[key] = paint_sea(mosaic(site["lon"], site["lat"], z, W / s + 80, 1500 / s), site["lon"], site["lat"], z, prefs)
    mos = _mos[key]
    mpp = 156543.03 * math.cos(math.radians(site["lat"])) / 2 ** z
    k = s * (1 + 0.08 * ease((t - (t_draw - 4)) / 16.0))
    px, py, cy = mos.width / 2, mos.height / 2, 440
    box = (px - (W / 2) / k, py - cy / k, px + (W / 2) / k, py + (H - cy) / k)
    im = mos.crop(tuple(int(round(b)) for b in box)).resize((W, H), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    rpx = site["r_land_1km"] * 1000 / mpp * k
    a = ramp(t, t_draw, 0.5)
    if a > 0:
        for wdt, col in ((16, (0, 0, 0, int(200 * a))), (11, c.RED + (int(255 * a),))):
            d.ellipse((W / 2 - rpx, cy - rpx, W / 2 + rpx, cy + rpx), outline=col, width=wdt)
        label(d, (W / 2, cy - rpx - 30), size_label, 52, c.WHITE, "ms", a)
    na = ramp(t, t_name, 0.4)
    if na > 0:
        label(d, (W / 2, cy + rpx + 56), name, 48, c.YELLOW, "mm", na)
    return im


def scene_haneda(t):
    return scene_photo(t, "haneda", HANEDA, 15, 0.85, "羽田空港", "直径 2.7 km", ch.at(5, "ハネダクウコオ"),
                       ch.at(5, "ハネダクウコオ"), (13, 14, 12))


def scene_yume(t):
    return scene_photo(t, "yume", YUME, 16, 0.8, "夢洲", "直径 1.6 km", ch.at(5, "ユメ"), ch.at(5, "ユメ"), (27, 28))


# ---------------------------------------------------------------- D: 矢臼別演習場
YAU_VIEW = (YAUSU["lon"], YAUSU["lat"] - 0.02, 2000.0)
T_D0 = ch.at(6) - 0.3


def scene_yausu(t):
    v = c.lerp_view(c.HOKKAIDO, YAU_VIEW, (t - T_D0) / 4.6)
    if t > T_D0 + 4.6:
        v = (YAU_VIEW[0], YAU_VIEW[1], YAU_VIEW[2] * (1 + 0.08 * ease((t - T_D0 - 4.6) / 12.0)))
    im = cell_view(v)
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, ch.at(6, "ヤウスベツ"), 0.5)
    if a > 0:
        lab = "直径 15 km" if t >= ch.at(6, "チョッケエ") else None
        cx, cy, rpx = c.CellMap.circle(d, v, YAUSU["lon"], YAUSU["lat"], YAUSU["r_land_1km"], alpha=a, width=12,
                                       label=lab, size=52)
        label(d, (cx, cy + rpx + 52), "矢臼別演習場", 48, c.YELLOW, "mm", a)
    a7 = ramp(t, ch.at(7, "ヒャク"), 0.4)
    if a7 > 0:
        c.card(d, 72, 70, "約168 km²", "自衛隊の演習場で最も広い", alpha=a7, size=96)
    return im


# ---------------------------------------------------------------- E: 大潟村 (aerial)
T_E0 = 73.0
T_E1 = ch.at(11) + 0.6
D_E = T_E1 - T_E0
_aer: dict = {}


def ogata_frames():
    if "f" not in _aer:
        t_circle = ch.at(8, "オオガタムラデス")
        t_sogo = ch.at(9, "ソオゴオ")
        f0, f1 = (t_circle - T_E0) / D_E, (t_circle + 1.6 - T_E0) / D_E
        g0, g1 = (t_sogo - T_E0) / D_E, (t_sogo + 1.2 - T_E0) / D_E
        ov = [{"type": "line", "coords": c.circle_coords(OGATA["lon"], OGATA["lat"], OGATA["r_land_1km"]),
               "color": "#ff2b2b", "width": 14, "draw": [f0, f1]},
              {"type": "line", "coords": c.circle_coords(CENTRE_SOGO[0], CENTRE_SOGO[1], 1.1),
               "color": "#ffee54", "width": 10, "draw": [g0, g1]}]
        _aer["f"] = c.aerial(HERE, "ogata", D_E, c.cam([139.99, 39.968], 11.45, 34, 0),
                             c.cam([139.985, 39.963], 11.85, 40, 8), ov, exaggeration=1.5)
    return _aer["f"]


def bbox_of(arr, test):
    m = test(arr)
    if m.sum() < 40:
        return None
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max(), ys.max()


def scene_ogata(t):
    im = c.aerial_frame(ogata_frames(), T_E0, t)
    d = ImageDraw.Draw(im, "RGBA")
    arr = np.asarray(im.convert("RGB"))[::2, ::2].astype(np.int16)
    red = bbox_of(arr, lambda a: (a[..., 0] > 235) & (a[..., 1] < 75) & (a[..., 2] < 75))
    yel = bbox_of(arr, lambda a: (a[..., 0] > 235) & (a[..., 1] > 205) & (a[..., 2] < 90))
    if red:
        x0, y0, x1, y1 = [int(v) * 2 for v in red]
        na = ramp(t, ch.at(8, "オオガタムラデス"), 0.4)
        label(d, ((x0 + x1) / 2, (y0 + y1) / 2 + 40), "大潟村", 56, c.YELLOW, "mm", na)
        da = ramp(t, ch.at(8, "チョッケエ"), 0.4)
        label(d, ((x0 + x1) / 2, y0 - 34), "直径 10 km", 52, c.WHITE, "ms", da)
    if yel:
        x0, y0, x1, y1 = [int(v) * 2 for v in yel]
        sa = ramp(t, ch.at(9, "ソオゴオ"), 0.4)
        label(d, (x0 - 22, (y0 + y1) / 2), "総合中心地", 48, c.YELLOW, "rm", sa)
    return im


# ---------------------------------------------------------------- F: 大潟富士 and 富士山, heights from 0
def scene_fuji(t):
    im, d = c.canvas()
    base_y, full = 780, 480
    xa, xb, bw = 400, 1080, 220
    d.line((300, base_y, 1640, base_y), fill=c.PALE + (255,), width=4)
    text(d, (1640, base_y + 10), "海抜 0 m", 36, fill=c.PALE, anchor="ra", bold=True)
    t0 = ch.at(11, "フジト") - 0.3
    a0 = ramp(t, t0, 0.5)
    a2 = ramp(t, ch.at(11, "フジサンノ"), 0.5)
    a3 = ramp(t, ch.at(11, "サンチョオノ"), 0.5)
    text(d, (W / 2, 50), "大潟富士", 80, anchor="ma", alpha=a0, stroke=5)
    if a0 > 0:
        h = full * ease((t - t0) / 1.2)
        d.rectangle((xa, base_y - h, xa + bw, base_y), fill=c.GREY + (255,))
        text(d, (xa + bw / 2, base_y + 16), "富士山", 44, anchor="ma", alpha=a0, bold=True)
        text(d, (xa + bw / 2, base_y - h - 14), "3,776 m", 56, anchor="ms", alpha=a0, bold=True)
        d.rectangle((xb, base_y - 5, xb + bw, base_y), fill=c.HILITE + (int(255 * a0),))
        text(d, (xb + bw / 2, base_y + 16), "大潟富士", 44, anchor="ma", alpha=a0, bold=True)
        text(d, (xb + bw / 2, base_y - 30), "3.776 m", 56, fill=c.HILITE, anchor="ms", alpha=a0, bold=True)
    if a2 > 0:
        c.card(d, 760, 170, "1000分の1", "大潟富士は富士山の", alpha=a2, title_col=c.YELLOW, size=84)
    if a3 > 0:
        c.card(d, 760, 440, "山頂の標高 0 m", "大潟富士の山頂は海抜 0 m", alpha=a3, size=60)
    return im


# ---------------------------------------------------------------- the timeline
SCENES = [  # (start, fn, credit)
    (0.0, scene_japan, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, CREDIT_ELEV)),
    (ch.at(2) - 0.2, scene_kanto, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
    (ch.at(5) - 0.3, scene_haneda, c.credits(CREDIT_PHOTO)),
    (ch.at(5, "オオサカフノ") - 0.2, scene_yume, c.credits(CREDIT_PHOTO)),
    (T_D0, scene_yausu, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
    (T_E0, scene_ogata, c.credits(c.CREDIT_MAP)),
    (ch.at(11) - 0.2, scene_fuji, c.credits(c.CREDIT_MAP)),
]
FADE = 0.5


def frame(t):
    k = max(i for i, s in enumerate(SCENES) if t >= s[0])
    start, fn, cr = SCENES[k]
    im = fn(t)
    if k > 0 and t < start + FADE:
        u = (t - start) / FADE
        im = c.blend(SCENES[k - 1][1](t), im, u)
        if u < 0.5:
            cr = SCENES[k - 1][2]
    im = im.copy()
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, cr)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        ogata_frames()
        print(c.render(frame, ch, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
