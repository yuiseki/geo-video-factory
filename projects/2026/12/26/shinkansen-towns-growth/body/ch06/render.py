"""駅のまわり 1 km

  python3 body/ch06/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(6)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
SRC = '駅から1kmの人口: 国土交通省の分析資料'


def intro(t, s):
    im = C.blank()
    k = R(t, '駅のすぐそば')
    C.Pen().dot(520, 520, 330).put(im, C.DOWN, 0.5)
    C.Pen().dot(520, 520, 110).put(im, C.UP, k)
    d = C.draw(im)
    C.text(d, (960, 420), '街全体は減っても', 104, C.WHITE, 'black', 'ls')
    C.text(d, (960, 580), '駅のそばは', 130, C.UP, 'black', 'ls', k)
    C.text(d, (960, 740), '別の動き？', 130, C.UP, 'black', 'ls', R(t, '別の動き'))
    return im


def near(key, station, n0, n1, y0, y1, k0, k1, col):
    def draw(t, s):
        im, d = C.pair(key, station, 1, 1.35, 1)
        for i, (n, y, kk) in enumerate(((n0, y0, k0), (n1, y1, k1))):
            a = R(t, kk)
            C.shade(im, (20 + 950 * i, 640, 950 + 950 * i, 915), 0.8 * a, 60)
            C.text(d, (50 + 950 * i, 740), y, 72, C.WHITE, 'black', 'ls', a, 9)
            C.num(d, 50 + 950 * i, 885, n, '人', 140, C.WHITE if i == 0 else col, a)
        C.text(d, (920, 210), f'{station}駅', 72, C.WHITE, 'black', 'rs', 1, 9)
        return im
    return draw


def city(t, s):
    im = C.blank()
    d = C.draw(im)
    C.text(d, (150, 290), '駅から1km', 88, C.WHITE, 'black', 'ls')
    C.num(d, 760, 310, '2.3', '倍', 210, C.UP)
    a = R(t, 'ところが、同じ20年')
    C.text(d, (150, 560), '下関市の全体', 88, C.WHITE, 'black', 'ls', a)
    C.text(d, (850, 580), '1万人以上減った', 116, C.DOWN, 'black', 'ls', R(t, '1万人以上'))
    C.text(d, (150, 830), '1975年から1995年', 72, C.SOFT, 'black', 'ls', a)
    return im


def farm(t, s):
    im = C.blank()
    k = C.ease((t - at('そこを、住宅') - 0.2) / 1.4)
    f = C.ease((t - at('およそ7割') + 0.1) / 0.8)
    C.grid(im, (130, 170, 1000, 900), 100, 12, lambda i: C.mix(C.mix(C.WHITE, C.OTHER, f), C.UP, k) if i < 70 else C.WHITE)
    d = C.draw(im)
    C.text(d, (1080, 330), '前は', 92, C.WHITE, 'black', 'ls')
    C.text(d, (1080, 490), '約7割が農地', 124, C.OTHER, 'black', 'ls', f)
    C.text(d, (1080, 680), '造り替えて', 92, C.WHITE, 'black', 'ls', R(t, 'そこを'))
    C.text(d, (1080, 830), '住宅や店の街', 124, C.UP, 'black', 'ls', R(t, 'そこを'))
    return im


C.chapter(6, '市の人口が減っても、駅のまわりは増える？', [
    (0, intro, '仕組みの図'), (at('山口県の'), near('shimonoseki', '新下関', '4,324', '9,856', '1975年', '1995年', '4324人', '9856人', C.UP), f'{SRC}  |  {C.PHOTO}'),
    (at('2.3倍に'), city, f'{SRC}  |  {C.CENSUS}'), (at('駅のまわりの土地は'), farm, '国土交通省の分析資料'),
    (at('ただし、駅の'), near('kurikoma', 'くりこま高原', '806', '567', '1985年', '2005年', '806人', '567人', C.DOWN), f'{SRC}  |  {C.PHOTO}')], v)
