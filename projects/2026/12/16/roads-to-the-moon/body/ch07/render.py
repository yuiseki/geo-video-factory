"""Chapter 7: bridges and tunnels (橋とトンネル).

    python3 render.py              # candidates/ch07.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  photo1   a road bridge (Kurushima-Kaikyo Bridge), slowly pushing in
  card     a number card: "約 69 万か所" on the number, then 13,862 km counting up
  chart    two bars from 0: the bridges joined (yellow, the one talked about) and the expressways (orange),
           both named left of the bars; on "長くなります" the difference
  photo2   a mountain road tunnel's mouth (Kinpachi Tunnel, Hokkaido), a card over it: about 11,000 places, 5,025 km
  earth    the Earth large: the joined tunnels laid along a parallel, one eighth of a lap (ticks every eighth)
  photo3   the Aqua-Line (a bridge and a tunnel) to close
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
from common import GREY, H, KM, LAP_KM, PALE, ROAD, W, WHITE, YELLOW, ease, ramp, text  # noqa: E402

CH = C.Chapter(7)
BRIDGE_KM, TUNNEL_KM = 13_862, 5_025                      # 道路統計年報 2025 表3
TUNNEL = YELLOW                                           # the joined tunnels: the thing talked about (purple is chapter 9's OSM only)
PH_BRIDGE = "commons:Kurushima-Kaikyo_Bridge_02.jpg"
PH_TUNNEL = "commons:Kinpachi_tunnel02.JPG"
PH_END = "commons:Ukishima_interchange,_Aqualine_entrance_3.jpg"
CR_BRIDGE = "写真: ノボホショコロトソ / Wikimedia Commons (CC BY 4.0)"
CR_TUNNEL = "写真: 221.20 / Wikimedia Commons (パブリックドメイン)"
CR_END = "写真: Syced / Wikimedia Commons (CC0)"


def at(i, kana=None):
    return CH.at(i, kana)


def count(v, t, t0, t1):
    return round(v * ease((t - t0) / max(0.1, t1 - t0)))


class Photo:
    def __init__(self, ref, t0, t1, credit, focus=(0.5, 0.5), zoom=(1.0, 1.1)):
        self.img, self.t0, self.t1, self.focus, self.zoom = C.photo(ref), t0, t1, focus, zoom
        self.credit = C.credits(credit)

    def base(self, t):
        """Always fills the frame (cover crop), pushing in slowly; 4:3 photos are cropped, not set on a blurred back."""
        u = ease((t - self.t0) / max(0.1, self.t1 - self.t0))
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * u
        iw, ih = self.img.size
        sc = max(W / iw, H / ih) * z
        big = self.img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
        x, y = int((big.width - W) * self.focus[0]), int((big.height - H) * self.focus[1])
        return big.crop((x, y, x + W, y + H)).convert("RGBA")

    def __call__(self, t):
        return self.base(t), self.credit


class TunnelPhoto(Photo):
    """The tunnel's mouth with a card over it."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.t_n = at(4, "オヨソ")
        self.t_join = at(4, "ツナグト")
        self.t_km = at(4, "ゴセン")
        self.t_end = at(4, "ゴキロメエトルデス") + 0.5

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_n - 0.1, 0.4)
        if a > 0:
            C.card(d, (50, 60, 1010, 470), alpha=a)
            text(d, (90, 130), "日本の道路のトンネルは", 48, anchor="ls", alpha=a)
            text(d, (90, 250), "約 1 万 1,000 か所", 88, anchor="ls", alpha=a, bold=True)
            b = ramp(t, self.t_join - 0.1, 0.4)
            text(d, (90, 340), "全部つなぐと", 48, anchor="ls", alpha=b)
            v = count(TUNNEL_KM, t, self.t_km - 0.1, self.t_end)
            text(d, (90, 440), f"{v:,} km", 96, anchor="ls", alpha=b, bold=True)
        return im, self.credit


class NumberCard:
    def __init__(self):
        self.bg = C.canvas()[0]
        self.t_n = at(1, "ロクジュウ")
        self.t_join = at(2, "ツナグト")
        self.t_km = at(2, "イチマン")
        self.t0 = at(1) - 0.1

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.4)
        text(d, (W / 2, 250), "日本の道路の橋は", 64, anchor="ms", alpha=a)
        b = ramp(t, self.t_n - 0.25, 0.4)
        k = 1 + 0.1 * np.sin(np.pi * min(1, max(0, (t - self.t_n) / 0.4)))
        text(d, (W / 2, 450), "約 69 万か所", int(140 * k), anchor="ms", alpha=b, bold=True)
        c = ramp(t, self.t_join - 0.1, 0.4)
        text(d, (W / 2, 640), "全部つなぐと", 64, anchor="ms", alpha=c)
        v = count(BRIDGE_KM, t, self.t_km - 0.1, at(2, "ニキロメエトル") + 0.4)
        text(d, (W / 2, 810), f"{v:,} km", 150, fill=WHITE, anchor="ms", alpha=c, bold=True)
        return im, C.credits(C.CREDIT_ROADS)


class BarChart:
    X0, X1 = 560, 1400
    YB, YE = (330, 430), (520, 620)
    LONGER = (820, 820)

    def __init__(self):
        self.bg = C.canvas()[0]
        self.t0 = at(3) - 0.1
        self.tb0, self.tb1 = at(3, "ハシオ"), at(3, "ツナイダダケデ") + 1.2
        self.te0, self.te1 = at(3, "コオソクドオロオ") - 0.5, at(3, "ミチヨリ")
        self.t_long = at(3, "ナガクナリマス")
        self.sc = (self.X1 - self.X0) / BRIDGE_KM

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.4)
        d.line((self.X0, 290, self.X0, 660), fill=PALE + (int(255 * a),), width=3)
        text(d, (self.X0, 715), "0 km", 40, fill=PALE, anchor="ms", bold=True, alpha=a)
        # the bridges (yellow)
        gb = ease((t - self.tb0) / (self.tb1 - self.tb0))
        nb = ramp(t, self.tb0 - 0.2, 0.4)
        text(d, (self.X0 - 30, (self.YB[0] + self.YB[1]) / 2 + 16), "道路の橋", 50, anchor="rm", alpha=nb, bold=True)
        if gb > 0:
            d.rectangle((self.X0, self.YB[0], self.X0 + max(2, BRIDGE_KM * self.sc * gb), self.YB[1]),
                        fill=YELLOW + (255,))
            text(d, (self.X0 + BRIDGE_KM * self.sc * gb + 20, (self.YB[0] + self.YB[1]) / 2 + 20),
                 f"{round(BRIDGE_KM * gb):,} km", 56, anchor="lm", bold=True) if gb < 0.999 else None
        if gb >= 0.999:
            text(d, (self.X0 + BRIDGE_KM * self.sc + 20, (self.YB[0] + self.YB[1]) / 2 + 20), f"{BRIDGE_KM:,} km", 56,
                 anchor="lm", bold=True)
        # the expressways (orange)
        ge = ease((t - self.te0) / (self.te1 - self.te0))
        ne = ramp(t, self.te0 - 0.2, 0.4)
        text(d, (self.X0 - 30, (self.YE[0] + self.YE[1]) / 2 + 16), "高速道路", 50, anchor="rm", alpha=ne, bold=True)
        if ge > 0:
            w = KM["expressway"] * self.sc * ge
            d.rectangle((self.X0, self.YE[0], self.X0 + max(2, w), self.YE[1]), fill=ROAD["expressway"] + (255,))
            text(d, (self.X0 + w + 20, (self.YE[0] + self.YE[1]) / 2 + 20), f"{round(KM['expressway'] * ge):,} km", 56,
                 anchor="lm", bold=True)
        # on "長くなります": a dashed line at the end of the expressways and the difference
        c = ramp(t, self.t_long - 0.3, 0.5)
        if c > 0:
            xe = self.X0 + KM["expressway"] * self.sc
            y = self.YB[0] - 20
            while y < self.YE[1] + 20:
                d.line((xe, y, xe, min(y + 14, self.YE[1] + 20)), fill=WHITE + (int(220 * c),), width=4)
                y += 26
            C.card(d, (330, 760, 1590, 900), alpha=c)
            diff = BRIDGE_KM - KM["expressway"]
            text(d, (960, 855), f"道路の橋のほうが、高速道路より {diff:,} km 長い", 52, anchor="ms", alpha=c, bold=True)
        return im, C.credits(C.CREDIT_ROADS)


class EarthEighth:
    LAT, LON0, LON1 = 18.0, 105.0, 150.0

    def __init__(self):
        self.t0 = at(5) - 0.1
        self.t_g0, self.t_g1 = at(5, "トンネルダケオ") + 0.3, at(5, "チキュウオ") + 0.1
        self.t_8 = at(5, "ハチブンノ")
        self.t_done = at(5, "デキマス")
        self.earth, self.project = C.big_earth(cx=W / 2, cy=H / 2 + 10, r=410, lon0=128.0, lat0=15.0)
        self.circle = [self.project(lon, self.LAT) for lon in np.arange(0, 360.01, 1.0)]

    def arc(self, d, upto, width=9):
        pts = [self.project(lon, self.LAT) for lon in np.arange(self.LON0, self.LON0 + (self.LON1 - self.LON0) * upto + 1e-6, 0.5)]
        for p, q in zip(pts, pts[1:]):
            if p[2] and q[2]:
                d.line((p[0], p[1], q[0], q[1]), fill=TUNNEL + (255,), width=width)
        return pts[-1]

    def __call__(self, t):
        im = self.earth.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.5)
        for p, q in zip(self.circle, self.circle[1:]):                    # one whole lap, faint
            if p[2] and q[2]:
                d.line((p[0], p[1], q[0], q[1]), fill=WHITE + (int(110 * a),), width=3)
        for k in range(8):                                                # the eighths
            x, y, s = self.project(self.LON0 + 45 * k, self.LAT)
            if s:
                d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=WHITE + (int(230 * a),))
        g = ease((t - self.t_g0) / (self.t_g1 - self.t_g0))
        if g > 0:
            tip = self.arc(d, g)
            d.ellipse((tip[0] - 9, tip[1] - 9, tip[0] + 9, tip[1] + 9), fill=TUNNEL + (255,))
        text(d, (1860, 190), "トンネルをつないだ道", 52, fill=TUNNEL, anchor="rs", alpha=ramp(t, self.t_g0 - 0.2, 0.4), stroke=5,
             bold=True)
        b = ramp(t, self.t_8 - 0.1, 0.3)
        if b > 0:
            k = 0.85 + 0.15 * ease((t - self.t_8) / 0.3)
            text(d, (1860, 300), "地球を 8 分の 1 周", int(84 * k), anchor="rs", alpha=b, stroke=6, bold=True)
        return im, C.credits(C.CREDIT_ROADS, C.CREDIT_EARTH)


class Chapter7:
    FADE = 0.3

    def __init__(self):
        cut = lambda t: t - 0.25
        self.starts = [0.0, at(1, "オヨソ") - 0.6, cut(at(3)), cut(at(4)), cut(at(5)), cut(at(6))]
        self.scenes = [
            Photo(PH_BRIDGE, 0, self.starts[1] + 1.0, CR_BRIDGE, focus=(0.5, 0.75), zoom=(1.0, 1.14)),
            NumberCard(),
            BarChart(),
            TunnelPhoto(PH_TUNNEL, self.starts[3], self.starts[4], CR_TUNNEL, focus=(0.5, 0.6), zoom=(1.0, 1.12)),
            EarthEighth(),
            Photo(PH_END, self.starts[5], CH.total, CR_END, focus=(0.5, 0.5), zoom=(1.0, 1.1)),
        ]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, credit)
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    c = Chapter7()
    print("scenes", [round(s, 2) for s in c.starts], "total", round(CH.total, 2))
    (HERE / "out").mkdir(exist_ok=True)
    if args.at:
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
