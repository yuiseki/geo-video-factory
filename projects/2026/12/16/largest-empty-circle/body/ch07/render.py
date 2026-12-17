"""Chapter 7 (人から最も遠い日本). Script: ../../script.md, section "7."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch07.mp4
    python3 render.py --stills 2   # out/stills.jpg

The CellMap raster stops at 30 N, so this chapter draws its own flat sea map: Japan's land from N03 (cached in
out/land.npz, made on the first run), every inhabited 1 km square of the 2020 census (common.mesh_sw) as a red-brown
dot, and a geodesic circle that grows from the island until it touches the nearest inhabited square (lit yellow).

Scenes (by the narration's lines; each picture is drawn WITHOUT subtitles and credit bar, cross-faded, then the
subtitles and the bar are drawn once):
  A  line 0-1  sea map south of Japan: the legend, then Okinotorishima's marker on its name
  B  line 2    a schematic card: the tide rises and only the two islets (北小島, 東小島) stay above the water
  C  line 3    the sea map again: a circle grows from Okinotorishima until it touches the square on Iwo To (yellow)
  D  line 4-5  Iwo To close up: the island and its one inhabited square, cards for 1,164 / 1944-07 / 2020 359
  E  line 6    the sea map: the whole circle with the neighbour's number
  F  line 7    Izu Islands: a circle from Sofugan touches the square on Aogashima (about 300 km)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import (W, H, ease, ramp, text, SEA, EMPTY, LIVED, RED, YELLOW, WHITE, PALE, DARK, CellMap)  # noqa: E402

ch = c.Chapter(7)
OKI = c.data("farthest_islets")[0]          # 沖ノ鳥島 (km_to_people 723.7)
SOFU = c.data("farthest_islets")[1]         # 孀婦岩 (301.2)
OKI_LL = (OKI["lon"], OKI["lat"])
SOFU_LL = (SOFU["lon"], SOFU["lat"])
EARTH_R = 6371.0088

WIDE = (136.5, 23.0, 38.5)
IWO = (141.284, 24.78, 10000.0)
IZU = (140.0, 30.6, 100.0)


# ---------------------------------------------------------------- geometry
def hav(lo1, la1, lo2, la2):
    p1, p2 = np.radians(la1), np.radians(la2)
    dl = np.radians(np.asarray(lo2) - lo1)
    return 2 * EARTH_R * np.arcsin(np.sqrt(np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2))


def nearest_square(lo, la):
    """(km to the nearest corner of the nearest inhabited square, its SW corner lon, lat)."""
    mlon, mlat = c.mesh_sw()
    best = (1e9, 0, 0)
    for dx in (0, 1 / 80):
        for dy in (0, 1 / 120):
            d = hav(lo, la, mlon + dx, mlat + dy)
            k = int(d.argmin())
            if d[k] < best[0]:
                best = (float(d[k]), float(mlon[k]), float(mlat[k]))
    return best


def geo_circle(lon, lat, r_km, n=360):
    th = np.linspace(0, 2 * math.pi, n + 1)
    dl = r_km / EARTH_R
    p1, l1 = math.radians(lat), math.radians(lon)
    p2 = np.arcsin(math.sin(p1) * math.cos(dl) + math.cos(p1) * math.sin(dl) * np.cos(th))
    l2 = l1 + np.arctan2(np.sin(th) * math.sin(dl) * math.cos(p1), math.cos(dl) - math.sin(p1) * np.sin(p2))
    return np.degrees(l2), np.degrees(p2)


NEAR_OKI = nearest_square(*OKI_LL)
NEAR_SOFU = nearest_square(*SOFU_LL)
R_OKI, R_SOFU = NEAR_OKI[0], NEAR_SOFU[0]
SQ_OKI = (NEAR_OKI[1], NEAR_OKI[2])          # SW corner of the square on Iwo To
SQ_SOFU = (NEAR_SOFU[1], NEAR_SOFU[2])       # SW corner of the square on Aogashima


# ---------------------------------------------------------------- land and the base maps
def build_land():
    """N03 rings south of 38.6 N, decimated to 0.002 degrees except the rings around Iwo To (full detail)."""
    rings = []
    for p in range(8, 48):
        gj = json.loads(next(c.N03.glob(f"N03-21_{p:02d}_210101.geojson")).read_text())
        for ft in gj["features"]:
            g = ft["geometry"]
            for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
                a = np.array(poly[0], float)
                if a[:, 1].min() > 38.6 or a[:, 1].max() < 20:
                    continue
                iwo = abs(a[:, 1].mean() - 24.78) < 0.3 and abs(a[:, 0].mean() - 141.3) < 0.3
                if not iwo:
                    s = np.round(a / 0.002).astype(np.int64)
                    a = a[np.r_[True, (np.diff(s, axis=0) != 0).any(1)]]
                    if len(a) < 3:
                        continue
                rings.append(a)
    off = np.cumsum([0] + [len(r) for r in rings])
    (HERE / "out").mkdir(exist_ok=True)
    np.savez_compressed(HERE / "out" / "land.npz", pts=np.concatenate(rings), off=off)


def load_land():
    p = HERE / "out" / "land.npz"
    if not p.exists():
        build_land()
    z = np.load(p)
    pts, off = z["pts"], z["off"]
    bb = np.array([[pts[off[i]:off[i + 1], 0].min(), pts[off[i]:off[i + 1], 0].max(),
                    pts[off[i]:off[i + 1], 1].min(), pts[off[i]:off[i + 1], 1].max()] for i in range(len(off) - 1)])
    return pts, off, bb


LAND = load_land()
MLON, MLAT = c.mesh_sw()
_bases: dict = {}


def base(view):
    """The sea map of a view (sea, land in EMPTY, every inhabited square in LIVED). Cached; callers copy()."""
    if view in _bases:
        return _bases[view]
    pts, off, bb = LAND
    clon, clat, ppd = view
    k = math.cos(math.radians(clat))
    x = W / 2 + (pts[:, 0] - clon) * ppd * k
    y = H / 2 - (pts[:, 1] - clat) * ppd
    SS = 1 if ppd > 2000 else 4                                # supersample the land, then box-filter (true shares)
    im = Image.new("RGB" if SS == 1 else "L", (W * SS, H * SS), SEA if SS == 1 else 0)
    d = ImageDraw.Draw(im)
    dlon, dlat = W / 2 / (ppd * k), H / 2 / ppd
    sel = np.where((bb[:, 1] > clon - dlon) & (bb[:, 0] < clon + dlon) & (bb[:, 3] > clat - dlat) & (bb[:, 2] < clat + dlat))[0]
    for i in sel:
        xy = list(zip((x[off[i]:off[i + 1]] * SS).tolist(), (y[off[i]:off[i + 1]] * SS).tolist()))
        if len(xy) >= 3:
            d.polygon(xy, fill=EMPTY if SS == 1 else 255, outline=(120, 110, 90) if ppd > 2000 else None)
    m = (np.abs(MLON - clon) < dlon + 0.05) & (np.abs(MLAT - clat) < dlat + 0.05)
    sx = W / 2 + (MLON[m] - clon) * ppd * k
    sy = H / 2 - (MLAT[m] + 1 / 120 - clat) * ppd              # top edge of the square
    wpx, hpx = ppd * k / 80, ppd / 120
    if SS == 1:                                                 # true size
        arr = np.array(im)
        for xx, yy in zip(sx, sy):
            x0, y0 = int(round(xx)), int(round(yy))
            x1, y1 = int(round(xx + wpx)), int(round(yy + hpx))
            arr[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = LIVED
    else:
        land = np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255.0
        cx, cy = sx + wpx / 2 - 0.5, sy + hpx / 2 - 0.5          # pixel-centre coordinates
        lived = np.zeros((H + 2, W + 2), np.float32)
        x0, y0 = np.floor(cx).astype(int), np.floor(cy).astype(int)
        fx, fy = cx - x0, cy - y0
        ok = (x0 >= 0) & (x0 < W) & (y0 >= 0) & (y0 < H)
        x0, y0, fx, fy = x0[ok], y0[ok], fx[ok], fy[ok]
        for dx_, wx in ((0, 1 - fx), (1, fx)):                   # bilinear splat of each square's true area (px^2)
            for dy_, wy in ((0, 1 - fy), (1, fy)):
                np.add.at(lived, (y0 + dy_, x0 + dx_), (wpx * hpx * wx * wy).astype(np.float32))
        lived = lived[:H, :W]
        lived = np.minimum(lived, 1.0)
        land = np.maximum(land, lived)
        f = lambda c_: np.array(c_, np.float32)
        arr = (f(SEA) * (1 - land)[..., None] + f(EMPTY) * (land - lived)[..., None] + f(LIVED) * lived[..., None])
        arr = np.clip(arr + 0.5, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    _bases[view] = out
    return out


def P(view, lon, lat):
    return CellMap.px(view, lon, lat)


def draw_geo_circle(d, view, lon, lat, r_km, width=10):
    """A circle (red, black edge) of r_km around lon, lat; returns the topmost y of its line."""
    if r_km < 0.5:
        return None
    lo, la = geo_circle(lon, lat, r_km)
    xy = [P(view, a, b) for a, b in zip(lo, la)]
    d.line(xy, fill=(0, 0, 0, 220), width=width + 6, joint="curve")
    d.line(xy, fill=RED + (255,), width=width, joint="curve")
    return min(p[1] for p in xy)


def pin(d, xy, r=9, fill=WHITE):
    d.ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=fill, outline=(0, 0, 0), width=3)


def lit_square(d, view, sw, t, t0, fill=True):
    """The inhabited square a circle touched, lit yellow (fill, outline, and a pulse when it is first lit)."""
    k = ramp(t, t0, 0.25)
    if k <= 0:
        return
    x0, y1 = P(view, sw[0], sw[1])
    x1, y0 = P(view, sw[0] + 1 / 80, sw[1] + 1 / 120)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = max(abs(x1 - x0), 12) / 2 + 2, max(abs(y1 - y0), 12) / 2 + 2
    pad = 26 * (1 - ease((t - t0) / 0.6))
    d.rectangle((cx - hx, cy - hy, cx + hx, cy + hy), fill=YELLOW + (int(255 * k),) if fill else None,
                outline=(0, 0, 0, 255), width=3)
    d.rectangle((cx - hx - pad - 6, cy - hy - pad - 6, cx + hx + pad + 6, cy + hy + pad + 6),
                outline=YELLOW + (int(255 * k),), width=5)


def dashed(d, a, b, fill, width=5, dash=18, gap=12, frac=1.0):
    full = math.hypot(b[0] - a[0], b[1] - a[1])
    L = full * frac
    if L < 1:
        return
    ux, uy = (b[0] - a[0]) / full, (b[1] - a[1]) / full
    s = 0.0
    while s < L:
        e = min(L, s + dash)
        d.line((a[0] + ux * s, a[1] + uy * s, a[0] + ux * e, a[1] + uy * e), fill=fill, width=width)
        s += dash + gap


def sq_centre(view, sw):
    return P(view, sw[0] + 1 / 160, sw[1] + 1 / 240)


# ---------------------------------------------------------------- the sea map (scenes A, C, E)
def sea_map(t):
    im = base(WIDE).copy()
    d = ImageDraw.Draw(im, "RGBA")
    c.legend(d, 72, 70)
    ox, oy = P(WIDE, *OKI_LL)
    t_name = ch.at(1, "オキノトリ")
    g0, g1 = ch.at(3, "オキノトリシマカラ"), ch.at(3, "ソノ")
    if t >= g0 - 0.3:                                           # the circle grows until it touches
        p = ease((t - g0) / (g1 - g0))
        top = draw_geo_circle(d, WIDE, *OKI_LL, R_OKI * p)
        if top is not None:
            text(d, (ox, top - 26), f"直径 約 {2 * R_OKI * p:,.0f} km", 48, anchor="ms", stroke=6)
    sqx, sqy = sq_centre(WIDE, SQ_OKI)
    tl = ch.at(3, "ナナヒャク")                                  # the distance: a yellow line to the square
    if t >= tl:
        dashed(d, (ox, oy), (sqx, sqy), YELLOW + (255,), 5, frac=ease((t - tl) / 0.7))
    lit_square(d, WIDE, SQ_OKI, t, g1)
    if t >= t_name - 0.1:                                       # the island's marker and name
        sc = c.pop(t, t_name, 0.45)
        pin(d, (ox, oy), 11 * sc)
        text(d, (ox - 26, oy + 4), "沖ノ鳥島", int(52 * sc), anchor="rm", stroke=6, alpha=ramp(t, t_name, 0.2))
        text(d, (ox - 26, oy + 54), "東京都", 36, anchor="rm", fill=PALE, stroke=5, alpha=ramp(t, t_name + 0.2, 0.3))
    ti = ch.at(3, "イオオトオニ")
    if t >= ti:
        text(d, (sqx + 40, sqy - 4), "硫黄島", 52, fill=YELLOW, anchor="lm", stroke=6, alpha=ramp(t, ti, 0.25))
    if t >= tl:
        c.card(d, 1250, 700, "いちばん近い人まで", "約 724 km", alpha=ramp(t, tl, 0.3), size=44)
    if ch.at(6) - 0.3 <= t < ch.at(7):                          # E: the neighbour (line 6)
        out = 1 - ramp(t, ch.at(7) - 0.5, 0.4)
        text(d, (1400, 330), "沖ノ鳥島の隣人は", 52, anchor="la", stroke=6, alpha=ramp(t, ch.at(6, "オキノトリシマノ"), 0.3) * out)
        text(d, (1400, 400), "724 km 先の", 64, anchor="la", stroke=6, alpha=ramp(t, ch.at(6, "ナナヒャク"), 0.3) * out)
        ts = ch.at(6, "サンビャク")
        text(d, (1400, 470), "359人", int(150 * c.pop(t, ts, 0.4)), fill=YELLOW, anchor="la", stroke=8,
             alpha=ramp(t, ts, 0.25) * out)
    return im


# ---------------------------------------------------------------- B: the tide (a schematic)
_sky = None


def sky():
    global _sky
    if _sky is None:
        top, bot = np.array([22, 22, 29]), np.array([47, 47, 54])
        ys = np.linspace(0, 1, H)[:, None]
        col = (top * (1 - ys) + bot * ys).astype(np.uint8)
        _sky = Image.fromarray(np.repeat(col[:, None, :], W, axis=1))
    return _sky


def tide_pic(t):
    im = sky().copy()
    d = ImageDraw.Draw(im, "RGBA")
    t_rise = ch.at(2, "マンチョオノ")
    lvl = 650 - 95 * ease((t - t_rise) / 3.2)               # water surface y: low tide 650, high tide 555
    d.polygon([(180, 1010), (420, 640), (520, 622), (1400, 622), (1500, 640), (1740, 1010)], fill=(86, 86, 93, 255))
    for cx in (780, 1160):                                  # the two islets (tiny; drawn large enough to read)
        d.polygon([(cx - 70, 626), (cx - 38, 536), (cx - 8, 512), (cx + 22, 520), (cx + 52, 560), (cx + 78, 626)],
                  fill=EMPTY + (255,), outline=(0, 0, 0, 255))
    surf = [(int(x), lvl + 7 * math.sin(x / 90 + t * 2.0) + 4 * math.sin(x / 37 - t * 1.3)) for x in range(0, W + 20, 20)]
    water = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(water)
    wd.polygon(surf + [(W, H), (0, H)], fill=(18, 60, 120, 175))
    wd.line(surf, fill=(150, 200, 255, 230), width=5)
    im = Image.alpha_composite(im.convert("RGBA"), water).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.card(d, 72, 70, "沖ノ鳥島", "東京都小笠原村", alpha=ramp(t, ch.at(2, "オキノトリシマワ"), 0.3), size=64)
    text(d, (96, 262), "日本の最南端の島", 52, anchor="la", stroke=6, alpha=ramp(t, ch.at(2, "サイナンタンノ"), 0.3))
    for cx, lab, key in ((780, "北小島", "キタ"), (1160, "東小島", "ヒガシコジマ")):
        a = ramp(t, ch.at(2, key), 0.3)
        if a > 0:
            d.line((cx - 8, 500, cx - 8, 450), fill=(255, 255, 255, int(220 * a)), width=3)
            text(d, (cx - 8, 438), lab, int(56 * c.pop(t, ch.at(2, key), 0.4)), anchor="ms", stroke=6, alpha=a)
    a = ramp(t, t_rise, 0.3)
    text(d, (1620, 470), "満潮", 72, anchor="ma", stroke=6, alpha=a)
    c.card(d, 520, 770, "海面の上に残るのは、2つの小島だけ", None, alpha=ramp(t, ch.at(2, "フタツノ"), 0.35), size=52)
    return im


# ---------------------------------------------------------------- D: Iwo To
def iwo_pic(t):
    im = base(IWO).copy()
    d = ImageDraw.Draw(im, "RGBA")
    lit_square(d, IWO, SQ_OKI, t, ch.at(4) - 0.1, fill=False)
    c.legend(d, 72, 760)
    c.card(d, 72, 70, "硫黄島", "東京都小笠原村", alpha=ramp(t, ch.at(4, "イオオトオニワ"), 0.3), size=64)
    k_old = 1 - ramp(t, ch.at(5) - 0.1, 0.3)
    if k_old > 0:
        t1, t2 = ch.at(4, "センヒャク"), ch.at(4, "キュウヒャク")
        text(d, (72, 260), "かつての島民", 44, anchor="la", stroke=5, alpha=ramp(t, t1, 0.3) * k_old, fill=PALE)
        text(d, (72, 308), "1,164人", 110, anchor="la", stroke=7, alpha=ramp(t, t1, 0.3) * k_old)
        text(d, (72, 440), "1944年7月", 72, anchor="la", stroke=6, alpha=ramp(t, t2, 0.3) * k_old)
        text(d, (72, 524), "本土へ疎開", 64, anchor="la", stroke=6, alpha=ramp(t, ch.at(4, "ホンドエ"), 0.3) * k_old)
    k = ramp(t, ch.at(5, "イマ"), 0.3)
    if k > 0:
        text(d, (72, 250), "いま常駐しているのは", 44, anchor="la", stroke=5, alpha=k, fill=PALE)
        for j, (lab, key) in enumerate((("海上自衛隊", "カイジョオ"), ("航空自衛隊", "コオクウ"), ("工事の関係者", "コオジ"))):
            text(d, (72, 306 + 70 * j), lab, 60, anchor="la", stroke=6, alpha=ramp(t, ch.at(5, key), 0.3))
        text(d, (72, 540), "2020年 国勢調査", 44, anchor="la", stroke=5, alpha=ramp(t, ch.at(5, "センニ"), 0.3), fill=PALE)
        ts = ch.at(5, "サンビャク")
        text(d, (72, 586), "359人", int(120 * c.pop(t, ts, 0.4)), fill=YELLOW, anchor="la", stroke=8, alpha=ramp(t, ts, 0.25))
    return im


# ---------------------------------------------------------------- F: Sofugan
def izu_pic(t):
    im = base(IZU).copy()
    d = ImageDraw.Draw(im, "RGBA")
    c.legend(d, 72, 70)
    sx, sy = P(IZU, *SOFU_LL)
    ax, ay = sq_centre(IZU, SQ_SOFU)
    text(d, (ax + 70, ay - 60), "伊豆諸島", 52, anchor="lm", stroke=6, alpha=ramp(t, ch.at(7, "イズショトオノ"), 0.3))
    t_name = ch.at(7, "ソオフガンデ")
    g0, g1 = ch.at(7, "ヒトノ"), ch.at(7, "マスマデ") + 0.4
    draw_geo_circle(d, IZU, *SOFU_LL, R_SOFU * ease((t - g0) / (g1 - g0)), width=9)
    tl = ch.at(7, "オヨソ")
    if t >= tl:
        dashed(d, (sx, sy), (ax, ay), YELLOW + (255,), 5, frac=ease((t - tl) / 0.5))
    lit_square(d, IZU, SQ_SOFU, t, g1 - 0.1)
    if t >= t_name - 0.1:
        sc = c.pop(t, t_name, 0.45)
        pin(d, (sx, sy), 11 * sc)
        text(d, (sx - 26, sy + 4), "孀婦岩", int(56 * sc), anchor="rm", stroke=6, alpha=ramp(t, t_name, 0.2))
    c.card(d, 72, 250, "2位  孀婦岩", None, alpha=ramp(t, t_name, 0.3), size=56)
    if t >= tl:
        text(d, ((sx + ax) / 2 + 24, (sy + ay) / 2 + 30), "約 300 km", 54, fill=YELLOW, anchor="lm", stroke=6, alpha=ramp(t, tl, 0.3))
    return im


# ---------------------------------------------------------------- timeline
BREAKS = [ch.at(2) - 0.15, ch.at(3) - 0.15, ch.at(4) - 0.15, ch.at(6) - 0.15, ch.at(7) - 0.15]
SCENES = [sea_map, tide_pic, sea_map, iwo_pic, sea_map, izu_pic]
XF = 0.5


def scene_credit(i):
    base_ = [c.CREDIT_CENSUS, c.CREDIT_N03]
    parts = [base_, ["沖ノ鳥島: 国土交通省 関東地方整備局"], base_,
             base_ + ["島民の疎開: 東京都福祉局"], base_, base_][i]
    return c.credits(*parts)


def picture(t):
    i = sum(t >= b for b in BREAKS)
    cur = SCENES[i](t)
    if i > 0 and t < BREAKS[i - 1] + XF:
        cur = c.blend(SCENES[i - 1](t), cur, (t - BREAKS[i - 1]) / XF)
    return cur, i


def frame(t):
    im, i = picture(t)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, scene_credit(i))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    print(f"R_oki {R_OKI:.1f} km, R_sofu {R_SOFU:.1f} km, breaks {[round(b, 1) for b in BREAKS]}, total {ch.total:.1f}")
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
