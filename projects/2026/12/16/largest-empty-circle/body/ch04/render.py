"""Chapter 4 (本州、四国、九州の空白). Script: ../../script.md, section "4."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch04.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (boundaries B; pictures are cross-faded WITHOUT subtitles, subtitles and credit bar are drawn once at the end):
  1  CellMap: Honshu, zoom into the Asahi circle (Niigata/Yamagata outlines), diameter 30 km, national 5th
  2  aerial: Okumiomote dam lake inside the Asahi circle; cards 三面 / 奥三面ダム
  3  photo: Shirakami beech (CC BY 3.0), cards 2nd, World Heritage 1993
  4  aerial: Tsugaru dam lake inside the Shirakami circle; 179 households
  5a CellMap: Honshu's three circles, zoom to the Southern Alps circle
  5b aerial: the opening's Southern Alps cut, diameter 26 km
  6a aerial: Tokuyama lake, continuing the opening's last camera
  6b cards: 466 households as dots, 1987 merged into Fujihashi village
  7  chart: four 1st circles at one scale (44, 30, 14, 14 km), dashed one third of Hokkaido
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from PIL import ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text  # noqa: E402

ch = c.Chapter(4)
RANK = c.data("rank")
ASAHI = RANK["island_本州_land"][0]
SHIRAKAMI = next(e for e in RANK["japan_land_1km"] if e["city"] == "鰺ヶ沢町")
ALPS = RANK["prefectures_land"]["22"][0]
GIFU = RANK["prefectures_land"]["21"][0]
SHIKOKU = RANK["island_四国_land"][0]
KYUSHU = RANK["island_九州_land"][0]
HOKKAIDO = RANK["japan_land_1km"][0]
RING = "#ff2b2b"
BORDER = (220, 226, 240)

# ---------------------------------------------------------------- timing
B = [0.0,
     ch.at(2) - 0.15,                                # 1 -> 2 aerial Okumiomote
     ch.at(4) - 0.25,                                # 2 -> 3 photo
     ch.at(5) - 0.2,                                 # 3 -> 4 aerial Tsugaru
     ch.at(6) - 0.2,                                 # 4 -> 5a map
     ch.at(6, "ミナミアルプスデス") - 0.4,             # 5a -> 5b alps aerial
     ch.at(7) - 0.2,                                 # 5b -> 6a Tokuyama
     ch.at(8) - 0.2,                                 # 6a -> 6b dots
     ch.at(9) - 0.2,                                 # 6b -> 7 chart
     ch.total]
FADE = 0.2


# ---------------------------------------------------------------- helpers
_view_cache: dict = {}
_cm = None


def cellmap(view):
    """A copy of the cached CellMap picture of a view (never draw on the cached one)."""
    global _cm
    if _cm is None:
        _cm = c.CellMap()
    k = tuple(round(v, 3) for v in view)
    if k not in _view_cache:
        if len(_view_cache) > 12:
            _view_cache.pop(next(iter(_view_cache)))
        _view_cache[k] = _cm.view(*view)
    return _view_cache[k].copy()


def shown(t, a, b=None, d=0.25):
    v = ramp(t, a, d)
    if b is not None:
        v *= 1 - ramp(t, b, d)
    return v


def card_at(d, t, x, y, title, sub, a, b=None, **kw):
    al = shown(t, a, b)
    if al > 0.02:
        c.card(d, x, y, title, sub, alpha=al, **kw)


def outline(d, view, pref, col, width=4):
    for ring in c.pref_outline(pref):
        pts = [c.CellMap.px(view, lo, la) for lo, la in ring[::2]]
        if len(pts) > 2:
            d.line(pts + [pts[0]], fill=tuple(col) + (255,), width=width)


def legend_bottom(d):
    c.legend(d, x=72, y=770)


# ---------------------------------------------------------------- scene 1: Asahi on the CellMap
V_OVER = (138.2, 37.8, 190.0)
V_ASAHI = (139.79, 38.33, 1400.0)


def s1(t):
    t_z0, t_z1 = ch.at(1, "ホンシュウノ"), ch.at(1, "サカイ") + 0.1
    u = min(1.0, max(0.0, (t - t_z0) / (t_z1 - t_z0)))
    view = tuple(round(v, 3) for v in c.lerp_view(V_OVER, V_ASAHI, u))
    im = cellmap(view)
    d = ImageDraw.Draw(im, "RGBA")
    for pref, a0 in ((15, ch.at(1, "ニイガタケント")), (6, ch.at(1, "ヤマガタケンノ"))):
        a = ramp(t, a0, 0.3) * ramp(u, 0.5, 0.4)
        if a > 0.02:
            outline(d, view, pref, tuple(int(30 + (v - 30) * a) for v in BORDER))
    a_ring = ramp(t, ch.at(1, "イチイワ"), 0.4)
    cx, cy, rpx = c.CellMap.circle(d, view, ASAHI["lon"], ASAHI["lat"], ASAHI["r_land_1km"], alpha=a_ring, width=12) \
        if a_ring > 0.02 else (0, 0, 0)
    a_l = ramp(t, ch.at(1, "チョッケエ") - 0.1, 0.3)
    if a_l > 0.02:
        text(d, (cx, cy - rpx - 28), "直径 30 km", 56, anchor="ms", alpha=a_l, stroke=6)
    if u > 0.5:
        for s, a0, lon, lat in (("新潟県", ch.at(1, "ニイガタケント"), 139.50, 38.58), ("山形県", ch.at(1, "ヤマガタケンノ"), 140.10, 38.58)):
            x, y = c.CellMap.px(view, lon, lat)
            text(d, (x, y), s, 52, anchor="mm", alpha=ramp(t, a0, 0.3) * ramp(u, 0.5, 0.4), stroke=6)
    a_n = ramp(t, ch.at(1, "アサヒサンチノ"), 0.3)
    if a_n > 0.02:
        text(d, (cx, cy), "朝日山地", 64, fill=c.YELLOW, anchor="mm", alpha=a_n, stroke=7)
    card_at(d, t, 72, 60, "全国 5位", None, ch.at(1, "ゼンコクデワ"), size=72)
    legend_bottom(d)
    return im


# ---------------------------------------------------------------- aerial cuts
_aerials: dict = {}


def aerials():
    if _aerials:
        return _aerials

    def r(e):
        return [{"type": "line", "coords": c.circle_coords(e["lon"], e["lat"], e["r_land_1km"]), "color": RING, "width": 14}]

    t0 = B[1] - FADE
    _aerials["mio"] = (t0, c.aerial(HERE, "okumiomote", B[2] + FADE + 0.1 - t0,
                                    c.cam([139.79, 38.27], 10.3, 56, 8), c.cam([139.75, 38.265], 11.2, 58, 18), r(ASAHI), 1.5))
    t0 = B[3] - FADE
    _aerials["tsu"] = (t0, c.aerial(HERE, "tsugaru", B[4] + FADE + 0.1 - t0,
                                    c.cam([140.12, 40.43], 10.3, 56, 4), c.cam([140.17, 40.49], 11.1, 58, 342), r(SHIRAKAMI), 1.5))
    _aerials["alps"] = (B[5] - FADE, c.opening_cut("alps"))
    t0 = B[6] - FADE
    _aerials["tok"] = (t0, c.aerial(HERE, "tokuyama2", B[7] + FADE + 0.1 - t0,
                                    c.cam([136.44, 35.70], 11.25, 56, 328), c.cam([136.43, 35.69], 11.9, 58, 316), r(GIFU), 1.5))
    return _aerials


def aerial_scene(key, t):
    t0, frames = aerials()[key]
    return c.aerial_frame(frames, t0, t)


def s2(t):
    im = aerial_scene("mio", t)
    d = ImageDraw.Draw(im, "RGBA")
    card_at(d, t, 72, 60, "三面", "集落", ch.at(2, "ミオモテト"), ch.at(2, "ヨンジュウ") - 0.25)
    card_at(d, t, 72, 60, "三面 42戸 150人", "ダムの建設で村を閉じた", ch.at(2, "ヨンジュウ"), ch.at(3) - 0.2)
    card_at(d, t, 72, 250, "1985年 閉村", None, ch.at(2, "セン"), ch.at(3) - 0.2, title_col=c.YELLOW)
    card_at(d, t, 72, 60, "奥三面ダム", "2001年 完成", ch.at(3, "オクミオモテダムノ"), ch.at(3, "ミズウミノ") + 0.35)
    card_at(d, t, 72, 60, "湖の底に 奥三面遺跡群", "縄文時代を中心とする", ch.at(3, "ミズウミノ") + 0.6)
    return im


def s4(t):
    im = aerial_scene("tsu", t)
    d = ImageDraw.Draw(im, "RGBA")
    card_at(d, t, 72, 60, "津軽ダムの湖", "白神山地の円の中", ch.at(5, "ツガルダムノ"), ch.at(5, "スナコセト") - 0.25)
    card_at(d, t, 72, 60, "砂子瀬と川原平", "津軽ダムの建設で", ch.at(5, "スナコセト"))
    card_at(d, t, 72, 250, "179世帯 移転", None, ch.at(5, "ヒャク"), title_col=c.YELLOW, size=64)
    return im


def s5b(t):
    im = aerial_scene("alps", t)
    d = ImageDraw.Draw(im, "RGBA")
    card_at(d, t, 72, 60, "本州 3位 南アルプス", "静岡県 静岡市葵区", ch.at(6, "ミナミアルプスデス"), ch.at(6, "チョッケエワ") - 0.25)
    card_at(d, t, 72, 60, "直径 26 km", "静岡県 南アルプス", ch.at(6, "チョッケエワ"), size=72)
    return im


def s6a(t):
    im = aerial_scene("tok", t)
    d = ImageDraw.Draw(im, "RGBA")
    card_at(d, t, 72, 60, "岐阜県 1位", "揖斐川町 直径 24 km", ch.at(7, "ギフケンノ"))
    card_at(d, t, 72, 270, "徳山湖", None, ch.at(7, "トクヤマコガ"), ch.at(7, "ソオチョスイヨオリョオワ") - 0.25)
    card_at(d, t, 72, 270, "総貯水容量 約6億6千万 m³", None, ch.at(7, "ソオチョスイヨオリョオワ"))
    card_at(d, t, 72, 400, "日本一", None, ch.at(7, "ニホンイチデス"), title_col=c.YELLOW, size=72)
    return im


# ---------------------------------------------------------------- scene 5a: Honshu's three circles
V_HONSHU = (138.1, 36.2, 420.0)
V_ALPS = (ALPS["lon"], ALPS["lat"], 1300.0)


def s5a(t):
    z0, z1 = ch.at(6, "ホンシュウノ"), B[5] + 0.1
    u = min(1.0, max(0.0, (t - z0) / (z1 - z0)))
    view = tuple(round(v, 3) for v in c.lerp_view(V_HONSHU, V_ALPS, u))
    im = cellmap(view)
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, ch.at(6, "ホンシュウノ"), 0.3)
    cx, cy, rpx = c.CellMap.circle(d, view, ALPS["lon"], ALPS["lat"], ALPS["r_land_1km"], alpha=a, width=12)
    text(d, (cx, cy - rpx - 22), "本州 3位", 72, fill=c.YELLOW, anchor="ms", alpha=ramp(t, ch.at(6, "サンイガ"), 0.3), stroke=7)
    legend_bottom(d)
    return im


# ---------------------------------------------------------------- scene 3: Shirakami photo
_photo = None


def s3(t):
    global _photo
    if _photo is None:
        _photo = c.photo("commons:400_years_old_beech_(400年ブナ)_-_panoramio.jpg")
    im = c.photo_frame(_photo, t, B[2], B[3], zoom=(1.0, 1.1), focus=(0.5, 0.35))
    d = ImageDraw.Draw(im, "RGBA")
    card_at(d, t, 72, 60, "本州 2位 白神山地", "青森県 鰺ヶ沢町 直径 26 km", ch.at(4, "ニイワ"), ch.at(4, "セン") - 0.3)
    card_at(d, t, 72, 60, "1993年 世界自然遺産", "屋久島とともに、日本で最初", ch.at(4, "セン"), size=56)
    return im


# ---------------------------------------------------------------- scene 6b: 466 households
ORDER = list(range(466))
random.Random(4).shuffle(ORDER)
RANKS = {k: i for i, k in enumerate(ORDER)}


def s6b(t):
    im, d = c.canvas()
    text(d, (W / 2, 80), "徳山村", 80, anchor="mm", alpha=ramp(t, ch.at(8, "トクヤマムラノ"), 0.3))
    t_c0, t_c1 = ch.at(8, "ヨンヒャク"), ch.at(8, "ロクセタイワ") + 0.3
    t_g0, t_g1 = ch.at(8, "スベテムラオ"), ch.at(8, "トクヤマムラワ") - 0.2
    n = int(466 * ease((t - t_c0) / (t_c1 - t_c0)))
    for k in range(min(n, 466)):
        x, y = 372 + (k % 34) * 36, 165 + (k // 34) * 36
        gone = ease((t - (t_g0 + (t_g1 - t_g0) * 0.7 * RANKS[k] / 466)) / 0.4)
        r = 13
        if gone < 0.99:
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * (1 - gone) + 4 * gone) for v in c.PALE) + (255,))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(90, 98, 118, 255), width=2)
    t_m = ch.at(8, "セン")
    if t < t_m:
        t_s = ch.at(8, "スベテムラオ")
        if t < t_s:
            text(d, (W / 2, 790), "466世帯", 96, fill=c.YELLOW, anchor="mm", alpha=ramp(t, ch.at(8, "ロクセタイワ"), 0.3))
        else:
            text(d, (W / 2, 790), "466世帯 すべて移転", 96, fill=c.YELLOW, anchor="mm")
    else:
        text(d, (W / 2, 745), "1987年", 84, fill=c.YELLOW, anchor="mm", alpha=ramp(t, t_m, 0.3))
        text(d, (W / 2, 825), "藤橋村に編入", 60, anchor="mm", alpha=ramp(t, ch.at(8, "フジハシムラニ"), 0.3))
    return im


# ---------------------------------------------------------------- scene 7: the four first circles at one scale
SC = 12.0      # px per km
CY = 370


def dashed(d, cx, cy, r, col, width=8, n=48, alpha=1.0):
    for wd, cl in ((width + 8, (0, 0, 0)), (width, tuple(col))):
      for k in range(0, n, 2):
        d.arc((cx - r, cy - r, cx + r, cy + r), 360 * k / n, 360 * (k + 1) / n, fill=tuple(cl) + (int(255 * alpha),), width=wd)


def s7(t):
    im, d = c.canvas()
    items = [("北海道", HOKKAIDO, B[8]), ("本州", ASAHI, B[8] + 0.35),
             ("四国", SHIKOKU, ch.at(9, "シコクノ")), ("九州", KYUSHU, ch.at(9, "キュウシュウノ"))]
    gap = 100
    ws = [2 * e["r_land_1km"] * SC for _, e, _ in items]
    x = (W - sum(ws) - gap * 3) / 2
    centres = []
    for w in ws:
        centres.append((x + w / 2, CY, w / 2))
        x += w + gap
    for (name, e, a0), (cx, cy, r) in zip(items, centres):
        a = ramp(t, a0, 0.4)
        if a < 0.02:
            continue
        rr = r * (0.9 + 0.1 * ease((t - a0) / 0.4))
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=c.EMPTY + (int(255 * a),))
        d.ellipse((cx - rr - 3, cy - rr - 3, cx + rr + 3, cy + rr + 3), outline=(0, 0, 0, int(200 * a)), width=16)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c.RED + (int(255 * a),), width=10)
        text(d, (cx, 690), name, 52, anchor="mm", alpha=a)
        a_d = a if name in ("北海道", "本州") else min(a, ramp(t, ch.at(9, "チョッケエワ"), 0.3))
        text(d, (cx, 752), "直径", 40, fill=c.PALE, anchor="mm", alpha=a_d)
        text(d, (cx, 815), f"{c.diameter(e['r_land_1km'])} km", 60, anchor="mm", alpha=a_d)
    third = 2 * HOKKAIDO["r_land_1km"] * SC / 3 / 2
    a3 = ramp(t, ch.at(10, "サンブンノ") - 0.2, 0.35)
    if a3 > 0.02:
        hx, hy, _ = centres[0]
        dashed(d, hx, hy, third, c.YELLOW, 8, alpha=a3)
        text(d, (hx, hy), "3分の1", 56, fill=c.YELLOW, anchor="mm", alpha=a3, stroke=6)
    a4 = ramp(t, ch.at(10, "イチニモ"), 0.35)
    if a4 > 0.02:
        for k in (2, 3):
            cx, cy, r = centres[k]
            dashed(d, cx, cy, third, c.YELLOW, 6, n=36, alpha=a4)
    return im


# ---------------------------------------------------------------- compose
SCENES = [s1, s2, s3, s4, s5a, s5b, s6a, s6b, s7]
CRED = [c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_N03),
        c.credits(c.CREDIT_MAP, "三面・奥三面ダム: 新潟県"),
        c.credits("写真: Ocavis Leechroot / Wikimedia Commons (CC BY 3.0)", "世界遺産: 環境省"),
        c.credits(c.CREDIT_MAP, "津軽ダム: 東北地方整備局"),
        c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND),
        c.credits(c.CREDIT_MAP),
        c.credits(c.CREDIT_MAP, "徳山ダム: 中部地方整備局"),
        c.credits("徳山ダム: 中部地方整備局", "e-Stat"),
        c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)]


def frame(t):
    k = sum(1 for b in B[1:-1] if t >= b)
    pic = None
    for j in range(1, len(SCENES)):
        if B[j] - FADE <= t < B[j] + FADE:
            u = (t - (B[j] - FADE)) / (2 * FADE)
            pic = c.blend(SCENES[j - 1](t).convert("RGB"), SCENES[j](t).convert("RGB"), u).convert("RGBA")
            break
    if pic is None:
        pic = SCENES[k](t).convert("RGBA")
    d = ImageDraw.Draw(pic, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, CRED[k])
    return pic


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    aerials()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch04.mp4"))


if __name__ == "__main__":
    main()
