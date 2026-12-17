"""Chapter 4: the 31 m wall (31メートルの壁).

    python3 render.py              # candidates/ch04.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  edo        Hiroshige's fire-watch tower (名所江戸百景 馬喰町初音の馬場), with a small ruler: the tower about 9 m
             beside the commonest house (7 m)
  ryounkaku  photo: Ryōunkaku over the pond, pushing in; the lift that stopped only at floors 1 and 8
  heights    a ruler to scale: the house, the fire-watch tower, Ryōunkaku as a band from 52 m to 67 m (both kept);
             1919: 100 shaku (about 31 m), the red wall line drawn here; "no clear ground" for the number
  quake      photo: Tokyo after the 1923 earthquake
  ibj        photo: the Industrial Bank of Japan, "almost no damage"
  1924       a timeline card: 1919, 1923, 1924 (the first seismic force in law, the white paper says)
  forty      blocks of buildings filling forty years, every one under the red line
The red line is drawn only where it measures something: on the ruler (heights) and over the forty years of buildings
(forty), at one height, y = WALL_Y, so it lands where chapter 5 picks it up. It is not drawn over the photos of
1923 or the 1924 card: they have no scale, so a line there means nothing (the owner, 2026-12-16).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, GREY, H, PALE, RED, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(4)
TD = C.tower_data()
COMMONEST_M = int(np.bincount(np.floor(TD["h"]).astype(int)).argmax())     # 7 (m), chapter 3
ILLUST = "イラスト: いらすとや"
CREDIT_EDO = "絵: 歌川広重「名所江戸百景 馬喰町初音の馬場」(国立国会図書館 / Wikimedia Commons、パブリックドメイン)"
CREDIT_RYOUNKAKU = "写真: 作者不明 / Wikimedia Commons (パブリックドメイン)"
CREDIT_QUAKE = "写真: Agence Rol (フランス国立図書館 Gallica) / Wikimedia Commons (パブリックドメイン)"
CREDIT_IBJ = "写真: 土木学会 / Wikimedia Commons (パブリックドメイン)"

FIRE_M, RYO_LO, RYO_HI, WALL_M = 9, 52, 67, 31
GROUND, PXM = 860, 9.0                     # the ruler: the ground line and px per metre
WALL_Y = GROUND - WALL_M * PXM             # 581: where the wall stays from here on


def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None, frac=0.0):
    i = line(words)
    if kana:
        try:
            return CH.at(i, kana)
        except KeyError:
            pass
    return CH.lines[i]["start"] + frac * CH.lines[i]["dur"]


T_WALL = at("1919年", "ヒャクシャク")


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGB")


def fit(img, scale=1.35):
    iw, ih = img.size
    k = max(W / iw, H / ih) * scale
    return img.resize((int(iw * k), int(ih * k)), Image.LANCZOS) if k < 1 else img


def wall(d, t, label="31 m の壁", t0=None):
    """The red line, at one height, drawn in from t0 (1919 by default)."""
    t0 = T_WALL if t0 is None else t0
    a = ramp(t, t0, 0.4)
    if a <= 0:
        return
    u = ease((t - t0) / 0.8)
    d.line((0, WALL_Y, W * u, WALL_Y), fill=RED + (int(255 * a),), width=6)
    text(d, (60, WALL_Y - 14), label, 44, fill=RED, anchor="ls", alpha=a, stroke=4)


def fire_tower(d, x, ground, s, a=1.0):
    """A fire-watch tower FIRE_M tall at s px per metre, in white (a thing compared with)."""
    top = ground - FIRE_M * s
    c = WHITE + (int(255 * a),)
    leg, cab = 0.45 * FIRE_M * s, 0.17 * FIRE_M * s
    d.line((x - leg / 2, ground, x - cab / 2, top + 0.22 * FIRE_M * s), fill=c, width=4)
    d.line((x + leg / 2, ground, x + cab / 2, top + 0.22 * FIRE_M * s), fill=c, width=4)
    for f in (0.3, 0.55, 0.8):
        y = ground - (ground - top - 0.22 * FIRE_M * s) * f
        hw = leg / 2 + (cab / 2 - leg / 2) * f
        d.line((x - hw, y, x + hw, y), fill=c, width=3)
    d.rectangle((x - cab / 2 - 4, top + 0.1 * FIRE_M * s, x + cab / 2 + 4, top + 0.22 * FIRE_M * s), fill=c)
    d.polygon([(x - cab / 2 - 12, top + 0.1 * FIRE_M * s), (x, top), (x + cab / 2 + 12, top + 0.1 * FIRE_M * s)],
              fill=c)


# ---------------------------------------------------------------- scene: Edo's fire-watch tower
class EdoScene:
    G, S, XF, XH = 800, 45.0, 1470, 1720

    def __init__(self, t1):
        self.t1 = t1
        self.img = fit(C.photo("commons:NDL-DC_1303210-Utagawa_Hiroshige-名所江戸百景_馬喰町初音の馬場-安政4-crd.jpg"))
        self.house = C.irasutoya("house_2f.png", int(COMMONEST_M * self.S))
        self.t9 = at("江戸の町で", "キュウメエトルデシタ")
        self.t_house = at("江戸の町で", "イマノ")
        self.t_name = at("江戸の町で", "ヒノミヤグラノ")

    def __call__(self, t):
        im = C.photo_frame(self.img, t, 0.0, self.t1, zoom=(1.0, 1.06), focus=(0.5, 0.45)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_name, 0.4)
        text(d, (60, 120), "江戸の火の見やぐら", 56, anchor="ls", alpha=a, stroke=5)
        b = ramp(t, self.t9, 0.4)
        if b > 0:
            C.card(d, (1340, 230, 1880, 900), alpha=b)
            d.line((1370, self.G, 1850, self.G), fill=PALE + (int(255 * b),), width=3)
            fire_tower(d, self.XF, self.G, self.S, b)
            text(d, (self.XF, self.G - FIRE_M * self.S - 24), f"約{FIRE_M} m", 56, anchor="ms", alpha=b)
            text(d, (self.XF, self.G + 52), "火の見やぐら", 40, anchor="ms", alpha=b)
        c = ramp(t, self.t_house, 0.4)
        if c > 0:
            ill = self.house.copy()
            ill.putalpha(Image.eval(ill.getchannel("A"), lambda v: int(v * c)))
            im.paste(ill, (int(self.XH - ill.width / 2), int(self.G - ill.height)), ill)
            d = ImageDraw.Draw(im, "RGBA")
            text(d, (self.XH, self.G - COMMONEST_M * self.S - 24), f"{COMMONEST_M} m台", 56, fill=CORAL, anchor="ms",
                 alpha=c)
            text(d, (self.XH, self.G + 52), "いまの家", 40, anchor="ms", alpha=c)
        return im, (CREDIT_EDO, ILLUST if c > 0 else None)


# ---------------------------------------------------------------- scene: Ryōunkaku
class RyounkakuScene:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.img = C.photo("commons:Ryounkaku-beforedestruction-pond.jpg")
        self.t_year = at("明治の1890年", "セン")
        self.t_name = at("明治の1890年", "ジュウ")
        self.t_lift = at("凌雲閣には", "エレベエタアガ")
        self.t1f = at("凌雲閣には", "イッカイト")
        self.t8f = at("凌雲閣には", "ハッカイダケデシタ")

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=(1.0, 1.14), focus=(0.8, 0.3)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_year, 0.4) * (1 - ramp(t, self.t_lift - 0.3, 0.3))
        if a > 0:
            C.card(d, (60, 60, 700, 300), alpha=a)
            text(d, (100, 150), "1890年 (明治23年)、浅草", 48, anchor="ls", alpha=a)
            b = ramp(t, self.t_name, 0.35)
            text(d, (100, 260), "凌雲閣 12階建て", 72, fill=CORAL, anchor="ls", alpha=a * b)
        a = ramp(t, self.t_lift, 0.4)
        if a > 0:
            C.card(d, (60, 60, 640, 900), alpha=a)
            text(d, (350, 140), "日本で初めての", 44, anchor="ms", alpha=a)
            text(d, (350, 200), "電動エレベーター", 52, anchor="ms", alpha=a)
            x0, x1, yb, fh = 300, 400, 860, 52
            for f in range(1, 13):
                y = yb - fh * f
                lit = 0.0
                if f == 1:
                    lit = ramp(t, self.t1f, 0.25)
                elif f == 8:
                    lit = ramp(t, self.t8f, 0.25)
                fill = tuple(int(30 + (255 - 30) * lit) for _ in range(3)) + (int(255 * a),)
                d.rectangle((x0, y + 4, x1, y + fh - 4), fill=fill, outline=PALE + (int(200 * a),), width=2)
                if f in (1, 8):
                    text(d, (x1 + 24, y + fh / 2), f"{f}階", 44, anchor="lm", alpha=a * max(0.35, lit))
            text(d, (x0 - 24, yb - fh * 12 + fh / 2), "12階", 40, fill=PALE, anchor="rm", alpha=a)
        return im, (CREDIT_RYOUNKAKU,)


# ---------------------------------------------------------------- scene: the heights to scale, and 1919
class HeightsScene:
    XAX, XHOUSE, XFIRE, XRYO = 340, 480, 620, 830

    def __init__(self, t0):
        self.t0 = t0
        self.t52 = at("資料によって", "ゴジュウ")
        self.t67 = at("資料によって", "ロクジュウ")
        self.t1919 = at("1919年")
        self.t_quote = at("100尺という数字", "ハッキリ")
        self.t_res = at("100尺という数字", "トシケエカクノ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "高さを同じ縮尺で比べると", 48)
        # the axis, metres from 0
        for m in range(0, 80, 10):
            y = GROUND - m * PXM
            d.line((self.XAX - 10, y, 1040, y), fill=(74, 74, 81, 255) if m else PALE + (255,), width=1 if m else 3)
            text(d, (self.XAX - 22, y), f"{m} m", 36, fill=PALE, anchor="rm", bold=True)
        # the commonest house (7 m) and the fire-watch tower (9 m)
        d.rectangle((self.XHOUSE - 40, GROUND - COMMONEST_M * PXM, self.XHOUSE + 40, GROUND), fill=CORAL + (255,))
        text(d, (self.XHOUSE, GROUND + 48), "家", 40, anchor="ms")
        fire_tower(d, self.XFIRE, GROUND, PXM)
        text(d, (self.XFIRE, GROUND + 48), "火の見", 40, anchor="ms")
        # Ryōunkaku: 52 m for sure in the drawing, up to 67 m as a band
        a = ramp(t, self.t0 + 0.2, 0.5)
        d.rectangle((self.XRYO - 60, GROUND - RYO_LO * PXM, self.XRYO + 60, GROUND), fill=CORAL + (int(255 * a),))
        b = ramp(t, self.t67, 0.4)
        if b > 0:
            y0, y1 = GROUND - RYO_HI * PXM, GROUND - RYO_LO * PXM
            d.rectangle((self.XRYO - 60, y0, self.XRYO + 60, y1), fill=CORAL + (int(90 * b),))
            for y in np.arange(y0 + 6, y1, 16):
                d.line((self.XRYO - 60, y, self.XRYO + 60, y), fill=CORAL + (int(200 * b),), width=3)
            text(d, (self.XRYO + 84, y0), f"約{RYO_HI} m", 48, fill=CORAL, anchor="lm", alpha=b)
        c = ramp(t, self.t52, 0.4)
        text(d, (self.XRYO + 84, GROUND - RYO_LO * PXM), f"約{RYO_LO} m", 48, fill=CORAL, anchor="lm", alpha=c)
        text(d, (self.XRYO, GROUND + 48), "凌雲閣", 40, anchor="ms", alpha=a)
        # 1919
        e = ramp(t, self.t1919, 0.4)
        if e > 0:
            C.card(d, (1080, 200, 1860, 530), alpha=e)
            text(d, (1120, 280), "1919年  市街地建築物法", 52, anchor="ls", alpha=e)
            f = ramp(t, T_WALL, 0.3)
            text(d, (1120, 370), "建物の高さは", 44, fill=PALE, anchor="ls", alpha=e * f)
            k = 0.85 + 0.15 * ease((t - T_WALL) / 0.3)
            text(d, (1120, 480), "100尺 (約31 m) まで", int(76 * k), fill=RED, anchor="ls", alpha=e * f)
        g = ramp(t, self.t_quote, 0.4)
        if g > 0:
            C.card(d, (1080, 640, 1860, 880), alpha=g)
            text(d, (1470, 740), "「根拠のない数値」", 64, anchor="ms", alpha=g)
            h = ramp(t, self.t_res, 0.4)
            text(d, (1470, 830), "森保・加藤 (都市計画論文集)", 40, fill=PALE, anchor="ms", alpha=g * h)
        wall(d, t, "31 m (100尺)")
        return im, ()


# ---------------------------------------------------------------- scenes: 1923
class QuakeScene:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.img = fit(C.photo(
            "commons:Faubourg_deTokio_(i.e._Tokyo,_après_le_tremblement_de_terre_du_1er_septembre_1923)"
            "_-_btv1b53119959d.jpg"))
        self.t_ryo = at("1923年", "リョオウン")

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=(1.22, 1.3), focus=(0.5, 0.5)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0 + 0.2, 0.4)
        C.card(d, (60, 60, 760, 260), alpha=a)
        text(d, (100, 140), "1923年9月1日", 48, anchor="ls", alpha=a)
        text(d, (100, 225), "関東大震災", 72, anchor="ls", alpha=a)
        b = ramp(t, self.t_ryo, 0.4)
        if b > 0:
            C.card(d, (1180, 640, 1860, 860), alpha=b)
            text(d, (1520, 730), "凌雲閣は上の階が崩れ", 48, anchor="ms", alpha=b)
            text(d, (1520, 815), "取り壊された", 56, anchor="ms", alpha=b)
        return im, (CREDIT_QUAKE,)


class IbjScene:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.img = C.photo("commons:Industrial_Bank_of_Japan_1923.png")
        self.t_name = at("一方、丸の内", "ニホンコオギョオギンコオノ")
        self.t_wall = at("一方、丸の内", "カベデ")
        self.t_ok = at("一方、丸の内", "ホトンド")

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=(1.0, 1.06), focus=(0.5, 0.35)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_name, 0.4)
        if a > 0:
            C.card(d, (60, 60, 820, 260), alpha=a)
            text(d, (100, 140), "丸の内で建設中だった", 44, anchor="ls", alpha=a)
            text(d, (100, 225), "日本興業銀行", 72, anchor="ls", alpha=a)
        b = ramp(t, self.t_wall, 0.4)
        if b > 0:
            C.card(d, (1140, 640, 1860, 860), alpha=b)
            text(d, (1500, 730), "壁で揺れに耐える工夫", 48, anchor="ms", alpha=b)
            c = ramp(t, self.t_ok, 0.3)
            k = 0.85 + 0.15 * ease((t - self.t_ok) / 0.3)
            text(d, (1500, 830), "ほとんど無傷", int(64 * k), fill=CORAL, anchor="ms", alpha=b * c)
        return im, (CREDIT_IBJ,)


# ---------------------------------------------------------------- scene: 1924, on a timeline
class LawOf1924:
    YEARS = [(1919, "高さは100尺まで"), (1923, "関東大震災"), (1924, "地震の力を法律で")]

    def __init__(self, t0):
        self.t0 = t0
        self.t_force = at("この震災の翌年", "タテモノガ")
        self.t_white = at("この震災の翌年", "ボオサイハクショワ")
        self.t_first = at("この震災の翌年", "セカイデ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        # the law
        a = ramp(t, self.t_force, 0.4)
        C.card(d, (260, 150, 1660, 500), alpha=ramp(t, self.t0, 0.4))
        text(d, (960, 250), "1924年", 56, anchor="ms", alpha=ramp(t, self.t0 + 0.3, 0.4))
        text(d, (960, 350), "建物が耐えるべき地震の力を、法律で定める", 56, anchor="ms", alpha=a)
        b = ramp(t, self.t_first, 0.35)
        k = 0.85 + 0.15 * ease((t - self.t_first) / 0.3)
        text(d, (960, 455), "世界で初めて", int(72 * k), fill=CORAL, anchor="ms", alpha=b)
        c = ramp(t, self.t_white, 0.4)
        text(d, (1640, 545), "令和5年版 防災白書", 40, fill=PALE, anchor="rs", alpha=c)
        # the timeline
        x0, x1, y = 300, 1700, 760
        d.line((x0 - 40, y, x1 + 40, y), fill=PALE + (255,), width=3)
        for k_, (yr, lab) in enumerate(self.YEARS):
            x = x0 + (x1 - x0) * (yr - 1919) / (1924 - 1919)
            lit = k_ == 2 and t >= self.t0
            col = WHITE
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(CORAL if lit else col) + (255,))
            text(d, (x, y - 30), f"{yr}年", 44, anchor="ms", fill=CORAL if lit else col)
            text(d, (x, y + 66), lab, 40, anchor="ms", fill=PALE)
        return im, ()


# ---------------------------------------------------------------- scene: forty years under the wall
class FortyYears:
    X0, X1 = 300, 1800

    def __init__(self, t0):
        self.t0 = t0
        rng = np.random.default_rng(4)
        self.n = 46
        self.h = rng.uniform(8, WALL_M - 1, self.n)          # a drawing, not data: every one under the wall
        self.h = np.where(rng.random(self.n) < 0.35, WALL_M - rng.uniform(0.3, 1.5, self.n), self.h)
        self.t_40 = at("それから40年", "ヨンジュウネン")
        self.t_row = at("それから40年", "トオキョオノ")
        self.t_row1 = at("それから40年", "ナラビツズケマシタ") + 0.8

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_40, 0.35)
        k = 0.85 + 0.15 * ease((t - self.t_40) / 0.3)
        text(d, (960, 230), "40年近く", int(110 * k), anchor="ms", alpha=a)
        d.line((self.X0 - 40, GROUND, self.X1 + 20, GROUND), fill=PALE + (255,), width=3)
        text(d, (self.X0 - 40, GROUND + 50), "1919年", 40, anchor="ls", fill=PALE)
        u = ease((t - self.t_row) / max(0.5, self.t_row1 - self.t_row))
        step = (self.X1 - self.X0) / self.n
        for i in range(int(self.n * u)):
            x = self.X0 + i * step
            hp = self.h[i] * PXM
            d.rectangle((x + 3, GROUND - hp, x + step - 3, GROUND), fill=CORAL + (255,),
                        outline=(70, 48, 24, 255), width=2)
        wall(d, t, t0=self.t0 + 0.2)
        return im, ()


# ---------------------------------------------------------------- the chapter
class Chapter4:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        st = [0.0, cut("明治の1890年"), cut("資料によって"), cut("1923年"), cut("一方、丸の内"),
              cut("この震災の翌年"), cut("それから40年")]
        self.starts = st
        end = lambda k: st[k + 1] if k + 1 < len(st) else CH.total
        self.scenes = [EdoScene(end(0)), RyounkakuScene(st[1], end(1)), HeightsScene(st[2]),
                       QuakeScene(st[3], end(3)), IbjScene(st[4], end(4)), LawOf1924(st[5]), FortyYears(st[6])]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    c = Chapter4()
    print("commonest", COMMONEST_M, "wall y", WALL_Y, "wall from", round(T_WALL, 2),
          "scenes", [round(s, 2) for s in c.starts])
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch04.mp4"))


if __name__ == "__main__":
    main()
