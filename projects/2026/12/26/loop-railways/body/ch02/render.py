"""残りの 7 本の輪。空中写真の上に輪を描き、最後に 11 本を同じ縮尺で並べる

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(2)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
BIG4 = ('山手線', '大江戸線の輪', '名城線', '大阪環状線')
SAME = f'{C.CREDIT_RAIL}  |  {C.CREDIT_CALC}  |  同じ縮尺'

ROW = (  # 輪、下絵、語りの始まり、町、名前、値、単位
    ('札幌市電', 'sapporo', '札幌の路面', '札幌', '路面電車', '8.9'),
    ('広島電鉄 循環線', 'hiroshima', '2026年3月に', '広島', '循環線', '約7'),
    ('松山 環状線', 'matsuyama', '愛媛県松山市', '松山', '路面電車', '約6.6'),
    ('ディズニーリゾートライン', 'maihama', '千葉県のディズニー', '千葉県浦安市', 'ディズニーリゾートライン', '5'),
    ('富山 環状線', 'toyama', '富山の路面', '富山', '路面電車', '約3.4'),
    ('ポートライナー', 'port', '神戸のポート', '神戸', 'ポートライナー', '約3.4'),
    ('ユーカリが丘線', 'yukari', 'いちばん小さな', '千葉県佐倉市', 'ユーカリが丘線', '約3'),
)
TAILS = ('松山 環状線', '富山 環状線', 'ポートライナー', 'ユーカリが丘線')


def one(name, base, key, town, label, km):
    def f(t, s):
        c = C.zoom(C.fit_ring(name, C.LEFT), 0.96 + 0.05 * C.clamp(s / 10))
        im = C.shot(base, c, 0.62)
        q = C.on(c, C.ring_pts(name))
        g = C.ease((s + 0.3) / 2.2)
        C.stroke(im, q, C.mix(C.BG, C.LOOP, 0.35), 8)
        C.stroke(im, C.cut(q, g), C.LOOP, 14)
        C.train(im, *C.along(q, g if g < 1 else ((s - 1.9) / 9) % 1))
        d = C.side(im)
        C.text(d, (1190, 330), town, 72, C.WHITE, 'black', 'ls', stroke=7)
        two = len(label) > 9
        for i, z in enumerate((label[:5], label[5:]) if two else (label,)):
            C.text(d, (1190, 450 + 100 * i), z, 88, C.WHITE, 'black', 'ls', stroke=7)
        C.num(d, 1190, 740, km, 'km', 200, C.LOOP, C.ramp(t, at(key) + 1.2))
        if name == '広島電鉄 循環線':
            C.text(d, (1190, 860), '走るのは10時〜16時', 68, C.WHITE, 'black', 'ls', R(t, '朝10時'), 7)
        if name == '松山 環状線':
            x, y = C.pt(c, (33.8456, 132.7655))
            if t > at('松山城を') - 0.2:
                C.marker(im, x, y, C.WHITE, 10)
                C.plate(d, x, y, '松山城', side='r')
        return im
    return f


def small(t, s):
    """小さな 7 本が、どれも 10 km より短いこと。"""
    im = C.blank()
    X = [230 + 245 * i for i in range(7)]
    for i, (r, x) in enumerate(zip(ROW, X)):
        C.glyph(im, r[0], x, 470, 62, C.LOOP, 9, C.ease((s - 0.15 * i) / 1.0))
    d = C.draw(im)
    C.text(d, (960, 810), 'どれも10kmより短い', 110, C.WHITE, 'black', 'ms', R(t, '10キロより'))
    return im


def pea(t, s):
    im = C.blank()
    C.glyph(im, '山手線', 600, 510, 50, C.mix(C.BG, C.LOOP, 0.65), 10)
    C.glyph(im, 'ユーカリが丘線', 1400, 510, 50, C.LOOP, 9)
    C.Pen().ring(1400, 510, 95 + 7 * math.sin(s * 5), 6).put(im, C.WHITE)
    d = C.draw(im)
    C.text(d, (600, 510), '山手線', 76, C.WHITE, 'black', 'mm')
    C.text(d, (1400, 350), 'ユーカリが丘線', 72, C.WHITE, 'black', 'ms')
    C.text(d, (1400, 740), '同じ縮尺', 64, C.WHITE, 'black', 'ms')
    return im


POS = {'山手線': (160, 440), '大江戸線の輪': (450, 420), '名城線': (760, 420), '大阪環状線': (1030, 420), '札幌市電': (1290, 330), '広島電鉄 循環線': (1520, 330), '松山 環状線': (1750, 330),
       'ディズニーリゾートライン': (1190, 640), '富山 環状線': (1380, 640), 'ポートライナー': (1550, 640), 'ユーカリが丘線': (1730, 640)}
SHORT = {'札幌市電': '札幌', '広島電鉄 循環線': '広島', '松山 環状線': '松山', 'ディズニーリゾートライン': '舞浜', '富山 環状線': '富山', 'ポートライナー': '神戸', 'ユーカリが丘線': '佐倉', '大阪環状線': '大阪', '大江戸線の輪': '大江戸', '名城線': '名城線', '山手線': '山手線'}


def ten(t, s):
    im = C.blank()
    late = t > at('11本のうち4本') - 0.1
    for i, n in enumerate(C.ALL):
        k = 32
        tail = C.tail(n) if n in TAILS and late else ()
        C.glyph(im, n, *POS[n], k, C.LOOP, 8, C.ease((s - 0.12 * i) / 0.6), a=1 if not late or n in TAILS else 0.3, extra=tail)
    d = C.draw(im)
    for i, n in enumerate(C.ALL):
        x, y = POS[n]
        a = C.ramp(s, 0.12 * i + 0.2) * (1 if not late or n in TAILS else 0.3)
        if n in BIG4:
            C.text(d, (x, y), SHORT[n], 56, C.WHITE, 'black', 'mm', a, 6)
        else:
            C.text(d, (x, y + (138 if y < 500 else 125)), SHORT[n], 56, C.WHITE, 'black', 'mm', a)
    if not late:
        C.num(d, 560, 890, '11', '本', 230, C.LOOP, R(t, '11本ありました', 0.3), 'm')
    elif t < at('出発した駅へ') - 0.2:
        C.text(d, (560, 860), '4本は、短いしっぽ付き', 84, C.WHITE, 'black', 'ms', R(t, '短いしっぽ'))
    else:
        C.text(d, (560, 780), '出発した駅へ', 80, C.WHITE, 'black', 'ms')
        C.text(d, (560, 890), 'そのまま戻る電車', 80, C.LOOP, 'black', 'ms')
    return im


def first(t, s):
    im = C.blank()
    for n, x in zip(BIG4, (270, 710, 1200, 1640)):
        C.glyph(im, n, x, 440, 40, C.LOOP, 10, 0.93, fill=0)
    d = C.draw(im)
    C.text(d, (960, 870), '初めから輪だった？', 130, C.WHITE, 'black', 'ms', R(t, '初めから'))
    return im


C.chapter(2, '残りの輪は、どこにある？', [(0, small, SAME)] + [(at(r[2]), one(*r), C.PHOTO + '  |  ' + C.CREDIT_CALC) for r in ROW] + [
          (at('山手線の輪と同じ'), pea, SAME), (at('数えると'), ten, SAME + '  |  2026年12月に確認'), (at('では、11本の'), first, SAME)], v)
