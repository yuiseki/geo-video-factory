"""本土の平地: 納沙布岬は、なぜ犬吠埼に負けるのか。日の出の線の傾きを、地図と地球で見せる。

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch01.jpg)
"""
import sys
from pathlib import Path

from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(1)
NOSA, INUB = (43.3853, 145.8167), (35.7076, 140.8689)
SAPP, KYOT = (43.0642, 141.3469), (35.0214, 135.7556)
t_map = v.at('まずは、北海道')
t_nosa = v.at('国立天文台の計算では')
t_inub = v.at('ところが、千葉県')
t_race = v.at('犬吠埼は、納沙布岬より')
t_why = v.at('なぜ、西にある')
t_sap = v.at('札幌と京都を')
t_sum = v.at('夏になると')
t_win = v.at('犬吠埼が勝てる')

wide = C.SunMap(38.0, 139.6, 40, 1130, 530)
near = C.SunMap(40.0, 143.4, 78, 1080, 510)
kyo = C.SunMap(39.2, 139.6, 66, 1130, 510)
summer = C.SunMap(40.0, 143.4, 78, 1080, 510, date=(2027, 6, 21))
globe = C.Globe(24, 148, r=440, cx=1340, cy=510)


def answers(t, s):
    k = [v.at('日本でいちばん早い'), v.at('2つ目は山の上'), v.at('3つ目は離島')]
    return C.places(C.backdrop().copy(), [('本土の平地', '', None), ('山の上', '', None), ('離島', '', None)], [C.ramp(t, x) for x in (v.at('3つに分かれ'), k[1], k[2])])


def guess(t, s):
    """4 つの島と、いちばん東の岬。"""
    im = wide.frame(330)
    d = C.draw(im)
    for n, la, lo, side in (('北海道', 43.4, 142.6, 'l'), ('本州', 36.6, 138.0, 'l'), ('四国', 33.7, 133.4, 'd'), ('九州', 32.6, 130.9, 'l')):
        x, y = wide.xy(la, lo)
        C.pin(d, float(x), float(y), n, '', side, C.ramp(t, v.at(n)) * (1 - C.ramp(t, v.at('本土のいちばん東'), 0.3)), C.WHITE)
    a = C.ramp(t, v.at('太陽は東から'))
    C.text(d, (90, 420), '東にあるほど', 76, kind='serif', a=a, stroke=6)
    C.text(d, (90, 520), '早いはず？', 76, kind='serif', a=C.ramp(t, v.at('いちばん早いはず')), stroke=6)
    x, y = wide.xy(*NOSA)
    C.pin(d, float(x), float(y), '納沙布岬', '北海道根室市', 'u', C.ramp(t, v.at('北海道根室市') - 0.2), C.WHITE)
    return im


def nosa(t, s):
    m = C.lerp(400, 409.17, C.ease(s / (v.at('6時49分') - t_nosa + 0.4)))
    im = C.sea(C.lerp(-3, 0.8, C.clamp((m - 408.2) / 2 + 0.3)), r=130, sx=0.7, hz=0.66)
    d = C.draw(im)
    C.text(d, (110, 330), '納沙布岬', 100, kind='serif', stroke=5)
    C.text(d, (100, 460), C.hm(m), 250, kind='black', stroke=6)
    return im


def inub(t, s):
    im = C.photo('inubo', s / (t_race - t_inub), fy=0.4)
    C.shade(im, (0, 140, 900, 700), 0.72)
    d = C.draw(im)
    C.text(d, (110, 330), '犬吠埼', 100, kind='serif', stroke=4)
    C.bigtime(d, 100, 460, 406, 250, a=C.ramp(t, v.at('6時46分')), anchor='la', stroke=6)
    return im


def two(d, mp, m, a, b, na, nb, ra, rb):
    for p, n, r, side in ((a, na, ra, 'l'), (b, nb, rb, 'l')):
        x, y = mp.xy(*p)
        C.pin(d, float(x), float(y), n, C.hm(r) if m >= r else '', side, 1, C.SUN if m >= r else C.WHITE, 42, 12)


def race(t, s):
    """日の出の線が進み、犬吠埼、納沙布岬の順に触れる。"""
    m = C.lerp(401.5, 409.6, C.clamp(s / (t_why - t_race - 1.0)))
    im = near.frame(m)
    d = C.draw(im)
    two(d, near, m, NOSA, INUB, '納沙布岬', '犬吠埼', 409.17, 406.1)
    C.text(d, (90, 400), C.hm(m), 170, kind='black', stroke=6)
    C.text(d, (90, 610), '西の犬吠埼が3分早い', 58, C.SUN, 'serif', a=C.ramp(t, v.at('3分早く')), stroke=6)
    return im


def tilt(t, s):
    """地球を外から見る。冬の太陽は南寄りで、夜と朝の境目が斜めになる。"""
    im = C.backdrop().copy()
    globe.frame(im, C.subsolar(C.lerp(350, 412, C.clamp(s / (t_sap - t_why)))), 1.1, 0.42)
    d = C.draw(im)
    a = C.ramp(t, v.at('なぜ、西'))
    C.text(d, (100, 260), 'なぜ西が勝つ？', 80, kind='serif', a=a)
    a = C.ramp(t, v.at('夜と朝の境目'))
    d.line((104, 440, 260, 440), fill=C.rgba(C.SUN, a), width=12)
    C.text(d, (290, 440), '日の出の線', 66, C.SUN, 'serif', 'lm', a)
    C.text(d, (100, 520), '太陽は南寄り', 66, kind='serif', a=C.ramp(t, v.at('冬の太陽は')))
    C.text(d, (100, 620), '線は斜めに傾く', 66, kind='serif', a=C.ramp(t, v.at('斜めに傾いて')))
    C.text(d, (100, 720), '南にも早く届く', 66, C.SUN, 'serif', a=C.ramp(t, v.at('南にある場所にも')))
    return im


def sapporo(t, s):
    m = C.lerp(412, 426.1, C.ease(s / (v.at('京都の初日の出は') + 1.6 - t_sap)))
    im = kyo.frame(m)
    d = C.draw(im)
    two(d, kyo, m, SAPP, KYOT, '札幌', '京都', 425.97, 424.77)
    # 札幌 7:06、京都 7:05 は国立天文台の値。印には四捨五入した分を出す
    for p, r, txt in ((SAPP, 425.97, '7:06'), (KYOT, 424.77, '7:05')):
        if m >= r:
            x, y = kyo.xy(*p)
            C.pin(d, float(x), float(y), '札幌' if p is SAPP else '京都', txt, 'l', 1, C.SUN, 42, 12)
    C.text(d, (90, 300), C.hm(m), 170, kind='black', stroke=6)
    return im


def natsu(t, s):
    m = C.lerp(208, 261.9, C.ease((t - v.at('夏至の日の出') + 1.2) / (v.at('犬吠埼が4時21分') + 1.6 - v.at('夏至の日の出') + 1.2)))
    im = summer.frame(m)
    d = C.draw(im)
    two(d, summer, m, NOSA, INUB, '納沙布岬', '犬吠埼', 216, 260.72)
    if m >= 260.72:
        x, y = summer.xy(*INUB)
        C.pin(d, float(x), float(y), '犬吠埼', '4:21', 'l', 1, C.SUN, 42, 12)
    C.text(d, (90, 230), '夏至', 80, kind='serif', stroke=6)
    C.text(d, (90, 340), C.hm(m), 170, kind='black', stroke=6)
    C.text(d, (90, 560), '夏は納沙布岬が', 58, C.SUN, 'serif', a=C.ramp(t, v.at('夏は、納沙布岬')), stroke=6)
    C.text(d, (90, 640), '45分早い', 88, C.SUN, 'serif', a=C.ramp(t, v.at('45分も')), stroke=6)
    return im


def win(t, s):
    im = C.photo('inubo', 1 - s / 12, fy=0.4)
    C.shade(im, (0, 120, 1100, 860), 0.76)
    d = C.draw(im)
    C.text(d, (110, 250), '本土の平地で', 72, kind='serif', a=C.ramp(t, v.at('本土の平地でいちばん早い初日')))
    C.text(d, (110, 345), 'いちばん早い初日の出', 72, kind='serif', a=C.ramp(t, v.at('いちばん早い初日の出は、犬吠埼')))
    a = C.ramp(t, v.at('犬吠埼の6時46分'))
    C.text(d, (110, 480), '犬吠埼', 110, kind='black', a=a, stroke=4)
    C.bigtime(d, 100, 600, 406, 220, a=a, anchor='la', stroke=5)
    return im


L = f'{C.CREDIT_NAO}  |  {C.CREDIT_CALC}  |  {C.CREDIT_COAST}'
P = f'{C.CREDIT_NAO}  |  {C.photo_credit("inubo")}'
C.chapter(1, '本土の平地で、いちばん早いのは？', [
    (0, answers, C.CREDIT_NAO), (t_map, guess, C.CREDIT_COAST), (t_nosa, nosa, f'{C.CREDIT_NAO}  |  海と太陽は模式図'),
    (t_inub, inub, P), (t_race, race, L), (t_why, tilt, f'出典: 国立天文台 暦Wiki「日の出入りの早い場所・遅い場所」  |  {C.CREDIT_CALC}  |  {C.CREDIT_EARTH}'), (t_sap, sapporo, L),
    (t_sum, natsu, L), (t_win, win, P)], v, lambda t: (1, 3, '答え'))
