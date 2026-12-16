"""Chapter 7 「平屋の東京は混んでいるか」: the 9.73 million people of the 23 wards in the flat Tokyo (about 4,300 per km²),
compared with Los Angeles and Phoenix; then Edo, a low town whose commoners lived at about 67,000 per km², twice
today's most crowded 1 km square. No map in this chapter, no corner tag (STYLE.md). Pink = people.

Scenes
  A  0.0-16.4   diagram + cards: the flat Tokyo's edge (cyan circle) filling with pink dots; 「平屋の東京に 973万人」,
                then 「1 km² あたり およそ4,300人」
  B  16.4-20.4  photo full frame: residential Los Angeles from the air (Carol M. Highsmith, public domain);
                card 「ロサンゼルス市 1 km² あたり およそ3,200人」
  C  20.4-24.3  chart from 0 (low scale): フェニックス市 1,200, ロサンゼルス市 3,200, 平屋の東京 4,300; 「3.6倍」
  D  24.3-30.0  print full frame: Hiroshige, 名所江戸百景「駿河町」 (1856), a street of the townspeople's two-storey houses
  E  30.0-34.3  irasutoya: a row of nagaya; card 「江戸の町 平屋と2階建ての長屋」
  F  34.3-51.3  diagram + cards: Edo's land as one band (武家地 68 %, 寺社地 16 %, 町人地 16 %);
                then 「町人地に およそ60万人」 and 「1 km² あたり およそ6万7千人」
  G  51.3-end   chart from 0 (high scale): 平屋の東京 4,300, 今の23区 15,500, 今の23区で最も混んだ1 km四方 31,000,
                江戸の町人地 67,000; 「およそ2倍」 and the nagaya

  python render.py            -> candidates/ch07.mp4
  python render.py --stills 2 -> out/stills.jpg
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ch = C.Chapter(7)
W, H = C.W, C.H
PHOTOS = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "photos"
DIM = (70, 80, 100)            # a bar or band not spoken yet (darker than GREY)

# ---------------------------------------------------------------- timing (accent phrases of the voice)
T_973 = ch.at(0, "キュウヒャク")
T_DOTS = ch.at(0, "ヒラヤニ") + 0.3
T_KM2 = ch.at(1, "イチヘエホオ")
T_4300 = ch.at(1, "ヨンセン")
T_B = (ch.end(1) + ch.at(2)) / 2
T_LA = ch.at(2, "ロサンゼルスシヨリ")
T_C = ch.at(2, "アリゾナシュウノ") - 0.3
T_PHX = ch.at(2, "フェニックスシノ")
T_36 = ch.at(2, "サンテン")
T_D = (ch.end(2) + ch.at(3)) / 2
T_E = (ch.end(3) + ch.at(4)) / 2
T_NAGAYA = ch.at(4, "ナガヤガ")
T_F = (ch.end(4) + ch.at(5)) / 2
T_7W = ch.at(5, "ナナワリ")
T_BUKE = ch.at(5, "ブケチデス")
T_CHONIN = ch.at(5, "チョウニンチワ")
T_16 = ch.at(5, "ジュウ")
T_60 = ch.at(6, "ロクジュウ")
T_KM2B = ch.at(6, "イチヘエホオ")
T_67 = ch.at(6, "ロクマン")
T_G = (ch.end(6) + ch.at(7)) / 2
T_31 = ch.at(7, "サンマン")
T_EDO = ch.at(8, "エドノ")
T_NAGAYA2 = ch.at(8, "ナガヤデ")
T_2X = ch.at(8, "ニバイノ")

CR_CENSUS = "人口: 国勢調査 2020 (総務省統計局)"
CR_MESH = "1 km 四方の人口: 国勢調査 2020 の地域メッシュ (総務省統計局) から計算"
CR_US = "米国の人口密度: 米国勢調査局 (2020)"
CR_EDO = "江戸の土地と人口: 東京都都市整備局「江戸の土地利用」"
CR_LA = "写真: Carol M. Highsmith / Library of Congress (パブリックドメイン、切り抜き)"
CR_PRINT = "絵: 歌川広重「名所江戸百景 駿河町」1856年 / ロサンゼルス郡立美術館 (パブリックドメイン)"
CR_IRASUTO = "イラスト: いらすとや"

BG = C.dark_bg().convert("RGB")

# ---------------------------------------------------------------- materials
_la = Image.open(PHOTOS / "la_highsmith.jpg").convert("RGB")
_la = _la.crop((0, 0, int(_la.width * 0.94), _la.height))          # the plane's window frame at the right edge
LA = _la.resize((2200, int(_la.height * 2200 / _la.width)), Image.LANCZOS)
PRINT = Image.open(PHOTOS / "edo_surugacho_lacma.jpg").convert("RGB")
NAGAYA_BIG = C.irasutoya("building_nagaya.png", 330)
NAGAYA_SMALL = C.irasutoya("building_nagaya.png", 120)


def fade(t, a, b, d=0.4):
    """1 inside [a, b], easing in and out."""
    return min(C.ramp(t, a, d), 1 - C.ramp(t, b - d, d))


def pop(t, a, d=0.35):
    """A small overshoot for the thing to look at (1.0 after d)."""
    u = (t - a) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 + 0.12 * math.sin(math.pi * u) * (1 - u) + (C.ease(u) - 1)


def shade_bottom(im, h=190, a=120):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle((0, H - h, W, H), fill=(0, 0, 0, a))
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


# ---------------------------------------------------------------- scene A: the flat Tokyo fills with people
CX, CY, R = 500, 470, 330
rng = random.Random(7)
DOTS = []
while len(DOTS) < 1400:
    x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
    if x * x + y * y < 0.97:
        DOTS.append((CX + x * R, CY + y * R, rng.random()))


def scene_a(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, 0.0, 0.5)
    d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=(18, 30, 52, int(255 * a)))
    n = int(len(DOTS) * C.ease((t - T_DOTS) / 4.0))
    for x, y, _ in DOTS[:n]:
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=C.PINK + (220,))
    d.ellipse((CX - R, CY - R, CX + R, CY + R), outline=C.CYAN + (int(255 * a),), width=7)
    C.text(d, (CX, CY - R - 34), "平屋の東京  半径 28 km", 44, fill=C.CYAN, anchor="ms", alpha=a)

    x0 = 1000
    a1 = C.ramp(t, T_973 - 0.6, 0.4)
    dim1 = 1 - 0.45 * C.ramp(t, T_4300 - 0.2, 0.4)
    C.card(d, (x0, 150, 1840, 470), a1)
    C.text(d, (x0 + 50, 240), "平屋の東京に 住む人", 46, alpha=a1 * dim1)
    s = pop(t, T_973)
    if s > 0.1:
        C.text(d, (x0 + 50, 420), "973万人", int(150 * s), fill=C.PINK, anchor="ls", alpha=dim1)

    a2 = C.ramp(t, T_KM2 - 0.2, 0.4)
    C.card(d, (x0, 520, 1840, 860), a2)
    C.text(d, (x0 + 50, 610), "1 km² あたり", 46, alpha=a2)
    s = pop(t, T_4300)
    if s > 0.1:
        C.text(d, (x0 + 50, 800), "およそ", 54, fill=C.PINK, anchor="ls")
        C.text(d, (x0 + 230, 800), "4,300人", int(140 * s), fill=C.PINK, anchor="ls")
    cr = C.credits(CR_CENSUS, C.CREDIT_PLATEAU)
    return im, d, cr


# ---------------------------------------------------------------- scene B: Los Angeles from the air
def scene_b(t):
    im = C.photo_frame(LA, t, T_B, T_C + 0.5, zoom=(1.0, 1.08), focus=(0.4, 0.75)).convert("RGB")
    im = shade_bottom(im)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_B + 0.2, 0.4)
    C.card(d, (70, 60, 860, 200), a)
    C.text(d, (110, 150), "アメリカ ロサンゼルス", 54, alpha=a, anchor="ls")
    a2 = C.ramp(t, T_LA - 0.1, 0.4)
    C.card(d, (70, 230, 1000, 470), a2)
    C.text(d, (110, 310), "ロサンゼルス市  1 km² あたり", 44, alpha=a2, anchor="ls")
    s = pop(t, T_LA + 0.2)
    if s > 0.1:
        C.text(d, (110, 440), "およそ", 50, fill=C.PINK, anchor="ls")
        C.text(d, (280, 440), "3,200人", int(110 * s), fill=C.PINK, anchor="ls")
    return im, d, C.credits(CR_LA, CR_US)


# ---------------------------------------------------------------- bar charts (from 0)
def bars(d, rows, vmax, *, x0=160, y0=210, row_h=150, wmax=1350):
    """rows: (label, value, colour, grow 0..1, alpha). Label above each bar; value after its end."""
    ends = []
    for k, (label, v, c, g, a) in enumerate(rows):
        yy = y0 + k * row_h
        C.text(d, (x0, yy + 46), label, 44, fill=C.WHITE if c != DIM else C.GREY, alpha=a, anchor="ls")
        bw = max(3.0, wmax * v / vmax * g)
        d.rectangle((x0, yy + 62, x0 + bw, yy + 122), fill=tuple(c[:3]) + (int(255 * a),))
        if g > 0.02:
            col = c if c != DIM else C.GREY
            C.text(d, (x0 + bw + 18, yy + 112), f"{v:,} 人", 46, fill=col, alpha=a * g, anchor="ls")
        ends.append((x0 + bw, yy + 92))
    d.line((x0, y0 + 50, x0, y0 + len(rows) * row_h - 20), fill=(200, 210, 230, 255), width=3)
    C.text(d, (x0 - 14, y0 + len(rows) * row_h + 10), "0", 34, fill=C.PALE, anchor="rs")
    return ends


def chart_title(d, s):
    C.text(d, (160, 120), s, 50, fill=C.PALE, anchor="ls")


def bracket(d, xa, xb, y, label, alpha, below=False):
    """A horizontal bracket from xa to xb at height y with the label above (or below) (pink: a ratio of densities)."""
    if alpha <= 0.01:
        return
    c = C.PINK + (int(255 * alpha),)
    tick = -22 if below else 22
    d.line((xa, y, xb, y), fill=c, width=5)
    d.line((xa, y, xa, y + tick), fill=c, width=5)
    d.line((xb, y, xb, y + tick), fill=c, width=5)
    ty = y + 62 if below else y - 14
    C.text(d, ((xa + xb) / 2, ty), label, 56, fill=C.PINK, anchor="ms", alpha=alpha)


def scene_c(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_C, 0.3)
    chart_title(d, "1 km² あたりの人")
    g = lambda k: C.ease((t - T_C - 0.15 * k) / 0.7)
    phx = C.PINK if t >= T_PHX - 0.3 else DIM
    rows = [("フェニックス市", 1200, phx, g(0), a),
            ("ロサンゼルス市", 3200, C.GREY, g(1), a),
            ("平屋の東京", 4300, C.PINK, g(2), a)]
    ends = bars(d, rows, 4300, y0=230, row_h=190, wmax=1300)
    ab = C.ramp(t, T_36 - 0.2, 0.4)
    bracket(d, ends[0][0], ends[2][0], 200, "およそ 3.6倍", ab)
    return im, d, C.credits(CR_US, CR_CENSUS)


# ---------------------------------------------------------------- scene D: Hiroshige's Suruga-cho
def scene_d(t):
    im = C.photo_frame(PRINT, t, T_D, T_E + 0.5, zoom=(1.0, 1.06), focus=(0.5, 0.65)).convert("RGB")
    im = shade_bottom(im)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_D + 0.4, 0.5)
    C.text(d, (300, 300), "江戸", 96, alpha=a, anchor="ms", stroke=6)
    C.text(d, (300, 380), "駿河町", 52, alpha=a, anchor="ms", stroke=5)
    C.text(d, (300, 450), "歌川広重 1856年", 40, fill=C.PALE, alpha=a, anchor="ms", stroke=5)
    return im, d, C.credits(CR_PRINT)


# ---------------------------------------------------------------- scene E: a row of nagaya
def scene_e(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_E, 0.4)
    C.card(d, (460, 90, 1460, 300), a)
    C.text(d, (W / 2, 180), "江戸の町", 60, anchor="ms", alpha=a)
    C.text(d, (W / 2, 260), "平屋と2階建ての長屋", 56, anchor="ms", alpha=a)
    for k in range(4):
        u = C.ease((t - T_NAGAYA + 0.6 - 0.18 * k) / 0.5)
        if u <= 0:
            continue
        lay = NAGAYA_BIG.copy()
        lay.putalpha(lay.split()[3].point(lambda p: int(p * u)))
        x = 70 + k * 450
        y = 470 + int(40 * (1 - u)) + C.bob(t, k * 0.25, 4)
        im.paste(lay, (x, y), lay)
    return im, d, C.credits(CR_IRASUTO)


# ---------------------------------------------------------------- scene F: Edo's land as one band
BX0, BX1, BY0, BY1 = 160, 1760, 220, 380
SEGS = [("武家地", 68), ("寺社地", 16), ("町人地", 16)]


def scene_f(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_F, 0.4)
    C.text(d, (BX0, 170), "江戸の土地", 50, fill=C.PALE, alpha=a, anchor="ls")
    x = BX0
    for name, p in SEGS:
        w = (BX1 - BX0) * p / 100
        if name == "武家地":
            c = C.GREY if t >= T_7W - 0.2 else DIM
        elif name == "町人地":
            c = C.PINK if t >= T_CHONIN - 0.2 else DIM
        else:
            c = DIM
        d.rectangle((x + 2, BY0, x + w - 2, BY1), fill=c + (int(255 * a),))
        cx = x + w / 2
        if name == "武家地":
            C.text(d, (cx, BY0 + 105), "68 %", 84, fill=C.DARK, anchor="ms", alpha=C.ramp(t, T_7W, 0.3))
            C.text(d, (cx, BY1 + 70), "武家地", 50, fill=C.WHITE, anchor="ms", alpha=C.ramp(t, T_BUKE - 0.1, 0.3))
        elif name == "寺社地":
            C.text(d, (cx, BY0 + 100), "16 %", 50, fill=C.PALE, anchor="ms", alpha=a)
            C.text(d, (cx, BY1 + 70), "寺社地", 44, fill=C.GREY, anchor="ms", alpha=a)
        else:
            C.text(d, (cx, BY0 + 105), "16 %", 64, fill=C.DARK, anchor="ms", alpha=C.ramp(t, T_16, 0.3))
            C.text(d, (cx, BY1 + 70), "町人地", 50, fill=C.PINK, anchor="ms", alpha=C.ramp(t, T_CHONIN - 0.1, 0.3))
        x += w

    a1 = C.ramp(t, ch.at(6) - 0.1, 0.4)
    C.card(d, (160, 520, 900, 860), a1)
    C.text(d, (210, 610), "町人地に 住んだ人", 46, alpha=a1, anchor="ls")
    s = pop(t, T_60)
    if s > 0.1:
        C.text(d, (210, 790), "およそ", 54, fill=C.PINK, anchor="ls")
        C.text(d, (390, 790), "60万人", int(130 * s), fill=C.PINK, anchor="ls")
    a2 = C.ramp(t, T_KM2B - 0.2, 0.4)
    C.card(d, (960, 520, 1760, 860), a2)
    C.text(d, (1010, 610), "1 km² あたり", 46, alpha=a2, anchor="ls")
    s = pop(t, T_67)
    if s > 0.1:
        C.text(d, (1010, 790), "およそ", 54, fill=C.PINK, anchor="ls")
        C.text(d, (1190, 790), "6万7千人", int(118 * s), fill=C.PINK, anchor="ls")
    return im, d, C.credits(CR_EDO)


# ---------------------------------------------------------------- scene G: the high-density chart
def scene_g(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_G, 0.3)
    chart_title(d, "1 km² あたりの人")
    g0 = C.ease((t - T_G) / 0.7)
    mesh_c = C.PINK if t >= T_31 - 0.3 else DIM
    edo_c = C.PINK if t >= T_EDO - 0.1 else C.GREY
    rows = [("平屋の東京", 4300, C.GREY, g0, a),
            ("今の23区 (平均)", 15500, C.GREY, C.ease((t - T_G - 0.15) / 0.7), a),
            ("今の23区で いちばん人の多い 1 km 四方", 31000, mesh_c, C.ease((t - T_31 + 0.3) / 0.8), a),
            ("江戸の町人地", 67000, edo_c, C.ease((t - T_G - 0.3) / 0.7), a)]
    ends = bars(d, rows, 67000, y0=190, row_h=165)
    ab = C.ramp(t, T_2X - 0.2, 0.4)
    bracket(d, ends[2][0], ends[3][0], ends[3][1] + 50, "およそ 2倍", ab, below=True)
    an = C.ramp(t, T_NAGAYA2 - 0.3, 0.5)
    if an > 0:
        lay = NAGAYA_SMALL.copy()
        lay.putalpha(lay.split()[3].point(lambda p: int(p * an)))
        im.paste(lay, (1100, 610 + C.bob(t, 0.1, 3)), lay)       # beside the Edo row, right of 31,000
    cr = C.credits(CR_MESH, CR_EDO, CR_IRASUTO if t >= T_NAGAYA2 - 0.3 else "", CR_CENSUS)
    return im, d, cr


# ---------------------------------------------------------------- frame
def frame(t):
    if t < T_B:
        im, d, cr = scene_a(t)
    elif t < T_C:
        im, d, cr = scene_b(t)
    elif t < T_D:
        im, d, cr = scene_c(t)
    elif t < T_E:
        im, d, cr = scene_d(t)
    elif t < T_F:
        im, d, cr = scene_e(t)
    elif t < T_G:
        im, d, cr = scene_f(t)
    else:
        im, d, cr = scene_g(t)
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--stills":
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=float(sys.argv[2])))
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch07.mp4"))
