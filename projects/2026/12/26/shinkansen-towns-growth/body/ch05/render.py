"""1988 年 3 月 13 日にできた 5 つの駅

  python3 body/ch05/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(5)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
FIVE = (('新富士', '富士市', 'u'), ('掛川', '掛川市', 'd'), ('三河安城', '安城市', 'u'), ('新尾道', '尾道市', 'd'), ('東広島', '東広島市', 'u'))
CAM = C.fit(131.9, 33.3, 139.6, 36.4, (60, 150, 1860, 900))


def five(t, s):
    c = C.zoom(CAM, 1 + 0.02 * C.clamp(s / 10))
    im = C.japan(c, 0.8)
    d = C.draw(im)
    k = R(t, 'その後は')
    for i, (st, n, side) in enumerate(FIVE):
        q = C.town(n)
        a = R(t, st + '、' if st != '東広島' else '東広島です')
        x, y = C.pt(c, (q['y'], q['x']))
        col = C.mix(C.WHITE, C.UP if C.UPS(q) else C.DOWN, k)
        C.marker(im, x, y, col, 20, a)
        C.plate(d, x, y, st, 72, col, side, a, gap=36)
    C.text(d, (110, 250), '1988年3月13日', 120, C.WHITE, 'black', 'ls', 1, 9)
    C.text(d, (110, 380), '5つの駅が同じ日に', 80, C.WHITE, 'black', 'ls', R(t, '5つの駅'), 9)
    return im


def look(key, station, name, a, b, col, k1, k2):
    def draw(t, s):
        im, d = C.pair(key, station, C.ease((t - at(k2) + 1.6) / 1.2), 1.7)
        for i, (n, kk) in enumerate(((a, k1), (b, k2))):
            C.shade(im, (20 + 950 * i, 720, 950 + 950 * i, 915), 0.75 * R(t, kk), 60)
            C.text(d, (50 + 950 * i, 885), n, 150, C.WHITE if i == 0 else col, 'black', 'ls', R(t, kk), 9)
        C.text(d, (900, 210), name, 72, C.WHITE, 'black', 'rs', 1, 9)
        return im
    return draw


def why(t, s):
    im = C.blank()
    d = C.draw(im)
    for i, (n, q, key) in enumerate((('東広島市', '広島大学が移ってきた', '東広島市には'), ('安城市', '工業団地に工場を呼んだ', '安城市は、工業'))):
        a = R(t, key)
        y = 300 + 270 * i
        C.text(d, (150, y), n, 120, C.UP, 'black', 'ls', a)
        C.text(d, (150, y + 115), q, 96, C.WHITE, 'black', 'ls', a)
    C.text(d, (150, 860), '駅のほかにも、理由があった', 112, C.WHITE, 'black', 'ls', R(t, '駅のほか'))
    return im


C.chapter(5, '同じ日に駅ができた街は、同じように伸びた？', [
    (0, five, C.MAPS + '  |  国会会議録 1990年4月27日'),
    (at('三河安城駅のある'), look('anjo', '三河安城', '安城市', '13万人', '約19万人', C.UP, '13万人から、およそ19', 'およそ19'), f'{C.PHOTO}  |  {C.CENSUS}'),
    (at('東広島市は、13'), look('higashi', '東広島', '東広島市', '13万人', '約20万人', C.UP, '13万人から、およそ20', 'およそ20'), f'{C.PHOTO}  |  {C.CENSUS}'),
    (at('一方、新尾道'), look('onomichi', '新尾道', '尾道市', '18万人', '12万人', C.DOWN, '18万人', '12万人へ'), f'{C.PHOTO}  |  {C.CENSUS}'),
    (at('東広島市には'), why, '村田・瀬谷（2021）土木計画学研究・講演集、国土交通省の分析資料')], v)
