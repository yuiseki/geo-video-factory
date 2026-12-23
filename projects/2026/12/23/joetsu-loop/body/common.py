"""冒頭と全章が使う部品。色、文字、字幕、出典の帯、地形の斜めの投影、線路、図、書き出し。

章の間で状態は共有しない。章は `chapter(章の番号, 問い, 場面の一覧, 声)` を呼ぶだけで、自分の mp4 を作れる。
下絵 (標高、空中写真、線路) は tmp/.cache/joetsu-loop/ から読む (trial/04_video_rasters.py が作る)。

色の意味 (1 色 1 意味):
  OLD    朱     1931 年の線路 (2 つの輪と清水トンネル。いまの上り線)
  NEW    青緑   1967 年の線路 (新清水トンネル。いまの下り線)
  SHIN   藤色   1982 年の上越新幹線 (大清水トンネル)
  WHITE  白     文字、数字、決まり (20 パーミル)、計算の上のまっすぐな線
  MUTED  灰     ほかの線路 (信越線、磐越西線) と、補助の線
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
CACHE = ROOT / 'tmp/.cache/joetsu-loop'
W, H, FPS = 1920, 1080, 30

QUESTION = '上越線はなぜ山の中をぐるりと1周するのか？'  # 画面に題の問いを出すときは、必ずここから読む

BG = (22, 22, 29)
PANEL = (34, 33, 40)
WHITE = (247, 245, 242)
SOFT = (200, 196, 198)
MUTED = (140, 136, 144)
OLD = (240, 92, 60)
NEW = (92, 206, 178)
SHIN = (186, 160, 255)

CREDIT_GSI = '地形と空中写真: 国土地理院（標高タイル、シームレス空中写真）'
CREDIT_OSM = '線路: © OpenStreetMap contributors'
CREDIT_MAP = f'{CREDIT_GSI}  |  {CREDIT_OSM}'
CREDIT_JSCE = '数値: 土木学会関東支部「土木遺産 JR上越線清水トンネル関連施設群」'
CREDIT_NIIGATA = '土木学会関東支部新潟会「にいがた土木構造物めぐり 第7回」'
CREDIT_SUGITA = '杉田安衛「新清水トンネル工事中間報告」土木学会誌 50巻9号（1965年）'
CREDIT_CALC = '勾配の計算: OpenStreetMap の線路と国土地理院の標高から（トンネルの中の高さは補間）'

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


def seg(t, a, b):
    """a から b の間を 0..1 に (なめらか)。"""
    return ease((t - a) / max(1e-6, b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def mix(a, b, u):
    return tuple(int(round(lerp(x, y, clamp(u)))) for x, y in zip(a, b))


def rgba(c, a=1.0):
    return tuple(c[:3]) + (int(255 * clamp(a)),)


LOG = None  # --check のときだけ、描いた文字の枠をためる
SUB, MIN = 80, 56  # 字幕と、図の中の文字の下限 (geo-video-art-direction の原則 F)。小さいのは出典の帯だけ

ROW = W - 76  # 字幕 1 行の幅


def text(d, xy, s, size, fill=WHITE, kind='sans', anchor='la', a=1.0, stroke=0, sc=BG, small=False, pad=(0, 0)):
    """文字はすべてここを通す。pad: 文字を載せた札の余白 (検査で、札ごとの重なりを見るため)。"""
    assert small or size >= MIN, f'{size} px は小さい: {s}'
    if LOG is not None and a > 0.3 and s.strip():
        l, t, r, b = d.textbbox(xy, s, font=font(size, kind), anchor=anchor)
        LOG.append(((l - pad[0], t - pad[1], r + pad[0], b + pad[1]), s, small))
    if a > 0.01:
        d.text(xy, s, font=font(size, kind), fill=rgba(fill, a), anchor=anchor, stroke_width=stroke, stroke_fill=rgba(sc, a) if stroke else None)


def panel(d, box, a=1.0, fill=PANEL, line=None, r=14, w=3, op=0.92):
    if a > 0.01:
        d.rounded_rectangle(box, r, fill=rgba(fill, op * a), outline=rgba(line, a) if line else None, width=w)


def draw(im):
    return ImageDraw.Draw(im, 'RGBA')


def blank():
    return Image.new('RGB', (W, H), BG)


def path(ks, t):
    """[(秒, 値), ...] の間を、なめらかに。値は数か、数の組。"""
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b:
            u = ease((t - a) / (b - a))
            return lerp(x, y, u) if not isinstance(x, (tuple, list)) else tuple(lerp(p, q, u) for p, q in zip(x, y))
    return ks[-1][1]


# ---- 線 (2 倍で描いて縮め、縁をなめらかにする) ---------------------------
def stroke(im, pts, col, w=8, a=1.0, dash=None, halo=0, close=False):
    """pts: [(x, y), ...]。dash=(実線, 空き) px。halo: 暗い縁の太さ。"""
    p = np.asarray(pts, 'f8')
    if len(p) < 2 or a <= 0.01:
        return
    m = w / 2 + halo + 3
    x0, y0 = max(0, int(p[:, 0].min() - m)), max(0, int(p[:, 1].min() - m))
    x1, y1 = min(W, int(p[:, 0].max() + m) + 1), min(H, int(p[:, 1].max() + m) + 1)
    if x1 <= x0 or y1 <= y0:
        return
    q = (p - (x0, y0)) * 2
    runs = [q]
    if dash:
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
        on, off = dash[0] * 2, dash[1] * 2
        runs, t = [], 0.0
        while t < s[-1]:
            k = (s >= t) & (s <= t + on)
            ends = [np.array([np.interp(v, s, q[:, 0]), np.interp(v, s, q[:, 1])]) for v in (t, min(t + on, s[-1]))]
            runs.append(np.vstack([ends[0], q[k], ends[1]]))
            t += on + off
    for width, c, al in ((w + 2 * halo, BG, 0.85 * a), (w, col, a)) if halo else ((w, col, a),):
        mask = Image.new('L', ((x1 - x0) * 2, (y1 - y0) * 2), 0)
        dm = ImageDraw.Draw(mask)
        for r in runs:
            xy = [tuple(v) for v in r.tolist()]
            dm.line(xy + (xy[:1] if close else []), fill=255, width=int(round(width * 2)), joint='curve')
            rr = width
            for x, y in (xy[0], xy[-1]):
                dm.ellipse((x - rr, y - rr, x + rr, y + rr), fill=255)
        mask = mask.resize((x1 - x0, y1 - y0), Image.BOX)
        if al < 0.995:
            mask = mask.point(lambda v: int(v * al))
        im.paste(tuple(c), (x0, y0), mask)


def dot(im, x, y, r, col, halo=4, a=1.0):
    if a <= 0.01 or not (-50 < x < W + 50 and -50 < y < H + 50):
        return
    n = int(r + halo + 3)
    mask = Image.new('L', (4 * n, 4 * n), 0)
    dm = ImageDraw.Draw(mask)
    for rr, c in ((r + halo, BG), (r, col)):
        mask.paste(0, (0, 0, 4 * n, 4 * n))
        dm.ellipse((2 * n - 2 * rr, 2 * n - 2 * rr, 2 * n + 2 * rr, 2 * n + 2 * rr), fill=int(255 * a))
        im.paste(tuple(c), (int(round(x)) - n, int(round(y)) - n), mask.resize((2 * n, 2 * n), Image.BOX))


def tag(d, x, y, s, size=MIN, col=WHITE, a=1.0, anchor='mm', kind='sans', pad=12, back=0.82):
    """暗い札にのせた文字。地図や写真の上でも読める。札が画面の横からはみ出すときは、内側へ寄せる。"""
    if a <= 0.01:
        return
    f = font(size, kind)
    l, t, r, b = d.textbbox((x, y), s, font=f, anchor=anchor)
    dx = max(0, 24 - (l - pad - 4)) - max(0, r + pad + 4 - (W - 24))
    x, l, r = x + dx, l + dx, r + dx
    if back:
        d.rounded_rectangle((l - pad - 4, t - pad, r + pad + 4, b + pad), 9, fill=rgba(BG, back * a))
    text(d, (x, y), s, size, col, kind, anchor, a, pad=(pad + 4, pad) if back else (0, 0))


# ---- 地形の斜めの投影 ---------------------------------------------------
class Terrain:
    """標高と空中写真を、真上から斜めまで、同じ仕組みで描く (平行投影)。

    view() がカメラを返す。カメラの image() が地形の絵、xy() が (経度、緯度、高さ) の画面の位置。
    tilt は真下を 0 度とした傾き、az は画面の上が向く方位 (北が 0、東が 90)、s は 1 m あたりの画素。
    高さは exag 倍に強調する (1 より大きいときは画面に「高さを強調」と書く)。
    """

    def __init__(self, name, dark=0.62):
        z = np.load(CACHE / f'{name}.npz')
        self.dem = z['dem'].astype('f4')
        self.x0, self.y0, self.n = int(z['x0']), int(z['y0']), 2 ** int(z['z']) * 256
        h, w = self.dem.shape
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (self.y0 + h / 2) / self.n))))
        self.mpp = 40075016.7 * math.cos(math.radians(lat)) / self.n
        gy, gx = np.gradient(self.dem, self.mpp)
        shade = np.clip(0.5 + (gx - gy) * 0.55, 0.0, 1.0)[..., None]
        rgb = z['rgb'].astype('f4')
        gray = rgb.mean(2, keepdims=True)
        tex = (rgb * 0.45 + gray * 0.55) * (0.42 + 0.9 * shade) * dark * 1.25 + 6
        self.tex = Image.fromarray(np.clip(tex, 0, 255).astype('u1'))
        self.im = Image.fromarray(self.dem)
        self.lo, self.hi = float(self.dem.min()), float(self.dem.max())

    def grid(self, lon, lat):
        lon, lat = np.asarray(lon, 'f8'), np.asarray(lat, 'f8')
        return (lon + 180) / 360 * self.n - self.x0, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * self.n - self.y0

    def height(self, lon, lat):
        x, y = self.grid(lon, lat)
        return self.dem[np.clip(np.round(y).astype(int), 0, self.dem.shape[0] - 1), np.clip(np.round(x).astype(int), 0, self.dem.shape[1] - 1)]

    def view(self, lon, lat, s, az=0.0, tilt=0.0, exag=1.0, h0=None, cx=W / 2, cy=H / 2):
        return Camera(self, lon, lat, s, az, tilt, exag, h0, cx, cy)


class Camera:
    def __init__(self, T, lon, lat, s, az, tilt, exag, h0, cx, cy):
        self.T, self.s, self.cx, self.cy = T, s, cx, cy
        self.gx0, self.gy0 = (float(v) for v in T.grid(lon, lat))
        self.h0 = float(T.height(lon, lat)) if h0 is None else h0
        self.ca, self.sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        self.ct, self.st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        self.k = exag * s * self.st  # 高さ 1 m が画面で何画素上がるか

    def xy(self, lon, lat, z=None):
        gx, gy = self.T.grid(lon, lat)
        e, n = (gx - self.gx0) * self.T.mpp, -(gy - self.gy0) * self.T.mpp
        u, f = e * self.ca - n * self.sa, e * self.sa + n * self.ca
        zz = self.h0 if z is None else np.asarray(z, 'f8')
        return np.stack([self.cx + u * self.s, self.cy - f * self.s * self.ct - (zz - self.h0) * self.k], -1)

    def image(self, fade=1.0, sky=BG, rise=900.0, f=1.5):
        """地形の絵。f: 中で描く大きさを 1/f にして速くする (線と文字は、あとから元の大きさで重ねる)。
        rise: 画面の下の外に、中心より何 m 高い山まで拾うか。"""
        T = self.T
        if self.st < 1e-4:
            f = 1.0
        w, h, s, cx, cy, k = round(W / f), round(H / f), self.s / f, self.cx / f, self.cy / f, self.k / f
        top = (-cy + (max(T.lo, self.h0 - 500) - self.h0) * k) / self.ct
        bot = (h - cy + (min(T.hi - self.h0, rise)) * k) / self.ct
        r0, R = -math.floor(top), int(min(4200, math.ceil(bot) - math.floor(top)))
        q = 1 / (s * T.mpp)
        cf = (self.ca * q, -self.sa * q, self.gx0 - (cx * self.ca - r0 * self.sa) * q,
              self.sa * q, self.ca * q, self.gy0 - (cx * self.sa + r0 * self.ca) * q)
        tex = np.asarray(T.tex.transform((w, R), Image.AFFINE, cf, Image.BILINEAR, fillcolor=BG))
        if self.st < 1e-4:
            out = tex[r0 - int(cy):r0 - int(cy) + h]
            return Image.fromarray(out if fade >= 0.999 else (out * fade + np.array(BG) * (1 - fade)).astype('u1'))
        dem = np.asarray(T.im.transform((w, R), Image.AFFINE, cf, Image.BILINEAR, fillcolor=T.lo - 400))
        y = (cy - r0 * self.ct + self.h0 * k) + np.arange(R, dtype='f4')[:, None] * np.float32(self.ct) - dem * np.float32(k)
        m = np.minimum.accumulate(y[::-1], axis=0)[::-1]  # 手前から奥へ、いちばん上の稜線
        kk = np.clip(np.ceil(m), 0, h).astype('i4')  # その行の稜線より下にある画素の、いちばん上
        kk += np.arange(w, dtype='i4')[None] * (h + 1)
        cnt = np.bincount(kk.ravel(), minlength=w * (h + 1)).reshape(w, h + 1)[:, 1:]
        cnt = np.cumsum(cnt[:, ::-1], axis=1)[:, ::-1].T  # (h, w): その画素より下に稜線がある行の数
        row = np.clip(R - 1 - cnt, 0, R - 1)
        cols = np.arange(w)[None]
        out = Image.fromarray(tex[row, cols])
        # 奥ほど霞ませる。地形の無い所 (空、データの端の崖) は背景の色
        gap = np.arange(h, dtype='f4')[:, None] - y[row, cols]
        haze = np.clip(1.08 - 0.5 * (R - 1 - row) / R, 0.55, 1.0) * fade
        haze[(cnt >= R) | (cnt == 0) | (gap > 40)] = 0
        out = Image.composite(out, Image.new('RGB', (w, h), sky), Image.fromarray((haze * 255).astype('u1')))
        return out if f == 1 else out.resize((W, H), Image.BICUBIC)


@lru_cache(None)
def terrain(name):
    return Terrain(name, 0.85 if name == 'wide' else 0.62)


# ---- 線路 -------------------------------------------------------------
@lru_cache(None)
def lines():
    return json.loads((CACHE / 'lines.json').read_text(encoding='utf-8'))


@lru_cache(None)
def track(name, step=0.02):
    """[起点 (水上) からの km、高さ、トンネルか、経度、緯度] を 20 m ごとに。name: 'old' (1931 年)、'new' (1967 年)。"""
    from scipy.interpolate import CubicSpline
    rows = np.array(lines()[name], float)
    km = np.arange(0, rows[-1, 0], step)
    f = CubicSpline(rows[:, 0], rows[:, 3:5])(km)
    return np.column_stack([km, np.interp(km, rows[:, 0], rows[:, 1]), np.interp(km, rows[:, 0], rows[:, 2]) > 0.5, f])


@lru_cache(None)
def shinkansen():
    """上越新幹線の [大宮からの km、経度、緯度]。"""
    p = np.array(lines()['shinkansen_all'], float)
    return np.column_stack([p[:, 2], p[:, 0], p[:, 1]])


# 輪が自分と交わる所の、水上からの km (下の線路、上の線路)。trial/02_loops.py の結果
YUBISO = (3.97, 6.59)
MATSUKAWA = (24.10, 26.62)
# 土木学会関東支部の資料の高低差 (本編の正)
RISE_YUBISO, RISE_MATSUKAWA = 46.5, 44.0
PLACES = {'水上駅': (138.9691, 36.7787), '越後中里駅': (138.8470, 36.9014), '湯檜曽駅': (138.9852, 36.8013), '土合駅': (138.9665, 36.8323),
          '土樽駅': (138.8805, 36.8663), '越後湯沢駅': (138.8094, 36.9361), '上毛高原駅': (138.9774, 36.6938), '谷川岳': (138.9300, 36.8372)}

LABEL_DY = {'越後中里駅': 126}  # 駅の印から札までの下がり。越後中里駅は、すぐ手前の松川の輪を隠さないように離す


def rail(im, cam, rows, col, w=8, a=1.0, upto=None, since=None, tunnel=True, halo=3, z=True):
    """線路を描く。地上は実線、トンネルは破線。upto、since は km で切る。"""
    m = np.ones(len(rows), bool)
    if upto is not None:
        m &= rows[:, 0] <= upto
    if since is not None:
        m &= rows[:, 0] >= since
    r = rows[m]
    if len(r) < 2:
        return None
    p = cam.xy(r[:, 3], r[:, 4], r[:, 1] if z else None)
    if not tunnel:
        stroke(im, p, col, w, a, halo=halo)
        return p[-1]
    edges = [0, *(np.flatnonzero(np.diff(r[:, 2])) + 1), len(r) - 1]
    for i0, i1 in zip(edges, edges[1:]):
        if i1 > i0:
            stroke(im, p[i0:i1 + 1], col, w, a, (16, 11) if r[i0, 2] else None, halo)
    return p[-1]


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
        if nx in '、。」』ーっゃゅょァィゥェォッャュョ' or c in '「『' or (c.isdigit() and nx.isdigit()):
            continue
        cost = 0 if c in '、。' else 1 if c == 'を' or c in BREAK and not ('ぁ' <= nx <= 'ん') else 6
        w0, w1 = width(s[:i]), width(s[i:])
        rows = math.ceil(w0 / mw) + math.ceil(w1 / mw)
        k = (cost == 6 or min(i, len(s) - i) < 6, cost, rows, abs(w0 - w1))  # 行が増えても、読点で切るほうを選ぶ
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
        cs = chunks(l['text'], width, ROW)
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
    """冒頭の 1 分の字幕。太く、縁取りして、1 行で出す。"""
    for a, b, s in cues(v.dir, 'black'):
        if a <= t < b:
            d.rectangle((0, 926, W, 1044), fill=rgba(BG, 0.62))
            text(d, (W / 2, 983), s, SUB, kind='black', anchor='mm', stroke=8)
            return


def credit_bar(d, s):
    """出典の帯。字幕があっても、いつも画面のいちばん下。"""
    d.rectangle((0, H - 36, W, H), fill=rgba(BG))
    n = 20
    while font(n, 'reg').getlength(s) > W - 40:
        n -= 1
    text(d, (W / 2, H - 18), s, n, SOFT, 'reg', 'mm', small=True)


def heading(d, q):
    """章の問い。左上に出したまま動かさない。"""
    w = font(MIN, 'serif').getlength(q)
    d.rectangle((0, 26, w + 92, 112), fill=rgba(BG, 0.88))
    d.rectangle((0, 26, 14, 112), fill=rgba(WHITE))
    text(d, (46, 69), q, MIN, kind='serif', anchor='lm')


def heading_big(d, q):
    """冒頭の 1 分のあいだ、画面の上に出し続ける題の問い。動かさない。"""
    d.rectangle((0, 0, W, 132), fill=rgba(BG, 0.9))
    text(d, (W / 2, 66), q, 80, kind='serif', anchor='mm')


def counter(d, n, of, label):
    """羅列の進み具合 (n/全部)。右上に出し続ける。"""
    s = f'{label} {n}/{of}'
    w = font(MIN).getlength(s)
    d.rectangle((W - w - 60, 26, W, 112), fill=rgba(BG, 0.88))
    text(d, (W - 30, 69), s, MIN, anchor='rm')


def bignum(d, x, y, s, size=200, col=WHITE, a=1.0, anchor='mm', stroke=8):
    text(d, (x, y), s, size, col, 'black', anchor, a, stroke)


def shade(im, box, a=0.7, blur=150):
    """写真や地図の一部を暗くして、上に置く文字を読ませる。"""
    m = Image.new('L', (W // 4, H // 4), 0)
    ImageDraw.Draw(m).rectangle([v / 4 for v in box], fill=int(255 * a))
    im.paste(BG, (0, 0), m.filter(ImageFilter.GaussianBlur(blur / 4)).resize((W, H), Image.BILINEAR))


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


def check(frame, voice, name, starts, step=1.0):
    """step 秒ごとに描いて、文字どうしの重なりと、画面の端へのはみ出しを数える。見つかれば 1 を返す。"""
    global LOG
    total = voice.total
    subs = {c[2] for k in ('sans', 'black') for c in cues(voice.dir, k)}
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
            if not small and s not in subs and b[3] > 924:  # 字幕の板は y 926 から
                bad.setdefault(('字幕の裏', NUM(s), ''), [t, b])
            for c, u, _ in LOG[k + 1:]:
                ox, oy = min(b[2], c[2]) - max(b[0], c[0]), min(b[3], c[3]) - max(b[1], c[1])
                if ox > 4 and oy > 4 and not (s == u or abs(b[0] - c[0]) < 3 and abs(b[1] - c[1]) < 3):
                    bad.setdefault(('重なり', NUM(s), NUM(u)), [t, b, c])
    for (kind, s, u), v in bad.items():
        print(f'{name} {v[0]:6.1f} 秒 {kind}: {s} / {u} {[tuple(map(int, q)) for q in v[1:]]}')
    print(f'{name}: {len(bad)} 件')
    return 1 if bad else 0


def run(folder, name, question, scenes, voice, progress=None, big=False, blend=0.3):
    """scenes: [(始まりの秒, 描く関数 (t, 場面の中の秒) -> 画像, 出典の文字列)]。始まりの順。場面の境目は blend 秒で溶かす。
    question: 左上に出し続ける章の問い (None なら出さない)。progress(t) -> (n, 全部, 名前) か None。
    big: 冒頭の 1 分の形 (題の問いを上に大きく出し続け、字幕を大きく 1 行で出す)。"""
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', nargs='*', type=float, help='秒を並べる。並べなければ場面ごとに 1 枚')
    ap.add_argument('--every', type=float, help='この秒おきの静止画の一覧')
    ap.add_argument('--check', action='store_true', help='文字の重なり、はみ出し、字幕の場所への入り込みを探す')
    args = ap.parse_args()
    starts = [s[0] for s in scenes]
    assert starts == sorted(starts), f'場面の順が時刻と合わない: {starts}'
    starts[0] = 0.0

    def frame(t):
        i = max(k for k, s in enumerate(starts) if s <= t + 1e-6)
        im = scenes[i][1](t, t - starts[i]).convert('RGB')
        if i and blend and t - starts[i] < blend:
            im = Image.blend(scenes[i - 1][1](t, t - starts[i - 1]).convert('RGB'), im, ease((t - starts[i]) / blend))
        d = draw(im)
        if big:
            heading_big(d, QUESTION)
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
        raise SystemExit(check(frame, voice, name, starts))
    out = Path(folder) / 'candidates'
    if args.stills is not None or args.every:
        ends = starts[1:] + [voice.total]
        ts = args.stills or ([i * args.every for i in range(int(voice.total / args.every) + 1)] if args.every else [a + (b - a) * 0.8 for a, b in zip(starts, ends)])
        (out / 'stills').mkdir(parents=True, exist_ok=True)
        cols = 3
        sheet = Image.new('RGB', (640 * cols, 360 * math.ceil(len(ts) / cols)), BG)
        for k, t in enumerate(ts):
            sheet.paste(frame(min(t, voice.total - 0.05)).resize((640, 360), Image.LANCZOS), (640 * (k % cols), 360 * (k // cols)))
        sheet.save(out / f'stills/{name}.jpg', quality=88)
        print('wrote', (out / f'stills/{name}.jpg').relative_to(ROOT), len(ts))
        return
    encode(frame, voice.total, voice.dir / 'voice.wav', out / f'{name}.mp4')


def chapter(n, question, scenes, voice, progress=None):
    run(BODY / f'ch{n:02d}', f'ch{n:02d}', question, scenes, voice, progress)


def chapter_voice(n):
    return Voice(BODY / f'out/ch{n:02d}')


# ---- 何度も使う図 -----------------------------------------------------
def slope(d, x0, y0, length, permil, col, k=10.0, a=1.0, label=None, size=64, grow=1.0, fillop=0.9):
    """1 km 進んで何 m 登るかの三角。横 length px が 1 km、縦は 1 m を k px に強調した模式図。"""
    if a <= 0.01:
        return
    x1 = x0 + length * max(grow, 0.02)
    top = y0 - permil * k * max(grow, 0.02)
    d.polygon([(x0, y0), (x1, y0), (x1, top)], fill=rgba(col, fillop * a))
    if label:
        text(d, (x1 + 18, top), label, size, col, 'black', 'lm', a)


def bar(d, x, y, w, h, col, a=1.0):
    if a > 0.01 and w > 0:
        d.rounded_rectangle((x, y, x + max(w, 6), y + h), 6, fill=rgba(col, a))


class JapanMap:
    """本州の中ほどの、海岸線だけの地図 (位置を見せるため)。"""

    def __init__(self, lon, lat, k, cx=W / 2, cy=H / 2):
        self.lon, self.lat, self.k, self.cx, self.cy = lon, lat, k, cx, cy
        self.c = math.cos(math.radians(lat))
        z = np.load(CACHE / 'coast.npz')
        land = Image.new('L', (W, H), 0)
        dl = ImageDraw.Draw(land)
        for r in np.split(z['pts'], np.cumsum(z['n'])[:-1]):
            p = self.xy(r[:, 0], r[:, 1])
            if p[:, 0].max() < 0 or p[:, 0].min() > W or p[:, 1].max() < 0 or p[:, 1].min() > H:
                continue
            dl.polygon([tuple(v) for v in p.tolist()], fill=255)
        self.base = Image.new('RGB', (W, H), (17, 17, 23))
        self.base.paste((58, 56, 64), (0, 0), land.filter(ImageFilter.GaussianBlur(0.8)))

    def xy(self, lon, lat):
        return np.stack([self.cx + (np.asarray(lon, 'f8') - self.lon) * self.c * self.k, self.cy - (np.asarray(lat, 'f8') - self.lat) * self.k], -1)

    def frame(self):
        return self.base.copy()


def at_km(rows, km):
    """線路の上の、起点から km の所の [km、高さ、トンネルか、経度、緯度]。"""
    i = int(np.clip(np.searchsorted(rows[:, 0], km), 0, len(rows) - 1))
    return rows[i]


def loop_centre(span):
    r = track('old')
    lap = r[(r[:, 0] >= span[0]) & (r[:, 0] <= span[1])]
    return float(lap[:, 3].mean()), float(lap[:, 4].mean())


def train(d, x, y, deg, s=1.0, body=WHITE, cars=2):
    """横から見た電車。(x, y) は車輪の下の中央。deg は登る向きの傾き。"""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    at = lambda px, py: (x + s * (px * c + py * n), y + s * (-px * n + py * c))  # noqa: E731
    for car in range(cars):
        o = (car - (cars - 1) / 2) * 184
        d.polygon([at(o - 86, -22), at(o + 86, -22), at(o + 86, -96), at(o + 72, -110), at(o - 72, -110), at(o - 86, -96)], fill=rgba(body))
        for k in (-54, -18, 18, 54):
            d.polygon([at(o + k - 13, -92), at(o + k + 13, -92), at(o + k + 13, -62), at(o + k - 13, -62)], fill=rgba(BG))
        for k in (-50, 50):
            cx, cy = at(o + k, -13)
            d.ellipse((cx - 13 * s, cy - 13 * s, cx + 13 * s, cy + 13 * s), fill=rgba(SOFT))


def ring(im, x, y, r, col, w=7, a=1.0):
    t = np.linspace(0, 2 * math.pi, 49)
    stroke(im, np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), col, w, a, halo=2)


def exag_tag(d, n, x=40, y=168, a=1.0):
    """高さを強調した 3D の絵に、必ず出す断り。"""
    tag(d, x, y, f'高さを{n:g}倍に強調', MIN, SOFT, a, 'lm')
