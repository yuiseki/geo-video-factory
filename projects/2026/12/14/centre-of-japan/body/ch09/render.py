"""Chapter 9, the ending: the seven centres on one map, then the question and the end card.

    python3 render.py               # candidates/ch09.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python3 render.py --stills 2.5  # out/stills.jpg, a contact sheet of frames every 2.5 s

Scenes (seconds of ../out/ch09/voice.wav):
  0.0-35.7   map   the lights of Japan, the camera slowly pulling back. The seven centres wait as faint pins and
                   light on their words: the three at sea on 「海の上が3つ」, each land centre on its place name.
                   On 「陸の上の4つの中心は」 a dashed yellow outline gathers the four land pins, and 「最大141km」
                   comes on 「150キロメートル」. Tokyo (white pin, red X) is there throughout; its X pulses once on
                   「東京は」.
  35.7-40.9  map   the anomaly's reason (「異変の理由は、測り方でした」): the panel's frame and 「測り方」 turn yellow.
  40.9-45.5  card  the question: あなたにとっての日本の中心は、どの測り方？
  45.5-60.1  card  the asks in big words: チャンネル登録と高評価を / あなたの街の異変をコメント欄へ
The panel 「測り方 7/7」 (top right) is all lit and never moves. Subtitles and the credit bar as body/STYLE.md says.

Word times inside a line are not in lines.json; they were read off voice.wav (pauses of 0.1 s or more under an
energy threshold, then split by mora inside a phrase). They are fixed because the narration is fixed.
Drawing code copied from ../../opening/compose.py (base picture, camera, pin, text, dashed).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
VOICE = HERE.parent / "out" / "ch09" / "voice.wav"
LINES = HERE.parent / "out" / "ch09" / "lines.json"
BASE_PNG = PROJECT / "opening" / "out" / "lights_base.png"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 170)
CREDIT = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"

# lights_base.png: 1 degree of latitude = 200 px, left edge 121.5 E, top edge 46.8 N
BASE_LON, BASE_LAT_MAX = 121.5, 46.8
BASE_K = 200.0
COS0 = math.cos(math.radians(36.0))

MEASURES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
# (measure index, lat, lon, place name or None for the sea, label side)
CENTRES = [
    (0, 32.0412, 138.5193, None, "r"),
    (1, 37.3449, 137.5292, None, "ul"),
    (2, 35.5677, 137.0557, "関市", "ul"),
    (3, 35.5349, 137.7794, "飯田市", "dl"),
    (4, 35.4292, 138.2438, "静岡市の北", "dr"),
    (5, 30.6527, 138.5063, None, "r"),
    (6, 36.232, 138.394, "佐久市", "ur"),
]
LAND = [2, 3, 4, 6]
TOKYO = (35.6812, 139.7671)

# times (s) from voice.wav: line 2 phrases 6.66 ウミノウエガミッツ, 8.22 ギフケンセキシ, 9.56 ナガノケンイイダシ,
# 11.14 シズオカシノキタノヤマノナカ, 13.29 ソシテナガノケンサクシ; line 3 21.03 タガイニ; line 4 25.39 トオキョオワ
LIGHT = {0: 7.30, 1: 7.45, 5: 7.60, 2: 8.75, 3: 10.20, 4: 11.15, 6: 14.30}
T_GROUP = 15.55          # 陸の上の4つの中心は
T_141 = 21.55            # ヒャクゴジュッキロメートル
T_TOKYO = 25.42          # 東京は
# after the Tokyo line, the times come from lines.json (line 5 the anomaly's reason, 6 the question, 7 and 8 the asks)
_L = json.loads(LINES.read_text())["lines"]
T_REASON = _L[4]["start"]          # 異変の理由は、測り方でした: the panel's 「測り方」 is marked
T_CARD = _L[5]["start"] - 0.3      # the question card fades in
T_END = _L[6]["start"] - 0.3       # the end card fades in
T_ASK2 = _L[7]["start"] - 0.3      # the second ask (comment) replaces the first

START = (34.05, 138.35, 100.0)    # (lat, lon, px per degree of latitude): all the pins above the subtitles
FINISH = (35.3, 138.1, 74.0)      # wider: Kyushu to Tohoku, the southern pin still above the subtitles
T_PULL0, T_PULL1 = 0.0, T_CARD

_fonts: dict = {}


def font(size, bold=False):
    k = (int(size), bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, int(size), index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(22, 22, 29, int(230 * alpha)) if stroke else None)


def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    """im.resize(size, box=box), with the parts of box outside the image left as fill."""
    x0, y0, x1, y1 = box
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    ix0, iy0, ix1, iy1 = max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)
    out = Image.new("RGB", size, fill)
    if ix1 <= ix0 or iy1 <= iy0:
        return out
    dx0, dy0 = round((ix0 - x0) * sx), round((iy0 - y0) * sy)
    dx1, dy1 = round((ix1 - x0) * sx), round((iy1 - y0) * sy)
    if dx1 > dx0 and dy1 > dy0:
        part = im.resize((dx1 - dx0, dy1 - dy0), resample, box=(ix0, iy0, ix1, iy1),
                         reducing_gap=2.0 if (ix1 - ix0) > 2 * (dx1 - dx0) else None)
        out.paste(part, (dx0, dy0))
    return out


class Camera:
    """Centre (lat, lon) and zoom z (screen pixels per degree of latitude)."""

    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def render(self, base: Image.Image) -> Image.Image:
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        box = (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s)
        return crop_resize(base, box, fill=(22, 22, 29))


def camera(t):
    """One slow pull-back over the whole map scene, zoom on a log scale, gentle at both ends."""
    u = min(max((t - T_PULL0) / (T_PULL1 - T_PULL0), 0), 1)
    u = 0.5 - 0.5 * math.cos(math.pi * u)
    (la0, lo0, z0), (la1, lo1, z1) = START, FINISH
    z = math.exp(math.log(z0) * (1 - u) + math.log(z1) * u)
    w = (1 / z - 1 / z0) / (1 / z1 - 1 / z0)
    return Camera(la0 + (la1 - la0) * w, lo0 + (lo1 - lo0) * w, z)


def pin(d, px, py, r=16, fill=YELLOW, alpha=1.0, outline_only=False):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    if outline_only:
        d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=(22, 22, 29, a // 2))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(22, 22, 29, a // 2), outline=f, width=3)
        d.line([(cx - r * 0.7, cy + r * 0.72), (px, py), (cx + r * 0.7, cy + r * 0.72)], fill=f, width=3)
        return
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)


def dashed_poly(d, pts, colour, alpha, width=4, dash=16, gap=11):
    s_carry = 0.0
    on = True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        s = 0.0
        while s < L:
            step = (dash if on else gap) - s_carry
            e = min(s + step, L)
            if on:
                d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)],
                       fill=tuple(colour) + (int(255 * alpha),), width=width)
            if s + step <= L:
                on, s_carry = not on, 0.0
            else:
                s_carry += e - s
            s = e


def label(d, x, y, side, measure, place, alpha, size=34):
    """The measure's name (yellow) and, for the land, the place (white, below it), set off the pin."""
    sz2 = 28
    lines = [(measure, size, YELLOW, False)] + ([(place, sz2, WHITE, True)] if place else [])
    hgt = sum(s + 8 for _, s, _, _ in lines)
    head = y - 34                                          # the pin's head
    if side == "r":
        ax, ay, al = x + 26, head - hgt / 2 + 4, "l"
    elif side == "ul":
        ax, ay, al = x - 22, head - hgt - 4, "r"
    elif side == "ur":
        ax, ay, al = x + 22, head - hgt - 4, "l"
    elif side == "dl":
        ax, ay, al = x + 6, y + 8, "r"
    else:                                                   # "dr"
        ax, ay, al = x + 18, y + 4, "l"
    yy = ay
    for s, sz, col, bold in lines:
        text(d, (ax, yy + sz), s, sz, fill=col, anchor=al + "s", bold=bold, alpha=alpha, stroke=6)
        yy += sz + 8


def wrap(s, f, maxw):
    """Split a subtitle at the comma nearest the middle when it is too wide for one line."""
    if f.getlength(s) <= maxw:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s) if c in "、。" and i + 1 < len(s)]
    best = min(cuts, key=lambda i: abs(f.getlength(s[:i]) - f.getlength(s[i:])))
    out = [s[:best]]
    out += wrap(s[best:], f, maxw)
    return out


class Chapter:
    def __init__(self):
        self.tl = json.loads(LINES.read_text())
        self.total = self.tl["total"]
        self.base = Image.open(BASE_PNG).convert("RGB")
        self.card_bg = None

    # ------------------------------------------------------------ the map
    def map_frame(self, t):
        cam = camera(t)
        img = cam.render(self.base)              # RGB, so RGBA drawing blends
        d = ImageDraw.Draw(img, "RGBA")
        pos = {i: cam.xy(la, lo) for i, la, lo, _, _ in CENTRES}
        # the four on land, gathered: a dashed outline drawn round them, then the greatest distance
        g = ramp(t, T_GROUP, 1.2)
        if g > 0:
            xs = [pos[i][0] for i in LAND]
            ys = [pos[i][1] for i in LAND] + [pos[i][1] - 50 for i in LAND]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            rx, ry = (max(xs) - min(xs)) / 2 * 1.32 + 30, (max(ys) - min(ys)) / 2 * 1.32 + 30
            n = 120
            pts = [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n))
                   for k in range(n)]
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=YELLOW + (int(26 * g),))
            m = max(2, int(n * g))
            dashed_poly(d, pts[:m], YELLOW, 0.9 * g, width=4) if g < 1 else dashed_poly(d, pts, YELLOW, 0.9)
            a = ramp(t, T_141, 0.4)
            if a > 0:
                pop = 1 + 0.18 * math.sin(math.pi * min(max((t - T_141) / 0.4, 0), 1))
                ix, iy = pos[3]                    # left of the 集まる場所 label, on its row
                x_r = ix + 6 - font(34).getlength(MEASURES[3]) - 30
                text(d, (x_r, iy + 40), "最大141km", int(52 * pop), fill=YELLOW, anchor="rm", alpha=a, stroke=7)
        # Tokyo, struck out, from the start; the X pulses once on 「東京は」
        x, y = cam.xy(*TOKYO)
        pin(d, x, y, r=18, fill=WHITE)
        pulse = 1 + 0.6 * math.sin(math.pi * min(max((t - T_TOKYO) / 0.55, 0), 1))
        k = 18 * pulse
        cy = y - 38
        for wdt, col in ((15, (22, 22, 29)), (9, RED)):
            for s in (-1, 1):
                d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=col + (255,), width=wdt)
        text(d, (x + 28, y - 30), "東京", 40, alpha=1.0, stroke=6)
        # the seven centres: faint until their words, then lit with their names
        order = sorted(CENTRES, key=lambda c: -c[1])
        for i, la, lo, place, side in order:
            px, py = pos[i]
            t0 = LIGHT[i]
            on = ramp(t, t0, 0.2)
            if on < 1:
                pin(d, px, py, r=16, alpha=0.75 * (1 - on), outline_only=True)
            if on > 0:
                bounce = 1 + 0.4 * math.sin(math.pi * min(max((t - t0) / 0.4, 0), 1))
                pin(d, px, py, r=16 * bounce, alpha=on)
        for i, la, lo, place, side in order:
            a = ramp(t, LIGHT[i] + 0.05, 0.3)
            if a > 0:
                label(d, *pos[i], side, MEASURES[i], place, a)
        return img

    # ------------------------------------------------------------ the cards
    def card_background(self):
        if self.card_bg is None:
            m = self.map_frame(T_PULL1).filter(ImageFilter.GaussianBlur(14))
            self.card_bg = Image.blend(m, Image.new("RGB", (W, H), (22, 22, 29)), 0.62)
        return self.card_bg.copy()

    def card_frame(self, t):
        img = self.card_background()
        d = ImageDraw.Draw(img, "RGBA")
        a = ramp(t, T_CARD + 0.2, 0.5) * (1 - ramp(t, T_END, 0.4))
        if a > 0:
            text(d, (W / 2, 420), "あなたにとっての", 96, fill=YELLOW, anchor="ms", alpha=a, stroke=8)
            text(d, (W / 2, 560), "日本の中心は、", 96, fill=YELLOW, anchor="ms", alpha=a, stroke=8)
            text(d, (W / 2, 700), "どの測り方？", 120, fill=YELLOW, anchor="ms", alpha=a, stroke=8)
        a = ramp(t, T_END + 0.2, 0.5) * (1 - ramp(t, T_ASK2, 0.4))
        if a > 0:
            text(d, (W / 2, 480), "チャンネル登録と", 120, anchor="ms", alpha=a, stroke=8)
            text(d, (W / 2, 650), "高評価を", 120, anchor="ms", alpha=a, stroke=8)
        a = ramp(t, T_ASK2 + 0.2, 0.5)
        if a > 0:
            text(d, (W / 2, 480), "あなたの街の異変を", 110, anchor="ms", alpha=a, stroke=8)
            text(d, (W / 2, 650), "コメント欄へ", 120, anchor="ms", alpha=a, stroke=8)
        return img

    # ------------------------------------------------------------ always on
    def panel(self, d, t=0.0):
        """Top right, the same place in every scene: 測り方 7/7, all seven lit. On the anomaly's reason
        (「異変の理由は、測り方でした」) its frame and the word 「測り方」 turn yellow until the question card."""
        x0, y0, x1 = 1594, 34, 1886
        row = 41
        y1 = y0 + 70 + row * 7 + 6
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, 175))
        m = ramp(t, T_REASON + 3.75, 0.3) * (1 - ramp(t, T_CARD, 0.4))   # on 「ハカリカタ」
        if m > 0:
            d.rounded_rectangle((x0, y0, x1, y1), radius=16, outline=YELLOW + (int(255 * m),), width=5)
        text(d, (x0 + 20, y0 + 52), "測り方", 36, anchor="ls")
        if m > 0:
            text(d, (x0 + 20, y0 + 52), "測り方", 36, fill=YELLOW, anchor="ls", alpha=m)
        text(d, (x1 - 20, y0 + 54), "7/7", 44, fill=YELLOW, anchor="rs")
        for k, name in enumerate(MEASURES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=YELLOW + (255,), outline=(22, 22, 29, 255), width=2)
            text(d, (cx, cy + 1), str(k + 1), 17, fill=(22, 22, 29), anchor="mm", bold=True)
            text(d, (cx + 26, cy), name, 28, anchor="lm", bold=True)

    def subtitles(self, d, t):
        f = font(46)
        for l in self.tl["lines"]:
            if l["start"] <= t <= l["start"] + l["dur"]:
                rows = wrap(l["text"], f, W - 160)
                for j, s in enumerate(reversed(rows)):
                    text(d, (W / 2, 1006 - j * 60), s, 46, anchor="ms", stroke=6)

    def frame(self, t) -> Image.Image:
        fade = ramp(t, T_CARD, 0.5)
        if fade <= 0:
            img = self.map_frame(t)
        elif fade >= 1:
            img = self.card_frame(t)
        else:
            img = Image.blend(self.map_frame(t), self.card_frame(t), fade)
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        self.panel(d, t)
        self.subtitles(d, t)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        text(d, (W / 2, H - 9), CREDIT, 15, fill=(160, 172, 196), anchor="ms", bold=True)
        img = img.convert("RGBA")
        img.alpha_composite(hud)
        return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    if args.stills:
        ts = list(np.arange(0.25, ch.total, args.stills))
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        dd = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
            dd.text(((k % cols) * 384 + 4, (k // cols) * 216 + 2), f"{t:.1f}", fill=(0, 255, 0), font=font(18, True))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}",
           str(out / "ch09.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch09.mp4", n / FPS)


if __name__ == "__main__":
    main()
