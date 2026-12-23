"""冒頭と全章が使う部品。色、文字、地図 (陰影の下絵とカメラ)、新幹線の線、字幕、出典の帯、書き出し。

章の間で状態は共有しない。章は `chapter(章の番号, 問い, 場面の一覧, 声)` を呼ぶだけで、自分の mp4 を作れる。
下絵は body/build_maps.py が tmp/.cache/shinkansen-detours/ に 1 度だけ作る。描画はそれを読むだけで、標高タイルは読まない。

色の意味 (1 色 1 意味):
  TRACK  朱     新幹線の線路 (OpenStreetMap の線から測った長さ)
  WHITE  白     文字と、まっすぐ結んだ線 (点線)
  EXTRA  青緑   遠回りの分 (線路 − まっすぐ)
  SNOW   水色   雪
  PEAK   薄紫   高い山 (その場面で示す標高より上の所)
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

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
ROOT = next(p for p in BODY.parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache/shinkansen-detours'
ROUTE = ROOT / 'tmp/.cache/route-terrain'
W, H, FPS = 1920, 1080, 30

QUESTION = ('新幹線は、まっすぐ結んだ線より', 'どれだけ遠回りしているのか？')  # 画面に題の問いを出すときは、必ずここから読む

BG = (22, 22, 29)
PANEL = (30, 29, 36)
WHITE = (255, 254, 250)
SOFT = (200, 196, 198)
MUTED = (140, 136, 144)
TRACK = (255, 136, 124)
EXTRA = (101, 242, 204)
SNOW = (152, 220, 255)
PEAK = (214, 170, 255)
DIM = (126, 78, 78)  # 話していない路線の線路 (TRACK を暗くした物)

OSM = '線路: © OpenStreetMap contributors'
GSI = '標高: 国土地理院 地理院タイルを加工'
CALC = '長さと倍率: OpenStreetMap の線と、駅を結ぶ大圏の直線から計算'
CREDIT_MAP = f'{OSM}  |  {GSI}'
CREDIT_NUM = f'{CALC}  |  {OSM}'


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


# ---- 地図: 陰影の下絵とカメラ。世界の座標は (経度, メルカトルの緯度) ----
SPEC = {  # 西, 南, 東, 北, 横の画素, 標高タイルのズーム, 明るさの上限の標高
    'japan': (127.5, 29.6, 147.5, 46.2, 3200, 8, 2600),
    'tokai': (134.3, 32.8, 141.2, 37.3, 3000, 10, 2800),
    'hokuriku': (134.6, 34.4, 141.0, 38.6, 3000, 10, 2800),
    'nagano': (136.5, 35.75, 139.0, 37.55, 3000, 11, 2800),
    'nagoya': (135.2, 34.2, 137.6, 35.95, 3000, 11, 1300),
    'joetsu': (137.2, 35.7, 140.2, 38.4, 3000, 10, 2400),
}


def merc(lat):
    return np.degrees(np.arcsinh(np.tan(np.radians(lat))))


@lru_cache(8)
def layer(name):
    f = CACHE / f'base-{name}.png'
    if not f.exists():
        raise FileNotFoundError(f'{f.name} が無い。先に python3 body/build_maps.py を流す')
    a = np.array(Image.open(f).convert('RGB'))
    return [a] + [cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for s in (0.5, 0.25)]


@lru_cache(8)
def height(name):
    """下絵と同じ形の標高 (m)。"""
    return np.array(Image.open(CACHE / f'base-{name}-dem.png')).astype('f4')


def fit(west, south, east, north, area=(80, 140, W - 80, 900)):
    """範囲を画面の area に収めるカメラ (中心の経度, 中心のメルカトル緯度, 倍率 px/度, 画面の x, y)。"""
    w, h = east - west, merc(north) - merc(south)
    k = min((area[2] - area[0]) / w, (area[3] - area[1]) / h)
    return np.array([(west + east) / 2, (merc(south) + merc(north)) / 2, k, (area[0] + area[2]) / 2, (area[1] + area[3]) / 2])


def move(c0, c1, q):
    """2 つのカメラの間。倍率は等比、位置は行き先が画面でまっすぐ動くように。"""
    q = clamp(q)
    k = c0[2] * (c1[2] / c0[2]) ** q
    r = q if abs(c1[2] / c0[2] - 1) < 1e-3 else (1 / c0[2] - 1 / k) / (1 / c0[2] - 1 / c1[2])
    c = c0 + (c1 - c0) * r
    c[2] = k
    c[3:] = c0[3:] + (c1[3:] - c0[3:]) * q
    return c


def drift(cam, u, s=0.05):
    """止まった画にしないための、ゆっくりした寄り。"""
    c = cam.copy()
    c[2] *= 1 + s * clamp(u)
    return c


def _affine(name, cam, n=0):
    west, _, east, north, w, *_ = SPEC[name]
    k = w / (east - west)
    r = k / cam[2] / 2 ** n
    return np.float32([[r, 0, (cam[0] - west) * k / 2 ** n - cam[3] * r], [0, r, (merc(north) - cam[1]) * k / 2 ** n - cam[4] * r]])


def shot(name, cam, dark=1.0):
    """下絵をカメラに合わせて切り出した画 (numpy、RGB)。dark < 1 で暗くして、上に置く線や字を立てる。"""
    west, _, east, _, w, *_ = SPEC[name]
    r = w / (east - west) / cam[2]
    n = 0 if r < 1.5 else 1 if r < 3 else 2
    a = cv2.warpAffine(layer(name)[n], _affine(name, cam, n), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=BG)
    if dark < 1:
        a = (a * dark + np.array(BG) * (1 - dark)).astype('u1')
    return a


def above(a, name, cam, metres, color=PEAK, alpha=0.6):
    """標高 metres より上の所を塗る。"""
    if alpha <= 0.01:
        return
    m = (height(name) >= metres).astype('u1') * 255
    m = cv2.warpAffine(m, _affine(name, cam), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[..., None] / 255 * alpha
    a[:] = np.round(a * (1 - m) + np.array(color) * m)


def xy(cam, pts):
    p = np.asarray(pts, float)
    return np.stack([cam[3] + (p[..., 0] - cam[0]) * cam[2], cam[4] - (merc(p[..., 1]) - cam[1]) * cam[2]], -1)


# ---- 線と面 (numpy の画に cv2 で描く) -----------------------------------
def cut(pts, f0, f1):
    """線の点の列を、長さの割合 f0 から f1 までに切る。"""
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s0, s1 = np.clip([f0, f1], 0, 1) * s[-1]
    e = np.stack([np.interp([s0, s1], s, pts[:, i]) for i in (0, 1)], 1)
    return np.vstack([e[:1], pts[(s > s0) & (s < s1)], e[1:]])


def line(a, pts, color, w=10, f=1.0, dash=None, halo=True):
    """線を割合 f まで描く。先端の点を返す。"""
    if f <= 0:
        return None
    pts = cut(pts, 0, f)
    total = np.hypot(*np.diff(pts, axis=0).T).sum()
    if total < 1:
        return pts[-1]
    parts = [pts]
    if dash:
        on, off = dash
        parts = [cut(pts, s / total, (s + on) / total) for s in np.arange(0, total, on + off)]
    ints = [np.round(np.clip(p, -4000, 6000) * 16).astype(np.int32) for p in parts]
    if halo:
        cv2.polylines(a, ints, False, BG, w + 8, cv2.LINE_AA, 4)
    cv2.polylines(a, ints, False, tuple(int(v) for v in color), w, cv2.LINE_AA, 4)
    return pts[-1]


def poly(a, pts, color, alpha=1.0):
    if alpha <= 0.01:
        return
    p = [np.round(np.clip(np.asarray(pts, float), -4000, 6000) * 16).astype(np.int32)]
    c = tuple(int(v) for v in color)
    if alpha < 1:
        b = a.copy()
        cv2.fillPoly(b, p, c, cv2.LINE_AA, 4)
        cv2.addWeighted(b, alpha, a, 1 - alpha, 0, a)
    else:
        cv2.fillPoly(a, p, c, cv2.LINE_AA, 4)


def dot(a, x, y, r, color, halo=5):
    p = (int(round(x * 16)), int(round(y * 16)))
    if halo:
        cv2.circle(a, p, int(round((r + halo) * 16)), BG, -1, cv2.LINE_AA, 4)
    cv2.circle(a, p, int(round(r * 16)), tuple(int(v) for v in color), -1, cv2.LINE_AA, 4)


DASH = (26, 18)


# ---- 新幹線の線と、測った値 ---------------------------------------------
ENDS = {'北海道': ('新青森', '新函館北斗'), '東北': ('東京', '新青森'), '上越': ('大宮', '新潟'), '北陸': ('高崎', '敦賀'),
        '東海道': ('東京', '新大阪'), '山陽': ('新大阪', '博多'), '九州': ('博多', '鹿児島中央'), '西九州': ('武雄温泉', '長崎')}
RANK = ['北陸', '西九州', '東海道', '北海道', '上越', '東北', '九州', '山陽']  # 倍率の大きい順


@lru_cache(1)
def tracks():
    # 駅を線の上に下ろし直した版 (trial/09_station_on_track.py)。05 の出力は、福島、盛岡、名古屋の km が長く出ている
    d = json.loads((CACHE / 'tracks_on_track.json').read_text(encoding='utf-8'))
    return {n: dict(track=np.array(t['track']), st={s: np.array(v) for s, v in t['stations'].items()}) for n, t in d.items()}


@lru_cache(1)
def pairs():
    d = json.loads((CACHE / 'detours_on_track.json').read_text(encoding='utf-8'))['pairs']
    return {(p['line'], p['from'], p['to']): p for p in d}


def pair(name, a, b):
    return pairs()[name, a, b]


def station(name, s):
    return tracks()[name]['st'][s][:2]


@lru_cache(64)
def between(name, a=None, b=None):
    """a 駅から b 駅までの線路 (経度, 緯度)。両端は駅の点につなぐ。省けば端から端まで。"""
    a, b = (a, b) if a else ENDS[name]
    t = tracks()[name]
    p, q, tr = t['st'][a], t['st'][b], t['track']
    lo, hi = sorted((p[2], q[2]))
    m = tr[(tr[:, 2] > lo) & (tr[:, 2] < hi)][:, :2]
    m = m if p[2] < q[2] else m[::-1]
    return np.vstack([p[:2], m, q[:2]])


def chord(name, a=None, b=None):
    a, b = (a, b) if a else ENDS[name]
    return np.array([station(name, a), station(name, b)])


def all_lines(a, cam, color=DIM, w=6, f=1.0, skip=()):
    for n in ENDS:
        if n not in skip:
            line(a, xy(cam, between(n)), color, w, f, halo=False)


# 全国の地図のカメラ。冒頭 (上に見出しの帯がある) と本編で、同じ縮尺にして、冒頭の最後から 1 章へそのまま入る
JAPAN_OPEN = fit(129.6, 31.2, 141.6, 42.0, (1000, 225, 1880, 900))
JAPAN = fit(129.6, 31.2, 141.6, 42.0, (1000, 120, 1880, 930))


def place(d, cam, lonlat, name, side='r', a=1.0, size=MIN, col=WHITE, r=10, dx=0, dy=0):
    """地図の上の地名。点と、縁取りの字。"""
    if a <= 0.01:
        return
    x, y = xy(cam, lonlat)
    if r:
        d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=rgba(BG, a))
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(col, a))
    g = r + 12
    px, py, an = {'r': (x + g, y, 'lm'), 'l': (x - g, y, 'rm'), 'u': (x, y - g - size * 0.5, 'mm'), 'd': (x, y + g + size * 0.55, 'mm')}[side]
    text(d, (px + dx, py + dy), name, size, col, 'black', an, a, 6)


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
        if nx in '、。」』をーっゃゅょァィゥェォッャュョ' or c in '「『' or (c.isdigit() and nx.isdigit()):
            continue
        cost = 0 if c in '、。' else 1 if c == 'を' or c in BREAK and not ('ぁ' <= nx <= 'ん') else 6
        w0, w1 = width(s[:i]), width(s[i:])
        rows = math.ceil(w0 / mw) + math.ceil(w1 / mw)
        k = (cost == 6 or min(i, len(s) - i) < 6, cost, rows, abs(w0 - w1))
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


def heading_big(d):
    """冒頭の 1 分のあいだ出し続ける、題の問い。動かさない。"""
    d.rectangle((0, 0, W, 196), fill=rgba(BG, 0.94))
    d.rectangle((0, 196, W, 202), fill=rgba(TRACK))
    for i, q in enumerate(QUESTION):
        text(d, (W / 2, 54 + 88 * i), q, 80, WHITE, 'black', 'mm')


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
    d.rectangle((0, 26, 14, 112), fill=rgba(TRACK))
    text(d, (46, 69), q, MIN, kind='serif', anchor='lm')


def counter(d, n, of, label):
    """羅列の進み具合 (n/全部)。右上に出し続ける。"""
    s = f'{label} {n}/{of}'
    w = font(MIN).getlength(s)
    d.rectangle((W - w - 60, 26, W, 112), fill=rgba(BG, 0.88))
    text(d, (W - 30, 69), s, MIN, anchor='rm')


# ---- 何度も使う図 -----------------------------------------------------
def count(u, v, form='{:.0f}'):
    """0 から v まで上がって止まる数。u は 0..1。"""
    return form.format(v * ease(u))


def number(d, xy_, s, unit='', size=170, col=WHITE, a=1.0, anchor='l', label='', lsize=MIN):
    """大きな数と単位。label は上に置く小さな見出し。"""
    if a <= 0.01:
        return
    x, y = xy_
    wn = font(size, 'black').getlength(s)
    us = max(MIN, size * 0.42)
    wu = font(us, 'black').getlength(unit) if unit else 0
    x0 = x if anchor == 'l' else x - (wn + wu + 10) / 2 if anchor == 'm' else x - wn - wu - 10
    text(d, (x0, y), s, size, col, 'black', 'ls', a, 8)
    if unit:
        text(d, (x0 + wn + 10, y), unit, us, col, 'black', 'ls', a, 6)
    if label:
        text(d, (x0 + 6, y - size * 0.86 - 10), label, lsize, WHITE, 'sans', 'ls', a, 6)


def bar(d, x, y, w, h, col, a=1.0, label='', value='', size=MIN, vcol=None):
    """横の棒 (軸は 0 から)。label は棒の中の左、value は棒の右。"""
    if a <= 0.01:
        return
    d.rounded_rectangle((x, y, x + max(w, 6), y + h), 8, fill=rgba(col, a))
    if label and w > font(size).getlength(label) + 30:
        text(d, (x + 16, y + h / 2), label, size, BG, 'black', 'lm', a)
    elif label:
        text(d, (x - 14, y + h / 2), label, size, WHITE, 'black', 'rm', a, 5)
    if value:
        text(d, (x + max(w, 6) + 16, y + h / 2), value, size + 8, vcol or col, 'black', 'lm', a, 5)


def backdrop():
    return Image.new('RGB', (W, H), BG)


def shade(im, box, a=0.7, blur=120):
    """地図の一部を暗くして、上に置く字を読ませる。"""
    m = Image.new('L', (W // 4, H // 4), 0)
    ImageDraw.Draw(m).rectangle([v / 4 for v in box], fill=int(255 * a))
    im.paste(BG, (0, 0), m.filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR))


def pil(a):
    return Image.fromarray(a)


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
            if not small and 911 < b[3] and b[1] < 925:  # 字幕の板は y 928 から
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
    question: 左上に出し続ける章の問い (None なら出さない)。progress(t) -> (n, 全部, 名前) か None。big: 冒頭の 1 分の見出しと字幕。"""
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
        if big:  # 冒頭: 題の問いを上に大きく出し続け、字幕も大きくする
            heading_big(d)
            subtitle_big(d, voice, t)
        else:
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




# ---- 章をまたいで使う場面の部品 -----------------------------------------
def detour(a, cam, name, st_a, st_b, f_chord=1.0, f_track=1.0, fill=0.0, w=12, head=True, col=TRACK):
    """2 つの駅の間の、まっすぐの線 (点線) と線路。fill で、間を遠回りの色で塗る。線路の点の列を返す。"""
    p, e = xy(cam, between(name, st_a, st_b)), xy(cam, chord(name, st_a, st_b))
    if fill > 0.01:
        poly(a, np.vstack([p, e[::-1]]), EXTRA, 0.45 * fill)
    line(a, e, WHITE, 7, f_chord, DASH)
    h = line(a, p, col, w, f_track)
    if head and h is not None and 0 < f_track < 1:
        dot(a, *h, w + 1, WHITE)
    return p


def runners(a, cam, s, names=None, speed=0.2, r=10, col=WHITE):
    """線路の上を走り続ける光。画を止めないために、地図の場面で使う。"""
    for i, n in enumerate(names or ENDS):
        dot(a, *cut(xy(cam, between(n)), 0, (s * speed + i * 0.13) % 1)[-1], r, col)


def sweep(d, X, Y, km, h, s, period=6.0, col=WHITE, unit=' m', label=True):
    """断面の上を行き来する印と、その場所の標高。X、Y は profile() が返す関数。標高は、縦軸の数字に重ならない所で止める。"""
    f = 0.5 - 0.5 * math.cos(s / period * 2 * math.pi)
    k = km.min() + (km.max() - km.min()) * f
    hh = float(np.interp(k, km, h))
    x, y = X(k), Y(hh)
    d.line((x, y, x, y - 46), fill=rgba(col), width=4)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=rgba(col))
    if label:
        text(d, (max(x, X(km.min()) + 120), y - 80), f'{hh:,.0f}{unit}', MIN, col, 'black', 'mm', 1, 5)


def tracer(a, pts, s, speed=0.2, r=11, col=WHITE):
    """点の列の上を走り続ける光。"""
    dot(a, *cut(pts, 0, (s * speed) % 1)[-1], r, col)


def bar_runner(d, x, y, w, h, s, px_per_s=420, col=WHITE):
    """棒の上を、同じ速さで端まで走っては戻る印。長い棒ほど、着くのが遅い。"""
    if w < 30:
        return
    u = (s * px_per_s) % (w * 1.25)
    xx = x + min(u, w)
    d.rectangle((xx - 5, y - 6, xx + 5, y + h + 6), fill=rgba(col))


@lru_cache(1)
def profiles():
    return json.loads((CACHE / 'straight_profiles.json').read_text(encoding='utf-8'))


def profile(d, box, km, h, f=1.0, top=None, col=SOFT, level=None, lcol=PEAK, a=1.0, ticks=(), unit='m'):
    """まっすぐの線の下の地面の断面。横は距離、縦は標高 (高さを強調した模式図)。f は左から描いた割合。
    level: その標高より上を lcol で塗る。ticks: 縦軸に書く標高。座標を返す関数を返す。"""
    x0, y0, x1, y1 = box
    km, h = np.asarray(km, float), np.asarray(h, float)
    top = top or float(h.max()) * 1.15
    X = lambda k: x0 + (x1 - x0) * k / km[-1]
    Y = lambda m: y1 - (y1 - y0) * m / top
    if a <= 0.01:
        return X, Y
    n = max(2, int(len(km) * clamp(f)))
    pts = [(X(k), Y(m)) for k, m in zip(km[:n], h[:n])]
    d.polygon([(X(0), y1)] + pts + [(pts[-1][0], y1)], fill=rgba(col, 0.85 * a))
    if level is not None:
        for i in range(n - 1):
            if h[i] > level or h[i + 1] > level:
                d.polygon([(X(km[i]), Y(level)), (X(km[i]), Y(max(h[i], level))), (X(km[i + 1]), Y(max(h[i + 1], level))), (X(km[i + 1]), Y(level))], fill=rgba(lcol, a))
    d.line((x0, y1, x1, y1), fill=rgba(WHITE, a), width=4)
    for m in ticks:
        d.line((x0, Y(m), x1, Y(m)), fill=rgba(MUTED, 0.7 * a), width=2)
        text(d, (x0 - 14, Y(m)), f'{m:,} {unit}', MIN, SOFT, 'sans', 'rm', a)
    return X, Y


def quote(d, box, rows, who, a_rows, col=WHITE):
    """当時の資料の言葉。rows: 引用の行。who: 誰が、いつ、どこで。a_rows: 行ごとの濃さ。"""
    x0, y0, x1, y1 = box
    panel(d, box, max(a_rows), line=MUTED, op=0.94)
    d.rectangle((x0, y0, x0 + 12, y1), fill=rgba(col, max(a_rows)))
    y = y0 + 70
    for r, a in zip(rows, a_rows):
        text(d, (x0 + 44, y), r, 60, col, 'serif', 'lm', a)
        y += 100
    text(d, (x0 + 44, y1 - 56), who, MIN, SOFT, 'sans', 'lm', max(a_rows))


def left_shade(im, x=960, a=0.62):
    shade(im, (0, 110, x, 960), a)
