"""冒頭と全章が使う部品。色、文字、字幕、出典の帯、日の出の計算、地図、地球、海の日の出、書き出し。

章の間で状態は共有しない。章は `run(章の番号, 問い, 場面の一覧)` を呼ぶだけで、自分の mp4 を作れる。

色の意味 (1 色 1 意味):
  SUN    朱   太陽と、日の出を迎えた場所や人
  NIGHT  灰   まだ夜の場所
  CLOCK  青緑 時計、時刻の決まり (標準時、暦)
  WHITE  白   文字と、まだ夜の場所に住む人の光
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import wave
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
ROOT = next(p for p in BODY.parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache/first-sunrise'
W, H, FPS = 1920, 1080, 30

SERIES = '地理異変探索室'
QUESTION = '日本でいちばん早い初日の出はどこ？'  # 画面に題の問いを出すときは、必ずここから読む

BG = (22, 22, 29)
PANEL = (30, 29, 36)
WHITE = (247, 245, 242)
SOFT = (200, 196, 198)
MUTED = (140, 136, 144)
SUN = (238, 82, 50)
SUN_SOFT = (250, 150, 122)
CLOCK = (92, 206, 178)
LAND_N, SEA_N = (66, 63, 74), (27, 26, 34)
LAND_D, SEA_D = (240, 214, 204), (150, 168, 172)

CREDIT_NAO = '時刻: 国立天文台暦計算室（標高 0 m）'
CREDIT_CALC = '日の出の線: 国立天文台の定義を使い、この動画が計算'
CREDIT_COAST = '海岸線: 国土数値情報（行政区域データ、国土交通省）を加工'
CREDIT_POP = '人口: 令和2年国勢調査 1 km メッシュ（総務省統計局）を加工'
CREDIT_EARTH = '地球画像: NASA Earth Observatory「Blue Marble: Next Generation」を加工'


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


# ---- 日の出の計算 (国立天文台の定数: 地平大気差 35'8"、上辺、標高の下がり 2.12' x 高さ m の平方根) ----
def _sun(jd):
    T = (jd - 2451545.0) / 36525
    l0 = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360
    m = np.radians(357.52911 + T * (35999.05029 - 0.0001537 * T))
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    c = np.sin(m) * (1.914602 - T * (0.004817 + 0.000014 * T)) + np.sin(2 * m) * (0.019993 - 0.000101 * T) + np.sin(3 * m) * 0.000289
    om = np.radians(125.04 - 1934.136 * T)
    lam = np.radians(l0 + c - 0.00569 - 0.00478 * np.sin(om))
    eps = np.radians(23 + (26 + (21.448 - T * 46.815) / 60) / 60 + 0.00256 * np.cos(om))
    dec = np.degrees(np.arcsin(np.sin(eps) * np.sin(lam)))
    y = np.tan(eps / 2) ** 2
    L = np.radians(l0)
    eq = 4 * np.degrees(y * np.sin(2 * L) - 2 * e * np.sin(m) + 4 * e * y * np.sin(m) * np.cos(2 * L) - 0.5 * y * y * np.sin(4 * L) - 1.25 * e * e * np.sin(2 * m))
    return dec, eq


def _jd(date):
    return (datetime(*date, tzinfo=timezone.utc) - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400 + 2451545.0


def sunrise(lat, lon, h=0, date=(2027, 1, 1), off=9):
    """その土地の時計で、午前 0 時からの分。"""
    doy = datetime(*date).timetuple().tm_yday
    alt = -(35 + 8 / 60 + 16.0 + 0.27 * math.cos(math.radians(360 / 365.25 * (doy - 3))) + 2.12 * np.sqrt(h)) / 60
    lat, lon = np.asarray(lat, 'f8'), np.asarray(lon, 'f8')
    t = np.full(np.broadcast(lat, lon).shape, 360.0 - off * 60)
    for _ in range(4):
        dec, eq = _sun(_jd(date) + t / 1440)
        la, de = np.radians(lat), np.radians(dec)
        x = (math.sin(math.radians(alt)) - np.sin(la) * np.sin(de)) / (np.cos(la) * np.cos(de))
        t = 720 - 4 * (lon + np.degrees(np.arccos(np.clip(x, -1, 1)))) - eq
        t = t + 1440 * np.round((360.0 - off * 60 - t) / 1440)
    return t + off * 60


def subsolar(minute, date=(2027, 1, 1), off=9):
    """太陽が真上に来ている地点 (緯度、経度)。"""
    ut = minute - off * 60
    dec, eq = _sun(_jd(date) + ut / 1440)
    return float(dec), float(((720 - ut - eq) / 4 + 180) % 360 - 180)


def hm(m):
    m = int(m + 1e-6)
    return f'{m // 60}:{m % 60:02d}'


# ---- 地図: 日の出の線が渡る日本 ---------------------------------------
@lru_cache(None)
def coast():
    z = np.load(CACHE / 'coast.npz')
    return np.split(z['pts'], np.cumsum(z['n'])[:-1])


@lru_cache(None)
def mesh():
    z = np.load(CACHE / 'mesh.npz')
    return {k: z[k] for k in z.files}


class SunMap:
    """中心 (lat, lon) を画面の (cx, cy) に置き、1 度あたり k px の地図。frame(分) が、その時刻の夜と朝を塗る。"""

    def __init__(self, lat, lon, k, cx=W / 2, cy=H / 2, date=(2027, 1, 1), people=False):
        self.lat, self.lon, self.k, self.cx, self.cy = lat, lon, k, cx, cy
        self.c = math.cos(math.radians(lat))
        land = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(land)
        for r in coast():
            x, y = self.xy(r[:, 1], r[:, 0])
            if x.max() < 0 or x.min() > W or y.max() < 0 or y.min() > H:
                continue
            if max(np.ptp(x), np.ptp(y)) < 3:  # 小さい島は点で残す
                a, b = float(x.mean()), float(y.mean())
                d.ellipse((a - 1.6, b - 1.6, a + 1.6, b + 1.6), fill=255)
            else:
                d.polygon(list(zip(x.tolist(), y.tolist())), fill=255)
        self.land = land.filter(ImageFilter.GaussianBlur(0.7))
        yy, xx = np.mgrid[0:H:4, 0:W:4]
        self.rise = sunrise(np.clip(lat - (yy - cy) / k, -65, 65), lon + (xx - cx) / k / self.c, date=date)
        self.dots = None
        if people:
            m = mesh()
            x, y = self.xy(m['lat'], m['lon'])
            g = np.zeros((H, W), 'f4')
            ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < H - 1)
            np.add.at(g, (y[ok].astype(int), x[ok].astype(int)), m['pop'][ok])
            g = np.clip(np.log10(1 + g) / 4.3, 0, 1) ** 1.25
            im = Image.fromarray((g * 255).astype('u1'))
            cell = k / 120  # 1 km の区画が画面で何 px か
            if cell > 1.6:
                im = im.filter(ImageFilter.MaxFilter(int(cell) // 2 * 2 + 3))
            glow = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), 'f4')
            self.dots = Image.fromarray(np.clip(np.asarray(im, 'f4') + glow * 1.1, 0, 255).astype('u1'))
        n = np.arange(-1000, 1001) / 12.0  # 日の出からの分 (約 -83..83)
        tw = np.exp(np.minimum(n, 0) / 14.0)  # 日の出の前の薄明かり
        day = np.clip(n / 2.0, 0, 1)
        near = np.exp(-(n / max(0.12, min(0.9, 40 / k))) ** 2)

        def lut(night, lit, glow, line):
            a = np.array(night, 'f4') + (np.array(glow, 'f4') - np.array(night, 'f4')) * (0.55 * tw)[:, None]
            b = a * (1 - day[:, None]) + np.array(lit, 'f4') * day[:, None]
            return np.clip(b * (1 - line * near[:, None]) + np.array(SUN, 'f4') * line * near[:, None], 0, 255).astype('u1')
        self.lut_sea = lut(SEA_N, SEA_D, (112, 74, 88), 0.9)
        self.lut_land = lut(LAND_N, LAND_D, (150, 96, 102), 0.9)
        self.lut_dot = lut((236, 232, 226), SUN, (246, 214, 204), 0.0)

    def xy(self, lat, lon):
        return self.cx + (np.asarray(lon) - self.lon) * self.c * self.k, self.cy - (np.asarray(lat) - self.lat) * self.k

    def frame(self, minute):
        i = np.clip((minute - self.rise) * 12 + 1000, 0, 2000).astype('i2')
        up = lambda a: Image.fromarray(a[i]).resize((W, H), Image.BICUBIC)
        im = up(self.lut_sea)
        im.paste(up(self.lut_land), (0, 0), self.land)
        if self.dots:
            im.paste(up(self.lut_dot), (0, 0), self.dots)
        return im

    def line(self, minute, lats):
        """minute に日の出を迎える所を結んだ線の画面の点。"""
        lo = np.full(len(lats), self.lon, 'f8')
        for _ in range(12):
            lo -= (minute - sunrise(lats, lo)) / 4.0 * 1.0
        return list(zip(*[v.tolist() for v in self.xy(np.asarray(lats), lo)]))


def pin(d, x, y, name, sub='', side='r', a=1.0, col=SUN, size=56, dot=12, dx=0):
    """地図の印。名前は暗い札にのせて、地図の明るさに左右されずに読ませる。dx は上下の札を横へずらす量。"""
    if a <= 0.01:
        return
    d.ellipse((x - dot - 3, y - dot - 3, x + dot + 3, y + dot + 3), fill=rgba(BG, a))
    d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=rgba(col, a))
    w = max(font(size).getlength(name), font(size + 10, 'black').getlength(sub) if sub else 0) + 32
    h = size + 18 + (size + 18 if sub else 0)
    x0 = x + dot + 14 if side == 'r' else x - dot - 14 - w if side == 'l' else x - w / 2 + dx
    y0 = y - h / 2 if side in 'rl' else y - dot - 14 - h if side == 'u' else y + dot + 14
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 9, fill=rgba(BG, 0.86 * a))
    text(d, (x0 + 16, y0 + 9 + size / 2), name, size, anchor='lm', a=a)
    if sub:
        text(d, (x0 + 16, y0 + size + 22 + size / 2), sub, size + 10, col, 'black', 'lm', a)


# ---- 地球 -------------------------------------------------------------
class Globe:
    """正射図法の地球。frame(太陽の真下の緯度経度) が、昼と夜を塗る。"""

    def __init__(self, lat, lon, r=430, cx=W / 2, cy=470):
        self.r, self.cx, self.cy, self.la0, self.lo0 = r, cx, cy, math.radians(lat), math.radians(lon)
        n = 2 * r + 1
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1] / r
        rr = xx ** 2 + yy ** 2
        z = np.sqrt(np.clip(1 - rr, 0, 1))
        s, c = math.sin(self.la0), math.cos(self.la0)
        la = np.arcsin(np.clip(-yy * c + z * s, -1, 1))
        lo = self.lo0 + np.arctan2(xx, z * c + yy * s)
        tex = np.asarray(Image.open(CACHE / 'earth_bmng_200408_4096.jpg').convert('RGB'), 'f4')
        th, tw = tex.shape[:2]
        col = tex[np.clip(((0.5 - la / math.pi) * th).astype(int), 0, th - 1), ((lo / (2 * math.pi) + 0.5) % 1 * tw).astype(int) % tw]
        gray = col.mean(2, keepdims=True)
        self.col = (col * 0.6 + gray * 0.4) * 1.25 + 22
        self.n = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1).astype('f4')
        self.mask = Image.fromarray((np.clip((1 - np.sqrt(rr)) * r + 0.5, 0, 1) * 255).astype('u1'))
        self.size = n

    def frame(self, im, sun, light=1.0, night=0.24):
        a, b = math.radians(sun[0]), math.radians(sun[1])
        h = self.n @ np.array([math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)], 'f4')
        day = np.clip(h / 0.10 + 0.35, 0, 1)[..., None]
        line = np.exp(-((h + 0.0148) / 0.010) ** 2)[..., None]
        out = self.col * (night + (1 - night) * day)
        out = out * (1 - 0.9 * line) + np.array(SUN, 'f4') * 0.9 * line
        im.paste(Image.fromarray(np.clip(out * light, 0, 255).astype('u1')), (int(self.cx - self.r), int(self.cy - self.r)), self.mask)

    def xy(self, lat, lon):
        """画面の位置と、こちら側に見えているか。"""
        a, b = math.radians(lat), math.radians(lon) - self.lo0
        x = math.cos(a) * math.sin(b)
        y = math.cos(self.la0) * math.sin(a) - math.sin(self.la0) * math.cos(a) * math.cos(b)
        z = math.sin(self.la0) * math.sin(a) + math.cos(self.la0) * math.cos(a) * math.cos(b)
        return self.cx + self.r * x, self.cy - self.r * y, z > 0.05


# ---- 空と海 -----------------------------------------------------------
@lru_cache(None)
def _noise(w, h):
    g = np.random.default_rng(2027).normal(0, 1, (h // 3 + 1, w // 24 + 1)).astype('f4')
    return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))


def sea(alt, w=W, h=H, hz=0.62, sx=0.5, r=70, k=None):
    """海の水平線の日の出。alt は太陽の中心の高さ (太陽の半径を 1 とする)。r は太陽の半径 px。"""
    y0 = int(h * hz)
    b = clamp((alt + 7) / 9)
    yy = np.arange(h, dtype='f4')[:, None]
    xx = np.arange(0, w, 4, dtype='f4')[None]
    up = np.clip((y0 - yy) / y0, 0, 1)
    dx = (xx - sx * w) / w
    top = np.array(mix((20, 19, 27), (112, 128, 140), b), 'f4')
    low = np.array(mix((58, 34, 44), (250, 170, 140), b), 'f4')
    g = np.exp(-up * 3.2) * np.exp(-(dx * 1.7) ** 2)
    sky = top + (low - top) * g[..., None]
    dn = np.clip((yy - y0) / (h - y0), 0, 1)
    se = np.array(mix((17, 17, 24), (82, 80, 86), b), 'f4') * (1 - 0.35 * dn[..., None])
    path = np.exp(-(dx / (0.035 + 0.10 * dn)) ** 2) * (1 - 0.55 * dn) * clamp((alt + 1.6) / 2)
    ripple = 0.62 + 0.38 * np.sin(yy * (0.9 - 0.5 * dn) + _noise(xx.shape[1], h) * 2.2)
    se = se + (np.array(SUN_SOFT, 'f4') - se) * (path * ripple)[..., None]
    a = np.where((yy < y0)[..., None], sky, se)
    im = Image.fromarray(np.clip(a, 0, 255).astype('u1')).resize((w, h), Image.BILINEAR)
    if alt > -1:
        cy = y0 - alt * r
        s = Image.new('L', (w, h), 0)
        d = ImageDraw.Draw(s)
        d.ellipse((sx * w - r, cy - r, sx * w + r, cy + r), fill=255)
        d.rectangle((0, y0, w, h), fill=0)
        halo = s.resize((w // 8, h // 8)).filter(ImageFilter.GaussianBlur(r / 9)).resize((w, h), Image.BILINEAR).point(lambda v: int(v * 0.75))
        im.paste((255, 176, 146), (0, 0), halo)
        im.paste((255, 104, 66), (0, 0), s)
    ImageDraw.Draw(im).line((0, y0, w, y0), fill=mix((40, 36, 46), (120, 92, 96), b), width=2)
    return im


# ---- 写真 -------------------------------------------------------------
@lru_cache(8)
def _photo(name, w, h):
    im = Image.open(CACHE / f'photos/{name}.jpg').convert('RGB')
    s = max(w / im.width, h / im.height) * 1.10
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def photo(name, u, w=W, h=H, z=0.05, fx=0.5, fy=0.5):
    """写真を画面いっぱいに。u (0..1) でゆっくり寄る。"""
    im = _photo(name, w, h)
    s = 1.10 * (1 - z * clamp(u)) / 1.10
    cw, ch = w * 1.09 * s / 1.0, h * 1.09 * s / 1.0
    cw, ch = min(cw, im.width), min(ch, im.height)
    x, y = (im.width - cw) * fx, (im.height - ch) * fy
    return im.transform((w, h), Image.AFFINE, (cw / w, 0, x, 0, ch / h, y), Image.BICUBIC)


@lru_cache(None)
def photo_credit(name):
    c = json.loads((BODY / 'credits.json').read_text(encoding='utf-8'))[name]
    return f'写真: {c["band"]}'


@lru_cache(None)
def backdrop():
    """数字や図のための、夜明け前の空の地。"""
    yy = np.linspace(0, 1, H, dtype='f4')[:, None, None]
    a = np.array(BG, 'f4') + (np.array((64, 42, 52), 'f4') - np.array(BG, 'f4')) * yy ** 2.4
    return Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype('u1').copy())


def shade(im, box, a=0.7, blur=150):
    """写真や地図の一部を暗くして、上に置く文字を読ませる。"""
    m = Image.new('L', (W // 4, H // 4), 0)
    ImageDraw.Draw(m).rectangle([v / 4 for v in box], fill=int(255 * a))
    im.paste(BG, (0, 0), m.filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR))


# ---- 声と字幕 ---------------------------------------------------------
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
CUT = ['では、日本でいちばん高い', 'こうしてキリバスは、', 'あなたの街の初日の出の時刻と、', '国立天文台は、']  # 自動ではうまく分からない行。この言葉のあとで切る


def chunks(s, width, mw):
    """1 行に収まる長さに分ける。句読点で切り、足りなければ助詞のあとで切る。数の途中では切らない。"""
    if width(s) <= mw:
        return [s]
    if (m := re.search('。(?!」)', s[:-1])) and not s.endswith('。」'):  # 文の終わりでは必ず分ける
        i = m.end()
        return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)
    for q in CUT:
        if s.startswith(q) and s != q:
            return [q] + chunks(s[len(q):], width, mw)
    best = None
    for i in range(1, len(s)):
        c, nx = s[i - 1], s[i]
        if nx in '、。」』ーっゃゅょァィゥェォッャュョ' or c in '「『' or (c.isdigit() and nx.isdigit()):
            continue
        cost = 0 if c in '、。' else 1 if c in BREAK and not ('ぁ' <= nx <= 'ん') else 6
        w0, w1 = width(s[:i]), width(s[i:])
        rows = math.ceil(w0 / mw) + math.ceil(w1 / mw)
        k = (cost == 6 or min(i, len(s) - i) < 6, rows, cost, abs(w0 - w1))
        if w0 <= mw or w1 <= mw or rows > 2:
            best = min(best, (k, i)) if best else (k, i)
    i = best[1]
    return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)


def quiet(folder, t, reach=0.6):
    """t のまわりで、声がいちばん静かな所の秒。字幕の切り替えを読点の間に合わせる。"""
    x, sr = wave_of(folder)
    n = int(0.06 * sr)
    ts = np.arange(max(0, t - reach), t + reach, 0.02)
    e = [float(np.abs(x[int(u * sr):int(u * sr) + n]).mean()) if int(u * sr) + n < len(x) else 0.0 for u in ts]
    lo = min(e)
    return float(min((u for u, k in zip(ts, e) if k <= lo * 1.5 + 1e-4), key=lambda u: abs(u - t)) + 0.03)


@lru_cache(None)
def wave_of(folder):
    with wave.open(str(Path(folder) / 'voice.wav')) as w:
        assert w.getsampwidth() == 2
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels())[:, 0].astype('f4') / 32768, w.getframerate()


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
    d.rectangle((0, 26, 14, 112), fill=rgba(SUN))
    text(d, (46, 69), q, MIN, kind='serif', anchor='lm')


def counter(d, n, of, label):
    """羅列の進み具合 (n/全部)。右上に出し続ける。"""
    s = f'{label} {n}/{of}'
    w = font(MIN).getlength(s)
    d.rectangle((W - w - 60, 26, W, 112), fill=rgba(BG, 0.88))
    text(d, (W - 30, 69), s, MIN, anchor='rm')


def bigtime(d, x, y, m, size=200, col=SUN, a=1.0, anchor='mm', stroke=0):
    text(d, (x, y), m if isinstance(m, str) else hm(m), size, col, 'black', anchor, a, stroke)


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
    """step 秒ごとに描いて、文字どうしの重なりと、画面の端へのはみ出しを数える。見つけた数を返す。"""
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
            if not small and 911 < b[3] and b[1] < 925:  # 字幕の板は y 928 から。文字は 911 までに収める
                bad.setdefault(('字幕の裏', NUM(s), ''), [t, b])
            for c, u, _ in LOG[k + 1:]:
                ox, oy = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
                if ox > 4 and oy > 4 and not (s == u or abs(b[0] - c[0]) < 3 and abs(b[1] - c[1]) < 3):
                    bad.setdefault(('重なり', NUM(s), NUM(u)), [t, b, c])
    for (kind, s, u), v in bad.items():
        print(f'{name} {v[0]:6.1f} 秒 {kind}: {s} / {u} {[tuple(map(int, q)) for q in v[1:]]}')
    print(f'{name}: {len(bad)} 件')
    return 1 if bad else 0


def run(folder, name, question, scenes, voice, progress=None):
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
        if question:
            heading(d, question)
        if progress and (p := progress(t)):
            counter(d, *p)
        subtitle(d, voice, t)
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


# ---- 何度も使う図 -----------------------------------------------------
def places(im, items, a=None):
    """条件ごとの答えを横に並べる。items: [(条件, 場所 or '', 分 or None)]。a: 中身の濃さ。札と「？」は初めから置いておく。"""
    d = draw(im)
    n, g = len(items), 44
    w = (W - 200 - g * (n - 1)) / n
    for i, (c, p, m) in enumerate(items):
        al = 1.0 if a is None else a[i]
        x = 100 + i * (w + g)
        panel(d, (x, 150, x + w, 900), 1, line=mix(MUTED, SUN, al) if m else MUTED)
        text(d, (x + w / 2, 680), '？', 170, kind='black', anchor='mm', a=1 - al if p else 1)
        cx = x + w / 2
        # 条件の形: 平地、山、島
        y = 330
        if i == 0:
            d.line((x + 70, y, x + w - 70, y), fill=rgba(SOFT, al), width=10)
        elif i == 1:
            d.polygon([(cx - 150, y), (cx - 26, y - 116), (cx + 26, y - 116), (cx + 150, y)], fill=rgba(SOFT, al))
        else:
            d.pieslice((cx - 90, y - 50, cx + 90, y + 50), 180, 360, fill=rgba(SOFT, al))
            for k in range(-3, 4):
                d.arc((cx + k * 60 - 30, y, cx + k * 60 + 30, y + 26), 180, 360, fill=rgba(MUTED, al), width=5)
        text(d, (cx, 430), c, 64, kind='serif', anchor='mm', a=al)
        text(d, (cx, 555), p, 92, kind='black', anchor='mm', a=al)
        if m:
            bigtime(d, cx, 745, m, 190, a=al)
    return im


def analog(d, x, y, r, m, label='', col=CLOCK, a=1.0):
    """針の時計。"""
    if a <= 0.01:
        return
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(PANEL, a), outline=rgba(col, a), width=12)
    for k in range(12):
        t = math.radians(k * 30)
        q = 0.82 if k % 3 else 0.74
        d.line((x + r * q * math.sin(t), y - r * q * math.cos(t), x + r * 0.9 * math.sin(t), y - r * 0.9 * math.cos(t)), fill=rgba(SOFT, a), width=6)
    for t, l, w in ((math.radians(m / 2), 0.5, 18), (math.radians(m * 6), 0.72, 10)):
        d.line((x, y, x + r * l * math.sin(t), y - r * l * math.cos(t)), fill=rgba(WHITE, a), width=w)
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=rgba(col, a))
    if label:
        text(d, (x, y + r + 60), label, 60, kind='serif', anchor='mm', a=a)
