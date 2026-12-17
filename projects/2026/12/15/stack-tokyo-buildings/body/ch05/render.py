"""Chapter 5: the day Tokyo went past 31 m (31メートルを越えた日).

    python3 render.py              # candidates/ch05.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words, so a re-synthesised voice still fits):
  debate     drawn: a stiff building that shakes with the ground and a soft one that sways, under the red 31 m wall
  timeline   the 31 m wall as a red line along the years from 1919; at 1963 it turns dotted and fades
  kasumi     photo: the Kasumigaseki Building from below, panning up; its year, height and storeys
  willow     illustration: a weeping willow and a soft tower swaying together
  muto       photo (another view of the building), darkened, with a card: who led the committee
  cups       drawn: the building as a unit of size, copies counted
  timeline   again, 1968 and 1970 added
  compare    white silhouettes to one scale: Kasumigaseki 147 m, Sunshine 60 about 240 m, Mori JP Tower about 330 m,
             the 31 m line dotted
  sunshine   photo: Sunshine 60
  mori       photo: Azabudai Hills Mori JP Tower
  compare    again, all three; the 31 m line lights up: still in the law
  elevator   illustration: a building cut open, the red 31 m line, the emergency lift, a firefighter;
             the floors above 31 m shaded
The heights and years here are facts of buildings and laws (script.md, research/trivia.md), not data of the tower.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, H, PALE, RED, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(5)
ILLUST = "イラスト: いらすとや"
REF_KASUMI = "commons:Kasumigaseki_building_-_Nov_21_2019_various_16_02_20_011000.jpeg"
REF_KASUMI2 = "commons:Kasumigaseki_building_-_Nov_21_2019_various_16_02_25_344000.jpeg"
REF_SUNSHINE = "commons:Ikebukuro-Tokyo---2024-06_003.jpg"
REF_MORI = "commons:Azabudai_Hills_Mori_JP_Tower_on_opening_day,_seen_from_Roppongi_Hills.jpg"
CREDIT_KASUMI = "写真: Nesnad / Wikimedia Commons (CC BY 4.0)"
CREDIT_SUNSHINE = "写真: RuinDig/Yuki Uchida / Wikimedia Commons (CC BY 4.0)"
CREDIT_MORI = "写真: Syced / Wikimedia Commons (CC0)"

WALL_M = 31.0
# (name, height m, year, label): the heights the narration says (script.md: 147 m, about 240 m, about 330 m)
RECORDS = [("霞が関ビル", 147.0, 1968, "147 m"), ("サンシャイン60", 240.0, 1978, "約240 m"),
           ("麻布台ヒルズ森JPタワー", 330.0, 2023, "約330 m")]


# ---------------------------------------------------------------- times, found by the words of the narration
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


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGB")


def shrink(img, k=1.5):
    """A photo scaled down to k times the size that covers the frame (faster per-frame pans)."""
    sc = max(W / img.width, H / img.height) * k
    if img.width / img.height < W / H * 0.85:              # tall: photo_frame fits its height
        sc = H / img.height * k
    if sc >= 1:
        return img
    return img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)


def red_line(d, y, x0, x1, alpha=1.0, dotted=False, width=6):
    if alpha <= 0.01:
        return
    col = RED + (int(255 * alpha),)
    if dotted:
        C.dashed_h(d, y, col, x0=x0, x1=x1, dash=14, gap=14, width=width - 1)
    else:
        d.line((x0, y, x1, y), fill=col, width=width)


def windows(d, x0, y0, x1, y1, fl, alpha=255):
    """Rows of dark windows on a building face."""
    for y in np.arange(y0 + fl * 0.3, y1 - fl * 0.5, fl):
        for x in np.arange(x0 + 12, x1 - 18, 26):
            d.rectangle((x, y, x + 12, y + fl * 0.4), fill=(86, 64, 36, alpha))


# ---------------------------------------------------------------- scene: the stiff and the soft
class Debate:
    GY, PXM = 860, 16.0                          # ground line, px per metre
    H_B = 29.0                                   # both buildings stand under the wall

    def __init__(self):
        self.ywall = self.GY - WALL_M * self.PXM
        self.t_q = at("高いビルを", "タカイ")
        self.t_shake = at("建物を硬く", "ユレニ")
        self.t_stiff = at("建物を硬く", "ゴオ")
        self.t_soft = at("建物を硬く", "ジュウコオゾオ")
        self.t_card = at("建物を硬く", "ジュウゴオロンソオト")
        self.t_still = at("論争は", "ケッチャク")
        self.t_war = at("論争は", "センソオノ")

    def amp(self, t):
        """How hard the ground shakes now."""
        return ramp(t, self.t_shake, 0.5) * (1 - ramp(t, self.t_still + 0.6, 1.2))

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        a = self.amp(t)
        jig = 9 * a * math.sin(2 * math.pi * 3.2 * t)            # the ground, fast
        sway = 70 * a * math.sin(2 * math.pi * 0.55 * (t - self.t_shake))   # the soft top, slow
        d.rectangle((0, self.GY, W, H), fill=(22, 22, 29, 255))
        d.line((0, self.GY, W, self.GY), fill=PALE + (255,), width=3)
        for k in range(0, W, 60):                                   # ground hatching moves with the ground
            d.line((k + jig, self.GY + 6, k + jig - 24, self.GY + 30), fill=(83, 83, 90, 255), width=3)
        hp = self.H_B * self.PXM
        # the stiff one: one box, moves with the ground, does not bend
        x0, x1 = 360 + jig, 700 + jig
        d.rectangle((x0, self.GY - hp, x1, self.GY), fill=(236, 132, 120, 255), outline=(70, 48, 24, 255), width=3)
        windows(d, x0, self.GY - hp, x1, self.GY, 46)
        d.line((x0, self.GY - hp, x1, self.GY), fill=(70, 48, 24, 255), width=8)
        d.line((x1, self.GY - hp, x0, self.GY), fill=(70, 48, 24, 255), width=8)
        # the soft one: floors that lean further the higher they are
        cx, wb, n = 1300, 240, 10
        for k in range(n):
            ya, yb = self.GY - hp * k / n, self.GY - hp * (k + 1) / n
            oa = jig + sway * (k / n) ** 1.4
            ob = jig + sway * ((k + 1) / n) ** 1.4
            d.polygon([(cx - wb / 2 + oa, ya), (cx + wb / 2 + oa, ya), (cx + wb / 2 + ob, yb), (cx - wb / 2 + ob, yb)],
                      fill=(236, 132, 120, 255), outline=(70, 48, 24, 255))
            for x in np.arange(-wb / 2 + 16, wb / 2 - 24, 28):
                xm = (oa + ob) / 2
                d.rectangle((cx + x + xm, yb + 12, cx + x + xm + 12, yb + 26), fill=(86, 64, 36, 255))
        # the wall
        red_line(d, self.ywall, 120, W - 120)
        text(d, (W - 120, self.ywall + 62), "31 mの壁", 48, fill=RED, anchor="rs", stroke=4)
        # labels
        a1 = ramp(t, self.t_stiff, 0.4)
        text(d, (530, 262), "剛構造", 72, anchor="ms", alpha=a1)
        text(d, (530, 322), "硬くして揺れに耐える", 44, fill=PALE, anchor="ms", alpha=a1)
        a2 = ramp(t, self.t_soft, 0.4)
        text(d, (1300, 262), "柔構造", 72, anchor="ms", alpha=a2)
        text(d, (1300, 322), "柔らかくして揺れを受け流す", 44, fill=PALE, anchor="ms", alpha=a2)
        a3 = ramp(t, self.t_card, 0.4)
        if a3 > 0:
            C.card(d, (560, 26, 1360, 186), alpha=a3)
            text(d, (960, 100), "柔剛論争 (1920年代〜)", 60, anchor="ms", alpha=a3)
            a4 = ramp(t, self.t_still, 0.4)
            text(d, (960, 164), "決着しないまま、戦争の時代へ", 44, fill=PALE, anchor="ms", alpha=a3 * a4)
        return im, ()


# ---------------------------------------------------------------- scene: the wall along the years
class Timeline:
    Y0, X0, X1, YR0, YR1 = 640, 160, 1760, 1915, 1980

    def __init__(self, marks, t_cut):
        """marks: (year, label, colour, appear time); t_cut: when the wall turns dotted (1963)."""
        self.marks = marks
        self.t_cut = t_cut

    def x(self, yr):
        return self.X0 + (self.X1 - self.X0) * (yr - self.YR0) / (self.YR1 - self.YR0)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "東京の建物の高さの決まり", 48)
        d.line((self.X0 - 40, self.Y0, self.X1 + 40, self.Y0), fill=PALE + (255,), width=4)
        for yr in range(1920, self.YR1 + 1, 10):
            d.line((self.x(yr), self.Y0 - 10, self.x(yr), self.Y0 + 10), fill=PALE + (255,), width=3)
            text(d, (self.x(yr), self.Y0 + 60), f"{yr}", 40, fill=PALE, anchor="ms", bold=True)
        # the wall: solid from 1919 to 1963, dotted and faint afterwards
        yw = self.Y0 - 150
        u = ramp(t, self.t_cut, 0.8)
        xc = self.x(1963)
        red_line(d, yw, self.x(1919), xc)
        if u > 0:
            red_line(d, yw, xc, self.x(self.YR1), alpha=0.45 * u, dotted=True)
        text(d, (self.x(1919) + 10, yw - 18), "31 mの壁", 48, fill=RED, stroke=4, anchor="ls")
        for yr, lab, col, ta, side in self.marks:
            a = ramp(t, ta, 0.4)
            if a <= 0:
                continue
            x = self.x(yr)
            k = 0.8 + 0.2 * ease((t - ta) / 0.3)
            d.ellipse((x - 14, self.Y0 - 14, x + 14, self.Y0 + 14), fill=col + (int(255 * a),))
            above = yr != 1919
            if above:
                xt, an = {"m": (x, "ms"), "r": (x - 24, "rs"), "l": (x + 24, "ls")}[side]
                text(d, (xt, 300), f"{yr}年", int(72 * k), fill=col, anchor=an, alpha=a)
                for j, s in enumerate(lab):
                    text(d, (xt, 360 + 52 * j), s, 44, anchor=an, alpha=a)
            else:
                text(d, (x, self.Y0 + 140), f"{yr}年", 52, fill=col, anchor="ms", alpha=a)
                for j, s in enumerate(lab):
                    text(d, (x, self.Y0 + 196 + 50 * j), s, 40, anchor="ms", alpha=a)
        return im, ()


# ---------------------------------------------------------------- photo scenes
class Photo:
    def __init__(self, ref, t0, t1, credit, zoom=(1.0, 1.1), f0=(0.5, 0.5), f1=(0.5, 0.5), dim=1.0, cap=None):
        self.img = shrink(C.photo(ref))
        self.t0, self.t1, self.credit = t0, t1, credit
        self.zoom, self.f0, self.f1, self.dim = zoom, f0, f1, dim
        self.cap = cap or []                         # (time, text, size, colour)

    def base(self, t):
        u = ease((t - self.t0) / max(0.1, self.t1 - self.t0))
        f = (self.f0[0] + (self.f1[0] - self.f0[0]) * u, self.f0[1] + (self.f1[1] - self.f0[1]) * u)
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=self.zoom, focus=f).convert("RGB")
        if self.dim < 1:
            im = Image.eval(im, lambda v: int(v * self.dim))
        return im

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        shown = [c for c in self.cap if t >= c[0] - 0.01]
        if shown:
            a0 = ramp(t, shown[0][0], 0.4)
            hgt = 60 + sum(c[2] + 26 for c in shown)
            C.card(d, (60, 60, 60 + max(font(c[2]).getlength(c[1]) for c in self.cap) + 80, 60 + hgt), alpha=a0)
            y = 90
            for ta, s, size, col in shown:
                y += size + 16
                k = 0.85 + 0.15 * ease((t - ta) / 0.3) if size >= 80 else 1.0
                text(d, (100, y), s, int(size * k), fill=col, anchor="ls", alpha=ramp(t, ta, 0.35))
                y += 10
        return im, (self.credit,)


class Muto(Photo):
    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0 + 0.2, 0.4)
        C.card(d, (440, 260, 1480, 760), alpha=a)
        text(d, (960, 360), "超高層ビルの委員会を率いた", 52, fill=PALE, anchor="ms", alpha=a)
        b = ramp(t, at("鹿島建設", "ムトオ"), 0.35)
        k = 0.85 + 0.15 * ease((t - at("鹿島建設", "ムトオ")) / 0.3)
        text(d, (960, 540), "武藤清", int(120 * k), anchor="ms", alpha=b)
        c = ramp(t, at("鹿島建設", "コオゾオノ"), 0.35)
        text(d, (960, 640), "構造の研究者", 48, anchor="ms", alpha=c)
        text(d, (960, 712), "鹿島建設の副社長", 48, fill=PALE, anchor="ms", alpha=a)
        return im, (self.credit,)


# ---------------------------------------------------------------- scene: the willow
class Willow:
    def __init__(self, t0):
        self.t0 = t0
        self.tree = C.irasutoya("tree_shidare_yanagi.png", 560)
        self.t_wind = at("柳が", "ヤナギガ")
        self.t_soft = at("柳が", "ジュウコオゾオデ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        gy = 860
        d.rectangle((0, gy, W, H), fill=(22, 22, 29, 255))
        d.line((0, gy, W, gy), fill=PALE + (255,), width=3)
        a = ramp(t, self.t_wind, 0.6)
        ang = 3.0 * a * math.sin(2 * math.pi * 0.45 * (t - self.t_wind))
        tree = self.tree.rotate(ang, resample=Image.BICUBIC, center=(self.tree.width / 2, self.tree.height),
                                expand=False)
        im.paste(tree, (470 - tree.width // 2, gy - tree.height + 6), tree)
        d = ImageDraw.Draw(im, "RGBA")
        # wind lines
        for k in range(3):
            xw = (t * 260 + k * 300) % 900 + 60
            text(d, (xw, 300 + k * 70), "〜", 60, fill=PALE, alpha=0.5 * a)
        # a tall soft tower swaying with the same rhythm
        cx, wb, n, hp = 1300, 150, 18, 640
        sway = 40 * a * math.sin(2 * math.pi * 0.45 * (t - self.t_wind))
        for k in range(n):
            ya, yb = gy - hp * k / n, gy - hp * (k + 1) / n
            oa, ob = sway * (k / n) ** 1.6, sway * ((k + 1) / n) ** 1.6
            d.polygon([(cx - wb / 2 + oa, ya), (cx + wb / 2 + oa, ya), (cx + wb / 2 + ob, yb), (cx - wb / 2 + ob, yb)],
                      fill=(236, 132, 120, 255), outline=(70, 48, 24, 255))
            for x in np.arange(-wb / 2 + 14, wb / 2 - 20, 24):
                xm = (oa + ob) / 2
                d.rectangle((cx + x + xm, yb + 9, cx + x + xm + 10, yb + 22), fill=(86, 64, 36, 255))
        b = ramp(t, self.t_soft, 0.4)
        text(d, (1580, 380), "柔構造", 72, anchor="ls", alpha=b)
        text(d, (1580, 450), "揺れを", 48, fill=PALE, anchor="ls", alpha=b)
        text(d, (1580, 510), "逃がす", 48, fill=PALE, anchor="ls", alpha=b)
        text(d, (470, 180), "柳が風を受け流すように", 52, anchor="ms", alpha=a)
        text(d, (1300, 180), "霞が関ビル", 52, anchor="ms", alpha=ramp(t, self.t0, 0.4))
        return im, (ILLUST,)


# ---------------------------------------------------------------- scene: the building as a unit of size
class Cups:
    GY = 820

    def __init__(self, t0):
        self.t0 = t0
        self.t_ruler = at("大きさの物差し", "モノサシニモ")
        self.t_cups = at("大きさの物差し", "ナンバイブン")
        self.t_ask = at("大きさの物差し", "キイタ")

    def block(self, d, x, a):
        w, h = 150, 147 * 3.0
        d.rectangle((x - w / 2, self.GY - h, x + w / 2, self.GY), fill=WHITE + (int(40 * a),),
                    outline=WHITE + (int(255 * a),), width=4)
        for y in np.arange(self.GY - h + 14, self.GY - 10, 24):
            d.line((x - w / 2 + 14, y, x + w / 2 - 14, y), fill=WHITE + (int(70 * a),), width=2)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        d.line((80, self.GY, W - 80, self.GY), fill=PALE + (255,), width=3)
        self.block(d, 300, ramp(t, self.t0, 0.4))
        text(d, (300, self.GY + 60), "霞が関ビル" if t < self.t_cups else "1杯", 44, anchor="ms",
             alpha=ramp(t, self.t0, 0.4))
        a = ramp(t, self.t_ruler, 0.4)
        text(d, (1180, 200), "大きさの物差し", 64, anchor="ms", alpha=a)
        n = 0
        for k in range(1, 6):
            tk = self.t_cups + 0.35 * k
            b = ramp(t, tk, 0.25)
            if b <= 0:
                continue
            n = k + 1
            x = 300 + 260 * k
            self.block(d, x, b)
            text(d, (x, self.GY + 60), f"{k + 1}杯", 44, anchor="ms", alpha=b)
        if n:
            c = ramp(t, self.t_cups, 0.3)
            text(d, (1180, 300), "霞が関ビル 何杯分", 72, fill=WHITE, anchor="ms", alpha=c)
        return im, ()


# ---------------------------------------------------------------- scene: the records to one scale
class Compare:
    GY, PXM = 790, 1.75                        # 330 m -> 578 px

    def __init__(self, shows, t_law=None):
        """shows: appear time of each record (RECORDS order); t_law: when the 31 m line lights up."""
        self.shows = shows
        self.t_law = t_law

    def silhouette(self, d, x, hm, kind, a):
        hp = hm * self.PXM
        col = WHITE + (int(255 * a),)
        fill = WHITE + (int(36 * a),)
        if kind == 0:                                   # a plain slab
            d.rectangle((x - 70, self.GY - hp, x + 70, self.GY), fill=fill, outline=col, width=4)
        elif kind == 1:                                 # a slab with a crown
            d.rectangle((x - 75, self.GY - hp, x + 75, self.GY), fill=fill, outline=col, width=4)
            d.rectangle((x - 40, self.GY - hp - 14, x + 40, self.GY - hp), fill=fill, outline=col, width=3)
        else:                                           # a tapering tower
            pts = [(x - 95, self.GY), (x - 72, self.GY - hp), (x + 72, self.GY - hp), (x + 95, self.GY)]
            d.polygon(pts, fill=fill, outline=col)
            d.line(pts + [pts[0]], fill=col, width=4)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "東京の高さの記録 (同じ縮尺)", 48)
        d.line((80, self.GY, W - 80, self.GY), fill=PALE + (255,), width=3)
        yw = self.GY - WALL_M * self.PXM
        lit = ramp(t, self.t_law, 0.4) if self.t_law else 0.0
        red_line(d, yw, 120, W - 120, alpha=0.6 + 0.4 * lit, dotted=lit < 0.5, width=6 if lit < 0.5 else 8)
        text(d, (130, yw - 16), "31 m", 48 if lit < 0.5 else int(48 + 16 * lit), fill=RED, anchor="ls", stroke=4)
        if lit > 0:
            C.card(d, (100, 200, 740, 330), alpha=lit)
            text(d, (420, 286), "31 mは、いまも法律に", 52, anchor="ms", alpha=lit)
        xs = [520, 900, 1360]
        for k, (name, hm, yr, lab) in enumerate(RECORDS):
            a = ramp(t, self.shows[k], 0.4)
            if a <= 0:
                continue
            x = xs[k]
            self.silhouette(d, x, hm, k, a)
            ytop = self.GY - hm * self.PXM
            text(d, (x, ytop - 24 - (14 if k == 1 else 0)), lab, 56, anchor="ms", alpha=a, stroke=4)
            text(d, (x, self.GY + 50), name if k < 2 else "森JPタワー", 40, anchor="ms", alpha=a)
            text(d, (x, self.GY + 96), f"{yr}年", 36, fill=PALE, anchor="ms", alpha=a, bold=True)
        return im, ()


# ---------------------------------------------------------------- scene: the emergency lift
class Elevator:
    GY, PXM = 860, 10.0                       # 60 m building -> 600 px

    def __init__(self, t0):
        self.t0 = t0
        self.fire = C.irasutoya("job_syouboushi_man.png", 300)
        self.lift = C.irasutoya("elevator_door_open.png", 150)
        self.t_fire = at("非常用", "ショオボオタイガ")
        self.t_lift = at("非常用", "ヒジョオヨオノ")
        self.t_above = at("より上の階", "ウエノ")
        self.t_hard = at("より上の階", "ハイリニクイカラ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((0, self.GY, W, H), fill=(22, 22, 29, 255))
        d.line((0, self.GY, W, self.GY), fill=PALE + (255,), width=3)
        hm = 60.0
        x0, x1 = 820, 1240
        top = self.GY - hm * self.PXM
        d.rectangle((x0, top, x1, self.GY), fill=(236, 132, 120, 255), outline=(70, 48, 24, 255), width=3)
        fl = 3.75 * self.PXM
        for y in np.arange(self.GY - fl, top, -fl):
            d.line((x0, y, x1, y), fill=(148, 59, 54, 255), width=2)
        windows(d, x0 + 150, top, x1, self.GY, fl)
        # the lift shaft
        sx0, sx1 = x0 + 24, x0 + 126
        d.rectangle((sx0, top + 10, sx1, self.GY), fill=(70, 70, 77, 255))
        yw = self.GY - WALL_M * self.PXM
        # floors above the wall, shaded once spoken
        sa = ramp(t, self.t_above, 0.5)
        if sa > 0:
            d.rectangle((x0, top, x1, yw), fill=(22, 22, 29, int(150 * sa)))
        red_line(d, yw, 200, W - 200, width=7)
        text(d, (W - 200, yw - 16), "31 m", 56, fill=RED, anchor="rs", stroke=4)
        # the lift car rides up the shaft
        la = ramp(t, self.t_lift, 0.4)
        if la > 0:
            u = ease((t - self.t_lift) / 2.5)
            ly = int(self.GY - self.lift.height - (self.GY - top - self.lift.height - 20) * u)
            lift = self.lift.resize((sx1 - sx0 - 6, int(self.lift.height * (sx1 - sx0 - 6) / self.lift.width)))
            im.paste(lift, (sx0 + 3, ly), lift)
            d = ImageDraw.Draw(im, "RGBA")
            text(d, (x0 - 30, 300), "非常用", 52, anchor="rs", alpha=la, stroke=4)
            text(d, (x0 - 30, 364), "エレベーター", 52, anchor="rs", alpha=la, stroke=4)
            d.line((x0 - 24, 330, sx0 + 10, 360), fill=WHITE + (int(255 * la),), width=3)
        fa = ramp(t, self.t_fire, 0.4)
        if fa > 0:
            im.paste(self.fire, (520 - self.fire.width // 2, self.GY - self.fire.height + 10 + C.bob(t, 0, 4)),
                     self.fire)
            d = ImageDraw.Draw(im, "RGBA")
            text(d, (520 - self.fire.width // 2 - 20, self.GY - 120), "消防隊", 48, anchor="rs", alpha=fa, stroke=4)
        a = ramp(t, self.t0 + 0.2, 0.4)
        text(d, (100, 120), "高さ31 mを超える建物には、非常用のエレベーター", 48, alpha=a)
        text(d, (100, 180), "建築基準法 第34条", 40, fill=PALE, alpha=a)
        ha = ramp(t, self.t_hard, 0.4)
        if ha > 0:
            C.card(d, (1300, 420, 1840, 600), alpha=ha)
            text(d, (1570, 494), "31 mより上の階は", 44, anchor="ms", alpha=ha)
            text(d, (1570, 566), "外から入りにくい", 52, fill=CORAL, anchor="ms", alpha=ha)
        return im, (ILLUST,)


# ---------------------------------------------------------------- the chapter
class Chapter5:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        t_kasumi = cut("霞が関ビルが完成")
        t_willow = cut("柳が")
        t_muto = cut("鹿島建設")
        t_cups = cut("大きさの物差し")
        t_1970 = cut("全国の制度")
        t_rec = cut("その後も伸び")
        t_sun = at("その後も伸び", "セン") - 0.2
        t_mori = at("その後も伸び", "ニセン") - 0.2
        t_law = cut("いまも法律")
        t_lift = cut("非常用")
        starts = [0.0, cut("1963年"), t_kasumi, t_willow, t_muto, t_cups, t_1970, t_rec, t_sun, t_mori, t_law, t_lift]
        self.starts = starts
        t63 = at("1963年", "セン")
        t_cut = at("1963年", "カワッテ")
        marks63 = [(1919, ["100尺 (31 m) まで"], RED, 0.0, "m"),
                   (1963, ["容積地区制", "建物の大きさを容積で縛る"], WHITE, t63, "m")]
        marks70 = [(1919, ["100尺 (31 m) まで"], RED, 0.0, "m"), (1963, ["容積地区制"], WHITE, 0.0, "r"),
                   (1970, ["全国の制度に"], CORAL, at("全国の制度", "セン"), "l")]
        cap_k = [(t_kasumi + 0.3, "霞が関ビル", 64, WHITE), (at("霞が関ビルが完成", "セン"), "1968年", 52, PALE),
                 (at("霞が関ビルが完成", "タカサ"), "高さ147 m・36階建て", 56, CORAL),
                 (at("霞が関ビルが完成", "ニホンデ"), "日本で初めての", 44, WHITE),
                 (at("霞が関ビルが完成", "ヒャクメエトルオ"), "高さ100 m超えの超高層ビル", 44, WHITE)]
        cap_s = [(t_sun + 0.3, "サンシャイン60", 60, WHITE), (at("その後も伸び", "ハチネンノ"), "1978年", 48, PALE),
                 (at("その後も伸び", "オヨソ"), "高さ約240 m", 64, CORAL)]
        t_mori_h = CH.at(line("その後も伸び"), "サンビャク")
        cap_m = [(t_mori + 0.3, "麻布台ヒルズ森JPタワー", 56, WHITE), (at("その後も伸び", "サンネンノ"), "2023年", 48, PALE),
                 (t_mori_h - 0.3, "高さ約330 m", 64, CORAL)]
        shows_rec = [t_rec, 1e9, 1e9]
        shows_all = [t_law, t_law + 0.25, t_law + 0.5]
        self.scenes = [
            Debate(),
            Timeline(marks63, t_cut),
            Photo(REF_KASUMI, t_kasumi, t_willow, CREDIT_KASUMI, zoom=(1.3, 1.35), f0=(0.55, 0.62), f1=(0.55, 0.0),
                  cap=cap_k),
            Willow(t_willow),
            Muto(REF_KASUMI2, t_muto, t_cups, CREDIT_KASUMI, zoom=(1.15, 1.22), f0=(0.5, 0.2), f1=(0.5, 0.2),
                 dim=0.45),
            Cups(t_cups),
            Timeline(marks70, -10.0),
            Compare(shows_rec),
            Photo(REF_SUNSHINE, t_sun, t_mori, CREDIT_SUNSHINE, zoom=(1.0, 1.08), f0=(0.5, 0.3), f1=(0.5, 0.2),
                  cap=cap_s),
            Photo(REF_MORI, t_mori, t_law, CREDIT_MORI, zoom=(1.0, 1.06), f0=(0.5, 0.0), f1=(0.5, 0.0), cap=cap_m),
            Compare(shows_all, t_law=at("いまも法律", "サンジュウ")),
            Elevator(t_lift),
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
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    c = Chapter5()
    print("scenes", [round(s, 2) for s in c.starts], "total", round(CH.total, 2))
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch05.mp4"))


if __name__ == "__main__":
    main()
