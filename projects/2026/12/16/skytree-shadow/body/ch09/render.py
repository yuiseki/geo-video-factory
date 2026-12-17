"""Chapter 9 of the body (../../script.md, ## 9.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch09.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)

Scenes (line numbers of out/ch09/lines.json):
  day3d   0-3   the day from above (city("day")): a red ring on the place 1 km from the tower that stays longest in
                the dark shadow (trial/out/shade50_minutes_grid.npy: east -630 m, north 770 m, 13.3 min), push in,
                the shadow crosses it, "13 分" on 13分です (frozen), then out again and the shadow sweeps round to 15:50
  chart   3-4   the longest time in the dark shadow by distance (PATH_AREA["shade_grid"]), 1 km in yellow, a cup noodle
  area    4     the 3D foot of the tower, darkened, with the cells in the dark shadow 60 min or more (2.0 ha), a card
  law     5     the law card: art. 56-2 (shade rule for buildings) is not applied to structures by art. 88
  photo   6-7   the tower and the Tobu Isesaki line (CC BY 4.0), the Tokyo EIA's conclusion
  end     8     the closing card

Where a ground point lands in city("day"): the render has no points_px.json, so the camera of opening/render.sh
("0,450,GZ" target, "170,60,3000" azimuth/elevation/distance, 35 mm lens on Blender's 36 mm sensor, 1920x1080) is
rebuilt here as a pinhole (proj below). Checked: the tower's foot (0, 0, 0) and top (0, 0, 634) land on the model.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(9)
W, H = C.W, C.H

# ---------------------------------------------------------------- the day camera (opening/render.sh) as a pinhole
_A, _E = math.radians(170), math.radians(60)
_T = np.array([0.0, 450.0, 0.0])
_P = _T + np.array([math.sin(_A) * math.cos(_E), math.cos(_A) * math.cos(_E), math.sin(_E)]) * 3000
_F = (_T - _P) / np.linalg.norm(_T - _P)
_R = np.cross(_F, [0, 0, 1.0]); _R /= np.linalg.norm(_R)
_U = np.cross(_R, _F)
_FP = 35 / 36 * W


def proj(e, n, z=0.0):
    """Scene metres (east, north, up from the tower's foot) -> pixel of city("day")."""
    v = np.array([e, n, z]) - _P
    return float(W / 2 + _FP * (v @ _R) / (v @ _F)), float(H / 2 - _FP * (v @ _U) / (v @ _F))


def zpt(p, z, c):
    """Where pixel p of the image goes after zoom_crop(img, z, *c)."""
    return (c[0] + (p[0] - c[0]) * z, c[1] + (p[1] - c[1]) * z)


# ---------------------------------------------------------------- the research's numbers
SG = C.PATH_AREA["shade_grid"]
BARS = [(lab, round(SG[k]["max_min_50pct"])) for lab, k in
        (("100 m", "100"), ("300 m", "300"), ("500 m", "500"), ("1 km", "1000"), ("1.5 km", "1500"))]
GRID = np.load(C.PROJ / "trial" / "out" / "shade50_minutes_grid.npy")    # 10 m cells, -1500..1500 m, [north, east]
_g = np.arange(-1500, 1500.1, 10.0)
GX, GY = np.meshgrid(_g, _g)
_ring = (np.hypot(GX, GY) > 990) & (np.hypot(GX, GY) <= 1010)
_i = int(np.argmax(np.where(_ring, GRID, -1)))
SPOT = (float(GX.flat[_i]), float(GY.flat[_i]))                          # the 1 km place with the longest shade
SPOT_PX = proj(*SPOT)
_cells = (GRID >= 60) & (np.hypot(GX, GY) > 40)
AREA = unary_union([box(x - 5, y - 5, x + 5, y + 5) for x, y in zip(GX[_cells], GY[_cells])])
AREA_HA = _cells.sum() * 100 / 1e4
FOOT = proj(0, 0)

CRED_3D = C.credits(C.CREDIT_PP, C.CREDIT_TOWER, C.CREDIT_SUN)
CRED_CHART = C.credits("影の計算: " + C.CREDIT_TOWER, C.CREDIT_SUN, "イラスト: いらすとや")
CRED_LAW = C.credits("法令: 建築基準法 第56条の2・第88条 (e-Gov 法令検索)")
CRED_PHOTO = C.credits("写真: くろふね / Wikimedia Commons (CC BY 4.0)",
                       "日影の予測: 東京都 環境影響評価 (業平橋押上地区開発事業)")
CRED_END = C.credits("影の計算: " + C.CREDIT_TOWER, C.CREDIT_SUN)

# ---------------------------------------------------------------- times (accent phrases of the narration)
T_RING = ch.at(1, "イチキロ")
T_PASS0 = ch.at(2, "コタエワ")
T_13 = ch.at(2, "サンプンデス")
T_SWEEP = ch.at(3, "カゲノ")
T_CHART = ch.at(3, "ウゴキツズケルノデ") + 0.6
T_AREA = ch.at(4, "イチジカン") - 0.3
T_NEAR = ch.at(4, "スグ")
T_2HA = ch.at(4, "ニヘクタアルダケデシタ")
T_LAW = ch.at(5) - 0.15
T_PHOTO = ch.at(6) - 0.15
T_END = ch.at(8) - 0.15

_cache: dict = {}


def day_img(jm):
    k = round(jm, 1)
    if k not in _cache:
        if len(_cache) > 40:
            _cache.pop(next(iter(_cache)))
        _cache[k] = C.city("day").at(k).convert("RGBA")
    return _cache[k]


_once: dict = {}


def once(name, make):
    if name not in _once:
        _once[name] = make()
    return _once[name]


# ---------------------------------------------------------------- day3d: 0 .. T_CHART
ZMAX = 1.9
ZC = (SPOT_PX[0] * 0.75 + FOOT[0] * 0.25, SPOT_PX[1] * 0.8 + FOOT[1] * 0.2)   # zoom centre: the spot, a bit of the tower


def day3d_state(t):
    """(jst minutes, zoom) at time t."""
    m0, m1, m2, m3, mE = 8 * 60 + 10, 8 * 60 + 36, 8 * 60 + 47, 9 * 60 + 3, 15 * 60 + 50
    if t < T_RING:
        jm = m0 + (m1 - m0) * C.ease(t / T_RING)
    elif t < T_PASS0:
        jm = m1 + (m2 - m1) * (t - T_RING) / (T_PASS0 - T_RING)
    elif t < T_13:
        jm = m2 + (m3 - m2) * C.ease((t - T_PASS0) / (T_13 - T_PASS0))
    elif t < T_SWEEP + 0.3:
        jm = m3                                             # frozen on the answer
    else:
        jm = m3 + (mE - m3) * C.ease((t - T_SWEEP - 0.3) / (T_CHART - T_SWEEP - 0.6))
    z = 1 + (ZMAX - 1) * C.ease((t - T_RING - 0.4) / 4.5)
    if t > T_SWEEP:
        z = ZMAX - (ZMAX - 1) * C.ease((t - T_SWEEP) / 1.6)
    return min(jm, mE), z


def scene_day3d(t, d):
    jm, z = day3d_state(t)
    base = C.zoom_crop(day_img(jm), z, *ZC)
    C.clock_label(d, jm, alpha=C.ramp(t, 0.2, 0.4))
    if t >= T_RING:
        x, y = zpt(SPOT_PX, z, ZC)
        r = (26 + 16 * (z - 1)) * C.pop(t, T_RING)
        C.ring(d, x, y, r, alpha=C.ramp(t, T_RING, 0.15))
        a = C.ramp(t, T_RING + 0.45, 0.3) * (1 - C.ramp(t, T_SWEEP, 0.4))
        C.text(d, (x, y + r + 22), "塔から 1 km", 48, fill=C.YELLOW, alpha=a, stroke=6, ink_at="mt")
        if t < T_SWEEP + 0.6:                                    # the tower, named while we are close
            fx, fy = zpt(FOOT, z, ZC)
            if fy < H - 140:
                C.text(d, (fx + 40, fy - 10), "東京スカイツリー", 44, alpha=a, stroke=6, ink_at="lm")
    if t >= T_13 - 0.05:                                         # the answer, held still
        a = C.ramp(t, T_13 - 0.05, 0.15) * (1 - C.ramp(t, T_SWEEP + 0.2, 0.4))
        if a > 0.01:
            x0, y0 = 1180, 330
            C.card(d, (x0, y0, x0 + 600, y0 + 330), a)
            C.text(d, (x0 + 300, y0 + 40), "黒い影に入る時間", 44, alpha=a, ink_at="mt")
            C.text(d, (x0 + 300, y0 + 105), "長くても", 40, fill=C.PALE, alpha=a, ink_at="mt")
            C.text(d, (x0 + 300, y0 + 250), "13 分", int(150 * C.pop(t, T_13 - 0.05)), fill=C.YELLOW, alpha=a,
                   ink_at="mm")
    return base, CRED_3D


# ---------------------------------------------------------------- chart
def scene_chart(t, d):
    base = once("bg", C.dark_bg).copy()
    a = C.ramp(t, T_CHART, 0.35)
    C.text(d, (W / 2, 96), "塔からの距離と、黒い影に入る最長の時間", 60, alpha=a, ink_at="mt")
    C.text(d, (W / 2, 190), "冬至の 8 時から 16 時、1 か所ごとに", 40, fill=C.PALE, alpha=a, ink_at="mt")
    grow = C.ease((t - T_CHART - 0.3) / 1.2)
    rows = [(lab, v, C.YELLOW if lab == "1 km" else C.GREY) for lab, v in BARS]
    C.hbars(d, 140, 290, 1300, rows, BARS[0][1], row_h=112, size=48, fmt="{:.0f} 分", alpha=a, grow=grow,
            label_w=260)
    # the cup noodle beside the 1 km bar: 13 minutes is about four 3-minute noodles
    ta = T_CHART + 1.8
    if t >= ta:
        al = C.ramp(t, ta, 0.4)
        cup = once("cup", lambda: C.irasutoya("cup_noodle.png", 170))
        cy = 290 + 3 * 112 + 56
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.paste(cup, (900, int(cy - 90 + C.bob(t))), cup)
        if al < 1:
            lay.putalpha(Image.eval(lay.getchannel("A"), lambda v: int(v * al)))
        base.alpha_composite(lay)
        C.text(d, (1120, cy), "カップ麺 4 杯分ほど", 42, alpha=al, ink_at="lm")
    return base, CRED_CHART


# ---------------------------------------------------------------- area: the 60-minute cells at the tower's foot
AZ = 2.7
_q = proj(AREA.centroid.x, AREA.centroid.y)                 # the area's centre goes to (700, 470) of the frame
AC = ((700 - AZ * _q[0]) / (1 - AZ), (470 - AZ * _q[1]) / (1 - AZ))


def area_bg():
    im = C.zoom_crop(C.city("day").at(12 * 60).convert("RGBA"), AZ, *AC)
    return Image.eval(im.convert("RGB"), lambda v: int(v * 0.55)).convert("RGBA")


def area_poly():
    geoms = getattr(AREA, "geoms", [AREA])
    return [[zpt(proj(x, y), AZ, AC) for x, y in g.exterior.coords] for g in geoms]


def scene_area(t, d):
    base = once("area_bg", area_bg).copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    al = C.ramp(t, T_NEAR - 0.2, 0.5)
    pts_all = []
    for pts in once("area_poly", area_poly):
        ld.polygon(pts, fill=(0, 0, 0, int(200 * al)))
        ld.line(pts + [pts[0]], fill=C.WHITE + (int(255 * al),), width=4)
        pts_all += pts
    base.alpha_composite(lay)
    fx, fy = zpt(FOOT, AZ, AC)
    C.text(d, (fx - 50, 140), "東京スカイツリー", 46, stroke=6, ink_at="rm", alpha=C.ramp(t, T_AREA, 0.3))
    if pts_all and t >= T_NEAR:
        xs, ys = zip(*pts_all)
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 40
        C.ring(d, cx, cy, r * C.pop(t, T_NEAR), alpha=C.ramp(t, T_NEAR, 0.15))
    a = C.ramp(t, T_AREA, 0.35)
    x0, y0 = 1270, 230
    C.card(d, (x0, y0, x0 + 600, y0 + 560), a)
    C.text(d, (x0 + 300, y0 + 50), "冬至の 8 時から 16 時に", 40, fill=C.PALE, alpha=a, ink_at="mt")
    C.text(d, (x0 + 300, y0 + 120), "1 時間以上", 64, fill=C.YELLOW, alpha=a, ink_at="mt")
    C.text(d, (x0 + 300, y0 + 210), "スカイツリーの影に", 44, alpha=a, ink_at="mt")
    C.text(d, (x0 + 300, y0 + 270), "入る場所", 44, alpha=a, ink_at="mt")
    if t >= T_2HA:
        C.text(d, (x0 + 300, y0 + 440), f"約 {AREA_HA:.0f} ha", int(130 * C.pop(t, T_2HA)),
               alpha=C.ramp(t, T_2HA, 0.15), ink_at="mm")
    return base, CRED_3D


# ---------------------------------------------------------------- law
def building_icon(d, cx, by, a):
    A = int(255 * a)
    d.rectangle((cx - 90, by - 300, cx + 90, by), fill=(150, 160, 180, A), outline=(0, 0, 0, A), width=5)
    for r in range(6):
        for c in range(3):
            x = cx - 66 + c * 50
            y = by - 276 + r * 46
            d.rectangle((x, y, x + 32, y + 26), fill=(57, 57, 64, A))


def tower_icon(d, cx, by, a):
    A = int(255 * a)
    d.polygon([(cx, by - 360), (cx - 42, by), (cx + 42, by)], fill=C.WHITE + (A,), outline=(0, 0, 0, A), width=5)
    for yy, hw in ((by - 260, 28), (by - 205, 24)):                 # the two decks
        d.rectangle((cx - hw, yy - 12, cx + hw, yy + 12), fill=C.WHITE + (A,), outline=(0, 0, 0, A), width=4)


def scene_law(t, d):
    base = once("bg", C.dark_bg).copy()
    t1, t2 = ch.at(5, "タテモノノ"), ch.at(5, "デンパトオニワ")
    t3, t4 = ch.at(5, "ケンチクキジュンホオノ"), ch.at(5, "コオサクブツダカラデス")
    a1 = C.ramp(t, t1 - 0.2, 0.35)
    C.text(d, (W / 2, 90), "建物の日影規制", 84, alpha=a1, ink_at="mt")
    C.text(d, (W / 2, 205), "建築基準法 第56条の2", 52, fill=C.PALE, alpha=a1, ink_at="mt")
    by = 650
    building_icon(d, 560, by, a1)
    C.text(d, (560, by + 30), "建物", 52, alpha=a1, ink_at="mt")
    a2 = C.ramp(t, t2, 0.35)
    tower_icon(d, 1360, by, a2)
    C.text(d, (1360, by + 30), "電波塔", 52, alpha=a2, ink_at="mt")
    C.text(d, (1360 + 80, by - 300), "日影規制は", 46, fill=C.RED, alpha=a2, ink_at="lm")
    C.text(d, (1360 + 80, by - 230), "及ばない", 60, fill=C.RED, alpha=a2, ink_at="lm")
    a3 = C.ramp(t, t3, 0.35)
    C.text(d, (W / 2, 820), "第88条 (工作物への準用) に、第56条の2 は入らない", 46, alpha=a3, ink_at="mt")
    if t >= t4:
        s = int(48 * C.pop(t, t4))
        C.text(d, (1360, by + 100), "= 工作物", s, fill=C.WHITE, alpha=C.ramp(t, t4, 0.15), ink_at="mt")
    return base, CRED_LAW


# ---------------------------------------------------------------- photo
def scene_photo(t, d):
    img = once("photo", lambda: C.photo("skytree_genmori_tobu10000.jpg"))
    base = C.photo_frame(img, t, T_PHOTO, T_END, zoom=(1.0, 1.10), focus=(0.4, 0.75))
    ta = ch.at(6, "トオキョオトノ")
    a = C.ramp(t, ta - 0.2, 0.35)
    if a > 0.01:
        C.card(d, (60, 60, 900, 230), a)
        C.text(d, (90, 112), "東京都の環境影響評価", 52, alpha=a, ink_at="lm")
        C.text(d, (90, 186), "業平橋押上地区開発事業", 40, fill=C.PALE, alpha=a, ink_at="lm")
    tb, tc = ch.at(7, "トオジニ"), ch.at(7, "センロノ")
    b = C.ramp(t, tb - 0.1, 0.35)
    if b > 0.01:
        x0, y0 = 1020, 260
        C.card(d, (x0, y0, x0 + 840, y0 + 340), b)
        C.text(d, (x0 + 420, y0 + 40), "冬至に 4 時間以上の日影は", 48, alpha=b, ink_at="mt")
        c = C.ramp(t, tc, 0.2)
        C.text(d, (x0 + 420, y0 + 150), "東武伊勢崎線の", 60, alpha=c, ink_at="mt")
        C.text(d, (x0 + 420, y0 + 240), "線路内まで", int(64 * C.pop(t, tc)), fill=C.RED, alpha=c, ink_at="mt")
    return base, CRED_PHOTO


# ---------------------------------------------------------------- end card
def scene_end(t, d):
    base = once("bg", C.dark_bg).copy()
    t1, t2, t3 = ch.at(8, "タカサ"), ch.at(8, "トオクマデ"), ch.at(8, "イッカショニワ")
    a = C.ramp(t, T_END, 0.4)
    C.card(d, (360, 150, W - 360, 860), a)
    C.text(d, (W / 2, 230), "高さ 634 m の塔の影", 72, alpha=C.ramp(t, t1, 0.35), ink_at="mt")
    C.text(d, (W / 2, 370), "遠くまで伸びても", 56, fill=C.PALE, alpha=C.ramp(t, t2, 0.35), ink_at="mt")
    a3 = C.ramp(t, t3, 0.35)
    C.text(d, (W / 2, 500), "1 か所にとどまるのは", 56, alpha=a3, ink_at="mt")
    C.text(d, (W / 2, 640), "塔から 1 km で 長くても 13 分", 72, fill=C.YELLOW, alpha=a3, ink_at="mt")
    C.text(d, (W / 2, 770), f"1 時間以上は 約 {AREA_HA:.0f} ha だけ", 48, fill=C.PALE, alpha=a3, ink_at="mt")
    return base, CRED_END


SCENES = [(T_CHART, scene_day3d), (T_AREA, scene_chart), (T_LAW, scene_area), (T_PHOTO, scene_law),
          (T_END, scene_photo), (1e9, scene_end)]


def frame(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for t_end, fn in SCENES:
        if t < t_end:
            base, cred = fn(t, d)
            break
    base = base.convert("RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cred)
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    print("spot (e, n) m:", SPOT, "px:", SPOT_PX, "60-min area ha:", AREA_HA, "bars:", BARS)
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch09.mp4"))
