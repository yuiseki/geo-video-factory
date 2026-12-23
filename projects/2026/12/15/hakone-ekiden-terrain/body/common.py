"""冒頭と全章で共有する、色、文字、字幕、出典の帯、断面の下絵、書き出し。

章の間で状態を共有しない。各章はここだけを読み、chNN/audio/ (narration.py の出力) と合わせて 1 本の mp4 を書く。
色は 1 色 1 意味: 登り = 朱、下り = 青、平ら = 灰、往路 = 墨、復路 = 緑。最後の章まで変えない。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp/.cache/hakone-ekiden-terrain"
IMG = CACHE / "img"
PLATES = PROJ / "flyover/assets"
W, H, FPS = 1920, 1080, 30
SERIES = "地理異変探索室"

BG = (243, 244, 242)
PANEL = (255, 255, 255)
INK = (34, 34, 40)          # 文字、往路
UP = (214, 60, 38)          # 登り
DOWN = (36, 137, 174)       # 下り
FLAT = (134, 138, 142)      # 平ら
RETURN = (62, 128, 88)      # 復路
MUTED = (98, 100, 108)
RULE = (206, 209, 208)
DARK = (22, 22, 29)         # 固有灰。帯と字幕
WHITE = (250, 250, 250)

OFFICIAL_KM = {1: 21.3, 2: 23.1, 3: 21.4, 4: 20.9, 5: 20.8, 6: 20.8, 7: 21.3, 8: 21.4, 9: 23.1, 10: 23.0}
CR_TERRAIN = "地形：国土地理院 標高タイル (DEM5A、DEM10B) を加工"
CR_ROAD = "コースの線：© OpenStreetMap contributors (ODbL) から組み直し"
CR_RECORD = "記録：箱根駅伝公式サイト (関東学生陸上競技連盟、読売新聞社) を集計"
# 3D の背景 (flyover/) が映る間の出典。標高タイルも含むので、CR_TERRAIN は並べない
CR_PHOTO = "空中写真と地形：地理院タイル (シームレス空中写真、標高タイル) を加工  |  衛星画像：NASA Blue Marble (NASA GIBS 経由)"
# シームレス空中写真のズーム 13 以下は衛星画像。地理院のタイル一覧の備考が、次の文の明示を求める (wall、climb、down のすべて)
CR_LANDSAT = "データソース：Landsat8画像（GSI,TSIC,GEO Grid/AIST）, Landsat8画像（courtesy of the U.S. Geological Survey）, 海底地形（GEBCO）"
# ズーム 8 以下 (wall の地平線の近く) は、さらに次の文も要る。原文のまま。「(Year)」も地理院の書き方のまま
CR_MODIS = ("Images on 世界衛星モザイク画像 obtained from site https://lpdaac.usgs.gov/data_access maintained by the NASA Land Processes "
            "Distributed Active Archive Center (LP DAAC), USGS/Earth Resources Observation and Science (EROS) Center, Sioux Falls, "
            "South Dakota, (Year). Source of image data product.")
CR_ILLUST = "イラスト：いらすとや"

NOTO = "/usr/share/fonts/opentype/noto/"
FACE = {"black": "NotoSansCJK-Black.ttc", "bold": "NotoSansCJK-Bold.ttc", "reg": "NotoSansCJK-Regular.ttc",
        "serif": "NotoSerifCJK-Black.ttc", "serifb": "NotoSerifCJK-Bold.ttc"}
_font: dict = {}


def font(kind, size):
    k = (kind, int(size))
    if k not in _font:
        _font[k] = ImageFont.truetype(NOTO + FACE[kind], k[1], index=0)
    return _font[k]


def width(s, size, kind="bold"):
    return font(kind, size).getlength(s)


def clamp(u):
    return max(0.0, min(1.0, u))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ramp(t, t0, dur=0.4):
    return ease((t - t0) / dur)


def win(t, a, b, fade=0.35):
    """a で現れて b で消える物の濃さ。"""
    return ramp(t, a, fade) * (1 - ramp(t, b - fade, fade))


def lerp(a, b, u):
    return a + (b - a) * u


def mix(c0, c1, u):
    return tuple(int(round(lerp(a, b, u))) for a, b in zip(c0, c1))


SUB, MIN = 80, 56      # 字幕と、図の中の字の下限 (geo-video-art-direction の原則 F)。これより小さいのは出典の帯だけ
LOG = None             # --check のときだけ、描いた字の枠をためる


def text(im, xy, s, size, fill=INK, kind="bold", anchor="la", alpha=1.0, stroke=0, stroke_fill=WHITE, small=False):
    assert small or size >= MIN, f"{size} px is too small: {s}"
    if alpha <= 0.01 or not s:
        return
    if LOG is not None and alpha > 0.3 and s.strip() and not small:
        LOG.append((font(kind, size).getbbox(s, anchor=anchor), xy, s))
    d = ImageDraw.Draw(im, "RGBA")
    a = int(255 * clamp(alpha))
    d.text(xy, s, font=font(kind, size), fill=(*fill, a), anchor=anchor, stroke_width=stroke,
           stroke_fill=(*stroke_fill, a) if stroke else None)


def runs(im, xy, parts, anchor="l", alpha=1.0, stroke=0, stroke_fill=WHITE):
    """大きさの違う字を 1 行に並べる。parts = [(文字, 大きさ, 色, 書体)]。y はベースライン。"""
    total = sum(width(s, z, k) for s, z, _, k in parts)
    x, y = xy
    x -= {"l": 0, "m": total / 2, "r": total}[anchor]
    for s, z, c, k in parts:
        text(im, (x, y), s, z, c, k, "ls", alpha, stroke, stroke_fill)
        x += width(s, z, k)
    return total


def num(im, xy, s, size=160, fill=INK, anchor="l", alpha=1.0, stroke=0, stroke_fill=WHITE):
    """大事な数。数字を size、単位を 0.55 倍で並べる。y はベースライン。"""
    parts = [(q, size if q[0] in "0123456789.+-〜" else max(MIN, int(size * 0.55)), fill, "black") for q in re.findall(r"[0-9.+\-〜]+|[^0-9.+\-〜]+", s)]
    return runs(im, xy, parts, anchor, alpha, stroke, stroke_fill)


def rect(im, box, fill, alpha=1.0, radius=0, outline=None, w=0):
    if alpha <= 0.01 or box[2] <= box[0] or box[3] <= box[1]:
        return
    d = ImageDraw.Draw(im, "RGBA")
    a = int(255 * clamp(alpha))
    d.rounded_rectangle(box, radius, fill=(*fill, a) if fill else None, outline=(*outline, a) if outline else None, width=w)


def line(im, pts, fill, w=4, alpha=1.0):
    if alpha > 0.01 and len(pts) > 1:
        ImageDraw.Draw(im, "RGBA").line([tuple(p) for p in pts], fill=(*fill, int(255 * clamp(alpha))), width=int(w), joint="curve")


def dashed(im, p0, p1, fill, w=5, dash=22, gap=16, u=1.0, alpha=1.0):
    n = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    s = 0.0
    while s < n * u:
        e = min(s + dash, n * u)
        a, b = s / n, e / n
        line(im, [(lerp(p0[0], p1[0], a), lerp(p0[1], p1[1], a)), (lerp(p0[0], p1[0], b), lerp(p0[1], p1[1], b))], fill, w, alpha)
        s += dash + gap


def poly(im, pts, fill, alpha=1.0):
    """縁をなめらかにした多角形。"""
    if alpha <= 0.01:
        return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0 = max(0, int(min(xs)) - 1), max(0, int(min(ys)) - 1)
    x1, y1 = min(W, int(max(xs)) + 2), min(H, int(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0:
        return
    k = 3
    m = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * k, (y - y0) * k) for x, y in pts], fill=int(255 * clamp(alpha)))
    im.paste(fill, (x0, y0), m.resize((x1 - x0, y1 - y0), Image.BOX))


def disc(im, cx, cy, r, fill, alpha=1.0, ring=None):
    n = 48
    circle = lambda q: [(cx + q * math.cos(2 * math.pi * i / n), cy + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
    if ring:
        poly(im, circle(r + 6), ring, alpha)
    poly(im, circle(r), fill, alpha)


_pic: dict = {}


def picture(name, h=None, w=None, crop=None, flip=False):
    k = (name, h, w, crop, flip)
    if k not in _pic:
        im = Image.open(IMG / name).convert("RGBA")
        if crop:
            im = im.crop(crop)
        elif name.endswith(".png"):
            im = im.crop(im.getbbox())
        if h and not w:
            w = im.width * h // im.height
        if w and not h:
            h = im.height * w // im.width
        if w:
            im = im.resize((int(w), int(h)), Image.LANCZOS)
        _pic[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _pic[k]


def stamp_picture(im, pic, x, y, alpha=1.0):
    """左上を (x, y) に合わせて貼る。"""
    if alpha <= 0.01:
        return
    m = pic.getchannel("A")
    if alpha < 0.999:
        m = m.point(lambda v: int(v * alpha))
    im.paste(pic.convert("RGB"), (int(x), int(y)), m)


def photo(im, name, u, alpha=1.0, crop=None, zoom=0.06):
    """写真を画面いっぱいに置き、u (0..1) に合わせてゆっくり寄る。"""
    if alpha <= 0.01:
        return
    k = ("full", name, crop)
    if k not in _pic:
        p = Image.open(IMG / name).convert("RGB")
        if crop:
            p = p.crop(crop)
        r = max(W / p.width, H / p.height) * 1.12
        _pic[k] = p.resize((int(p.width * r), int(p.height * r)), Image.LANCZOS)
    p = _pic[k]
    s = 1.0 / (1.12) * (1.10 - zoom * clamp(u)) * 1.02
    cw, ch = W * 1.12 * s, H * 1.12 * s
    cw, ch = min(cw, p.width), min(ch, p.height)
    x, y = (p.width - cw) / 2, (p.height - ch) / 2
    q = p.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))
    im.paste(q if alpha > 0.999 else Image.blend(im, q, alpha), (0, 0))


def caption(im, x, y, s, size=56, alpha=1.0, anchor="l", fill=DARK, color=WHITE):
    """写真や地形の上に置く、短い説明の札。"""
    w = width(s, size) + 44
    x0 = {"l": x, "m": x - w / 2, "r": x - w}[anchor]
    rect(im, (x0, y, x0 + w, y + size + 26), fill, 0.9 * alpha, 6)
    text(im, (x0 + 22, y + (size + 26) / 2), s, size, color, "bold", "lm", alpha)


def card(im, label, number, alpha=1.0, color=INK, y=140):
    """3D の画の右上の札: 56 px の説明と、160 px の数。"""
    if alpha <= 0.01:
        return
    parts = re.findall(r"[0-9.+\-〜]+|[^0-9.+\-〜]+", number)
    w = max(width(label, 56), sum(width(q, 160 if q[0] in "0123456789.+-〜" else 88, "black") for q in parts)) + 60
    rect(im, (W - 60 - w, y, W - 60, y + 262), PANEL, 0.93 * alpha, 10)
    text(im, (W - 60 - w / 2, y + 48), label, 56, INK, "bold", "mm", alpha)
    num(im, (W - 60 - w / 2, y + 226), number, 160, color, "m", alpha)


def header(im, title, alpha=1.0):
    """章の問いを左上に 1 行。"""
    text(im, (64, 74), title, 60, INK, "serif", "lm", alpha)
    line(im, [(64, 128), (W - 64, 128)], RULE, 3, alpha)


def progress(im, i, n, unit="区間", alpha=1.0):
    """羅列の現在地 (i/n) を、章の問いの右に出す。"""
    runs(im, (W - 64, 98), [(str(i), 72, INK, "black"), (f" / {n} {unit}", 56, MUTED, "bold")], "r", alpha)


_canvas: dict = {}


def canvas():
    if "bg" not in _canvas:
        _canvas["bg"] = Image.new("RGB", (W, H), BG)
    return _canvas["bg"].copy()


def credit_rows(credit, max_w=W - 48):
    """出典の帯の字の大きさと行。1 行で 15 px 以上に収まれば 1 行、収まらなければ 17 px で折り返す。"""
    s, z = "  |  ".join(credit), 20
    while width(s, z) > max_w and z > 14:
        z -= 1
    if z >= 15:
        return z, [s]
    z, rows, cur = 17, [], ""
    for item in credit:
        if cur and width(cur + "  |  " + item, z) <= max_w:
            cur += "  |  " + item
            continue
        if cur:
            rows.append(cur)
        cur = item
        while width(cur, z) > max_w:      # 1 行に入らない英文は、語の切れ目で折る
            n = max(i for i, c in enumerate(cur) if c == " " and width(cur[:i], z) <= max_w)
            rows.append(cur[:n])
            cur = cur[n + 1:]
    return z, rows + [cur]


def sub_top(credit):
    """字幕の板の上端。帯が 2 行以上のときは、その分だけ上がる。画の字はこれより上に置く。"""
    n = len(credit_rows(credit)[1])
    return H - (36 if n == 1 else 23 * n + 10) - 8 - 104


def finish(im, t, ch, credit):
    """1 行の字幕と、いつも最下部の出典の帯。"""
    z, notes = credit_rows(credit)
    band = 36 if len(notes) == 1 else 23 * len(notes) + 10
    y0 = sub_top(credit)
    for l in ch.lines:
        for s, a, b in l["cues"]:
            if a <= t < b:
                w = width(s, SUB)
                rect(im, (W / 2 - w / 2 - 26, y0, W / 2 + w / 2 + 26, y0 + 104), DARK, 0.92, 10)
                text(im, (W / 2, y0 + 52), s, SUB, WHITE, "bold", "mm", small=True)
    rect(im, (0, H - band, W, H), DARK)
    for k, s in enumerate(notes):
        text(im, (W / 2, H - band / 2 + 23 * (k - (len(notes) - 1) / 2)), s, z, (214, 215, 220), "bold", "mm", small=True)


class Chapter:
    """1 章ぶんの声と、行ごとの秒。audio/ は narration.py が書く。"""

    def __init__(self, folder):
        self.dir = Path(folder)
        m = json.loads((self.dir / "audio/lines.json").read_text(encoding="utf-8"))
        self.total, self.lines = m["total"], m["lines"]
        self.wav = self.dir / "audio/voice.wav"

    def at(self, i, kana=None):
        """i 行目 (0 始まり) の始まりの秒。kana を渡すと、その読みで始まる句の秒。見つからなければ止める。"""
        l = self.lines[i]
        if kana is None:
            return l["start"]
        for k, dt in l["phrases"]:
            if k.startswith(kana):
                return l["start"] + dt
        raise KeyError(f"{self.dir.name} line {i}: no phrase {kana!r} in {[k for k, _ in l['phrases']]}")

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]


def ffmpeg():
    p = shutil.which("ffmpeg")
    if not p:
        raise FileNotFoundError("ffmpeg is not on PATH")
    return p


class Plate:
    """音なしの背景の動画を、好きな長さに伸び縮みさせて読む。前から順に読むときは速い。"""

    def __init__(self, name, seconds):
        self.path, self.src = PLATES / f"{name}.mp4", seconds
        self.pipe, self.i, self.last = None, -1, None

    def _open(self, i):
        if self.pipe:
            self.pipe.kill()
            self.pipe.wait()
        self.pipe = subprocess.Popen([ffmpeg(), "-v", "error", "-ss", f"{i / FPS:.4f}", "-i", str(self.path), "-f", "rawvideo",
                                      "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i = i - 1

    def frame(self, u):
        """u は 0..1 の進み。"""
        want = int(clamp(u) * (self.src * FPS - 2))
        if self.last is None or want < self.i or want > self.i + 40:
            self._open(want)
        while self.i < want:
            b = self.pipe.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                raise RuntimeError(f"{self.path.name}: ran out of frames at {self.i}")
            self.i, self.last = self.i + 1, b
        return Image.frombytes("RGB", (W, H), self.last)


_prof: dict = {}


def profile():
    """往路の断面: 距離 (km、公式の区間距離に合わせて伸縮)、標高 (m)、区間の番号。"""
    if not _prof:
        import pyarrow.parquet as pq
        t = pq.read_table(CACHE / "profile.parquet").to_pydict()
        s, z, leg = (np.array(t[k], dtype=float) for k in ("cum_m", "z", "leg"))
        km = np.zeros_like(s)
        base = 0.0
        for n in range(1, 6):
            m = leg == n
            a = s[m]
            km[m] = base + (a - a[0]) / (a[-1] - a[0]) * OFFICIAL_KM[n]
            base += OFFICIAL_KM[n]
        _prof.update(km=km, z=z, leg=leg)
    return _prof["km"], _prof["z"], _prof["leg"]


def leg5():
    """5 区だけの断面: 0..20.8 km と標高。最高地点 (16.2 km) までは測ったままの距離、その先だけを公式の 20.8 km に合わせる。"""
    import pyarrow.parquet as pq
    t = pq.read_table(CACHE / "profile.parquet").to_pydict()
    s, z, leg = (np.array(t[k], dtype=float) for k in ("cum_m", "z", "leg"))
    s, z = (s[leg == 5] - s[leg == 5][0]) / 1000, z[leg == 5]
    top = s[np.argmax(z)]
    return np.where(s <= top, s, top + (s - top) / (s[-1] - top) * (OFFICIAL_KM[5] - top)), z


class Relief:
    """断面を先に 1 枚描いておき、左から見せる。segments = [(km の始め, 終わり, 色)]。"""

    def __init__(self, km, z, box, zmax, segments, flip=False):
        self.box, self.km, self.z, self.zmax = box, km, z, zmax
        x0, y0, x1, y1 = box
        self.span = km[-1] - km[0]
        k = 3
        m = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
        pts = [((a - km[0]) / self.span * (x1 - x0) * k, (y1 - y0) * k * (1 - max(b, 0) / zmax)) for a, b in zip(km, z)]
        base = (y1 - y0) * k
        ImageDraw.Draw(m).polygon([(0, base), *pts, ((x1 - x0) * k, base)], fill=255)
        col = Image.new("RGB", (x1 - x0, y1 - y0), FLAT)
        d = ImageDraw.Draw(col)
        for a, b, c in segments:
            d.rectangle(((a - km[0]) / self.span * (x1 - x0), 0, (b - km[0]) / self.span * (x1 - x0), y1 - y0), fill=c)
        self.mask, self.col = m.resize((x1 - x0, y1 - y0), Image.BOX), col
        self.flip = flip
        if flip:
            self.mask, self.col = (q.transpose(Image.FLIP_LEFT_RIGHT) for q in (self.mask, self.col))

    def xy(self, km):
        x0, y0, x1, y1 = self.box
        u = (km - self.km[0]) / self.span
        zz = float(np.interp(km, self.km, self.z))
        return x0 + (1 - u if self.flip else u) * (x1 - x0), y1 - max(zz, 0) / self.zmax * (y1 - y0)

    def draw(self, im, u=1.0, alpha=1.0):
        x0, y0, x1, y1 = self.box
        w = int((x1 - x0) * clamp(u))
        if w < 1 or alpha <= 0.01:
            return
        m = self.mask.crop((0, 0, w, y1 - y0))
        if alpha < 0.999:
            m = m.point(lambda v: int(v * alpha))
        im.paste(self.col.crop((0, 0, w, y1 - y0)), (x0, y0), m)


def spread():
    """区間ごとの、1 位と 10 位の差の平均 (秒)。{'now': 第93〜102回, 'long': 第82〜92回, 'each': 大会ごと}"""
    r = json.loads((CACHE / "official/results.json").read_text(encoding="utf-8"))
    gap = lambda n, s: sorted(r[f"{n}-{s}"])[9] - sorted(r[f"{n}-{s}"])[0]
    return {"now": {s: float(np.mean([gap(n, s) for n in range(93, 103)])) for s in range(1, 11)},
            "long": {s: float(np.mean([gap(n, s) for n in range(82, 93)])) for s in range(1, 11)},
            "each": {n: {s: gap(n, s) for s in range(1, 11)} for n in range(93, 103)}}


def bars(im, items, base=835, height=420, vmax=190.0, w=126, x0=127, step=169, labels=(5,)):
    """縦の棒。items = [(列の位置、小数でもよい), 区間, 秒, 色, 伸び 0..1, 数字の濃さ]。秒の字を付けるのは labels の区間だけ。"""
    for col, sec, v, c, g, a in items:
        x = x0 + col * step
        y = base - height * v / vmax * g
        rect(im, (x, y, x + w, base), c)
        text(im, (x + w / 2, base + 38), f"{sec}区", 56, c if c in (UP, DOWN) else INK, "black", "mm")
        if sec in labels:
            text(im, (x + w / 2 if col > 0.5 else x - 17, y - 40), mmss(v), 56, c if c in (UP, DOWN) else INK, "black", "mm" if col > 0.5 else "lm", a)
    line(im, [(x0 - 27, base), (x0 + 9 * step + w + 27, base)], INK, 4)


def leg_color(n):
    return UP if n == 5 else DOWN if n == 6 else FLAT


def order(vals):
    """大きい順に並べたときの列の位置 {区間: 0..}。"""
    return {s: i for i, s in enumerate(sorted(vals, key=lambda k: -vals[k]))}


def tower(im, cx, base, h, color=INK, alpha=1.0):
    """東京タワーの形の物差し (333 m)。"""
    w = h * 0.24
    side = [(0, 1.0), (0.25, 0.52), (0.45, 0.26), (0.75, 0.11), (0.9, 0.05), (1.0, 0.012)]
    poly(im, [(cx - w * b, base - h * a) for a, b in side] + [(cx + w * b, base - h * a) for a, b in reversed(side)], color, alpha)
    poly(im, [(cx - w * 0.55, base), (cx - w * 0.2, base - h * 0.17), (cx + w * 0.2, base - h * 0.17), (cx + w * 0.55, base)], BG, alpha)
    for a, b in ((0.45, 0.36), (0.75, 0.2)):
        rect(im, (cx - w * b, base - h * (a + 0.028), cx + w * b, base - h * a), color, alpha)


def mmss(sec):
    sec = int(round(sec))
    return f"{sec // 60}分{sec % 60}秒" if sec >= 60 else f"{sec}秒"


def check(name, frame, credit, ch, step=0.5):
    """字の枠どうしの重なり、画面の端、字幕の板への入り込みを数える。"""
    global LOG
    bad = {}
    for i in range(int(ch.total / step)):
        t, LOG = i * step, []
        frame(canvas(), t, ch)
        top = sub_top(credit(t) if callable(credit) else credit)
        log = [((b[0] + x, b[1] + y, b[2] + x, b[3] + y), s) for b, (x, y), s in LOG]
        for k, (b, s) in enumerate(log):
            if b[0] < 40 or b[2] > W - 40 or b[1] < 20:
                bad.setdefault(("edge", re.sub(r"[\d.]+", "#", s), ""), (t, b))
            if b[3] > top - 4:
                bad.setdefault(("subtitle", re.sub(r"[\d.]+", "#", s), ""), (t, b, top))
            for c, u in log[k + 1:]:
                if min(b[2], c[2]) - max(b[0], c[0]) > 3 and min(b[3], c[3]) - max(b[1], c[1]) > 3 and s != u:
                    bad.setdefault(("overlap", re.sub(r"[\d.]+", "#", s), re.sub(r"[\d.]+", "#", u)), (t, b, c))
    LOG = None
    for (k, s, u), v in bad.items():
        print(f"{name} {v[0]:5.1f}s {k}: {s} / {u}", [tuple(map(int, q)) if isinstance(q, tuple) else q for q in v[1:]])
    print(f"{name}: {len(bad)} problems")
    return 1 if bad else 0


def run(folder, frame, credit, out_name=None):
    """1 本を書き出す。--stills 秒,秒,… を渡すと、その秒の静止画だけを candidates/stills/ に書く。"""
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--each-line", action="store_true", help="各行の終わりの直前を 1 枚ずつ、縮小の一覧にする")
    ap.add_argument("--check", action="store_true", help="0.5 秒ごとに描き、字の重なり、画面の端、字幕の板への入り込みを探す")
    ap.add_argument("--phone", action="store_true", help="--each-line の一覧を、幅 390 px の実寸で並べる")
    a = ap.parse_args()
    folder = Path(folder)
    ch = Chapter(folder)
    out = folder / "candidates"
    out.mkdir(exist_ok=True)

    def full(t):
        im = canvas()
        r = frame(im, t, ch)
        im = r if r is not None else im
        finish(im, t, ch, credit(t) if callable(credit) else credit)
        return im

    if a.check:
        sys.exit(check(folder.name, frame, credit, ch))
    if a.stills or a.each_line:
        ts = [float(x) for x in a.stills.split(",") if x] or [c[2] - 0.3 for l in ch.lines for c in l["cues"]]
        (out / "stills").mkdir(exist_ok=True)
        ims = [full(t) for t in ts]
        if a.each_line:
            n, (sw, sh) = 4, (390, 219) if a.phone else (640, 360)
            sheet = Image.new("RGB", (n * sw, -(-len(ims) // n) * sh))
            for i, q in enumerate(ims):
                sheet.paste(q.resize((sw, sh), Image.LANCZOS), (i % n * sw, i // n * sh))
            sheet.save(out / "stills/sheet.jpg", quality=90)
        else:
            for t, q in zip(ts, ims):
                q.save(out / f"stills/{t:06.2f}.jpg", quality=92)
        print("stills:", len(ims))
        return
    mp4 = out / f"{out_name or folder.name}.mp4"
    # 描きかけは candidates/ の外に置く。remote_render.sh が途中のファイルを持ち帰って送り返すと、できあがりが壊れる
    (folder / "out").mkdir(exist_ok=True)
    tmp = folder / "out" / mp4.name
    n = int(round(ch.total * FPS))
    p = subprocess.Popen([ffmpeg(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(ch.wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                          "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(tmp)],
                         stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(full(i / FPS).tobytes())
        if i % 300 == 0:
            print(f"{folder.name} {i}/{n}", flush=True)
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg failed")
    tmp.replace(mp4)
    print(f"== done {mp4.name} {n / FPS:.2f} s ==")
