"""4. 法律と役所の境目 (線 4/11 NTT、5/11 経済産業局).

    python render.py            # candidates/ch04.mp4
    python render.py --stills   # candidates/stills.jpg
    python render.py --at 12 40 # single frames

Scenes (times are voice.wav seconds; word times were read from silences in voice.wav):
  map    0.0-9.3   列島。前の 3 本を細く、「NTTの東日本の区域」で青の線を北から引き、線の東を青で薄く塗る
  card   9.3-21.9  法律の名前と、17 の都道県の名前を北から順に (北海道と東北、関東、新潟・山梨・長野)
  map   21.9-28.0  中部。名古屋、愛知県、静岡県の県境を灯し、「NTTでは西日本」の札
  card  28.0-35.9  NTTの線の東 6255万人、西 6360万人 (数え上がる)
  chart 35.9-50.3  横棒 4 本目 (49.6%)、目盛りを 46〜54% に寄せて、NTT の棒と 50% の点線の差「105万人」
  map   50.3-85.0  中部。水色の線を北から引き、関東経済産業局の 1都10県を灯す。静岡県へ寄り、
                   富士川で電気の線の東を黄で塗り、「電気は関東経済産業局」「電気は中部経済産業局」
  card  85.0-94.0  経済産業局の線の東 6618万人、西 5997万人
  chart 94.0-end   横棒 5 本目 (52.5%)、5 本の先が 48.9〜52.5% の帯にそろう
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403
from common import CACHE, LINES  # noqa: E402

from shapely.geometry import LineString, box  # noqa: E402

CHAP = 4
META = load_lines(CHAP)
LN = META["lines"]
TOTAL = META["total"]

PREV = ["freq", "istl", "dialect"]
LIT = ["freq", "istl", "dialect", "ntt", "meti"]
MAP_CREDIT = POP_CREDIT + " / " + LINE_CREDIT
LAW_CREDIT = "日本電信電話株式会社等に関する法律 (e-Gov 法令検索)"
METI_CREDIT = "関東経済産業局「関東経済産業局管轄区域」 / " + MAP_CREDIT

BLUE = LINES["ntt"][0]
CYAN = LINES["meti"][0]
WHITE = (255, 255, 255)

# word times (from silencedetect on voice.wav)
T_NTT = LN[1]["start"]                # 「NTTの東日本の区域は、…」: the 4th line is named
T_NTT_EAST = 5.55
T_HOKKAIDO, T_TOHOKU, T_KANTO = 13.48, 14.55, 15.46
T_NIIGATA, T_YAMANASHI, T_NAGANO, T_17 = 16.52, 17.48, 18.46, 19.47
T_NAGOYA, T_AICHI, T_SHIZ, T_NISHI = 22.33, 24.25, 25.59, 26.55
T_E1, T_W1, T_PCT1 = 30.30, 33.20, 36.35
T_HALF, T_KONO, T_SA, T_105 = 41.30, 44.86, 46.86, 48.34
T_METI = LN[6]["start"]               # 「5本目は、経済産業省の…経済産業局の区域です。」
T_KANTOKYOKU, T_1TO6 = 57.19, 59.48
T_PREF = {"15": (61.44, "新潟"), "19": (62.43, "山梨"), "20": (63.41, "長野"), "22": (64.23, "静岡")}
T_1TO10 = 65.67
T_TOKORO, T_SHIZ_UCHI, T_FUJI, T_CITIES, T_CHUBU = 68.28, 70.70, 72.44, 74.74, 77.29
T_HITOTSU, T_TOOTTE = 80.48, 82.78
T_E2, T_W2, T_PCT2 = 88.14, 91.10, 94.45
T_KOKOMADE, T_RANGE = 97.26, 98.74

KANTO7 = ["08", "09", "10", "11", "12", "13", "14"]

CAM_JAPAN = (137.6, 37.7, 62)
CAM_NTT = (138.4, 36.7, 105)
CAM_CHUBU = (137.95, 35.65, 175)
CAM_METI = (138.9, 36.45, 175)
CAM_SHIZ = (138.3, 35.0, 430)


# ---------- helpers ----------

def draw_cut(frame: Image.Image, cam, lid: str, top: float, bottom: float, width: float, alpha: float = 1.0,
             glow: bool = True) -> None:
    """Draw the part of a line between latitudes bottom..top (reveals north to south as bottom falls)."""
    if alpha <= 0 or top <= bottom:
        return
    col = LINES[lid][0]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    clip = box(120, bottom, 160, top)
    for pts in line_parts()[lid]:
        g = LineString(pts).intersection(clip)
        geoms = [g] if g.geom_type == "LineString" else list(getattr(g, "geoms", []))
        for gg in geoms:
            if gg.geom_type != "LineString" or gg.is_empty:
                continue
            sp = [to_screen(cam, *p) for p in gg.coords]
            if len(sp) > 1:
                if glow:
                    d.line(sp, fill=(0, 0, 0, int(150 * alpha)), width=int(width + 5), joint="curve")
                d.line(sp, fill=col + (int(255 * alpha),), width=int(round(width)), joint="curve")
    frame.paste(ov, (0, 0), ov)


def reveal(t, t0, t1, top=37.05, bottom=34.55):
    """Latitude of the south end of a line being drawn from the north, t0..t1."""
    return lerp(top, bottom, ramp(t, t0, t1))


@lru_cache(None)
def pref_polys() -> dict:
    gj = json.loads((CACHE / "land.geojson").read_text())
    out = {}
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out[f["properties"]["pref"]] = [p[0] for p in polys if len(p[0]) > 30]
    return out


def pref_outline(frame, cam, codes, alpha, fill_alpha=0.0, width=3):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for code in codes:
        for ring in pref_polys()[code]:
            sp = [to_screen(cam, *c) for c in ring]
            if fill_alpha > 0:
                d.polygon(sp, fill=(255, 255, 255, int(255 * fill_alpha * alpha)))
    for code in codes:
        for ring in pref_polys()[code]:
            d.line([to_screen(cam, *c) for c in ring], fill=(255, 255, 255, int(220 * alpha)), width=width,
                   joint="curve")
    frame.paste(ov, (0, 0), ov)


def label(frame, cam, lon, lat, text, alpha=1.0, size=36, colour=WHITE, xy=None):
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    text_box(d, xy or to_screen(cam, lon, lat), text, size=size, fill=colour)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def label2(frame, xy, rows, alpha=1.0):
    """A two-row label box at a screen point: [(text, size, colour), ...]."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    widths = [d.textlength(t, font=font(s)) for t, s, _ in rows]
    hs = [s * 1.35 for _, s, _ in rows]
    bw, bh = max(widths) + 40, sum(hs) + 24
    x, y = xy
    d.rounded_rectangle((x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2), radius=12, fill=(22, 22, 29, 210))
    cy = y - bh / 2 + 12
    for (t, s, c), h in zip(rows, hs):
        d.text((x, cy + h / 2), t, font=font(s), fill=c, anchor="mm")
        cy += h
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def plain_bg() -> Image.Image:
    return _plain().copy()


@lru_cache(None)
def _plain() -> Image.Image:
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    r = np.sqrt(x ** 2 * 0.6 + (y - 0.45) ** 2)
    k = np.clip(1.25 - r, 0.5, 1.0)[..., None]
    top = np.array([22, 22, 29], np.float32)
    return Image.fromarray((np.ones((H, W, 1), np.float32) * top * k).astype(np.uint8))


def man_r(n: int) -> str:
    """common.man rounded to the nearest 10,000 (the narration rounds: 6254.8万 -> 6255万人)."""
    return man(int(round(n / 10000)) * 10000)


# ---------- the east-share chart with a movable scale ----------

def chart_z(frame: Image.Image, lids, grow=None, lo=0.0, hi=100.0, dim=None, band=None, ticks_alpha=1.0):
    """common.chart's look, with the axis running lo..hi %. dim {lid: alpha} fades bars; band (a, b, u) shades
    a..b %. Returns the geometry so a scene can draw marks on it."""
    grow = grow or {}
    dim = dim or {}
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    X0, X1, Y0 = 430, 1300, 150
    rowh = min(74, 760 / max(len(lids), 1))
    d.rounded_rectangle((90, 70, 1490, Y0 + rowh * len(lids) + 90), radius=20, fill=(22, 22, 29, 215))
    d.text((130, 118), "東の人口の割合", font=font(40), fill=(255, 255, 255), anchor="ls")
    yb = Y0 + rowh * len(lids) + 10
    xv = lambda v: X0 + (X1 - X0) * (min(max(v, lo), hi) - lo) / (hi - lo)
    if band and band[2] > 0:
        a, b, u = band
        d.rectangle((xv(a), Y0 - 10, xv(a) + (xv(b) - xv(a)) * ease(u), yb), fill=(255, 255, 255, int(46 * u)))
    for v in (lo, 50, hi):
        txt = f"{v:.0f}%"
        d.text((xv(v), yb + 34), txt, font=font(24, bold=True), fill=(170, 178, 196, int(255 * ticks_alpha)),
               anchor="mm")
    x50 = xv(50)
    for y in range(int(Y0 - 10), int(yb), 14):
        d.line((x50, y, x50, y + 7), fill=(220, 220, 230, 200), width=2)
    rows = {}
    for i, lid in enumerate(lids):
        cy = Y0 + rowh * i + rowh / 2
        col, short, _ = LINES[lid]
        a = dim.get(lid, 1.0)
        u = grow.get(lid, 1.0)
        v = lo + (share(lid) - lo) * ease(u) if lo > 0 else share(lid) * ease(u)
        d.text((X0 - 24, cy), short, font=font(30, bold=True), fill=(255, 255, 255, int(255 * a)), anchor="rm")
        bh = rowh * 0.56
        if u > 0:
            d.rectangle((X0, cy - bh / 2, xv(v), cy + bh / 2), fill=col + (int(255 * a),))
        if u > 0.6:
            d.text((xv(v) + 14, cy), f"{share(lid):.1f}%", font=font(30), fill=col + (int(255 * a),), anchor="lm")
        rows[lid] = (cy, bh, xv(share(lid)))
    frame.paste(ov, (0, 0), ov)
    return rows, x50, yb


# ---------- scenes ----------

def scene_ntt_intro(t):
    cam = cam_lerp(CAM_JAPAN, CAM_NTT, ramp(t, T_NTT + 1.0, 9.6))
    f = night(cam)
    f = tint(f, cam, "ntt", ramp(t, T_NTT_EAST, T_NTT_EAST + 0.8))
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_cut(f, cam, "ntt", 37.05, reveal(t, T_NTT + 0.4, T_NTT + 2.4, bottom=35.1), 6)
    label(f, cam, 140.6, 39.6, "NTT東日本の区域", alpha=ramp(t, T_NTT_EAST + 0.3, T_NTT_EAST + 0.6), size=40,
          colour=BLUE)
    return f, MAP_CREDIT


def law_items():
    """[(name, row, col_x, appear_time)] in the law's order (north to south)."""
    items = []
    cellw = 165
    row_names = [["北海道", "青森", "岩手", "宮城", "秋田", "山形", "福島"],
                 ["茨城", "栃木", "群馬", "埼玉", "千葉", "東京", "神奈川"],
                 ["新潟", "山梨", "長野"]]
    times = [[T_HOKKAIDO] + [T_TOHOKU + 0.09 * i for i in range(6)],
             [T_KANTO + 0.09 * i for i in range(7)],
             [T_NIIGATA, T_YAMANASHI, T_NAGANO]]
    for r, (names, ts) in enumerate(zip(row_names, times)):
        n = len(names)
        for c, (nm, tt) in enumerate(zip(names, ts)):
            items.append((nm, r, 860 + (c - (n - 1) / 2) * cellw, tt))
    return items


def scene_law(t):
    f = plain_bg()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((230, 110, 1490, 850), radius=22, fill=(22, 22, 29, 215))
    d.text((860, 200), "日本電信電話株式会社等に関する法律", font=font(54), fill=WHITE, anchor="mm")
    a = ramp(t, 10.2, 10.6)
    d.text((860, 286), "NTT東日本の区域", font=font(42), fill=BLUE + (int(255 * a),), anchor="mm")
    k = 0
    for nm, r, x, tt in law_items():
        u = ramp(t, tt, tt + 0.25)
        if u <= 0:
            continue
        k += t >= tt + 0.12
        y = 420 + r * 118 + 14 * (1 - u)
        d.rounded_rectangle((x - 74, y - 44, x + 74, y + 44), radius=12, fill=(45, 45, 52, int(255 * u)),
                            outline=BLUE + (int(255 * u),), width=3)
        d.text((x, y), nm, font=font(44), fill=(255, 255, 255, int(255 * u)), anchor="mm")
    if k:
        s = 1 + 0.18 * math.sin(math.pi * ramp(t, T_17, T_17 + 0.5))
        d.text((860, 770), f"{k}都道県", font=font(int(56 * s)), fill=WHITE, anchor="mm")
    f.paste(ov, (0, 0), ov)
    return f, LAW_CREDIT


def scene_west(t):
    cam = CAM_CHUBU
    f = night(cam)
    f = tint(f, cam, "ntt", 1.0)
    for lid in PREV:
        draw_line(f, cam, lid, width=3, alpha=0.55)
    draw_line(f, cam, "ntt", width=6)
    pref_outline(f, cam, ["23"], ramp(t, T_AICHI, T_AICHI + 0.3))
    pref_outline(f, cam, ["22"], ramp(t, T_SHIZ, T_SHIZ + 0.3))
    pin(f, cam, 136.906, 35.181, "名古屋", alpha=ramp(t, T_NAGOYA, T_NAGOYA + 0.3), offset=(-40, -50))
    u = ramp(t, T_NISHI, T_NISHI + 0.3)
    for (x, y), name, tc in (((720, 760), "愛知県", T_AICHI), ((1130, 760), "静岡県", T_SHIZ)):
        a = ramp(t, tc, tc + 0.3)
        if a <= 0:
            continue
        rows = [(name, 40, WHITE)] + ([("NTTでは西日本", 36, BLUE)] if u > 0 else [])
        label2(f, (x, y), rows, alpha=a)
    return f, MAP_CREDIT


def count_card(lid_name, east, west, te, tw):
    def scene(t):
        f = plain_bg()
        ue, uw = ramp(t, te, te + 1.4), ramp(t, tw, tw + 1.2)
        rows = [(f"{lid_name}の東 " + (man_r(int(east * ue)) if ue > 0 else "　"), WHITE),
                (f"{lid_name}の西 " + (man_r(int(west * uw)) if uw > 0 else "　"), WHITE)]
        card(f, rows, y=460, size=72, gap=120)
        return f, POP_CREDIT
    return scene


scene_ntt_count = count_card("NTTの線", SPLIT["ntt"]["east"], SPLIT["ntt"]["west"], T_E1, T_W1)
scene_meti_count = count_card("経済産業局の線", SPLIT["meti"]["east"], SPLIT["meti"]["west"], T_E2, T_W2)


def scene_ntt_chart(t):
    f = plain_bg()
    lids = ["freq", "istl", "dialect", "ntt"]
    z = ramp(t, T_HALF, T_HALF + 1.4)
    lo, hi = lerp(0, 46, z), lerp(100, 54, z)
    ticks = 1 - min(ramp(t, T_HALF, T_HALF + 0.3), 1 - ramp(t, T_HALF + 1.1, T_HALF + 1.4))
    dk = ramp(t, T_KONO, T_KONO + 0.4)
    dim = {l: 1 - 0.65 * dk for l in lids if l != "ntt"}
    rows, x50, yb = chart_z(f, lids, grow={"ntt": ramp(t, T_PCT1, T_PCT1 + 1.4)}, lo=lo, hi=hi, dim=dim,
                            ticks_alpha=ticks)
    ub = ramp(t, T_SA, T_SA + 0.5)
    if ub > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        cy, bh, xt = rows["ntt"]
        yb2 = cy + bh / 2 + 12
        xr = xt + (x50 - xt) * ub
        d.line((xt, yb2, xr, yb2), fill=(255, 255, 255, 255), width=4)
        d.line((xt, yb2 - 12, xt, yb2 + 2), fill=(255, 255, 255, 255), width=4)
        if ub >= 1:
            d.line((x50, yb2 - 12, x50, yb2 + 2), fill=(255, 255, 255, 255), width=4)
        mx = (xt + x50) / 2
        d.line((mx, yb2, mx, 640), fill=(255, 255, 255, int(200 * ub)), width=3)
        a = ramp(t, T_SA + 0.3, T_SA + 0.6)
        u105 = ramp(t, T_105, T_105 + 0.4)
        txt = "NTTの線の東と西の差" + (f" およそ{man_r(SPLIT['ntt']['west'] - SPLIT['ntt']['east'])}" if u105 > 0 else "")
        text_box(d, (mx, 690), txt, size=52, fill=(255, 255, 255, int(255 * a)), bg=(22, 22, 29, int(225 * a)),
                 outline=BLUE + (int(255 * a),))
        f.paste(ov, (0, 0), ov)
    return f, POP_CREDIT


def scene_meti(t):
    cam = cam_lerp(CAM_METI, CAM_SHIZ, ramp(t, T_TOKORO - 0.3, T_SHIZ_UCHI + 0.4))
    zoomed = ramp(t, T_TOKORO - 0.3, T_TOKORO + 0.6)
    f = night(cam)
    fuji = ramp(t, T_FUJI, T_FUJI + 0.6)
    f = tint(f, cam, "meti", ramp(t, T_KANTOKYOKU, T_KANTOKYOKU + 0.6) * (1 - 0.6 * fuji))
    f = tint(f, cam, "freq", fuji)
    for lid in ["istl", "dialect", "ntt"]:
        draw_line(f, cam, lid, width=3, alpha=0.55 * (1 - 0.5 * zoomed))
    pulse = 0.5 + 0.5 * math.sin(math.pi * ramp(t, T_TOOTTE, T_TOOTTE + 1.2))
    fw = lerp(3, 6, fuji) + (5 * pulse if T_TOOTTE <= t <= T_TOOTTE + 1.2 else 0)
    draw_line(f, cam, "freq", width=fw, alpha=lerp(0.55, 1.0, fuji))
    draw_cut(f, cam, "meti", 37.05, reveal(t, T_METI + 0.4, T_METI + 2.4), 6)
    # 関東経済産業局の 1都10県
    a_k = ramp(t, T_1TO6, T_1TO6 + 0.4)
    keep = 1 - zoomed
    pref_outline(f, cam, KANTO7, a_k * keep, fill_alpha=0.10)
    for code, (tc, _) in T_PREF.items():
        a = ramp(t, tc, tc + 0.3)
        pref_outline(f, cam, [code], a if code == "22" else a * keep, fill_alpha=0.10 * (keep if code != "22" else 1 - fuji))
    pos = {"15": (138.95, 37.55), "19": (138.62, 35.62), "20": (138.05, 36.15), "22": (138.15, 35.05)}
    for code, (tc, name) in T_PREF.items():
        label(f, cam, *pos[code], name, alpha=ramp(t, tc, tc + 0.3) * keep, size=40)
    label(f, cam, 139.75, 36.15, "関東の1都6県", alpha=a_k * keep, size=40)
    label2(f, (1180, 160), [("関東経済産業局の受け持ち", 38, CYAN), ("1都10県", 46, WHITE)],
           alpha=ramp(t, T_1TO10, T_1TO10 + 0.3) * keep)
    # 静岡県の中
    pin(f, cam, 138.50, 35.13, "富士川", colour=WHITE, alpha=ramp(t, T_FUJI, T_FUJI + 0.3), offset=(70, -40))
    pin(f, cam, 138.383, 34.976, "静岡市", alpha=ramp(t, T_CITIES, T_CITIES + 0.3), offset=(-70, -46))
    pin(f, cam, 137.727, 34.711, "浜松市", alpha=ramp(t, T_CITIES + 0.7, T_CITIES + 1.0), offset=(0, -50))
    label2(f, (1250, 760), [("富士川より東", 36, WHITE), ("電気は関東経済産業局", 40, WHITE)],
           alpha=ramp(t, T_FUJI + 0.6, T_FUJI + 0.9))
    label2(f, (640, 790), [("静岡市や浜松市", 36, WHITE), ("電気は中部経済産業局", 40, WHITE)],
           alpha=ramp(t, T_CHUBU, T_CHUBU + 0.3))
    return f, METI_CREDIT


def scene_end_chart(t):
    f = plain_bg()
    band = (share("freq"), share("meti"), ramp(t, T_RANGE, T_RANGE + 1.2))
    chart_z(f, LIT, grow={"meti": ramp(t, T_PCT2, T_PCT2 + 1.4)}, band=band)
    return f, POP_CREDIT


SCENES = [  # (start, function); each crossfades into the next over XF seconds before its start
    (0.0, scene_ntt_intro),
    (9.3, scene_law),
    (21.9, scene_west),
    (28.0, scene_ntt_count),
    (35.9, scene_ntt_chart),
    (50.3, scene_meti),
    (85.0, scene_meti_count),
    (94.0, scene_end_chart),
]
XF = 0.4


def make_frame(t: float) -> Image.Image:
    i = max(k for k, (s, _) in enumerate(SCENES) if s <= t)
    f, cred = SCENES[i][1](t)
    if i + 1 < len(SCENES) and t > SCENES[i + 1][0] - XF:
        u = ease((t - (SCENES[i + 1][0] - XF)) / XF)
        g, cred2 = SCENES[i + 1][1](t)
        f = Image.blend(f, g, u)
        if u >= 0.5:
            cred = cred2
    lit = PREV + [l for l, tl in (("ntt", T_NTT), ("meti", T_METI)) if t >= tl]
    panel(f, lit, {"ntt": ramp(t, T_NTT, T_NTT + 0.4), "meti": ramp(t, T_METI, T_METI + 0.4)})
    subtitle(f, line_at(LN, t))
    credit(f, cred)
    return f


if __name__ == "__main__":
    if "--stills" in sys.argv:
        print(stills(CHAP, make_frame))
    elif "--at" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--at") + 1:]]
        for x in ts:
            p = Path(__file__).resolve().parent / "candidates" / f"at_{x:05.1f}.jpg"
            p.parent.mkdir(exist_ok=True)
            make_frame(x).save(p, quality=88)
            print(p)
    else:
        print(write_video(CHAP, make_frame))
