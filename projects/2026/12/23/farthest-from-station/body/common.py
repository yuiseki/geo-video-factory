"""冒頭と全章が使う部品。色、文字、地図 (陸、人の住むマス、駅、線路)、字幕、出典の帯、書き出し。

章の間で状態は共有しない。章は `chapter(章の番号, 問い, 場面の一覧, 声)` を呼ぶだけで、自分の mp4 を作れる。
読むデータは tmp/.cache/farthest-from-station/ の body.npz と body.json だけ (trial/prepare_body.py が作る)。numpy と Pillow だけで描く。

色の意味 (1 色 1 意味):
  FAR    朱   駅から遠い場所と、そこに住む人
  RAIL   青緑 駅と、いま走っている線路
  GONE   薄紫 いまは無い線路 (消えた線は破線、来なかった線は点線)
  WHITE  白   文字と、人の住むマス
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
from PIL import Image, ImageDraw, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
ROOT = next(p for p in BODY.parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache/farthest-from-station'
W, H, FPS = 1920, 1080, 30

QUESTION = '日本でいちばん駅から遠い町はどこ？'  # 画面に題の問いを出すときは、必ずここから読む

BG = (22, 22, 29)
PANEL = (34, 33, 40)
WHITE = (247, 245, 242)
SOFT = (200, 196, 198)
MUTED = (140, 136, 144)
FAR = (238, 82, 50)
FAR_SOFT = (250, 150, 122)
RAIL = (92, 206, 178)
GONE = (196, 160, 236)
LAND, SEA, EDGE = (62, 60, 70), (27, 26, 34), (96, 92, 104)

CREDIT_EKI = '駅: 駅データ.jp（2026年7月31日版）、国土数値情報（鉄道）'
CREDIT_POP = '人口: 令和2年国勢調査 1 km メッシュ'
CREDIT_LAND = '地図: 国土数値情報（行政区域）を加工'
CREDIT_OSM = '線路: © OpenStreetMap contributors'
CREDIT_CALC = '距離は最寄り駅までの直線距離（計算）'
CREDIT_BASE = f'{CREDIT_EKI}  |  {CREDIT_POP}  |  {CREDIT_LAND}  |  {CREDIT_CALC}'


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


# ---- データ -----------------------------------------------------------
@lru_cache(None)
def Z():
    z = np.load(CACHE / 'body.npz')
    return {k: z[k] for k in z.files}


@lru_cache(None)
def J():
    return json.loads((CACHE / 'body.json').read_text(encoding='utf-8'))


@lru_cache(None)
def polys(kind):
    """(輪の一覧、輪ごとの西南東北)。kind: land (粗い陸)、fine (細かい陸)、none (駅の無い市町村)、rail、old。"""
    z = Z()
    rs = np.split(z[kind + '_pts'].astype('f8'), np.cumsum(z[kind + '_n'])[:-1])
    bb = np.array([(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rs])
    return rs, bb


@lru_cache(None)
def rail_points():
    """いまの線路を、約 150 m おきの点にした物 (広い地図に点で打つ)。"""
    out = []
    for r in polys('rail')[0]:
        a, b = r[:-1], r[1:]
        n = np.maximum(1, np.ceil(np.hypot((b[:, 0] - a[:, 0]) * 91, (b[:, 1] - a[:, 1]) * 111) / 0.15).astype(int))
        i = np.repeat(np.arange(len(a)), n)
        f = (np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)) / np.repeat(n, n)
        out.append(a[i] + (b[i] - a[i]) * f[:, None])
    return np.concatenate(out)


def old_lines(west, south, east, north, name=None):
    """OpenStreetMap に廃線として描かれた線のうち、範囲に入る物。name があれば名前にその字を含む物だけ。"""
    rs, bb = polys('old')
    nm = Z()['old_name']
    return [r for r, b, n in zip(rs, bb, nm) if b[0] >= west and b[2] <= east and b[1] >= south and b[3] <= north and (name is None or name in n)]


@lru_cache(None)
def osumi():
    """大隅線 (志布志〜国分) の廃線の線。同じ範囲の志布志線 (志布志から北へ延びる線) は除く。西の端から東へ並べる。"""
    rs = [r for r in old_lines(130.5, 31.2, 131.15, 31.8) if not (r[:, 1].max() > 31.5 and r[:, 0].min() > 130.95)]
    return rs


def km(a, b):
    """2 点 (経度, 緯度) の直線距離 km。"""
    (lo1, la1), (lo2, la2) = np.radians(a), np.radians(b)
    return 2 * 6371.0 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def arc(a, b, n=64):
    """2 点を結ぶ最短の線 (経度, 緯度)。"""
    v = [np.array([math.cos(q) * math.cos(l), math.cos(q) * math.sin(l), math.sin(q)]) for l, q in np.radians([a, b])]
    w = math.acos(float(np.clip(v[0] @ v[1], -1, 1)))
    t = np.linspace(0, 1, n)[:, None]
    p = (np.sin((1 - t) * w) * v[0] + np.sin(t * w) * v[1]) / math.sin(w)
    return np.degrees(np.stack([np.arctan2(p[:, 1], p[:, 0]), np.arcsin(p[:, 2])], 1))


# ---- 地図 -------------------------------------------------------------
class Cam:
    """(lat, lon) を画面の (cx, cy) に置き、緯度 1 度が k px の地図。経度は中心の緯度の余弦で縮める。"""

    def __init__(self, lat, lon, k, cx=W / 2, cy=H / 2):
        self.lat, self.lon, self.k, self.cx, self.cy = lat, lon, k, cx, cy
        self.c = math.cos(math.radians(lat))

    def xy(self, lon, lat):
        return self.cx + (np.asarray(lon, 'f8') - self.lon) * self.c * self.k, self.cy - (np.asarray(lat, 'f8') - self.lat) * self.k

    def pt(self, p):
        x, y = self.xy(p[0], p[1])
        return float(x), float(y)

    def box(self, pad=0.0):
        return (self.lon - self.cx / self.k / self.c - pad, self.lat - (H - self.cy) / self.k - pad, self.lon + (W - self.cx) / self.k / self.c + pad, self.lat + self.cy / self.k + pad)


def move(c0, c1, u):
    """2 つの地図のあいだを寄る、引く。u は 0..1。"""
    u = ease(u)
    k = math.exp(lerp(math.log(c0.k), math.log(c1.k), u))
    # 寄るときに中心が先に動きすぎないよう、縮尺の進み具合で位置を混ぜる
    v = (1 / c0.k - 1 / k) / (1 / c0.k - 1 / c1.k) if abs(c0.k - c1.k) > 1e-6 else u
    return Cam(lerp(c0.lat, c1.lat, v), lerp(c0.lon, c1.lon, v), k, lerp(c0.cx, c1.cx, u), lerp(c0.cy, c1.cy, u))


def base(cam, land=LAND, sea=SEA, edge=None, pref=None):
    """海と陸。pref: {都道府県の番号: 色} を渡すと、県ごとに塗る。"""
    kind = 'fine' if cam.k > 110 else 'land'
    rs, bb = polys(kind)
    ids = Z()[kind + '_id']
    w, s, e, n = cam.box()
    im = Image.new('RGB', (W, H), sea)
    d = ImageDraw.Draw(im)
    for i in np.where((bb[:, 2] >= w) & (bb[:, 0] <= e) & (bb[:, 3] >= s) & (bb[:, 1] <= n))[0]:
        x, y = cam.xy(rs[i][:, 0], rs[i][:, 1])
        col = pref.get(int(ids[i]), land) if pref else land
        if max(np.ptp(x), np.ptp(y)) < 2.5:
            d.point((float(x.mean()), float(y.mean())), fill=col)
        else:
            d.polygon(list(zip(x.tolist(), y.tolist())), fill=col, outline=edge)
    return im


def specks(im, cam, lon, lat, col, r=0, a=1.0):
    """点をまとめて打つ。col は 1 色か、点ごとの色 (N, 3)。r は半径 px (四角) か、(横, 縦)。a は濃さ (1 つか、点ごと)。"""
    x, y = cam.xy(lon, lat)
    rx, ry = r if isinstance(r, tuple) else (r, r)
    ok = (x >= rx) & (x < W - rx) & (y >= ry) & (y < H - ry)
    if not ok.any():
        return im
    xi, yi = x[ok].astype(int), y[ok].astype(int)
    col = np.asarray(col, 'f4')
    col = col[ok] if col.ndim == 2 else col
    a = np.asarray(a, 'f4')
    a = a[ok][:, None] if a.ndim == 1 else float(a)
    arr = np.array(im)
    for dx in range(-rx, rx + 1):
        for dy in range(-ry, ry + 1):
            v = arr[yi + dy, xi + dx]
            arr[yi + dy, xi + dx] = v + (col - v) * a
    return Image.fromarray(arr)


def mesh_dots(im, cam, sel=None, col=WHITE, a=0.9, pop=True):
    """人の住む 1 km のマス。sel で絞る。pop が真なら、人の多いマスほど濃く。"""
    z = Z()
    sel = slice(None) if sel is None else sel
    lon, lat = z['lon'][sel], z['lat'][sel]
    r = (int(min(30, max(0, cam.k * cam.c / 80 / 2 - 0.3))), int(min(30, max(0, cam.k / 120 / 2 - 0.3))))  # マスの大きさ (経度 1/80 度、緯度 1/120 度)
    al = np.clip(np.log10(1 + z['pop'][sel]) / 3.6, 0.18, 1) * a if pop else a
    return specks(im, cam, lon, lat, col, r, al)


def rails(im, cam, col=RAIL, a=0.9, w=None):
    """いまの線路。広い地図は点で、寄った地図は線で描く。"""
    if cam.k < 420:
        p = rail_points()
        return specks(im, cam, p[:, 0], p[:, 1], col, 1 if cam.k > 140 else 0, a)
    rs, bb = polys('rail')
    wt, s, e, n = cam.box()
    d = draw(im)
    for i in np.where((bb[:, 2] >= wt) & (bb[:, 0] <= e) & (bb[:, 3] >= s) & (bb[:, 1] <= n))[0]:
        x, y = cam.xy(rs[i][:, 0], rs[i][:, 1])
        d.line(list(zip(x.tolist(), y.tolist())), fill=rgba(col, a), width=w or (4 if cam.k > 1500 else 3))
    return im


def stations(im, cam, col=RAIL, r=None, a=1.0, n=None):
    """駅の点。n を渡すと、先頭から n 個だけ (数え上げに合わせて増やす)。"""
    st = Z()['st'][:n]
    return specks(im, cam, st[:, 0], st[:, 1], col, (0 if cam.k < 120 else 1 if cam.k < 500 else 3 if cam.k < 2500 else 7) if r is None else r, a)


def path(d, cam, pts, col, w=6, f=1.0, dash=None, a=1.0):
    """線 (経度, 緯度) を、長さの割合 f まで描く。dash=(実, 空) px で破線。先端の画面の位置を返す。"""
    x, y = cam.xy(np.asarray(pts)[:, 0], np.asarray(pts)[:, 1])
    q = np.stack([x, y], 1)
    seg = np.hypot(*np.diff(q, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    end = cum[-1] * clamp(f)
    if end <= 0:
        return tuple(q[0])

    def at(v):
        i = min(len(seg) - 1, max(0, int(np.searchsorted(cum, v, 'right')) - 1))
        return tuple(q[i] + (q[i + 1] - q[i]) * ((v - cum[i]) / max(1e-9, seg[i])))
    if dash:
        s = 0.0
        while s < end:
            e = min(end, s + dash[0])
            mid = [tuple(q[j]) for j in range(len(q)) if s < cum[j] < e]
            d.line([at(s)] + mid + [at(e)], fill=rgba(col, a), width=w)
            s += dash[0] + dash[1]
    else:
        mid = [tuple(q[j]) for j in range(len(q)) if cum[j] < end]
        d.line(mid + [at(end)], fill=rgba(col, a), width=w, joint='curve')
    return at(end)


def shape(d, cam, rings, fill=None, line=None, w=4, a=1.0):
    """市の形 (経度緯度の輪の一覧)。"""
    for r in rings:
        r = np.asarray(r)
        x, y = cam.xy(r[:, 0], r[:, 1])
        q = list(zip(x.tolist(), y.tolist()))
        if fill:
            d.polygon(q, fill=rgba(fill, a))
        if line:
            d.line(q + q[:1], fill=rgba(line, a), width=w, joint='curve')


def city(name):
    return J()['city'][name]


def pin(d, x, y, name, sub='', side='r', a=1.0, col=FAR, size=56, dot=10, subcol=None):
    """地図の印。名前は暗い札にのせて、地図の明るさに左右されずに読ませる。"""
    if a <= 0.01:
        return
    d.ellipse((x - dot - 3, y - dot - 3, x + dot + 3, y + dot + 3), fill=rgba(BG, a))
    d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=rgba(col, a))
    if not name:
        return
    w = max(font(size).getlength(name), font(size + 10, 'black').getlength(sub) if sub else 0) + 32
    h = size + 18 + (size + 22 if sub else 0)
    x0 = x + dot + 14 if side == 'r' else x - dot - 14 - w if side == 'l' else x - w / 2
    y0 = y - h / 2 if side in 'rl' else y - dot - 14 - h if side == 'u' else y + dot + 14
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 9, fill=rgba(BG, 0.88 * a))
    text(d, (x0 + 16, y0 + 9 + size / 2), name, size, anchor='lm', a=a)
    if sub:
        text(d, (x0 + 16, y0 + size + 24 + size / 2), sub, size + 10, subcol or col, 'black', 'lm', a)


def shade(im, box, a=0.7):
    """地図の一部を暗くして、上に置く文字を読ませる。"""
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle(box, fill=rgba(BG, a))
    im.paste(ov, (0, 0), ov)


def count(u, v, fmt='{:,.0f}'):
    """0 から v まで数え上げる字。u は 0..1。"""
    return fmt.format(v * ease(u))


def hbar(d, x, y, w, h, frac, col, a=1.0, back=PANEL):
    """横の棒 (軸は 0 から)。frac は 0..1。"""
    d.rounded_rectangle((x, y, x + w, y + h), 8, fill=rgba(back, a))
    if frac > 0:
        d.rounded_rectangle((x, y, x + max(10, w * clamp(frac)), y + h), 8, fill=rgba(col, a))


def legend(d, x, y, items, size=56, a=1.0):
    """凡例。items: [(色, 言葉, 'dot' か 'line' か 'dash' か 'dots')]"""
    for i, (c, s, kind) in enumerate(items):
        yy = y + i * (size + 22)
        if kind == 'dot':
            d.ellipse((x, yy - 12, x + 24, yy + 12), fill=rgba(c, a))
        elif kind == 'line':
            d.line((x - 8, yy, x + 34, yy), fill=rgba(c, a), width=7)
        elif kind == 'dash':
            for k in range(3):
                d.line((x - 8 + k * 16, yy, x + k * 16, yy), fill=rgba(c, a), width=7)
        else:
            for k in range(4):
                d.ellipse((x - 8 + k * 12, yy - 3, x - 2 + k * 12, yy + 3), fill=rgba(c, a))
        text(d, (x + 50, yy), s, size, anchor='lm', a=a, stroke=4)


# ---- 声と字幕 ---------------------------------------------------------
class Voice:
    def __init__(self, folder):
        self.dir = Path(folder)
        m = json.loads((self.dir / 'lines.json').read_text(encoding='utf-8'))
        self.total, self.lines = m['total'], m['lines']
        self.T = [l['start'] for l in self.lines] + [self.total]  # 行ごとの始まりの秒と、終わり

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


def subtitle_big(d, v, t):
    """冒頭の字幕。太く、縁取りを付けて、1 行で出す。"""
    for a, b, s in cues(v.dir, 'black'):
        if a <= t < b:
            text(d, (W / 2, 972), s, SUB, kind='black', anchor='mm', stroke=9)
            return


def headline(d):
    """冒頭の 1 分のあいだ、画面の上に出し続ける題の問い。動かさない。"""
    d.rectangle((0, 0, W, 124), fill=rgba(BG))
    d.rectangle((0, 124, W, 130), fill=rgba(FAR))
    text(d, (W / 2, 60), QUESTION, 80, kind='serif', anchor='mm')


def credit_bar(d, s):
    """出典の帯。字幕があっても、いつも画面のいちばん下。"""
    d.rectangle((0, H - 36, W, H), fill=rgba(BG))
    n = 22
    while font(n, 'reg').getlength(s) > W - 40:
        n -= 1
    text(d, (W / 2, H - 18), s, n, SOFT, 'reg', 'mm', small=True)


def heading(d, q, light=False):
    """章の問い。左上に出したまま動かさない。"""
    w = font(MIN, 'serif').getlength(q)
    d.rectangle((0, 26, w + 92, 112), fill=rgba(BG, 0.88))
    d.rectangle((0, 26, 14, 112), fill=rgba(FAR))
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
            if not small and 911 < b[3] and b[1] < 925:  # 字幕の板は y 928 から。画は最大 4 % まで寄る
                bad.setdefault(('字幕の裏', NUM(s), ''), [t, b])
            for c, u, _ in LOG[k + 1:]:
                ox, oy = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
                if ox > 4 and oy > 4 and not (s == u or abs(b[0] - c[0]) < 3 and abs(b[1] - c[1]) < 3):
                    bad.setdefault(('重なり', NUM(s), NUM(u)), [t, b, c])
    for (kind, s, u), v in bad.items():
        print(f'{name} {v[0]:6.1f} 秒 {kind}: {s} / {u} {[tuple(map(int, q)) for q in v[1:]]}')
    print(f'{name}: {len(bad)} 件')
    return 1 if bad else 0


def run(folder, name, question, scenes, voice, progress=None, big=False):
    """scenes: [(始まりの秒, 描く関数 (t, 場面の中の秒) -> 画像, 出典の文字列)]。始まりの順。場面の境目は 0.3 秒で溶かす。
    question: 左上に出し続ける章の問い (None なら出さない)。progress(t) -> (n, 全部, 名前) か None。
    big: 冒頭の 1 分。上に題の問いを大きく出し続け、字幕を大きく 1 行で出す。場面の境目は 0.15 秒で切り替える。"""
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', nargs='*', type=float, help='秒を並べる。並べなければ場面ごとに 1 枚')
    ap.add_argument('--check', action='store_true', help='文字の重なり、はみ出し、字幕の場所への入り込みを探す')
    args = ap.parse_args()
    starts = [s[0] for s in scenes]
    assert starts == sorted(starts), f'場面の順が時刻と合わない: {starts}'
    starts[0] = 0.0
    X = 0.15 if big else 0.3
    ends = starts[1:] + [voice.total]

    def shot(i, t):
        """場面 i の画。場面のあいだ、画の全体へゆっくり寄りつづける (止まった画を作らないため。最大で 4 %)。"""
        im = scenes[i][1](t, t - starts[i]).convert('RGB')
        z = 1 + min(0.008, 0.04 / max(ends[i] - starts[i], 1e-3)) * (t - starts[i])
        return im.transform((W, H), Image.AFFINE, (1 / z, 0, W / 2 * (1 - 1 / z), 0, 1 / z, H / 2 * (1 - 1 / z)), resample=Image.BICUBIC)

    def frame(t):
        i = max(k for k, s in enumerate(starts) if s <= t + 1e-6)
        im = shot(i, t)
        if i and t - starts[i] < X:
            im = Image.blend(shot(i - 1, t), im, ease((t - starts[i]) / X))
        d = draw(im)
        if question:
            heading(d, question)
        if progress and (p := progress(t)):
            counter(d, *p)
        if big:
            headline(d)
            subtitle_big(d, voice, t)
        else:
            subtitle(d, voice, t)
        credit_bar(d, scenes[i][2])
        return im

    if args.check:
        raise SystemExit(check(frame, voice.total, name, starts))
    out = Path(folder) / 'candidates'
    if args.stills is not None:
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
def track(ks, t):
    """[(秒, 値), ...] のあいだを、なめらかにつなぐ。"""
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b:
            return lerp(x, y, ease((t - a) / (b - a)))
    return ks[-1][1]


def around(c, r_km, n=121):
    """c (経度, 緯度) から r_km の輪。"""
    l, b = np.radians(c)
    d, z = r_km / 6371.0, np.linspace(0, 2 * math.pi, n)
    la = np.arcsin(math.sin(b) * math.cos(d) + math.cos(b) * math.sin(d) * np.cos(z))
    lo = l + np.arctan2(np.sin(z) * math.sin(d) * math.cos(b), math.cos(d) - math.sin(b) * np.sin(la))
    return np.degrees(np.stack([lo, la], 1))


@lru_cache(None)
def backdrop():
    """数字や図のための地。"""
    yy = np.linspace(0, 1, H, dtype='f4')[:, None, None]
    a = np.array(BG, 'f4') + (np.array((44, 40, 50), 'f4') - np.array(BG, 'f4')) * yy ** 2.2
    return Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype('u1').copy())


def big(d, xy, s, size, col=WHITE, a=1.0, anchor='la', stroke=8):
    text(d, xy, s, size, col, 'black', anchor, a, stroke)


def label(d, xy, s, size=56, col=WHITE, a=1.0, anchor='la', stroke=6):
    text(d, xy, s, size, col, 'sans', anchor, a, stroke)


def rows(d, items, x=110, y=250, w=1500, h=96, gap=40, vmax=None, unit='', fmt='{:,.0f}', name_w=470, size=56):
    """名前と横棒の並び (軸は 0 から)。items: [(名前, 値, 色, 出す濃さ 0..1, 伸び 0..1)]"""
    vmax = vmax or max(i[1] for i in items)
    for k, (n, val, col, a, u) in enumerate(items):
        yy = y + k * (h + gap)
        text(d, (x, yy + h / 2), n, size, anchor='lm', a=a)
        hbar(d, x + name_w, yy, w - name_w - 330, h, val / vmax * ease(u), col, a)
        text(d, (x + w - 310, yy + h / 2), fmt.format(val * ease(u)) + unit, 96, col, 'black', 'lm', a)


def timeline(d, x0, x1, y, a, b, marks, u, col=GONE, size=56):
    """年の線。a 年から b 年まで。marks: [(年, 言葉)]。u (0..1) で左から伸びる。"""
    d.line((x0, y, x1, y), fill=rgba(MUTED), width=6)
    px = lambda yr: x0 + (x1 - x0) * (yr - a) / (b - a)
    ys = [m[0] for m in marks]
    cur = lerp(ys[0], ys[-1], clamp(u))
    d.line((px(ys[0]), y, px(cur), y), fill=rgba(col), width=16)
    for yr, s in marks:
        on = 1.0 if cur >= yr - 1e-6 else 0.25
        d.ellipse((px(yr) - 16, y - 16, px(yr) + 16, y + 16), fill=rgba(WHITE, on))
        text(d, (px(yr), y - 70), f'{yr}年', size, anchor='mm', a=on, kind='black')
        text(d, (px(yr), y + 66), s, size, anchor='mm', a=on)

