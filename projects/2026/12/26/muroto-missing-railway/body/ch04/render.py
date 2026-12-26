"""線路の来なかった海岸の地形と人口

  python3 body/ch04/render.py            書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(4)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

POP = '人口: 2000年国勢調査 地域メッシュ統計（総務省統計局）を加工'


def road(t, s):
    c = C.zoom(C.CAPE, 1 + 0.04 * C.clamp(s / 6))
    im = C.ground(c)
    C.tracks(im, c, 1, 1)
    C.stroke(im, C.cut(C.on(c, C.L['海岸']), C.ease(s / 4)), C.ROAD, 11)
    d = C.side(im)
    C.ends(im, c)
    C.words(d, t, v, [(470, '線路はない', 120, C.WHITE, '線路が'), (640, '国道55号', 130, C.ROAD, '国道55')])
    return im


def cliff(t, s):
    c = C.cam(33.42 - 0.002 * s, 134.225, C._layers()['coast']['k'] * 0.98, 760, 540)
    im = C.shot('coast', c)
    C.stroke(im, C.on(c, C.L['海岸']), C.ROAD, 12)
    d = C.side(im, 0.75)
    C.words(d, t, v, [(500, '山が、そのまま', 96, C.WHITE, '山が'), (650, '海へ落ちる', 124, C.WHITE, 'そのまま海')])
    return im


def model(t, s):
    c = C.GAPCAM
    im = C.ground(c)
    C.tracks(im, c, 1, 1, C.ease((s - 0.5) / 4))
    d = C.side(im)
    C.ends(im, c)
    C.words(d, t, v, [(270, 'もし造っていたら', 80, C.WHITE, None), (815, 'がトンネル', 80, C.WHITE, 'そのうち'), (900, '私たちの計算', 56, C.SOFT, 'これは、私')])
    C.num(d, 1190, 460, '約54', 'km', 190, C.GAP, R(t, '長さは'))
    C.num(d, 1190, 705, '24〜40', '%', 170, C.WHITE, R(t, 'そのうち'))
    return im


def people(t, s):
    """1 km あたりの人数を、50 人で 1 つの点にして並べる。"""
    im = C.blank()
    p, q = C.Pen(), C.Pen()
    a, b = C.ease((t - at('西側の、奈半利')) / 3), C.ease((t - at('線路の来なかった海岸')) / 1.5)
    for i in range(27):
        if i < 27 * a:
            p.dot(170 + 78 * (i % 9), 360 + 78 * (i // 9), 26)
    for i in range(7):
        if i < 7.1 * b:
            q.dot(170 + 78 * i, 750, 26)
    p.put(im, C.RAIL)
    q.put(im, C.GAP)
    d = C.draw(im)
    if t < at('西側の、奈半利') - 0.1:
        if t < at('2000年') - 0.15:
            C.text(d, (960, 400), '沿線に住む人は', 130, C.WHITE, 'black', 'mm')
            C.text(d, (960, 610), 'どれだけいた？', 170, C.GAP, 'black', 'mm', R(t, 'どれだけ'))
            return im
        C.text(d, (960, 420), '1km以内に住む人を', 110, C.WHITE, 'black', 'mm', R(t, '1キロ以内'))
        C.text(d, (960, 580), '数えてみた', 130, C.WHITE, 'black', 'mm', R(t, '1キロ以内'))
        C.text(d, (960, 800), '2000年の国勢調査', 72, C.SOFT, 'black', 'mm')
        return im
    C.text(d, (140, 280), '奈半利〜後免（線路1kmにつき）', 60, C.WHITE, 'black', 'ls')
    C.num(d, 960, 490, '約1350', '人', 180, C.RAIL, R(t, 'およそ1350'))
    k = R(t, '線路の来なかった海岸')
    C.text(d, (140, 670), '線路の来なかった海岸（国道1kmにつき）', 60, C.WHITE, 'black', 'ls', k)
    C.num(d, 960, 830, '約355', '人', 180, C.GAP, R(t, 'およそ355'))
    C.text(d, (1580, 830), '4分の1', 84, C.WHITE, 'black', 'ls', R(t, '4分の1'), 6)
    return im


def guess(t, s):
    im = C.blank()
    d = C.draw(im)
    C.panel(d, (110, 170, 520, 280), 1, C.PANEL, C.WHITE)
    C.text(d, (315, 225), 'ここから推測', 60, C.WHITE, 'black', 'mm')
    rows = ((390, 'トンネルが多い', 104, C.WHITE, 'トンネルが多く'), (540, '乗る人は少ない', 104, C.WHITE, '乗る人は'), (740, 'いちばん重い区間？', 140, C.GAP, 'いちばん重い'), (880, '理由を書いた文書は見つかっていない', 68, C.SOFT, '会社や県が'))
    for y, z, n, col, k in rows:
        C.text(d, (160, y), z, n, col, 'black', 'ls', R(t, k))
    return im


def holders(t, s):
    c = C.zoom(C.CAPE, 1.02 + 0.03 * C.clamp(s / 8))
    im = C.ground(c)
    a = R(t, '室戸市と東洋町')
    for n in ('室戸市', '東洋町'):
        C.town(im, c, n, C.WHITE, 0.4 * a)
    C.tracks(im, c, 1, 1, 1)
    d = C.side(im)
    C.plate(d, *C.pt(c, (33.355, 134.13)), '室戸市', 64, side='l', a=a, gap=-60)
    C.plate(d, *C.pt(c, (33.515, 134.245)), '東洋町', 64, side='l', a=a, gap=-20)
    C.words(d, t, v, [(330, '西側の鉄道会社の', 80, C.WHITE, None), (470, '株主', 120, C.WHITE, '株主'), (640, '線路の来ない', 100, C.GAP, '線路の来なかった、2'), (770, '2つのまちも', 100, C.GAP, '線路の来なかった、2')])
    return im


C.chapter(4, '線路が来なかった海岸は、どんな場所だった？', [
    (0, road, C.MAPS), (at('室戸岬に近づく'), cliff, C.PHOTO), (at('標高のデータ'), model, C.MODEL), (at('では、沿線'), people, POP), (at('ここからは'), guess, '私たちの推測'),
    (at('ところが、西側'), holders, C.MODEL + '  |  土佐くろしお鉄道 企業情報')], v)
