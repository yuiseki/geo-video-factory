"""Chapter 6 (間に合うのか). Script: ../../script.md, section "6."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch06.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (cross-faded 0.3 s): mystery card -> clock + speed cards -> ISS photo -> speed chart -> per-square cards and
counters -> "Santa physics" on the Earth -> uniform vs. real distribution -> mystery card with the answer
-> what is still to come (the town-by-town times at the end, and how the road was drawn).
"""
from __future__ import annotations

import argparse
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, HILITE, YELLOW, RED, WHITE, GREY, PALE, DARK, text, font, ramp, pop, ease  # noqa: E402

ch = c.Chapter(6)
PHOTO_REF = "commons:International_Space_Station_after_undocking_of_STS-132.jpg"
CREDIT_ISS = "写真: NASA/STS-132 乗組員 / Wikimedia Commons (パブリックドメイン)"
CREDIT_PHYS = "サンタの物理: インターネットで転載されている文章「Is There a Santa Claus?」"
CREDIT_SPEED = "音速: 15℃の空気中で約1,225 km/h、国際宇宙ステーション: 時速約27,600 km (Caltech IPAC Cool Cosmos)"

T = [ch.at(i) for i in range(12)]
T_ISS_END = ch.at(4, "サンタノ")
T_ANS = ch.at(9, "マニアイマス")
T_FINAL = T_ANS - 0.6      # the mysteries come back just before "間に合います"
T_NEXT = ch.at(10, "アナタノ")   # the answered mysteries stay a little into the next line
FADE = 0.3

SPEED_ISS = 27_600
SOUND = 1_225
SPEED_KMH = c.SPEED_KMH


def P(t, a, d=0.35):
    return ramp(t, a, d)


def put(im, layer, a=1.0, xy=(0, 0)):
    im.alpha_composite(c.fade(layer, a) if a < 0.999 else layer, xy)


# ---------------------------------------------------------------- backgrounds (cached)
@lru_cache(1)
def japan_bg():
    fm = c.japan()
    im = fm.base()
    im.alpha_composite(fm.children())
    return im


@lru_cache(1)
def night():
    return c.canvas()[0]


# ---------------------------------------------------------------- scene 1 and 8: the three mysteries
def veil(im, a):
    im.alpha_composite(Image.new("RGBA", (W, H), DARK + (int(255 * a),)))


def mystery3(d, t, t0, answer_t=None):
    ans = {1: "小笠原諸島の母島", 2: "197,367 km"}
    if answer_t is not None and t >= answer_t:
        ans[3] = "音速の13倍"
    c.mysteries(d, answers=ans, highlight=3 if t - t0 > 0.25 else None, veil=False)


def scene_mystery_first(t):
    im = japan_bg().copy()
    veil(im, 0.67)
    d = ImageDraw.Draw(im, "RGBA")
    mystery3(d, t, 0.0)
    return im


def scene_mystery_last(t):
    im = japan_bg().copy()
    veil(im, 0.67)
    d = ImageDraw.Draw(im, "RGBA")
    mystery3(d, t, T_FINAL, answer_t=T_ANS)
    return im


# ---------------------------------------------------------------- scene 2: clock and speed cards
CX, CY, R = 520, 440, 270


def clock_layer(p, t):
    im = night().copy()
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((CX - R - 30, CY - R - 30, CX + R + 30, CY + R + 30), fill=(14, 28, 25, 235), outline=(120, 160, 146, 255), width=3)
    labels = [18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5]
    for k in range(12):
        a = math.radians(90 + 30 * k)
        d.line((CX + (R - 10) * math.cos(a), CY + (R - 10) * math.sin(a), CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)),
               fill=PALE + (255,), width=4)
        if k == 0:
            continue
        text(d, (CX + (R - 62) * math.cos(a), CY + (R - 62) * math.sin(a)), str(labels[k]), 44, anchor="mm", fill=PALE, bold=True)
    text(d, (CX, CY + R - 62), "18 / 6", 44, anchor="mm", fill=PALE, bold=True)
    if p > 0.003:
        d.arc((CX - R, CY - R, CX + R, CY + R), 90, 90 + 360 * min(p, 1.0), fill=HILITE + (255,), width=16)
    text(d, (CX, CY - 20), "12時間", 96, anchor="mm", stroke=5)
    text(d, (CX, CY + 66), "夕方6時 から 朝6時", 38, anchor="mm", fill=PALE)
    a = math.radians(90 + 360 * p)
    s = c.santa(170)
    sx_, sy_ = CX + R * math.cos(a), CY + R * math.sin(a) + c.bob(t)
    im.alpha_composite(s, (int(sx_ - s.width / 2), int(sy_ - s.height / 2)))
    return im


def scene_clock(t):
    p = ease((t - T[1]) / (T[3] - T[1] - 0.2))
    im = clock_layer(p, t)
    d = ImageDraw.Draw(im, "RGBA")
    a1 = P(t, ch.at(1, "ロクジニ"))
    if a1 > 0:
        text(d, (CX, CY + R + 80), "18:00 与那国島を出る", 48, anchor="mm", alpha=a1, stroke=4)
    a2 = P(t, ch.at(1, "モドルト") - 0.3)
    if a2 > 0:
        text(d, (CX, CY + R + 138), "6:00 与那国島へ戻る", 48, anchor="mm", alpha=a2, stroke=4)

    def box(y0, y1_, a):
        c.card(d, (1010, y0, 1840, y1_), alpha=a)
    tA, tB, tC = ch.at(2, "キュウマン"), ch.at(2, "ジソク"), ch.at(3, "オヨソ")
    aA = P(t, tA)
    if aA > 0:
        box(190, 360, aA)
        text(d, (1425, 245), "道の長さ ÷ 夜の長さ", 44, anchor="mm", alpha=aA, fill=PALE)
        text(d, (1425, 312), "197,367 km ÷ 12時間", 56, anchor="mm", alpha=aA, bold=True)
    aB = P(t, tB)
    if aB > 0:
        box(390, 640, aB)
        text(d, (1425, 450), "サンタのそりの速さ", 44, anchor="mm", alpha=aB, fill=PALE)
        text(d, (1425, 535), "時速 16,400 km", int(88 * pop(t, tB)), anchor="mm", alpha=aB, fill=HILITE, bold=True, stroke=4)
        text(d, (1425, 600), "(197,367 ÷ 12 = 16,447)", 40, anchor="mm", alpha=aB, fill=PALE)
    aC = P(t, tC)
    if aC > 0:
        box(670, 850, aC)
        text(d, (1425, 760), "音速の 13 倍", int(110 * pop(t, tC)), anchor="mm", alpha=aC, bold=True, stroke=5)
    return im


# ---------------------------------------------------------------- scene 3: the ISS photo
def scene_photo(t):
    im = c.photo_frame(c.photo(PHOTO_REF), t, T[4], T_ISS_END, zoom=(1.0, 1.1), focus=(0.5, 0.45))
    d = ImageDraw.Draw(im, "RGBA")
    t0 = ch.at(4, "ジソク") - 0.1
    a = P(t, t0)
    if a > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((90, 50, 1160, 250), 16, fill=(14, 28, 25, int(200 * a)))
        im.alpha_composite(lay)
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (130, 92), "国際宇宙ステーションの速さ", 44, alpha=a, fill=PALE)
        text(d, (130, 192), "時速 27,600 km", int(84 * pop(t, t0)), anchor="lm", alpha=a, bold=True, stroke=4)
    return im


# ---------------------------------------------------------------- scene 4: the chart (axis from 0)
AX0, AX1, AXMAX = 640, 1780, 30_000


def sx(v):
    return AX0 + (AX1 - AX0) * v / AXMAX


def scene_chart(t):
    im = night().copy()
    d = ImageDraw.Draw(im, "RGBA")
    text(d, (AX0, 70), "時速 (km)", 44, fill=PALE)
    for v in (0, 10_000, 20_000, 30_000):
        x = sx(v)
        d.line((x, 155, x, 735), fill=(120, 160, 146, 110 if v else 255), width=2 if v else 4)
        text(d, (x, 780), f"{v:,}", 40, anchor="mm", fill=PALE)
    rows = [("音速", SOUND, GREY, 0.2), ("サンタのそり", SPEED_KMH, HILITE, 0.7), ("国際宇宙ステーション", SPEED_ISS, GREY, 1.2)]
    t0 = T_ISS_END
    for k, (name, v, col, dl) in enumerate(rows):
        y = 195 + k * 190
        a = P(t, t0 + dl - 0.2, 0.4)
        if a <= 0:
            continue
        text(d, (AX0 - 30, y + 55), name, 44, anchor="rm", alpha=a, bold=True, fill=WHITE if col == HILITE else PALE)
        g = ease((t - (t0 + dl)) / 0.9)
        x1 = AX0 + (sx(v) - AX0) * g
        d.rectangle((AX0, y, max(x1, AX0 + 1), y + 110), fill=col + (255,))
        if g > 0.6:
            text(d, (x1 + 18, y + 55), f"{v:,}", 48, anchor="lm", alpha=min(1, (g - 0.6) / 0.4), bold=True,
                 fill=HILITE if col == HILITE else WHITE)
    ts = ch.at(4, "ウチュウステエションノ")
    a = P(t, ts)
    if a > 0:
        c.card(d, (1500, 340, 1890, 560), alpha=a)
        text(d, (1695, 395), "宇宙ステーションの", 40, anchor="mm", alpha=a, fill=PALE)
        text(d, (1695, 485), "6 割", int(100 * pop(t, ts)), anchor="mm", alpha=a, fill=HILITE, bold=True, stroke=4)
    return im


# ---------------------------------------------------------------- scene 5: per-square cards and counters
def scene_cards(t):
    im = night().copy()
    d = ImageDraw.Draw(im, "RGBA")
    items = [(ch.at(5), "1 マスにいられる時間", "0.34 秒", 170),
             (ch.at(6, "ヒトリアタリデワ") - 0.2, "子ども 1 人あたり", "2.9 ミリ秒", 400),
             (ch.at(6, "イチビョオデ"), "1 秒に届けられる子ども", "およそ 350 人", 630)]
    for t0, lab, big, y in items:
        a = P(t, t0)
        if a <= 0:
            continue
        c.card(d, (100, y, 1000, y + 200), alpha=a)
        text(d, (550, y + 50), lab, 44, anchor="mm", alpha=a, fill=PALE)
        text(d, (550, y + 135), big, int(100 * pop(t, t0)), anchor="mm", alpha=a, bold=True, stroke=4)
    ta = ch.at(5) + 0.2
    if t >= ta:
        n = int((t - ta) / 0.34) + 1
        c.card(d, (1060, 170, 1820, 440))
        text(d, (1440, 225), "サンタが通りすぎたマス", 44, anchor="mm", fill=PALE)
        text(d, (1440, 330), f"{n:,} マス", 110, anchor="mm", bold=True, stroke=4)
        text(d, (1440, 405), "(実際と同じ速さで数える)", 40, anchor="mm", fill=PALE)
    tb = ch.at(6, "イチビョオデ")
    if t >= tb:
        n = int((t - tb) * 346)
        c.card(d, (1060, 470, 1820, 740))
        text(d, (1440, 525), "サンタが届けた子ども", 44, anchor="mm", fill=PALE)
        text(d, (1440, 630), f"{n:,} 人", 110, anchor="mm", bold=True, stroke=4)
        text(d, (1440, 705), "(実際と同じ速さで数える)", 40, anchor="mm", fill=PALE)
    return im


# ---------------------------------------------------------------- scene 6: "Santa physics" on the Earth
@lru_cache(1)
def earth_layer():
    img, proj = c.big_earth(cx=520, cy=540, r=340, lon0=137.0, lat0=20.0)
    rng = np.random.default_rng(6)
    n = 2600
    lon = rng.uniform(-180, 180, n)
    lat = np.degrees(np.arcsin(rng.uniform(-1, 1, n)))
    pts = []
    for lo, la in zip(lon, lat):
        x, y, seen = proj(lo, la)
        if seen:
            pts.append((x, y))
    return img, pts


def scene_earth(t):
    img, pts = earth_layer()
    im = img.copy()
    d = ImageDraw.Draw(im, "RGBA")
    t_dot = ch.at(7, "セカイジュウノ")
    g = ease((t - t_dot) / 1.4)
    for x, y in pts[: int(len(pts) * g)]:
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=WHITE + (255,), outline=(0, 0, 0, 200))
    a = P(t, t_dot - 0.4)
    if a > 0:
        d.rounded_rectangle((100, 70, 124, 94), 4, fill=WHITE + (int(255 * a),))
        text(d, (140, 56), "サンタの物理が置く家 (地球に均等)", 40, alpha=a, bold=True, stroke=3)
    t1 = ch.at(7, "サンタノ")
    a1 = P(t, t1)
    if a1 > 0:
        c.card(d, (1000, 200, 1840, 480), alpha=a1)
        text(d, (1420, 270), "インターネットで出回る", 44, anchor="mm", alpha=a1, fill=PALE)
        text(d, (1420, 360), "「サンタの物理」", int(84 * pop(t, t1)), anchor="mm", alpha=a1, bold=True, stroke=4)
        text(d, (1420, 435), "世界中の子どもに届ける計算", 44, anchor="mm", alpha=a1, fill=PALE)
    t2 = ch.at(7, "オンソクノ")
    a2 = P(t, t2)
    if a2 > 0:
        c.card(d, (1000, 520, 1840, 780), alpha=a2)
        text(d, (1420, 585), "必要なそりの速さ", 44, anchor="mm", alpha=a2, fill=PALE)
        text(d, (1420, 680), "音速の 3,000 倍", int(100 * pop(t, t2)), anchor="mm", alpha=a2, bold=True, stroke=4)
    return im


# ---------------------------------------------------------------- scene 7: uniform (left) vs. real (right)
PW, PH = 732, 600
LX, RX, PY = 100, 1088, 260
LON0, LON1, LAT0, LAT1 = 122.5, 154.5, 24.0, 45.6


@lru_cache(1)
def panels():
    bm = Image.open(c.TEX / "earth_bluemarble_4096.jpg").convert("RGB")
    box = ((LON0 + 180) / 360 * bm.width, (90 - LAT1) / 180 * bm.height, (LON1 + 180) / 360 * bm.width, (90 - LAT0) / 180 * bm.height)
    b = np.asarray(bm.resize((PW, PH), Image.BICUBIC, box=box)).astype(np.float32) / 255
    b = b * 0.45 + np.array(DARK) / 255 * 0.55
    base = Image.fromarray((b * 255).astype(np.uint8)).convert("RGBA")

    lon, lat, kids, _ = c.route()
    x = (lon - LON0) / (LON1 - LON0) * PW
    y = (LAT1 - lat) / (LAT1 - LAT0) * PH
    a = np.zeros((PH, PW), np.float32)
    lv = 0.55 + 0.45 * np.minimum(1.0, np.log10(1 + kids) / 3)
    xi, yi = x.astype(int), y.astype(int)
    ok = (xi >= 0) & (xi < PW) & (yi >= 0) & (yi < PH)
    np.maximum.at(a, (yi[ok], xi[ok]), lv[ok] * 255)
    core = Image.fromarray(a.astype(np.uint8))
    g = np.maximum(np.asarray(core, np.float32), np.asarray(core.filter(ImageFilter.GaussianBlur(2)), np.float32) * 2.6)
    rgba = np.zeros((PH, PW, 4), np.uint8)
    rgba[..., :3] = YELLOW
    rgba[..., 3] = np.clip(g, 0, 255).astype(np.uint8)
    right = base.copy()
    right.alpha_composite(Image.fromarray(rgba))
    rng = np.random.default_rng(66)
    n = len(lon)
    ua = np.zeros((PH, PW), np.uint8)
    ua[rng.integers(0, PH, n), rng.integers(0, PW, n)] = 235
    ug = np.maximum(ua, (np.asarray(Image.fromarray(ua).filter(ImageFilter.GaussianBlur(1.2)), np.float32) * 3).clip(0, 255).astype(np.uint8))
    lrgba = np.zeros((PH, PW, 4), np.uint8)
    lrgba[..., :3] = WHITE
    lrgba[..., 3] = ug
    left = base.copy()
    left.alpha_composite(Image.fromarray(lrgba))
    return left, right, list(zip(x.tolist(), y.tolist()))


def scene_diagram(t):
    left, right, xy = panels()
    im = night().copy()
    d = ImageDraw.Draw(im, "RGBA")
    tl, tr = T[8] + 0.1, ch.at(8, "ジッサイノ")
    al = P(t, T[8])
    if al > 0:
        d.rounded_rectangle((LX, 172, LX + 24, 196), 4, fill=WHITE + (int(255 * al),))
        text(d, (LX + 40, 158), "均等に散らした 127,058 個の家", 40, alpha=al, bold=True, stroke=3)
        text(d, (LX + 40, 206), "(サンタの物理の仮定)", 40, alpha=al, fill=PALE)
        put(im, left, P(t, tl, 0.8), (LX, PY))
        d.rectangle((LX, PY, LX + PW, PY + PH), outline=(120, 160, 146, int(255 * al)), width=2)
    ar = P(t, tr - 0.5)
    if ar > 0:
        d.rounded_rectangle((RX, 172, RX + 24, 196), 4, fill=YELLOW + (int(255 * ar),))
        text(d, (RX + 40, 158), "子どものいる 127,058 マス", 40, alpha=ar, bold=True, stroke=3)
        text(d, (RX + 40, 206), "(本当の分布)", 40, alpha=ar, fill=PALE)
        put(im, right, P(t, tr, 0.8), (RX, PY))
        d.rectangle((RX, PY, RX + PW, PY + PH), outline=(120, 160, 146, int(255 * ar)), width=2)
    t_road = ch.at(9, "ミチオ")
    if t >= t_road - 0.3:
        u = ease((t - t_road) / 3.0)
        n = max(2, int(len(xy) * u))
        pts = [(RX + px, PY + py) for px, py in xy[:n:3]]
        d.line(pts, fill=RED + (230,), width=2)
        a = P(t, t_road - 0.3)
        d.line((RX + PW - 330, 236, RX + PW - 290, 236), fill=RED + (int(255 * a),), width=8)
        text(d, (RX + PW - 275, 214), "サンタの道", 40, alpha=a, bold=True, stroke=3)
    t13 = ch.at(9, "オンソクノ")
    a13 = P(t, t13)
    if a13 > 0:
        veil(im, 0.67 * a13)
        c.card(d, (440, 320, 1480, 670), alpha=a13)
        text(d, (960, 410), "日本だけを回るサンタは", 48, anchor="mm", alpha=a13, fill=PALE)
        text(d, (960, 505), "音速の 13 倍", int(130 * pop(t, t13)), anchor="mm", alpha=a13, fill=HILITE, bold=True, stroke=5)
        text(d, (960, 622), "で飛べるそりがあれば", 44, anchor="mm", alpha=a13, fill=PALE)
    return im


# ---------------------------------------------------------------- scene 9: what is still to come
def scene_next(t):
    """The three mysteries are answered by here (this chapter plays third, 2026-12-22): a reason to stay to the end."""
    im = japan_bg().copy()
    veil(im, 0.6)
    d = ImageDraw.Draw(im, "RGBA")
    a = P(t, T_NEXT)
    c.card(d, (260, 130, 1660, 540), alpha=a)
    text(d, (960, 215), "サンタがあなたの街の上を通るのは", 56, anchor="mm", alpha=a, fill=PALE)
    text(d, (960, 345), "何時ごろ？", int(150 * pop(t, T_NEXT + 0.2)), anchor="mm", alpha=a, bold=True, stroke=5)
    t1 = ch.at(10, "ドオガノ")
    text(d, (960, 475), "動画の最後に、街ごとの時刻を出します", 48, anchor="mm", alpha=P(t, t1), fill=HILITE, bold=True)
    b = P(t, T[11])
    if b > 0:
        c.card(d, (260, 590, 1660, 850), alpha=b)
        text(d, (960, 655), "その前に", 44, anchor="mm", alpha=b, fill=PALE)
        text(d, (960, 760), "この道は、どうやって引いた？", int(84 * pop(t, T[11] + 0.2)), anchor="mm", alpha=b, bold=True, stroke=4)
    return im


# ---------------------------------------------------------------- the whole chapter
SCENES = [
    (0.0, scene_mystery_first, c.credits(c.CREDIT_CENSUS, c.CREDIT_EARTH)),
    (T[1], scene_clock, c.credits(c.CREDIT_IRASUTOYA)),
    (T[4], scene_photo, c.credits(CREDIT_ISS)),
    (T_ISS_END, scene_chart, c.credits(CREDIT_SPEED)),
    (T[5], scene_cards, c.credits(c.CREDIT_CENSUS, c.CREDIT_ROUTE)),
    (T[7], scene_earth, c.credits(CREDIT_PHYS, c.CREDIT_EARTH)),
    (T[8], scene_diagram, c.credits(c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH)),
    (T_FINAL, scene_mystery_last, c.credits(c.CREDIT_CENSUS, c.CREDIT_EARTH)),
    (T_NEXT, scene_next, c.credits(c.CREDIT_CENSUS, c.CREDIT_EARTH)),
]


def frame(t: float):
    k = max(i for i, s in enumerate(SCENES) if t >= s[0])
    s0, fn, credit = SCENES[k]
    im = fn(t).copy()
    if k > 0 and t - s0 < FADE:
        prev = SCENES[k - 1][1](t).copy()
        prev.alpha_composite(c.fade(im, (t - s0) / FADE))
        im = prev
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, credit)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
