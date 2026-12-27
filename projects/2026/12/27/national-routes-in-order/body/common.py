"""国道の回の部品。地図、文字、字幕、書き出しは loop-railways の body/common.py をそのまま使い、違う所だけをここに置く。

色の意味 (1 色 1 意味):
  RUN   水色  走る国道
  MOVE  藤色  国道から次の国道への移動
  SEA   青緑  海の上の国道 (いつも点線)
  STOP  朱    車で通れない区間、途切れ
  WHITE 白    文字、地名、ほかの国道
"""
import importlib.util
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely

_BODY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('loop_common', _BODY.parents[2] / '26/loop-railways/body/common.py')
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
M.BODY, M.PROJ, M.CACHE = _BODY, _BODY.parent, M.ROOT / 'tmp/.cache/national-routes-render'
M.QUESTION = ('国道を1号から番号順に走ると、', 'なぜ何度も北海道へ飛ばされる？')
globals().update({k: v for k, v in vars(M).items() if not k.startswith('__')})


@lru_cache(None)
def _layers():
    out = {}
    for f in sorted(M.CACHE.glob('*.layer.json')):
        out.update(json.loads(f.read_text(encoding='utf-8')))
    return out


M._layers = _layers

RUN, MOVE, SEA, STOP = M.LOOP, M.PLAN, M.OTHER, M.GAP
CREDIT_OSM = '道路: © OpenStreetMap contributors'
MAPS = f'{M.CREDIT_GSI}  |  {CREDIT_OSM}'
CALC = f'{MAPS}  |  移動: いちばん早く着く道での計算'
SEAC = f'{MAPS}  |  長さ: 道路統計年報2025（国土交通省）'
PHOTO = f'空中写真: 国土地理院  |  {CREDIT_OSM}'
RULE = '国土交通省「道の相談室」、一般国道の路線を指定する政令'

D = M.DATA()
ORDER = D['order']
BOX, OBOX = (60, 140, 1130, 915), (60, 235, 1130, 905)
JP = M.fit(123.2, 24.0, 146.0, 45.6, BOX)
MAIN = M.fit(129.2, 30.9, 146.0, 45.6, BOX)
SIDE = 1190


_stroke = M.stroke


def stroke(im, pts, col, w, a=1.0, halo=4):
    """描き始めの、長さがほとんど無いうちは描かない (点だけが先に出ないように)。"""
    if sum(math.dist(p, q) for p, q in zip(pts, pts[1:])) < 2:
        return im
    return _stroke(im, pts, col, w, a, halo)


M.stroke = stroke


def shot(name, c, dim=1.0):
    return M.shot(name, c, dim)


@lru_cache(24)
def _web(c, w):
    p = M.Pen()
    for v in D['routes'].values():
        for l in v:
            q = M.on(c, l)
            if any(-200 < x < M.W + 200 and -200 < y < M.H + 200 for x, y in q):
                p.line(q, w)
    return p.m.reduce(2)


def web(im, c, a=0.5, w=1.5, col=M.WHITE):
    """459 本の国道を、細く重ねる。"""
    im.paste(tuple(col), (0, 0), _web(tuple(c), w).point(lambda v: int(v * M.clamp(a))))
    return im


def japan(c=JP, a=0.4, dim=0.9):
    return web(shot('nation', c, dim), c, a)


def route(im, c, r, f=1.0, w=9, col=RUN, a=1.0, halo=4):
    """国道 r を、起点から f まで描く。端から端までたどれない国道は、全部の線を一度に出す。"""
    q = D['through'].get(str(r))
    if q:
        return M.stroke(im, M.cut(M.on(c, q), f), col, w, a, halo) if f > 0 else im
    if f > 0:
        h, p = M.Pen(), M.Pen()
        for l in D['routes'][str(r)]:
            h.line(M.on(c, l), w + halo)
            p.line(M.on(c, l), w)
        h.put(im, M.BG, a * 0.9 * min(1, f * 3))
        p.put(im, col, a * min(1, f * 3))
    return im


def leg_pts(a):
    """国道 a の終点から、次の番号の国道の起点までの道。"""
    return D['legs'][ORDER.index(a)]


def leg(im, c, a, f=1.0, w=9, al=1.0, head=True):
    q = M.on(c, leg_pts(a))
    if f > 0 and len(q) > 1:
        q = M.cut(q, f)
        M.stroke(im, q, MOVE, w, al)
        if head and f < 1:
            M.train(im, *q[-1], M.WHITE, 12)
    return im


def km(a):
    return D['legkm'][ORDER.index(a)]


def fine(im, c, r, w=9, col=RUN, keep=None, walk=False, a=1.0, halo=4):
    """国道 r の細かい線。keep(経度, 緯度) が真の所だけ。walk=True なら歩く道だけ、False なら車の道だけ。海の上は描かない。"""
    h, p = M.Pen(), M.Pen()
    for k, l in D['detail'][str(r)]:
        if k != 'sea' and bool(k) == walk:
            x, y = l[len(l) // 2]
            if keep is None or keep(x, y):
                q = M.on(c, l)
                h.line(q, w + halo)
                p.line(q, w)
    if halo:
        h.put(im, M.BG, a * 0.9)
    return p.put(im, col, a)


def dots(im, pts, col=SEA, w=11, f=1.0, a=1.0, on=24, off=18):
    """曲がった点線。点の細かさに左右されないよう、長さで刻む。"""
    q = np.asarray(pts, 'f8')
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    at = lambda u: (float(np.interp(u, s, q[:, 0])), float(np.interp(u, s, q[:, 1])))
    p, h, end, u = M.Pen(), M.Pen(), s[-1] * M.clamp(f), 0.0
    while u < end:
        seg = [at(v) for v in np.linspace(u, min(end, u + on), 5)]
        p.line(seg, w)
        h.line(seg, w + 4)
        u += on + off
    h.put(im, M.BG, a * 0.9)
    return p.put(im, col, a)


def sea(im, c, r, f=1.0, w=11, a=1.0, keep=None):
    """国道 r の海の上の区間。"""
    for l in sea_lines(r):
        if keep is None or keep(*l[len(l) // 2]):
            dots(im, M.on(c, l), SEA, w, f, a)
    return im


def sea_lines(r):
    return [l for k, l in D['detail'][str(r)] if k == 'sea' and l[0] != l[-1]]


def words(d, t, v, rows, x=SIDE):
    """右の文字。rows: [(y, 文字, 大きさ, 色, 出る語りの文字か None)]"""
    for y, s, size, col, key in rows:
        assert M.font(size, 'black').getlength(s) <= M.W - x - 24, f'右にはみ出す: {s} {size}'
        M.text(d, (x, y), s, size, col, 'black', 'ls', 1.0 if key is None else M.ramp(t, v.at(key) - 0.15), 8)


def sign(im, x, y, n, size=150, a=1.0):
    """国道の番号の標識 (角の丸い逆三角形)。(x, y) は中心、size は幅。"""
    if a <= 0.01:
        return im
    k = size / 2
    P = [(-0.98, -0.62), (0.98, -0.62), (0.0, 0.98)]

    def shape(s):
        q = shapely.Polygon([(x + u * k * s, y + w * k * s) for u, w in P]).buffer(-k * 0.16).buffer(k * 0.34)
        return list(q.exterior.coords)
    M.Pen().poly(shape(1.0)).put(im, M.WHITE, a)
    M.Pen().poly(shape(0.88)).put(im, (20, 70, 170), a)
    d = M.draw(im)
    s = str(n)
    d.text((x, y - k * 0.12), s, font=M.font(size * (0.46 if len(s) < 3 else 0.35), 'black'), fill=M.rgba(M.WHITE, a), anchor='mm')
    return im


def spot(im, c, lon, lat, name, side='r', size=60, a=1.0, col=M.WHITE):
    x, y = M.pt(c, (lat, lon))
    if a > 0.01:
        M.marker(im, x, y, col, 12, a)
        M.plate(M.draw(im), x, y, name, size, M.WHITE, side, a)
    return x, y


def turn(lon, lat, cx, cy, start, k=0.81):
    """(cx, cy) を中心に、start から時計まわりに何周めか (0..1)。"""
    w = lambda x, y: math.atan2((x - cx) * k, y - cy)
    return ((w(lon, lat) - w(*start)) / (2 * math.pi)) % 1


NAHA, ASAHIKAWA, KUSHIRO, NAGO = (127.68, 26.21), (142.365, 43.77), (144.38, 42.985), (127.98, 26.59)
JUMPS = ((332, 333, '那覇', '旭川'), (390, 391, '那覇', '釧路'), (449, 450, '名護', '旭川'))


@lru_cache(64)
def _bundle(c, rs, w):
    p = M.Pen()
    for r in rs:
        for l in D['routes'][str(r)]:
            p.line(M.on(c, l), w)
    return p.m.reduce(2)


def bundle(im, c, rs, w=5, col=RUN, a=1.0):
    """何本もの国道を、一度に重ねる。"""
    if rs:
        im.paste(tuple(col), (0, 0), _bundle(tuple(c), tuple(rs), w).point(lambda v: int(v * M.clamp(a))))
    return im


@lru_cache(8)
def _paths(c, which, w):
    p = M.Pen()
    for l in D[which]:
        if len(l) > 1:
            p.line(M.on(c, l), w)
    return p.m.reduce(2)


def paths(im, c, which, w=2, a=0.6, col=MOVE):
    """番号順 (legs) か、いちばん短い順番 (best) の、すべての移動。"""
    im.paste(tuple(col), (0, 0), _paths(tuple(c), which, w).point(lambda v: int(v * M.clamp(a))))
    return im


def sweep(im, c, a, b, u, w=7):
    """国道を a から b まで、番号の順に光らせる。いま光った番号を返す。"""
    n = [r for r in ORDER if a <= r <= b]
    k = max(1, min(len(n), int(math.ceil(len(n) * M.clamp(u)))))
    bundle(im, c, n[:k - 1], w, RUN, 0.75)
    bundle(im, c, n[k - 1:k], w + 5, M.WHITE)
    return n[k - 1]


def grid(im, u=1.0, y0=300, miss=0.0, size=43, only=range(1, 508)):
    """1 から 507 までの番号のます。使われていない番号は空のます。"""
    d = M.draw(im)
    have = set(ORDER)
    x0 = (M.W - 39 * size) / 2
    for i in range(507):
        if i > 507 * u:
            break
        x, y = x0 + i % 39 * size, y0 + i // 39 * size
        if i + 1 in have:
            d.rectangle((x + 3, y + 3, x + size - 4, y + size - 4), fill=M.rgba(RUN, 1 - 0.65 * miss))
        else:
            d.rectangle((x + 3, y + 3, x + size - 4, y + size - 4), fill=M.rgba(STOP, miss if i + 1 in only else 0), outline=M.rgba(M.MUTED, 1), width=2)
    return d


def globes(im, n, y=480, r=170, gap=400, slots=4):
    """地球を n 周ぶん、丸で数える。"""
    m = slots
    for i in range(m):
        x = M.W / 2 + (i - (m - 1) / 2) * gap
        f = M.clamp(n - i)
        M.Pen().ring(x, y, r, 5).put(im, M.MUTED)
        for k in (0.35, 0.75):
            M.draw(im).ellipse((x - r * k, y - r, x + r * k, y + r), outline=M.rgba(M.MUTED, 0.5), width=3)
        M.draw(im).line((x - r, y, x + r, y), fill=M.rgba(M.MUTED, 0.5), width=3)
        q = [(x + r * math.sin(2 * math.pi * f * j / 80), y - r * math.cos(2 * math.pi * f * j / 80)) for j in range(81)]
        if f > 0:
            M.Pen().line(q, 20).put(im, MOVE)
    return im


def loop_parts(r):
    """輪の国道 (16、302) を、起点から時計まわりの順に並べた [(何周め, 線)]。"""
    cx, cy = {16: (139.85, 35.60), 302: (136.92, 35.16)}[r]
    s = D['ends'][str(r)][0]
    out = []
    for k, l in D['detail'][str(r)]:
        if k == 'sea' or k:
            continue
        x, y = l[len(l) // 2]
        # 16 号には、輪の内側へ延びる有料の道 (京葉道路、新大宮バイパスの一部) も含まれる。輪だけを描く
        if r == 16 and (139.51 < x < 139.74 and 35.70 < y < 35.90 or 139.84 < x < 140.093 and 35.62 < y < 35.74):
            continue
        out.append((turn(x, y, cx, cy, s), l))
    return sorted(out, key=lambda q: q[0])


_loops = lru_cache(None)(loop_parts)


def loop(im, c, r, f=1.0, w=12):
    h, p = M.Pen(), M.Pen()
    for u, l in _loops(r):
        if u <= f:
            q = M.on(c, l)
            h.line(q, w + 5)
            p.line(q, w)
    h.put(im, M.BG, 0.9)
    p.put(im, RUN)
    return im
