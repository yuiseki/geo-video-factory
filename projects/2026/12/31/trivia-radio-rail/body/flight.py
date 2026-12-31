"""初めの地球と、話から話への移動 (flyTo) を描き、全部の区間をつないで 1 本の動画にする。

どの瞬間も、カメラ (経度、緯度、1 度あたりの px、画面の中の中心) 1 つで決まる。引くと地球の球、寄ると話の地図と同じ図法になる。
python3 flight.py look 秒…   その秒のコマを out/look/ に書き出す
"""

import math
import os
import subprocess
import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from multiprocessing import get_context

import cv2
import numpy as np
import render as R
from PIL import Image, ImageDraw

FPS = 30
FAST = 5, 5  # 初めの地図の赤い線の太さと、縁の太さ
OPEN_PARTS = 6  # 初めの地球を分けて、並べて描く
W, H = R.W, R.H
STORY = (W + R.LEFT) / 2, R.SUB / 2  # 話の地図の中心
Cam = namedtuple("Cam", "lon lat s cx cy")
JAPAN = Cam(137.6, 38.0, 46.0, *STORY)  # 場所の無い話と、答えを隠す話の背景
OPEN = Cam(137.2, 37.7, 62.0, W / 2, 490)  # 初めの地球が寄り終わる所
GLOBE = 8.2  # 初めの地球の大きさ (1 度あたりの px)。半径は約 470 px
TOKYO = 139.767, 35.681
FLOOR = 30.0  # 移動の途中で、これより引かない
GREY = (150, 156, 154)

smooth = lambda x, a=0.0, b=1.0: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))  # noqa: E731


# ---- 地面の絵

Tex = namedtuple("Tex", "img x0 y0 kx s cx cy")  # 経度 x0、緯度 y0 が (cx, cy) に来る、縦横がまっすぐな絵


@lru_cache(1)
def marble():
    a = cv2.cvtColor(cv2.imread(str(R.REPO / "tmp/.cache/first-sunrise/earth_bluemarble_4096.jpg")), cv2.COLOR_BGR2RGB)
    return cv2.copyMakeBorder(a, 0, 0, 2, 2, cv2.BORDER_WRAP)


def cached(name, draw):
    f = R.OUT / "ground" / f"{name}.png"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f".{name}.{os.getpid()}.png")
        cv2.imwrite(str(tmp), draw()[..., ::-1])
        tmp.replace(f)
    return cv2.imread(str(f))[..., ::-1].copy()


@lru_cache(1)
def nation():
    """日本の全体。"""
    x0, y0, s, k, w, h = 137.0, 35.5, 110.0, 0.82, 2800, 2600
    tex = Tex(None, x0, y0, k * s, s, w / 2, h / 2)
    draw = lambda: R.fill_water(R.terrain((x0, y0, s, k), w, h, w / 2, h / 2), R.waters()[R.WIDE], lambda p: place(tex, p))  # noqa: E731
    return tex._replace(img=cached("nation", draw))


def place(tex, p):
    return np.stack([tex.cx + (p[:, 0] - tex.x0) * tex.kx, tex.cy - (p[:, 1] - tex.y0) * tex.s], 1)


@lru_cache(12)
def grounds(slug):
    """話の場所の地面を、日本の全体と同じ細かさまで、2 倍ずつ引いた絵。粗い順。"""
    if not R.SCENES[slug][2]:
        return []
    x0, y0, s, k = R.camera(slug)
    out, j = [], 0
    while j == 0 or s / 2**j > 150:
        t = s / 2**j
        tex = Tex(None, x0, y0, k * t, t, *STORY)
        polys = R.waters()[slug if j == 0 else R.WIDE] + (R.waters()[slug] if j else [])
        out.append(tex._replace(img=cached(f"{slug}-{j}", lambda t=t, tex=tex, polys=polys: R.fill_water(R.terrain((x0, y0, t, k)), polys, lambda p: place(tex, p)))))
        j += 1
    return out[::-1]


# ---- 図法

def screen_to_earth(c, flat, grid=None):
    """画面の各点の経度と緯度、球の縁からの距離 (px、外は負)。flat は 1 で話の地図の図法、0 で球。"""
    x, y = (np.arange(W), np.arange(H)) if grid is None else grid
    x, y = np.meshgrid(x.astype(np.float32) - c.cx, c.cy - y.astype(np.float32))
    k = math.cos(math.radians(c.lat))
    lon1, lat1 = c.lon + x / (c.s * k), c.lat + y / c.s
    if flat >= 1:
        return lon1, lat1, np.full(x.shape, 1e6, np.float32)
    r = math.degrees(c.s)
    u, v = x / r, y / r
    d = u * u + v * v
    w = np.sqrt(np.clip(1 - d, 0, 1))
    sin0, cos0 = math.sin(math.radians(c.lat)), k
    lat = np.degrees(np.arcsin(np.clip(v * cos0 + w * sin0, -1, 1)))
    lon = c.lon + np.degrees(np.arctan2(u, w * cos0 - v * sin0))
    edge = (1 - np.sqrt(d)) * r
    return lon * (1 - flat) + lon1 * flat, lat * (1 - flat) + lat1 * flat, edge


def earth_to_screen(c, flat, p):
    """緯度経度の列 → 画面の px。球の裏側は nan。"""
    p = np.asarray(p, float)
    k = math.cos(math.radians(c.lat))
    q1 = np.stack([c.cx + (p[:, 0] - c.lon) * k * c.s, c.cy - (p[:, 1] - c.lat) * c.s], 1)
    if flat >= 1:
        return q1
    r, la, lo = math.degrees(c.s), np.radians(p[:, 1]), np.radians(p[:, 0] - c.lon)
    s0, front = math.sin(math.radians(c.lat)), np.sin(la) * math.sin(math.radians(c.lat)) + np.cos(la) * k * np.cos(lo)
    q = np.stack([c.cx + r * np.cos(la) * np.sin(lo), c.cy - r * (np.sin(la) * k - np.cos(la) * s0 * np.cos(lo))], 1)
    q[front < 0.02] = np.nan
    return q * (1 - flat) + q1 * flat


@lru_cache(1)
def stars():
    g = np.random.default_rng(7)
    a = np.zeros((H, W), np.float32)
    n = 420
    a[g.integers(0, H, n), g.integers(0, W, n)] = 40 + 190 * g.random(n) ** 4
    return (np.maximum(a, cv2.GaussianBlur(a, (0, 0), 0.9) * 2.2))[..., None]


STEP = 8
COARSE = np.arange(-1, W // STEP + 1) * STEP + (STEP - 1) / 2, np.arange(-1, H // STEP + 1) * STEP + (STEP - 1) / 2


def full(a):
    """粗い格子で計算した、なめらかな値を、画面の全部の点へ引き伸ばす。"""
    h, w = a.shape
    return cv2.resize(a.astype(np.float32), (w * STEP, h * STEP), interpolation=cv2.INTER_LINEAR)[STEP:-STEP, STEP:-STEP]


def relief(lon, lat, s, slugs, up):
    """陰影のついた日本の地形。lon と lat は粗い格子 (up が画面へ引き伸ばす) か、画面の全部の点。"""
    a = np.empty((H, W, 3), np.uint8)
    a[:] = np.round(np.array(R.BG) * 1.15)
    todo = []
    for tex in [nation(), *(t for q in slugs for t in grounds(q) if t.s < s * 2.2)]:
        h, w = tex.img.shape[:2]
        mx, my = tex.cx + (lon - tex.x0) * tex.kx, tex.cy - (lat - tex.y0) * tex.s
        fade = float(np.clip(2.2 - tex.s / s, 0, 1)) if tex.s > 110.5 else 1.0  # 細かい絵は、寄るにつれて現れる
        m = np.clip(np.minimum(np.minimum(mx, w - 1 - mx), np.minimum(my, h - 1 - my)) / 90, 0, 1) * fade
        if m.max() <= 0:
            continue
        todo = [] if m.min() >= 1 else todo  # 細かい絵が画面を覆うなら、下に隠れる粗い絵は描かない
        todo.append((tex, mx, my, m))
    for tex, mx, my, m in todo:
        b = cv2.remap(tex.img, up(mx), up(my), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = up(m)
        a = cv2.blendLinear(b, a, m, 1 - m)
    return a


def ground(c, flat, slugs=()):
    """線の無い地面。slugs は、寄る先か離れる元の話。"""
    near = float(smooth(math.log(c.s), math.log(12), math.log(36)))
    if near >= 1:  # 球の縁は画面の外
        lon, lat, _ = screen_to_earth(c, flat, COARSE)
        return relief(lon, lat, c.s, slugs, full)
    lon, lat, edge = screen_to_earth(c, flat)
    mx, my = ((lon + 180) % 360) / 360 * 4096 + 1.5, (90 - lat) / 180 * 2048 - 0.5
    out = cv2.remap(marble(), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * 1.12
    if near > 0:
        out = cv2.addWeighted(out, 1 - near, relief(lon, lat, c.s, slugs, lambda v: v.astype(np.float32)).astype(np.float32), near, 0)
    if near < 1:
        r = math.degrees(c.s)
        e = screen_to_earth(c, flat, COARSE)[2]
        z = np.sqrt(np.clip(1 - (1 - e / r) ** 2, 0, 1))
        disc = np.clip(edge + 0.5, 0, 1).astype(np.float32)
        out = cv2.multiply(out, cv2.merge([full(1 - (0.55 - 0.55 * z**0.6) * (1 - near)) * disc] * 3))
        if edge.min() < 0:
            out += stars() * (1 - disc[..., None])
        glow = np.exp(-np.abs(edge) / np.where(edge < 0, 26, 60)).astype(np.float32) * (1 - near)
        out += cv2.merge([glow * 70, glow * 130, glow * 190])
    return np.clip(out, 0, 255).astype(np.uint8)


# ---- 線

@lru_cache(1)
def network():
    """広い地図に描く線。(新幹線, 85 km より長い路線)。鉄道の回だけの物なので、道路の回は差し替える。"""
    size, by = {}, {}
    for name, owner, c in R.rails():
        size[name] = size.get(name, 0) + np.hypot(np.diff(c[:, 0]) * 0.81, np.diff(c[:, 1])).sum() * 111
        by.setdefault(name, []).append(c)
    pick = lambda ok: [c[:, :2] for n, cs in by.items() if ok(n) for c in cs]  # noqa: E731
    return [joined(pick(ok)) for ok in (lambda n: n.endswith("新幹線"), lambda n: not n.endswith("新幹線") and size[n] > 85)]


def joined(cs):
    """端でつながる線を 1 本にまとめてから、点を減らす。1 km より短い枝は落とす。"""
    from shapely import MultiLineString
    from shapely.ops import linemerge

    return [thin(np.array(g.coords)) for g in linemerge(MultiLineString(cs)).geoms if g.length > 0.01]


def thin(c, tol=0.004):
    """形をほとんど変えずに、点を減らす。"""
    q = cv2.approxPolyDP((np.asarray(c)[:, None, :2]).astype(np.float32), tol, False)[:, 0]
    return q.astype(float)


@lru_cache(1)
def reach():
    """線の各点の、東京からの遠さ (0〜1)。初めの地図で、線が東京から延びる順。"""
    d = [[np.hypot((c[:, 0] - TOKYO[0]) * 0.81, c[:, 1] - TOKYO[1]) for c in cs] for cs in network()]
    top = [max(x.max() for x in g) for g in d]
    return [[v / m for v in g] for g, m in zip(d, top)]


def grown(cs, far, front):
    """東京から front までの遠さに入る部分だけ。"""
    out = []
    for c, d in zip(cs, far):
        on = np.flatnonzero(d <= front)
        for run in np.split(on, np.flatnonzero(np.diff(on) > 1) + 1):
            if len(run) > 1:
                out.append(c[run])
    return out


def draw_lines(a, c, flat, cs, color, width, edge=0):
    q = [earth_to_screen(c, flat, p) for p in cs]
    q = [np.round(p * 16).astype(np.int32) for p in q if np.isfinite(p).all() and R.seen(p)]
    if edge:
        cv2.polylines(a, q, False, R.BG, width + edge, cv2.LINE_AA, 4)
    cv2.polylines(a, q, False, color, width, cv2.LINE_AA, 4)


def nation_lines(a, c, flat, alpha=1.0):
    b = a.copy()
    fast, slow = network()
    draw_lines(b, c, flat, slow, GREY, 2)
    draw_lines(b, c, flat, fast, (226, 150, 138), min(3, FAST[0]))
    cv2.addWeighted(b, alpha, a, 1 - alpha, 0, a)


@lru_cache(1)
def japan():
    """答えを隠すあいだの、日本の全体。"""
    a = ground(JAPAN, 1.0)
    nation_lines(a, JAPAN, 1.0)
    return a


# ---- 移動

def node(slug, hidden=False):
    """話の画面のカメラ。場所を見せない話は、日本の全体。"""
    if hidden or slug is None or not R.SCENES[slug][2]:
        return JAPAN
    x0, y0, s, _ = R.camera(slug)
    return Cam(x0, y0, s, *STORY)


def path(a, b, t):
    """a から b への途中 (t は 0〜1)。離れた 2 か所は、いったん引いてから寄る (van Wijk と Nuij の経路)。"""
    k = math.cos(math.radians((a.lat + b.lat) / 2))
    w0, w1 = W / a.s, W / b.s
    d = math.hypot((b.lon - a.lon) * k, b.lat - a.lat)
    rho = 1.35
    if d < 1e-6 * w0 or d < 0.02 * min(w0, w1):
        u, w = t, w0 * (w1 / w0) ** t
    else:
        b0 = (w1**2 - w0**2 + rho**4 * d**2) / (2 * w0 * rho**2 * d)
        b1 = (w1**2 - w0**2 - rho**4 * d**2) / (2 * w1 * rho**2 * d)
        r0, r1 = -math.asinh(b0), -math.asinh(b1)
        s = (r1 - r0) * t
        u = w0 / (rho**2 * d) * (math.cosh(r0) * math.tanh(r0 + s) - math.sinh(r0))
        w = w0 * math.cosh(r0) / math.cosh(r0 + s)
    mix = lambda p, q, v=t: p + (q - p) * v  # noqa: E731
    return Cam(mix(a.lon, b.lon, u), mix(a.lat, b.lat, u), max(W / w, min(FLOOR, a.s, b.s)), mix(a.cx, b.cx), mix(a.cy, b.cy))


@lru_cache(4)
def overlay(slug, hidden):
    """話の画面の暗い帯と、左の題。(下の絵に掛ける値, 足す値)。"""
    o = np.asarray(R.panel(Image.new("RGBA", (W, H), (*R.BG, 0)), slug, hidden, moving=True)).astype(np.float32)
    m, dark = o[..., 3:] / 255, (np.asarray(R.shade()).astype(np.float32) / 255)[..., None]
    return np.repeat((1 - dark) * (1 - m), 3, axis=2), np.array(R.BG, np.float32) * dark * (1 - m) + o[..., :3] * m


def cover(a, slug, hidden, alpha=1.0):
    """話の画面の暗い帯と題を、alpha の濃さで重ねる。"""
    keep_, add = overlay(slug, hidden)
    b = cv2.add(cv2.multiply(a, keep_, dtype=cv2.CV_32F), add)
    return b if alpha >= 1 else cv2.addWeighted(b, alpha, a.astype(np.float32), 1 - alpha, 0)


def fly(prev, slug, t, was_hidden, hidden, first, last):
    """prev から slug へ移る途中のコマ。first と last は、前後の止まった画面。prev が None なら、初めの地球から。"""
    a, b = (OPEN if prev is None else node(prev, was_hidden)), node(slug, hidden)
    e = float(smooth(t))
    c = path(a, b, e)
    flat = 1.0 if min(a.s, b.s, c.s) > 400 else float(max(1 - smooth(e, 0, 0.3) if prev else 0, smooth(e, 0.7, 1)))
    im = ground(c, flat, [s for s, h in ((prev, was_hidden), (slug, hidden)) if s and not h])
    nation_lines(im, c, flat, float(np.clip(1.3 - c.s / 900, 0.25, 1)))
    for s, h, al in ((prev, was_hidden, 1 - smooth(e, 0, 0.5)), (slug, hidden, smooth(e, 0.55, 0.95))):
        if s and not h and al > 0.01 and R.SCENES[s][2]:
            R.strokes(im, R.bold_lines(s), lambda p: earth_to_screen(c, flat, p), float(al))
    if prev is None:
        im = title(im, float(1 - smooth(t, 0, 0.2)))
    im = cover(im, slug, hidden, 1.0 if prev else float(smooth(t, 0, 0.35)))
    for still, al in ((first, 1 - smooth(t, 0, 0.1)), (last, smooth(t, 0.9, 1))):
        if still is not None and al > 0:
            im = cv2.addWeighted(still, float(al), im, 1 - float(al), 0)
    return np.clip(im, 0, 255).astype(np.uint8)


# ---- 初めの地球

TITLE = "線路のなぜ", "50選"
SOURCE = "線路：国土数値情報 ／ 湖：© OpenStreetMap contributors"


@lru_cache(1)
def title_layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((80, 70), "地理雑学放送局", R.WHITE, R.font(54), stroke_width=6, stroke_fill=(0, 0, 0))
    d.text((74, 145), TITLE[0], R.WHITE, R.font(118, "Black"), stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((74, 290), TITLE[1], R.MINT, R.font(150, "Black"), stroke_width=9, stroke_fill=(0, 0, 0))
    d.text((W - 24, 40), "衛星画像：NASA Blue Marble ／ 地形：地理院タイル ／ " + SOURCE, R.SOFT, R.font(22), anchor="rm", stroke_width=3, stroke_fill=(0, 0, 0))
    return np.asarray(im).astype(np.float32)


def title(a, alpha):
    if alpha <= 0:
        return a
    a = a.astype(np.float32)
    for y0, y1, x0, x1 in ((62, 500, 0, 760), (0, 62, 0, W)):  # 字のある所だけ
        o, b = title_layer()[y0:y1, x0:x1], a[y0:y1, x0:x1]
        b += (o[..., :3] - b) * o[..., 3:] / 255 * alpha
    return a


def caption(a, line):
    """地球の上の字幕。帯は敷かず、縁取りで読ませる。"""
    if not line:
        return a
    im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    rows = R.wrap(R.shown(line), R.font(58), W - 260)
    for k, row in enumerate(rows):
        d.text((W / 2, 970 + (k - (len(rows) - 1) / 2) * 80), row, R.WHITE, R.font(58), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    return np.asarray(im)


def opening(at, total, line):
    """初めの紹介のコマ。回る地球 → 日本へ寄る → 新幹線、主な路線の順に線が延びる。"""
    f = at / total
    z = float(smooth(f, 0.26, 0.64))
    s = math.exp(math.log(GLOBE) * (1 - z) + math.log(OPEN.s) * z)
    turn = 1 - min(f / 0.44, 1)
    lat = 18 + (OPEN.lat - 18) * z
    c = Cam(OPEN.lon + 235 * turn**1.6, lat, s, W / 2 + 230 * (1 - z), H / 2 + (OPEN.cy - H / 2) * z)
    a = ground(c, 0.0)
    fast, slow = network()
    far = reach()
    grey, red = float(smooth(f, 0.62, 0.92)), float(smooth(f, 0.48, 0.74))
    if grey > 0:
        draw_lines(a, c, 0.0, grown(slow, far[1], grey), GREY, 2)
    if red > 0:
        draw_lines(a, c, 0.0, grown(fast, far[0], red), R.LINE, *FAST)
    a = title(a, float(smooth(at, 0.0, 0.6)))
    return caption(np.clip(a, 0, 255).astype(np.uint8), line)


# ---- 組み立て

def plan():
    """区間の列。(種類, 始めのコマ, 終わりのコマ, 中身)。区間は隙間なく続く。"""
    rows, out, at = R.timeline(), [], 0.0
    cut = lambda sec: round(sec * FPS)  # noqa: E731
    intro = [r for r in rows if r[0] == R.make.INTRO]
    if intro:
        n, lines, x = cut(sum(r[2] for r in intro)), [], 0.0
        for _, line, sec in intro:
            lines.append((x, line))
            x += sec
        out += [("open", i * n // OPEN_PARTS, (i + 1) * n // OPEN_PARTS, (lines, n)) for i in range(OPEN_PARTS)]
        at, rows = x, rows[len(intro):]
    shown = None  # いま映っている話
    for i, (slug, line, sec) in enumerate(rows):
        a, b = cut(at), cut(at + sec)
        at += sec
        if line is None:
            out.append(("fly", a, b, (shown, slug)))
        elif shown == slug and line == R.HIDE.get(slug):
            out.append(("reveal", a, b, (slug, line)))
        elif out and out[-1][0] == "talk" and out[-1][3][0] == slug:
            out[-1][3][1].append((a, line))
            out[-1] = ("talk", out[-1][1], b, out[-1][3])
        else:
            hid = slug in R.HIDE and not any(k == "reveal" and v[0] == slug for k, _, _, v in out)
            out.append(("talk", a, b, (slug, [(a, line)], hid)))
        shown = slug
    return out


def still(slug, hidden=False):
    return np.asarray(R.frame(slug, hidden)).astype(np.float32)


def picture(part, n):
    """区間 part の n コマ目 (動画の初めから数える)。"""
    kind, a, b, x = part
    if kind == "open":
        lines, total = x
        return opening(n / FPS, total / FPS, [ln for s, ln in lines if s <= n / FPS][-1])
    if kind == "talk":
        slug, lines, hid = x
        return np.asarray(R.subtitle(R.frame(slug, hid), [ln for s, ln in lines if s <= n][-1]))
    if kind == "fly":
        prev, slug = x
        hid = slug in R.HIDE
        return fly(prev, slug, (n - a) / max(1, b - a - 1), False, hid, None if prev is None else keep(prev, False), keep(slug, hid))
    slug, line = x
    t = min(1, (n - a) / min(b - a - 1, 2.6 * FPS))
    return np.asarray(R.subtitle(Image.fromarray(fly(slug, slug, t, True, False, keep(slug, True), keep(slug, False))), line))


@lru_cache(4)
def keep(slug, hidden):
    return still(slug, hidden)


# GPU の圧縮は、同時に使える本数が少なく、ほかの処理と取り合うので、CPU で圧縮する
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "3", "-g", "60", "-bf", "0", "-pix_fmt", "yuv420p", "-video_track_timescale", "30000",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
VF = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"


def write(job):
    """1 つの区間を動画にする。止まった画面は、変わる所だけを描いて繰り返す。"""
    i, part = job
    cv2.setNumThreads(2)
    kind, a, b, x = part
    f = R.OUT / f"parts/{i:04d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-vf", VF, *ENC, str(f)], stdin=subprocess.PIPE)
    if kind == "talk":
        slug, lines, hid = x
        plain = R.frame(slug, hid)
        for (s, line), e in zip(lines, [q[0] for q in lines[1:]] + [b]):
            raw = np.asarray(R.subtitle(plain, line)).tobytes()
            for _ in range(s, e):
                p.stdin.write(raw)
    else:
        for n in range(a, b):
            p.stdin.write(np.ascontiguousarray(picture(part, n)).tobytes())
    p.stdin.close()
    assert p.wait() == 0, f
    return i, b - a


def build(workers=8):
    cv2.setNumThreads(1)  # OpenCV のスレッドを作った後に fork すると、子の処理が止まる
    parts = plan()
    d = R.OUT / "parts"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.mp4"):
        f.unlink()
    japan(), nation()
    jobs = sorted(enumerate(parts), key=lambda j: ("open", "fly", "reveal", "talk").index(j[1][0]))  # 描くのに時間のかかる区間から始める
    network(), reach()
    with ProcessPoolExecutor(workers, mp_context=get_context("fork")) as ex:  # 道路の回の差し替えを、子の処理へそのまま渡す
        for k, (i, n) in enumerate((f.result() for f in as_completed([ex.submit(write, j) for j in jobs])), 1):
            print(f"{k}/{len(parts)} 区間 {i} {parts[i][0]} {n} コマ", flush=True)
    (R.OUT / "list.txt").write_text("".join(f"file '{d}/{i:04d}.mp4'\n" for i in range(len(parts))))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(R.OUT / "list.txt"), "-i", str(R.RADIO / "out/all-all-normal.mp3"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(R.OUT / "video.mp4")], check=True, stdin=subprocess.DEVNULL)
    print(f"{parts[-1][2] / FPS:.2f} 秒", flush=True)


def look(secs):
    d = R.OUT / "look"
    d.mkdir(exist_ok=True)
    parts = plan()
    for sec in secs:
        n = min(round(float(sec) * FPS), parts[-1][2] - 1)
        part = next(p for p in parts if p[1] <= n < p[2])
        Image.fromarray(np.asarray(picture(part, n))).save(d / f"{float(sec):07.2f}.jpg", quality=90)


if __name__ == "__main__":
    if sys.argv[1:2] == ["look"]:
        look(sys.argv[2:])
