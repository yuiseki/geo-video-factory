"""室戸岬の回の部品。地図、文字、字幕、書き出しは loop-railways の body/common.py をそのまま使い、違う所だけをここに置く。

色の意味 (1 色 1 意味):
  RAIL  水色  造られた、いまもある線路
  GAP   朱    つながらなかった区間 (いつも点線)、工事の中断
  OLD   藤色  昔あって、消えた鉄道
  ROAD  青緑  道路
  WHITE 白    文字、駅、ほかの線路
"""
import importlib.util
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import ImageChops

_BODY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('loop_common', _BODY.parents[1] / 'loop-railways/body/common.py')
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
M.BODY, M.PROJ, M.CACHE = _BODY, _BODY.parent, M.ROOT / 'tmp/.cache/muroto-render'
M.QUESTION = ('四国の海沿いの鉄道は、', 'なぜ室戸岬の手前で止まった？')
globals().update({k: v for k, v in vars(M).items() if not k.startswith('__')})


@lru_cache(None)
def _layers():
    out = {}
    for f in sorted(M.CACHE.glob('*.layer.json')):
        out.update(json.loads(f.read_text(encoding='utf-8')))
    return out


M._layers = _layers

RAIL, ROAD, OLD = M.LOOP, M.OTHER, M.PLAN
CREDIT_OSM = '線路と道路: © OpenStreetMap contributors'
MAPS = f'{M.CREDIT_GSI}  |  {CREDIT_OSM}'
MODEL = f'{MAPS}  |  点線: 標高から計算した仮の道筋'
PHOTO = f'空中写真: 国土地理院（加工）  |  {CREDIT_OSM}'
JAPANC = f'{M.CREDIT_RAIL}  |  {M.CREDIT_GSI}'

D = M.DATA()
L, ST = D['lines'], D['stations']
EAST = L['徳島牟岐'] + L['牟岐阿波海南'] + L['海部甲浦']   # 徳島から甲浦へ
WEST = L['後免高知'][::-1] + L['後免奈半利']                # 高知から奈半利へ
NEW_E, NEW_W = L['牟岐阿波海南'] + L['海部甲浦'], L['後免奈半利']
MISS = D['routes']['甲浦-室戸'] + D['routes']['室戸-奈半利']
CUT = (134.28816, 33.54699)  # 甲浦駅の線路の端
JP = M.fit(128.8, 30.6, 146.2, 45.7, (60, 140, 1130, 915))
CAPE = M.fit(133.60, 33.20, 134.46, 33.68, (70, 150, 1120, 900))
AWA = M.fit(133.45, 33.18, 134.75, 34.14, (70, 150, 1120, 900))
GAPCAM = M.fit(133.98, 33.22, 134.34, 33.58, (70, 150, 1120, 900))


def station(n):
    q = ST[n]
    return q[1], q[0]


def dots(im, pts, col=None, w=12, f=1.0, a=1.0, on=24, off=16):
    """曲がった点線。点の細かさに左右されないよう、長さで刻む。"""
    q = np.asarray(pts, 'f8')
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    at = lambda u: (float(np.interp(u, s, q[:, 0])), float(np.interp(u, s, q[:, 1])))
    p, end = M.Pen(), s[-1] * M.clamp(f)
    h, u = M.Pen(), 0.0
    while u < end:
        seg = [at(v) for v in np.linspace(u, min(end, u + on), 5)]
        p.line(seg, w)
        h.line(seg, w + 4)
        u += on + off
    h.put(im, M.BG, a * 0.9)
    return p.put(im, M.GAP if col is None else col, a)


def ground(c, name='cape', dim=1.0):
    """広い下絵の上に、室戸岬のまわりの細かい下絵を重ねる。"""
    im = M.shot('shikoku', c)
    im = M.over(im, name, c) if name else im
    return im if dim >= 1 else M.Image.blend(M.Image.new('RGB', im.size, M.BG), im, dim)


def tracks(im, c, east=1.0, west=1.0, gap=0.0, w=13, new=1.0):
    """両側から来た線路と、つながらなかった区間。east、west、gap は描き進める割合。"""
    if gap > 0:
        dots(im, M.on(c, MISS), M.GAP, w, gap)
    if east > 0:
        M.stroke(im, M.cut(M.on(c, EAST), east), RAIL, w)
    if west > 0:
        M.stroke(im, M.cut(M.on(c, WEST), west), RAIL, w)
    return im


def ends(im, c, a=1.0, names=('甲浦', '奈半利'), size=60):
    d = M.draw(im)
    for n in names:
        x, y = M.pt(c, station(n))
        M.marker(im, x, y, M.WHITE, 13, a)
        M.plate(d, x, y, n, size, side='r' if n in ('甲浦', '野根', '牟岐', '海部', '宍喰') else 'u', a=a)
    return d


def cross(im, x, y, a=1.0, r=34):
    M.Pen().line([(x - r, y - r), (x + r, y + r)], 18).line([(x - r, y + r), (x + r, y - r)], 18).put(im, M.GAP, a)


def words(d, t, v, rows, x=1190):
    """右の文字。rows: [(y, 文字, 大きさ, 色, 出る語りの文字か None)]"""
    for y, s, size, col, key in rows:
        assert M.font(size, 'black').getlength(s) <= M.W - x - 24, f'右にはみ出す: {s} {size}'
        M.text(d, (x, y), s, size, col, 'black', 'ls', 1.0 if key is None else M.ramp(t, v.at(key) - 0.15), 8)


def town(im, c, name, col, a=0.5):
    """市や町の形を塗る。"""
    p = M.Pen()
    for r in rings(D['muni'][name]):
        p.poly(M.on(c, r))
    # 市町村の境は海の上にも引かれているので、陸だけを塗る
    land = ground(c).convert('L').point(lambda q: 255 if q > 30 else 0)
    m = ImageChops.multiply(p.m.reduce(2), land).point(lambda q: int(q * M.clamp(a)))
    im.paste(tuple(col), (0, 0), m)
    return im


def rings(g):
    """入れ子の深さが違っても、経度と緯度の輪だけを取り出す。"""
    if isinstance(g, dict):
        g = g.get('coordinates') or g.get('geometry')
        return rings(g)
    if isinstance(g[0][0], (int, float)):
        return [g]
    return [r for q in g for r in rings(q)]
