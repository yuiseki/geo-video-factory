"""Chapter 9: every road drawn on the map (地図に描かれた道を全部) -- OpenStreetMap.

    python3 render.py              # candidates/ch09.mp4
    python3 render.py --stills 2   # out/stills.jpg
    python3 render.py --at 31 50   # out/at_031.0.jpg (single frames to check)

Scenes (each starts on its line of the narration):
  map     Japan flat (common.japan_map), the four kinds of road; "OpenStreetMap" named on line 1
  card    two bars from 0: OSM's roads for cars 1,236,664 km and the statistics' 1,231,333 km, then "差は 0.4 %"
  paths   the same map; the legend row (violet, "地図に描かれた道", the same meaning as the line in space) comes
          first, then on "描かれています" the real OSM layer of path, footway, track, cycleway, pedestrian, steps and
          bridleway (opening/assets/roads/paths.png, made by trial/road_raster_paths.py) comes up between the
          municipal layer and the national roads; illustrations (hiker, children in a wood, bicycle on a pavement)
          on their words
  space   the Earth and the Moon to one scale: a violet line ("地図に描かれた道", legend first) out and back, out and
          back, out again: the 5th way out touches the Moon (bounce, flash), then a little beyond (194 万 km)
  people  illustrations of people drawing the map; a violet line below grows a little at a time
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import (DARK, EY, GREY, H, KM, MX, PALE, ROAD, TOTAL_KM, W, WHITE, YELLOW,  # noqa: E402
                    ease, ramp, text)

CH = C.Chapter(9)
OSM_CARS_KM = 1_236_664
OSM_ALL_KM = 1_940_000                       # 約 194 万 km (findings.md)
OSM_LINE = C.OSM_PURPLE                      # roads drawn on the map (OSM), legend shown first
ILLUST = "イラスト: いらすとや"
CREDIT_BM = "衛星画像: NASA Blue Marble (NASA GIBS)"
LEG = C.leg_km()


def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def P(i, kana=None, nth=0):
    """Line i start, or the nth accent phrase beginning with kana."""
    if kana is None:
        return CH.lines[i]["start"]
    hits = [CH.lines[i]["start"] + t for k, t in CH.phrases[i] if k.startswith(kana)]
    return hits[nth]


def fade_img(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    return im


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([16, 16, 21])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def pop(t, t0, d=0.3):
    return 0.85 + 0.15 * ease((t - t0) / d)


def legend_chip(d, y, colour, label, a=1.0):
    d.rounded_rectangle((72, y + 8, 112, y + 48), 6, outline=colour + (int(255 * a),), width=3,
                        fill=colour + (int(255 * a),))
    text(d, (132, y + 2), label, 44, alpha=a, stroke=4)


# ---------------------------------------------------------------- scene: the map
class MapScene:
    """Japan flat. With osm=True: the legend row, then the real OSM paths layer on its phrases, then a close-up of
    west Tokyo (real OSM lines, trial/road_inset.py) grows out of a yellow box on the map, with the illustrations
    over the mountains (登山道, 林道) and the city (駅前の歩道) on their words."""

    INSET = (40, 452)                         # top left of the close-up on the frame

    def __init__(self, osm):
        self.osm = osm
        C.japan_map({})
        self.lay = C._flat[next(iter(C._flat))][1]
        self.base = C.japan_map({})
        self.pos = self.lay["municipal"][1]
        if osm:
            # the real OSM layer, the same geometry as the four kinds (MAP_BOX over map_geom)
            x0, y0, w, h = C.map_geom()
            pa = Image.open(C.ASSETS / "roads" / "paths.png").resize((round(w), round(h)), Image.BOX)
            self.paths = pa          # no alpha boost: boosted, the violet fills the whole land and hides the density
            self.t_leg = P(3) - 0.1
            self.t_g = [P(3, "エガカレテ"), P(3, "イマス")]
            self.t_in = P(3, "ヤマノ") - 0.3
            self.t_pics = [P(3, "トザンドオ"), P(3, "リンドオ"), P(3, "エキマエノ")]
            # the close-up: municipal dimmed so the violet shows, then the paths, then the main roads
            d = C.ASSETS / "roads" / "inset_west_tokyo"
            meta = json.loads((d / "inset.json").read_text())
            iw, ih = meta["size"]
            ins = Image.new("RGBA", (iw, ih), DARK + (255,))
            for k in ["municipal", "paths", "prefectural", "national", "expressway"]:
                ins.alpha_composite(fade_img(Image.open(d / f"{k}.png"), 0.5 if k == "municipal" else 1.0))
            self.inset = ins
            bw, bs, be, bn = meta["box"]
            (ax, ay), (bx, by) = C.lonlat_xy(bw, bn), C.lonlat_xy(be, bs)
            self.rect = (ax, ay, bx, by)
            self.panel = (self.INSET[0], self.INSET[1], self.INSET[0] + iw, self.INSET[1] + ih)
        pics = [("tozan_fuku_man.png", 170, "登山道", 0.10), ("yagai_kyoushitsu_casual_walk.png", 150, "林道", 0.30),
                ("jitensya_hodou.png", 130, "駅前の歩道", 0.80)]     # x of the centre within the close-up
        self.pics = [(C.irasutoya(n, h), lab, fx) for n, h, lab, fx in pics]

    def __call__(self, t):
        im = self.base.copy()
        # violet comes up in two steps, on "描かれて" and on "います"
        pv = 0.5 * ramp(t, self.t_g[0] - 0.2, 0.6) + 0.5 * ramp(t, self.t_g[1] - 0.1, 0.6) if self.osm else 0
        for k in ["prefectural", "municipal", "national", "expressway"]:
            a = 1.0 - 0.45 * pv if k == "municipal" else 1.0
            im.alpha_composite(fade_img(self.lay[k][0], a), self.lay[k][1])
            if k == "municipal" and pv > 0:
                im.alpha_composite(fade_img(self.paths, pv), self.pos)
        d = ImageDraw.Draw(im, "RGBA")
        C.kinds_panel(d, dict(KM))
        if self.osm:
            legend_chip(d, 70 + 4 * 74, OSM_LINE, "国の統計に入らない道", ramp(t, self.t_leg, 0.4))
            r = ramp(t, self.t_in - 0.3, 0.3)
            if r > 0:
                d.rectangle(self.rect, outline=YELLOW + (int(255 * r),), width=3)
            u = ease((t - self.t_in) / 0.55)
            if u > 0:
                bx = [ra + (pa - ra) * u for ra, pa in zip(self.rect, self.panel)]
                size = (max(1, round(bx[2] - bx[0])), max(1, round(bx[3] - bx[1])))
                # the box on the map and its close-up, joined (left corners of the box to the right corners of the
                # close-up, which lies to the left; drawn first, so the close-up covers them)
                d.line((self.rect[0], self.rect[1], bx[2], bx[1]), fill=YELLOW + (150,), width=2)
                d.line((self.rect[0], self.rect[3], bx[2], bx[3]), fill=YELLOW + (150,), width=2)
                ins = self.inset if u >= 1 else self.inset.resize(size, Image.BILINEAR)
                im.alpha_composite(ins, (round(bx[0]), round(bx[1])))
                d = ImageDraw.Draw(im, "RGBA")
                d.rectangle(bx, outline=YELLOW + (255,), width=3)
                if u >= 1:
                    text(d, (self.panel[0] + 14, self.panel[1] + 8), "東京の西部", 40, stroke=5)
            px0, py0, px1, py1 = self.panel
            for (pic, lab, fx), t0 in zip(self.pics, self.t_pics):
                a = ramp(t, t0 - 0.15, 0.35)
                if a <= 0:
                    continue
                x = round(px0 + (px1 - px0) * fx - pic.width / 2)
                y0 = py1 - 12 - pic.height + C.bob(t, fx * 3, 5)
                im.alpha_composite(fade_img(pic, a), (x, y0))
                d = ImageDraw.Draw(im, "RGBA")
                text(d, (x + pic.width / 2, y0 - 8), lab, 40, alpha=a, anchor="ms", stroke=5)
        else:
            c = ramp(t, P(1, "オオプン") - 0.2, 0.4)
            if c > 0:
                C.card(d, (60, 700, 860, 880), alpha=c)
                text(d, (460, 810), "OpenStreetMap", int(84 * pop(t, P(1, "オオプン") - 0.2)), alpha=c, anchor="ms")
        cr = [C.CREDIT_ROADS, C.CREDIT_OSM, CREDIT_BM]
        if self.osm:
            cr.append(ILLUST)
        elif t < P(1, "オオプン") - 0.2:
            cr = [C.CREDIT_ROADS, CREDIT_BM]
        return im, tuple(cr)


# ---------------------------------------------------------------- scene: the two numbers
class CardScene:
    def __init__(self):
        self.bg = backdrop()
        self.t_osm = P(2, "ヒャク")
        self.t_stat = P(2, "クニノ")
        self.t_diff = P(2, "レエテン")

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        x0, x1 = 160, 1760
        vmax = 1_300_000
        # bars from 0
        a = ramp(t, P(2, "オオプン"), 0.4)
        text(d, (x0, 170), "車の通る道の長さ", 52, alpha=a, anchor="ls")
        d.line((x0, 230, x0, 800), fill=PALE + (int(255 * a),), width=3)
        text(d, (x0, 835), "0", 40, fill=PALE, alpha=a, anchor="mt")
        rows = [("OpenStreetMap", OSM_CARS_KM, self.t_osm, 270), ("国の統計", TOTAL_KM, self.t_stat, 520)]
        for name, v, t0, y in rows:
            b = ramp(t, t0 - 0.2, 0.4)
            if b <= 0:
                continue
            grow = ease((t - t0 + 0.2) / 1.0)
            w = (x1 - x0) * v / vmax * grow
            focus = (name == "OpenStreetMap" and t < self.t_stat - 0.1) or (name == "国の統計" and t >= self.t_stat - 0.1)
            col = YELLOW if focus else GREY
            text(d, (x0 + 10, y - 20), name, 48, alpha=b, anchor="ls", stroke=4)
            d.rectangle((x0, y, x0 + w, y + 130), fill=col + (int(255 * b),))
            text(d, (x0 + w - 20, y + 65), f"{C.kms(v)} km", int(64 * pop(t, t0 - 0.2)), fill=DARK, alpha=b * grow,
                 anchor="rm", bold=True)
        c = ramp(t, self.t_diff - 0.15, 0.35)
        if c > 0:
            C.card(d, (1020, 720, 1840, 850), alpha=c)
            text(d, (1430, 812), "差は 0.4 %", int(96 * pop(t, self.t_diff - 0.15)), alpha=c, anchor="ms")
        return im, (C.CREDIT_ROADS, C.CREDIT_OSM)


# ---------------------------------------------------------------- scene: the Earth and the Moon
KNOTS = [(46.0, 0.0), (46.9, 1.0), (47.7, 2.0), (48.55, 3.0), (49.5, 4.0), (51.4, 5.0), (52.15, OSM_ALL_KM / LEG)]
T_TOUCH = KNOTS[5][0]


def legs_at(t):
    if t <= KNOTS[0][0]:
        return 0.0
    for (ta, la), (tb, lb) in zip(KNOTS, KNOTS[1:]):
        if t < tb:
            return la + (lb - la) * ease((t - ta) / (tb - ta))
    return KNOTS[-1][1]


class SpaceScene:
    def __init__(self):
        self.bg = C.space_scene()
        self.t_leg = P(4, "エガカレタ")
        self.t_num = P(4, "ヒャク")
        self.t_five = P(5, "ツキニ")
        r = 14
        self.moon = self.bg.crop((int(MX - r), int(EY - r), int(MX + r), int(EY + r)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        C.road_line(ImageDraw.Draw(lay, "RGBA"), [(OSM_LINE, LEG)], start_km=4 * LEG, width=22)
        self.glow = lay.filter(ImageFilter.GaussianBlur(10))

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        km = legs_at(t) * LEG
        if km < 1:
            C.dots_to_moon(d, C._x0())
        if km > 0:
            C.road_line(d, [(OSM_LINE, OSM_ALL_KM)], upto_km=km)
        f = max(0.0, 1 - abs(t - T_TOUCH - 0.15) / 0.55)
        if f > 0:
            im.alpha_composite(fade_img(self.glow, f))
            d = ImageDraw.Draw(im, "RGBA")
            C.road_line(d, [(OSM_LINE, LEG)], start_km=4 * LEG, width=int(7 + 4 * f))
        s = t - T_TOUCH
        if 0 <= s < 1.2:
            k = 1 + 1.6 * math.exp(-3.2 * s) * abs(math.sin(math.pi * s / 0.45))
            mm = self.moon.resize((int(self.moon.width * k), int(self.moon.height * k)), Image.LANCZOS)
            im.alpha_composite(mm, (int(MX - mm.width / 2), int(EY - mm.height / 2)))
            d = ImageDraw.Draw(im, "RGBA")
        C.space_labels(d)
        # the legend first, top left where the four kinds were
        a = ramp(t, self.t_leg - 0.1, 0.4)
        legend_chip(d, 70, OSM_LINE, "地図に描かれた道の全部", a)
        b = ramp(t, self.t_num - 0.15, 0.35)
        if b > 0:
            C.card(d, (960, 90, 1840, 330), alpha=b)
            text(d, (1400, 170), "OpenStreetMap の道の全部", 48, alpha=b, anchor="ms")
            text(d, (1400, 290), "およそ 194 万 km", int(96 * pop(t, self.t_num - 0.15)), alpha=b, anchor="ms")
        c = ramp(t, self.t_five - 0.1, 0.35)
        if c > 0:
            text(d, (1290, 800), "5 回目の片道で、月に届いた", int(60 * pop(t, self.t_five - 0.1)), alpha=c,
                 anchor="ms", stroke=5)
        return im, (C.CREDIT_OSM, C.CREDIT_EARTH)


# ---------------------------------------------------------------- scene: the people who drew it
class PeopleScene:
    def __init__(self, t0):
        self.t0 = t0
        self.bg = backdrop()
        self.items = [("video_kaigi.png", 330), ("tozan_fuku_man.png", 340),
                      ("job_sokuryoushi.png", 330), ("yagai_kyoushitsu_casual_walk.png", 300),
                      ("jitensya_hodou.png", 260)]
        self.imgs = [C.irasutoya(n, h) for n, h in self.items]
        self.t_first = P(6, "タクサンノ") - 0.1
        self.t_last = P(6, "エガキタシテ") + 0.2
        self.t_line0 = P(6, "コノ")
        self.t_line1 = CH.end(6) - 0.3

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        n = len(self.imgs)
        xs = np.linspace(190, W - 190, n)
        for i, (pic, x) in enumerate(zip(self.imgs, xs)):
            t0 = self.t_first + (self.t_last - self.t_first) * i / (n - 1)
            a = ramp(t, t0, 0.35)
            if a <= 0:
                continue
            y = 740 - pic.height + C.bob(t, i * 0.37, 6)
            im.alpha_composite(fade_img(pic, a), (int(x - pic.width / 2), y))
        d = ImageDraw.Draw(im, "RGBA")
        # the violet line below grows a little at a time (steps)
        u = min(max((t - self.t_line0) / (self.t_line1 - self.t_line0), 0), 1)
        steps = 12
        u = math.floor(u * steps) / steps + ease(u * steps - math.floor(u * steps)) / steps if u < 1 else 1
        x_a, x_b = 140, W - 140
        d.line((x_a, 860, x_a + (x_b - x_a) * u, 860), fill=OSM_LINE + (255,), width=9)
        return im, (C.CREDIT_OSM, ILLUST)


# ---------------------------------------------------------------- the chapter
class Chapter9:
    FADE = 0.3

    def __init__(self):
        cut = lambda t: t - 0.25
        self.starts = [0.0, cut(P(2)), cut(P(3)), cut(P(4)), cut(P(6))]
        self.scenes = [MapScene(False), CardScene(), MapScene(True), SpaceScene(), PeopleScene(cut(P(6)))]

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
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    c = Chapter9()
    print("scenes", [round(s, 2) for s in c.starts], "legs", round(OSM_ALL_KM / LEG, 3), "total", round(CH.total, 2))
    if args.at:
        (HERE / "out").mkdir(exist_ok=True)
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch09.mp4"))


if __name__ == "__main__":
    main()
