"""新幹線の駅の街の回の部品。地図、文字、字幕、書き出しは loop-railways の body/common.py をそのまま使い、違う所だけをここに置く。

色の意味 (1 色 1 意味):
  UP    水色  増えた、似た街より伸びた
  DOWN  朱    減った、似た街に届かなかった
  RIVAL 藤色  比べる相手 (駅の無い似た街、くじで選んだ街)
  WHITE 白    文字、新幹線の線路、駅
"""
import importlib.util
import json
from functools import lru_cache
from pathlib import Path

_BODY = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location('loop_common', _BODY.parents[1] / 'loop-railways/body/common.py')
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
M.BODY, M.PROJ, M.CACHE = _BODY, _BODY.parent, M.ROOT / 'tmp/.cache/towns-growth-render'
M.QUESTION = ('新幹線の駅ができた街は、', '本当に大きくなった？')
globals().update({k: v for k, v in vars(M).items() if not k.startswith('__')})


@lru_cache(None)
def _layers():
    out = {}
    for f in sorted(M.CACHE.glob('*.layer.json')):
        out.update(json.loads(f.read_text(encoding='utf-8')))
    return out


M._layers = _layers

UP, DOWN, RIVAL = M.LOOP, M.GAP, M.PLAN
CENSUS = '人口: 国勢調査（都道府県市区町村 uub.jp の組み替え）'
CALC = f'{CENSUS}  |  比べ方: この動画の計算'
MAPS = f'{CENSUS}  |  {M.CREDIT_RAIL}  |  {M.CREDIT_GSI}'
PHOTO = '空中写真: 国土地理院（1974〜1978年と全国最新写真、加工）'
D = M.DATA()
TOWNS = D['towns']
VS = [t for t in TOWNS if t['gap'] is not None]
JP = M.fit(129.4, 31.1, 142.3, 42.3, (50, 130, 1130, 912))  # 駅のある範囲だけを大きく。北海道の東は入れない
UPS = lambda t: t['pop1'] > t['pop0']


def town(n):
    return next(t for t in TOWNS if t['name'] == n)


def japan(c=JP, line=0.5):
    im = M.shot('japan', c)
    return M.rails(im, 'shinkansen', c, M.WHITE, line, 4)


def spots(im, c, f=1.0, col=None, r=11, a=1.0, rows=None):
    """駅の街を、できた年の順に、全体の f まで置く。col(街) が None を返す街は描かない。"""
    rows = sorted(rows or TOWNS, key=lambda t: (t['opened'], t['x']))
    back, pens = M.Pen(), {}
    for t in rows[:int(round(len(rows) * M.clamp(f)))]:
        k = col(t) if col else M.WHITE
        if k is None:
            continue
        x, y = M.pt(c, (t['y'], t['x']))
        back.dot(x, y, r + 4)
        pens.setdefault(k, M.Pen()).dot(x, y, r)
    back.put(im, M.BG, a)
    for k, p in pens.items():
        p.put(im, k, a)
    return im


def words(d, t, v, rows, x=1190):
    """右の文字。rows: [(y, 文字, 大きさ, 色, 出る語りの文字か None)]"""
    for y, s, size, col, key in rows:
        assert M.font(size, 'black').getlength(s) <= M.W - x - 24, f'右にはみ出す: {s} {size}'
        M.text(d, (x, y), s, size, col, 'black', 'ls', 1.0 if key is None else M.ramp(t, v.at(key) - 0.15), 8)


def middle(d, y, s, size, col=M.WHITE, a=1.0):
    assert M.font(size, 'black').getlength(s) <= M.W - 80, f'はみ出す: {s} {size}'
    M.text(d, (M.W / 2, y), s, size, col, 'black', 'mm', a, 8)


def grid(im, box, n, cols, col, f=1.0, a=1.0, r=None):
    """n 個の点を並べる。col(i) が色。"""
    x0, y0, x1, y1 = box
    g = (x1 - x0) / cols
    pens = {}
    for i in range(int(round(n * M.clamp(f)))):
        pens.setdefault(col(i), M.Pen()).dot(x0 + g * (i % cols + 0.5), y0 + g * (i // cols + 0.5), r or g * 0.36)
    for k, p in pens.items():
        p.put(im, k, a)
    return im


def pair(key, station, f, km=1.6, ring=0.0):
    """駅のまわりの昔 (左) と今 (右)。f は今の写真が現れる割合。km は 1 枚の写真の横幅の半分。ring は 1 km の輪の濃さ。"""
    im = M.blank()
    x, y = D['spots'][station]
    k = 111.32 * M.math.cos(M.math.radians(y))
    for i, tag in enumerate(('old', 'now')):
        a = 1.0 if i == 0 else M.clamp(f)
        if a <= 0:
            continue
        c = M.cam(y, x, 465 / km * k, 485 + 950 * i, 540)
        p = M.shot(f'{key}-{tag}', c, 1.0, False)
        q = p.copy()
        for l in D['rail']['near']:
            M.stroke(q, M.on(c, l), M.WHITE, 6, 0.0 if i == 0 and town_of(station)['opened'] > 1978 and station not in LINE_BEFORE else 0.9)
        if ring:
            M.Pen().ring(485 + 950 * i, 540, 465 / km, 7).put(q, M.WHITE, ring)
        M.Pen().ring(485 + 950 * i, 540, 26, 7).put(q, UP)
        box = (20 + 950 * i, 130, 950 + 950 * i, 915)
        im.paste(M.Image.blend(M.blank(), q, a).crop(box), box[:2])
    d = M.draw(im)
    for i, s in enumerate(('1970年代', 'いま')):
        a = 1.0 if i == 0 else M.clamp(f)
        M.text(d, (50 + 950 * i, 210), s, 72, M.WHITE, 'black', 'ls', a, 9)
    return im, d


LINE_BEFORE = ('三河安城', '東広島', '新尾道', '新下関')  # 駅より前に、線路はもう通っていた


def town_of(station):
    return next((t for t in TOWNS if t['station'] == station), {'opened': 9999})
