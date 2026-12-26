"""冒頭と全章が使う部品。色、文字、字幕、出典の帯、地図の下絵とカメラ、線を描くペン、書き出し。

章の間で状態は共有しない。章は `chapter(章の番号, 問い, 場面の一覧, 声)` を呼ぶだけで、自分の mp4 を作れる。
下絵とデータは body/prepare.py が tmp/.cache/loop-railways-render/ に作る。描画は Pillow と numpy だけを使う。

色の意味 (1 色 1 意味):
  LOOP   水色  1 周できる輪
  GAP    朱    輪を閉じた最後の線路、閉じていないすき間、乗り換え
  PLAN   藤色  計画だけの輪 (いつも点線)
  OTHER  青緑  輪に見えるが、1 周はしない電車と線
  WHITE  白    文字、駅、電車、ほかの線路
"""
import argparse
import json
import math
import os
import re
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
ROOT = next(p for p in BODY.parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache/loop-railways-render'
W, H, FPS = 1920, 1080, 30

QUESTION = ('ぐるっと1周できる鉄道は、', '日本にいくつある？')  # 画面に題の問いを出すときは、必ずここから読む

BG = (22, 22, 29)
PANEL = (30, 29, 36)
WHITE = (247, 245, 242)
SOFT = (200, 196, 198)
MUTED = (140, 136, 144)
LOOP = (104, 200, 240)
GAP = (240, 96, 74)
OTHER = (92, 214, 172)
PLAN = (190, 160, 245)

CREDIT_RAIL = '線路と駅: 国土数値情報 鉄道データ（国土交通省）'
CREDIT_GSI = '地形: 国土地理院 地理院タイル（標高）'
CREDIT_ROAD = '道: © OpenStreetMap contributors'
CREDIT_PHOTO = '空中写真: 国土地理院'
CREDIT_CALC = '長さ: 会社の値、または線路のデータから測った値'
CREDIT_POP = '人口: 2020年国勢調査 250mメッシュ（総務省統計局）を加工'
MAPC = f'{CREDIT_RAIL}  |  {CREDIT_GSI}'
CITY = f'{MAPC}  |  {CREDIT_ROAD}'
PHOTO = f'{CREDIT_PHOTO}  |  {CREDIT_RAIL}'

merc = lambda lat: np.degrees(np.arcsinh(np.tan(np.radians(lat))))


@lru_cache(None)
def DATA():
    return json.loads((CACHE / 'data.json').read_text(encoding='utf-8'))


# ---- 文字 -------------------------------------------------------------
_F = {'sans': 'NotoSansCJK-Bold.ttc', 'black': 'NotoSansCJK-Black.ttc', 'serif': 'NotoSerifCJK-Black.ttc', 'reg': 'NotoSansCJK-Regular.ttc'}


@lru_cache(None)
def font(size, kind='sans'):
    for d in ('/usr/share/fonts/opentype/noto', '/usr/share/fonts/noto-cjk', str(Path.home() / 'Library/Fonts'), '/Library/Fonts'):
        try:
            return ImageFont.truetype(f'{d}/{_F[kind]}', int(size), index=0)
        except OSError:
            continue
    raise FileNotFoundError(f'{_F[kind]} が見つからない (別の書体には落とさない)')


def clamp(u):
    return 0.0 if u <= 0 else 1.0 if u >= 1 else float(u)


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ramp(t, t0, dur=0.35):
    return ease((t - t0) / dur)


def lerp(a, b, u):
    return a + (b - a) * u


def mix(a, b, u):
    return tuple(int(round(lerp(x, y, clamp(u)))) for x, y in zip(a, b))


def rgba(c, a=1.0):
    return tuple(c[:3]) + (int(255 * clamp(a)),)


LOG = None  # --check のときだけ、描いた文字の枠をためる
SUB, MIN = 80, 56  # 字幕と、図の中の文字の下限 (geo-video-art-direction の原則 F)。小さいのは出典の帯だけ


def text(d, xy, s, size, fill=WHITE, kind='sans', anchor='la', a=1.0, stroke=0, sc=BG, small=False):
    assert small or size >= MIN, f'{size} px は小さい: {s}'
    if LOG is not None and a > 0.3 and s.strip():
        LOG.append((d.textbbox(xy, s, font=font(size, kind), anchor=anchor), s, small))
    if a > 0.01:
        d.text(xy, s, font=font(size, kind), fill=rgba(fill, a), anchor=anchor, stroke_width=stroke, stroke_fill=rgba(sc, a) if stroke else None)


def panel(d, box, a=1.0, fill=PANEL, line=None, r=14, w=3, op=0.92):
    if a > 0.01:
        d.rounded_rectangle(box, r, fill=rgba(fill, op * a), outline=rgba(line, a) if line else None, width=w)


def draw(im):
    return ImageDraw.Draw(im, 'RGBA')


# ---- 地図: 下絵とカメラ -----------------------------------------------
@lru_cache(None)
def _layers():
    return json.loads((CACHE / 'layers.json').read_text(encoding='utf-8'))


@lru_cache(40)
def _mip(name, m):
    if m == 0:
        return Image.open(CACHE / _layers()[name]['file']).convert('RGB')
    return _mip(name, m - 1).reduce(2)


def cam(lat, lon, k, cx=W / 2, cy=H / 2):
    """カメラ: (lat, lon) を画面の (cx, cy) に置き、経度 1 度を k px に描く。"""
    return (float(lat), float(lon), float(k), float(cx), float(cy))


def fit(west, south, east, north, box=(80, 150, W - 80, 960)):
    """範囲が box に収まるカメラ。"""
    k = min((box[2] - box[0]) / (east - west), (box[3] - box[1]) / float(merc(north) - merc(south)))
    lat = float(np.degrees(np.arctan(np.sinh(np.radians((merc(north) + merc(south)) / 2)))))
    return cam(lat, (west + east) / 2, k, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def fit_line(a, b, box, pad=0.0):
    return fit(min(a[1], b[1]) - pad, min(a[0], b[0]) - pad, max(a[1], b[1]) + pad, max(a[0], b[0]) + pad, box)


def move(c0, c1, u):
    """2 つのカメラの間。寄り引きは倍率を等比で変える。"""
    u = ease(u)
    k = c0[2] * (c1[2] / c0[2]) ** u
    r = 0.0 if abs(c1[2] - c0[2]) < 1e-9 else (k - c0[2]) / (c1[2] - c0[2])  # 画面の上で、目標がまっすぐ近づくように
    r = u if abs(c1[2] / c0[2] - 1) < 0.02 else r
    return (lerp(c0[0], c1[0], r), lerp(c0[1], c1[1], r), k, lerp(c0[3], c1[3], u), lerp(c0[4], c1[4], u))


def zoom(c, f):
    return (c[0], c[1], c[2] * f, c[3], c[4])


def xy(c, lat, lon):
    return c[3] + (np.asarray(lon, 'f8') - c[1]) * c[2], c[4] - (merc(np.asarray(lat, 'f8')) - merc(c[0])) * c[2]


def pt(c, p):
    x, y = xy(c, p[0], p[1])
    return float(x), float(y)


def shot(name, c, dim=1.0, edge=True):
    """下絵 name を、カメラ c で切り出す。"""
    L = _layers()[name]
    a = L['k'] / c[2]
    m = max(0, min(4, int(math.floor(math.log2(max(a, 1e-9) / 1.3))) if a > 1.3 else 0))
    im, s = _mip(name, m), 2 ** m
    x0 = (c[1] - c[3] / c[2] - L['west']) * L['k']
    y0 = (L['north'] - (float(merc(c[0])) + c[4] / c[2])) * L['k']
    out = im.transform((W, H), Image.AFFINE, (a / s, 0, x0 / s, 0, a / s, y0 / s), Image.BICUBIC, fillcolor=BG)
    if dim < 1:
        out = Image.blend(Image.new('RGB', (W, H), BG), out, dim)
    return feather(out, name, c) if edge else out


def feather(im, name, c, n=260):
    """下絵の右の端が画面の中にあるとき、端へ向けて暗い地に溶かす (切れ目を見せない)。"""
    L = _layers()[name]
    x1 = c[3] + (L['west'] + L['w'] / L['k'] - c[1]) * c[2]
    if x1 >= W:
        return im
    g = np.clip((x1 - 4 - np.arange(W)) / n, 0, 1)
    m = Image.fromarray(np.repeat((255 * g * g * (3 - 2 * g)).astype('u1')[None], H, 0))
    return Image.composite(im, Image.new('RGB', (W, H), BG), m)


def over(im, name, c, q=1.0):
    """下絵 name を、その絵がある範囲にだけ、濃さ q で重ねる (広い下絵から細かい下絵へ寄るとき)。"""
    if q <= 0.003:
        return im
    L = _layers()[name]
    x0 = c[3] + (L['west'] - c[1]) * c[2]
    y0 = c[4] - (L['north'] - float(merc(c[0]))) * c[2]
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle((x0 + 2, y0 + 2, x0 + L['w'] / L['k'] * c[2] - 2, y0 + L['h'] / L['k'] * c[2] - 2), fill=int(255 * clamp(q)))
    im.paste(shot(name, c, 1.0, False), (0, 0), m)
    return im


# ---- 線: 2 倍の大きさの型に描いて縮め、縁をなめらかにする ---------------
class Pen:
    def __init__(self):
        self.m = Image.new('L', (W * 2, H * 2), 0)
        self.d = ImageDraw.Draw(self.m)

    def line(self, pts, w, v=255):
        p = [(x * 2, y * 2) for x, y in pts]
        if len(p) > 1:
            self.d.line(p, fill=v, width=max(1, int(round(w * 2))), joint='curve')
            for x, y in (p[0], p[-1]):
                self.d.ellipse((x - w, y - w, x + w, y + w), fill=v)
        return self

    def dash(self, a, b, w, on=22, off=16):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(int(n // (on + off)) + 1):
            u0, u1 = i * (on + off) / max(n, 1e-6), min(1, (i * (on + off) + on) / max(n, 1e-6))
            if u0 < 1:
                self.line([(lerp(a[0], b[0], u0), lerp(a[1], b[1], u0)), (lerp(a[0], b[0], u1), lerp(a[1], b[1], u1))], w)
        return self

    def dot(self, x, y, r, v=255):
        self.d.ellipse((x * 2 - r * 2, y * 2 - r * 2, x * 2 + r * 2, y * 2 + r * 2), fill=v)
        return self

    def ring(self, x, y, r, w):
        self.d.ellipse((x * 2 - r * 2, y * 2 - r * 2, x * 2 + r * 2, y * 2 + r * 2), outline=255, width=int(w * 2))
        return self

    def poly(self, pts, v=255):
        self.d.polygon([(x * 2, y * 2) for x, y in pts], fill=v)
        return self

    def put(self, im, col, a=1.0):
        m = self.m.reduce(2)
        if a < 0.995:
            m = m.point(lambda v: int(v * clamp(a)))
        im.paste(tuple(col), (0, 0), m)
        return im


def cut(pts, f):
    """折れ線の、始めから f (0..1) までの部分。"""
    pts = [tuple(map(float, p)) for p in pts]
    if f >= 1:
        return pts
    d = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    t, out = sum(d) * clamp(f), [pts[0]]
    for (a, b), n in zip(zip(pts, pts[1:]), d):
        if t <= n:
            u = t / n if n else 0
            out.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            return out
        out.append(b)
        t -= n
    return out


def stroke(im, pts, col, w, a=1.0, halo=4):
    """縁取りつきの線。pts は画面の点。"""
    if len(pts) < 2 or a <= 0.01:
        return im
    if halo:
        Pen().line(pts, w + halo).put(im, BG, a * 0.9)
    return Pen().line(pts, w).put(im, col, a)


def marker(im, x, y, col, r=13, a=1.0):
    Pen().dot(x, y, r + 4).put(im, BG, a)
    Pen().dot(x, y, r).put(im, col, a)


def plate(d, x, y, s, size=MIN, col=WHITE, side='r', a=1.0, kind='sans', gap=22):
    """暗い札にのせた名前。side: 点から見た札の側 (r, l, u, d)。"""
    if a <= 0.01:
        return
    w, h = font(size, kind).getlength(s) + 28, size + 20
    x0 = x + gap if side == 'r' else x - gap - w if side == 'l' else x - w / 2
    y0 = y - h / 2 if side in 'rl' else y - gap - h if side == 'u' else y + gap
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 9, fill=rgba(BG, 0.86 * a))
    text(d, (x0 + 14, y0 + h / 2 - 1), s, size, col, kind, 'lm', a)


def shade(im, box, a=0.7, blur=150):
    """写真や地図の一部を暗くして、上に置く文字を読ませる。"""
    m = Image.new('L', (W // 4, H // 4), 0)
    ImageDraw.Draw(m).rectangle([v / 4 for v in box], fill=int(255 * a))
    im.paste(BG, (0, 0), m.filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR))


def count(u, v, nd=1):
    """数え上げ。u が 1 で v に止まる。"""
    return f'{v * ease(u):.{nd}f}'


def num(d, x, y, s, unit, size=170, col=WHITE, a=1.0, anchor='l', stroke=8):
    """大きな数字と、小さめの単位。"""
    if a <= 0.01:
        return
    us = max(MIN, size * 0.46)
    f, g = font(size, 'black'), font(us, 'black')
    w = f.getlength(s) + 10 + g.getlength(unit)
    x0 = x if anchor == 'l' else x - w if anchor == 'r' else x - w / 2
    text(d, (x0, y), s, size, col, 'black', 'ls', a, stroke)
    text(d, (x0 + f.getlength(s) + 10, y), unit, us, col, 'black', 'ls', a, stroke)


def bars(d, rows, u, x0=120, y0=300, wmax=1500, vmax=None, h=96, gap=150, unit='km', nd=1, a=1.0, size=160):
    """横の棒。軸は 0 から。rows: [(名前, 値, 色, 現れる u)]。"""
    vmax = vmax or max(r[1] for r in rows)
    for i, (n, v, col, t0) in enumerate(rows):
        g = ease((u - t0) / 0.25)
        if g <= 0:
            continue
        y = y0 + i * gap
        text(d, (x0, y - 20), n, MIN, WHITE, anchor='ls', a=a * min(1, g * 3))
        d.rounded_rectangle((x0, y, x0 + max(8, wmax * v / vmax * g), y + h), 8, fill=rgba(col, a))
        num(d, x0 + max(8, wmax * v / vmax * g) + 24, y + h / 2 + size * 0.36, f'{v * g:.{nd}f}', unit, size, col, a, stroke=0)
    d.line((x0 - 6, y0 - 60, x0 - 6, y0 + (len(rows) - 1) * gap + h + 20), fill=rgba(SOFT, a), width=4)


# ---- 輪 ---------------------------------------------------------------
def ring_pts(name, close=True):
    q = DATA()['loops'][name]['ring']
    return q + [q[0]] if close and q[0] != q[-1] else q


def on(c, pts):
    """経度、緯度の並びを、画面の点の並びにする。"""
    a = np.asarray(pts, 'f8')
    x, y = xy(c, a[:, 1], a[:, 0])
    return list(zip(x.tolist(), y.tolist()))


def nearest(pts, p):
    return min(range(len(pts)), key=lambda i: ((pts[i][0] - p[0]) * 0.8) ** 2 + (pts[i][1] - p[1]) ** 2)


def arcs(name, p, q):
    """輪を 2 点で切る。(p から q への短いほう、q から p への残り)。"""
    r = ring_pts(name, False)
    r = r[:-1] if r[0] == r[-1] else r
    i, j = nearest(r, p), nearest(r, q)
    n = len(r)
    a = [r[(i + k) % n] for k in range((j - i) % n + 1)]
    b = [r[(j + k) % n] for k in range((i - j) % n + 1)]
    L = lambda s: sum(math.hypot((u[0] - v[0]) * 0.8, u[1] - v[1]) for u, v in zip(s, s[1:]))
    return (a, b) if L(a) <= L(b) else (b[::-1], a[::-1])


def along(pts, f):
    """画面の折れ線を、始めから f まで進んだ所。"""
    return cut(pts, max(1e-6, min(f, 0.999999)))[-1]


@lru_cache(8)
def _rails(region, c, w):
    p = Pen()
    for l in DATA()['rail'][region]:
        q = on(c, l)
        if any(-200 < x < W + 200 and -200 < y < H + 200 for x, y in q):
            p.line(q, w)
    return p.m.reduce(2)


def rails(im, region, c, col=WHITE, a=0.35, w=2):
    """地域のすべての線路を、細く重ねる。"""
    m = _rails(region, tuple(c), w).point(lambda v: int(v * clamp(a)))
    im.paste(tuple(col), (0, 0), m)
    return im


def fit_ring(name, box, pad=1.0, pts=None):
    a = np.asarray(pts or ring_pts(name))
    (w, s), (e, n) = a.min(0), a.max(0)
    c = fit(w, s, e, n, box)
    return zoom(c, 1 / pad)


def glyph(im, name, x, y, ppk, col=LOOP, w=9, f=1.0, a=1.0, fill=0.16, pts=None, extra=(), ecol=WHITE):
    """輪だけを、1 km が ppk 画素の縮尺で (x, y) を中心に描く。画面の範囲 (上、下) を返す。extra はしっぽの線。"""
    q = np.asarray(pts or ring_pts(name), 'f8')
    m = (q.min(0) + q.max(0)) / 2
    k = np.array([111.32 * math.cos(math.radians(m[1])), -110.95]) * ppk
    P = [tuple(v) for v in ((q - m) * k + (x, y)).tolist()]
    for l in extra:
        e = [tuple(v) for v in ((np.asarray(l, 'f8') - m) * k + (x, y)).tolist()]
        Pen().line(e, w).put(im, ecol, a)
    if fill and f >= 1:
        Pen().poly(P).put(im, col, fill * a)
    if f > 0:
        Pen().line(cut(P, f), w).put(im, col, a)
    return min(p[1] for p in P), max(p[1] for p in P)


def tail(name):
    """輪のしっぽ: 輪に入る前の、駅からの線。"""
    D = DATA()['lines']
    box = {'松山 環状線': ('matsuyama', 132.75, 33.80, 132.78, 33.90), 'ポートライナー': ('port', 135.18, 34.6735, 135.23, 34.70),
           '富山 環状線': ('toyama', 137.2105, 36.6985, 137.2160, 36.7030), 'ユーカリが丘線': ('yukari', 140.10, 35.70, 140.20, 35.80)}[name]
    out = []
    for l in D[box[0]]:
        run = []
        for p in l:
            if box[1] <= p[0] <= box[3] and box[2] <= p[1] <= box[4]:
                run.append(p)
            else:
                out, run = out + [run], []
        out.append(run)
    return [r for r in out if len(r) > 1]


def train(im, x, y, col=WHITE, r=15):
    Pen().dot(x, y, r + 6).put(im, BG)
    Pen().dot(x, y, r).put(im, col)


LEFT = (70, 160, 1120, 890)  # 右に文字を置くときの、地図の範囲


def side(im, a=0.8, x=1150):
    """画面の右を暗くして、文字の置き場にする。"""
    shade(im, (x, 130, W, 920), a)
    return draw(im)


def blank():
    return Image.new('RGB', (W, H), BG)


def dashed(im, pts, col, w=12, a=1.0, on_=24, off=16):
    p = Pen()
    for u, z in zip(pts, pts[1:]):
        p.dash(u, z, w, on_, off)
    return p.put(im, col, a)


ALL = ('山手線', '大江戸線の輪', '名城線', '大阪環状線', '札幌市電', '広島電鉄 循環線', '松山 環状線', 'ディズニーリゾートライン', '富山 環状線', 'ポートライナー', 'ユーカリが丘線')


# ---- 声と字幕 ---------------------------------------------------------
def profile(im, box, vals, col, f=1.0, vmax=None, w=7):
    """標高の断面。box=(x0, y0, x1, y1) の下端が 0 m。f は左から描き進める割合。先端の (x, y, 値) を返す。"""
    x0, y0, x1, y1 = box
    vmax = vmax or max(vals)
    pts = [(x0 + (x1 - x0) * i / (len(vals) - 1), y1 - (y1 - y0) * q / vmax) for i, q in enumerate(vals)]
    n = max(2, int(round(len(pts) * clamp(f))))
    Pen().poly(pts[:n] + [(pts[n - 1][0], y1), (x0, y1)]).put(im, col, 0.28)
    Pen().line(pts[:n], w).put(im, col)
    Pen().line([(x0, y1), (x1, y1)], 4).put(im, SOFT)
    return pts[n - 1][0], pts[n - 1][1], vals[n - 1]


class Voice:
    def __init__(self, folder):
        self.dir = Path(folder)
        m = json.loads((self.dir / 'lines.json').read_text(encoding='utf-8'))
        self.total, self.lines = m['total'], m['lines']

    def at(self, snippet, lead=0.12):
        """語りの中で snippet を言い始める秒。文字の位置から見積もる。見つからなければ止まる (黙ってずれない)。"""
        for l in self.lines:
            i = l['text'].find(snippet)
            if i >= 0:
                return l['start'] + max(0.0, l['dur'] * i / len(l['text']) - (lead if i else 0.1))
        raise KeyError(f'台本に「{snippet}」が無い: {self.dir}')

    def end(self, snippet):
        l = next(l for l in self.lines if snippet in l['text'])
        return l['start'] + l['dur']


BREAK = 'はがをにでともへ'


def chunks(s, width, mw):
    """1 行に収まる長さに分ける。句読点で切り、足りなければ助詞のあとで切る。数の途中では切らない。"""
    if width(s) <= mw:
        return [s]
    if '。' in s[:-1]:  # 文の終わりでは必ず分ける
        i = s.index('。') + 1
        return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)
    best = None
    for i in range(1, len(s)):
        c, nx = s[i - 1], s[i]
        if nx in '、。」』ーっゃゅょァィゥェォッャュョ' or c in '「『' or (c in '0123456789.' and nx in '0123456789.'):
            continue
        cost = 0 if c in '、。' else 1 if c in BREAK and not ('ぁ' <= nx <= 'ん') else 6
        w0, w1 = width(s[:i]), width(s[i:])
        rows = math.ceil(w0 / mw) + math.ceil(w1 / mw)
        k = (cost == 6 or min(i, len(s) - i) < 6, cost > 0, rows, abs(w0 - w1))
        best = min(best, (k, i)) if best else (k, i)
    i = best[1]
    return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)


@lru_cache(None)
def wave_of(folder):
    with wave.open(str(Path(folder) / 'voice.wav')) as w:
        assert w.getsampwidth() == 2
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels())[:, 0].astype('f4') / 32768, w.getframerate()


def quiet(folder, t, reach=0.6):
    """t のまわりで、声がいちばん静かな所の秒。字幕の切り替えを読点の間に合わせる。"""
    x, sr = wave_of(folder)
    n = int(0.06 * sr)
    ts = np.arange(max(0, t - reach), t + reach, 0.02)
    e = [float(np.abs(x[int(u * sr):int(u * sr) + n]).mean()) if int(u * sr) + n < len(x) else 0.0 for u in ts]
    lo = min(e)
    return float(min((u for u, k in zip(ts, e) if k <= lo * 1.5 + 1e-4), key=lambda u: abs(u - t)) + 0.03)


@lru_cache(None)
def cues(folder, kind):
    """[(始まり, 終わり, 1 行の字幕)]。"""
    v = Voice(folder)
    width = font(SUB, kind).getlength
    out = []
    for l in v.lines:
        cs = chunks(l['text'], width, W - 90)
        at, ts = 0, [l['start'] - 0.05]
        for c in cs[:-1]:
            at += len(c)
            g = l['start'] + l['dur'] * at / len(l['text'])
            ts.append(quiet(folder, g) if c[-1] in '、。' else g)
        ts.append(l['start'] + l['dur'] + 0.2)
        assert all(b - a > 0.8 for a, b in zip(ts, ts[1:])), f'字幕が 0.8 秒より短い: {cs} {ts}'
        out += [(a, b, c) for a, b, c in zip(ts, ts[1:], cs)]
    return out


def subtitle(d, v, t):
    for a, b, s in cues(v.dir, 'sans'):
        if a <= t < b:
            w = font(SUB).getlength(s)
            d.rounded_rectangle((W / 2 - w / 2 - 26, 928, W / 2 + w / 2 + 26, 1036), 10, fill=rgba(BG, 0.88))
            text(d, (W / 2, 982), s, SUB, anchor='mm')
            return


def subtitle_big(d, v, t):
    """冒頭の字幕。太く、縁取りを付けて、いつも 1 行。"""
    for a, b, s in cues(v.dir, 'black'):
        if a <= t < b:
            text(d, (W / 2, 976), s, SUB, WHITE, 'black', 'mm', 1, 9)
            return


def title(d):
    """題の問い。冒頭の 1 分のあいだ、上に出したまま動かさない。"""
    d.rectangle((0, 0, W, 214), fill=rgba(BG, 0.9))
    for i, q in enumerate(QUESTION):
        text(d, (W / 2, 58 + 98 * i), q, 84, WHITE, 'serif', 'mm')


def credit_bar(d, s):
    """出典の帯。字幕があっても、いつも画面のいちばん下。"""
    d.rectangle((0, H - 36, W, H), fill=rgba(BG))
    n = 20
    while font(n, 'reg').getlength(s) > W - 40:
        n -= 1
    text(d, (W / 2, H - 18), s, n, SOFT, 'reg', 'mm', small=True)


def heading(d, q, light=False):
    """章の問い。左上に出したまま動かさない。"""
    w = font(MIN, 'serif').getlength(q)
    d.rectangle((0, 26, w + 92, 112), fill=rgba(BG, 0.88))
    d.rectangle((0, 26, 14, 112), fill=rgba(LOOP))
    text(d, (46, 69), q, MIN, kind='serif', anchor='lm')


def counter(d, n, of, label):
    """羅列の進み具合 (n/全部)。右上に出し続ける。"""
    s = f'{label} {n}/{of}'
    w = font(MIN).getlength(s)
    d.rectangle((W - w - 60, 26, W, 112), fill=rgba(BG, 0.88))
    text(d, (W - 30, 69), s, MIN, anchor='rm')


# ---- 書き出し ---------------------------------------------------------
def encode(frame, total, wav, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    # 途中のファイルは candidates/ に置かない。remote_render.sh を並列に流すと、途中の写しが行き来して壊れる
    tmp = Path(wav).parent / f'{out.stem}.part.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', os.environ.get('X264_PRESET', 'medium'), '-crf', '18',
                          '-threads', os.environ.get('X264_THREADS', '4'), '-pix_fmt', 'yuv420p', '-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                          '-movflags', '+faststart', str(tmp)], stdin=subprocess.PIPE)
    for i in range(round(total * FPS)):
        p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError('ffmpeg が失敗した')
    tmp.replace(out)
    print('wrote', out.relative_to(ROOT), f'{total:.1f} s')


def check(frame, total, name, starts, step=1.0):
    """step 秒ごとに描いて、文字どうしの重なり、画面の端へのはみ出し、字幕の裏に入った文字を探す。1 件でもあれば 1 を返す。"""
    global LOG
    NUM = lambda q: re.sub(r'[\d,.]+', '#', q)
    bad = {}
    for i in range(int(total / step)):
        t = i * step
        if any(0 <= t - q < 0.4 for q in starts[1:]):  # 場面の境目は 2 つの画が溶けている
            t += 0.45
        LOG = []
        frame(min(t, total - 0.05))
        for k, (b, s, small) in enumerate(LOG):
            if not small and (b[0] < 20 or b[2] > W - 20):
                bad.setdefault(('端', NUM(s), ''), [t, b])
            if not small and (b[1] < 0 or b[3] > H):
                bad.setdefault(('画面の外', NUM(s), ''), [t, b])
            if not small and 922 < b[3] and b[1] < 925:  # 字幕の板は y 928 から
                bad.setdefault(('字幕の裏', NUM(s), ''), [t, b])
            for c, u, _ in LOG[k + 1:]:
                ox, oy = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
                if ox > 4 and oy > 4 and not (s == u or abs(b[0] - c[0]) < 3 and abs(b[1] - c[1]) < 3):
                    bad.setdefault(('重なり', NUM(s), NUM(u)), [t, b, c])
    LOG = None
    for (kind, s, u), q in bad.items():
        print(f'{name} {q[0]:6.1f} 秒 {kind}: {s} / {u} {[tuple(map(int, z)) for z in q[1:]]}')
    print(f'{name}: {len(bad)} 件')
    return 1 if bad else 0


def run(folder, name, question, scenes, voice, progress=None, big=False):
    """scenes: [(始まりの秒, 描く関数 (t, 場面の中の秒) -> 画像, 出典の文字列)]。始まりの順。場面の境目は 0.3 秒で溶かす。
    question: 左上に出し続ける章の問い (None なら出さない)。progress(t) -> (n, 全部, 名前) か None。"""
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', nargs='*', type=float, help='秒を並べる。並べなければ場面ごとに 1 枚')
    ap.add_argument('--check', action='store_true', help='文字の重なり、はみ出し、字幕の場所への入り込みを探す')
    args = ap.parse_args()
    starts = [s[0] for s in scenes]
    assert starts == sorted(starts), f'場面の順が時刻と合わない: {starts}'
    starts[0] = 0.0
    X = 0.3

    def frame(t):
        i = max(k for k, s in enumerate(starts) if s <= t + 1e-6)
        im = scenes[i][1](t, t - starts[i]).convert('RGB')
        if i and t - starts[i] < X:
            im = Image.blend(scenes[i - 1][1](t, t - starts[i - 1]).convert('RGB'), im, ease((t - starts[i]) / X))
        d = draw(im)
        if big:
            title(d)
        elif question:
            heading(d, question)
        if progress and (p := progress(t)):
            counter(d, *p)
        (subtitle_big if big else subtitle)(d, voice, t)
        credit_bar(d, scenes[i][2])
        return im

    if args.check:
        raise SystemExit(check(frame, voice.total, name, starts))
    out = Path(folder) / 'candidates'
    if args.stills is not None:
        ends = starts[1:] + [voice.total]
        ts = args.stills or [a + (b - a) * 0.8 for a, b in zip(starts, ends)]
        (out / 'stills').mkdir(parents=True, exist_ok=True)
        cols = 3
        sheet = Image.new('RGB', (640 * cols, 360 * math.ceil(len(ts) / cols)), BG)
        for k, t in enumerate(ts):
            sheet.paste(frame(t).resize((640, 360), Image.LANCZOS), (640 * (k % cols), 360 * (k // cols)))
        sheet.save(out / f'stills/{name}.jpg', quality=88)
        print('wrote', (out / f'stills/{name}.jpg').relative_to(ROOT), len(ts))
        return
    encode(frame, voice.total, voice.dir / 'voice.wav', out / f'{name}.mp4')


def chapter(n, question, scenes, voice, progress=None):
    run(BODY / f'ch{n:02d}', f'ch{n:02d}', question, scenes, voice, progress)


def chapter_voice(n):
    return Voice(BODY / f'out/ch{n:02d}')


