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
near = C.SunMap(40.0, 143.4, 78, 1080, 480)
kyo = C.SunMap(39.2, 139.6, 66, 1130, 510)
summer = C.SunMap(40.0, 143.4, 78, 1080, 480, date=(2027, 6, 21))
globe = C.Globe(24, 148, r=440, cx=1340, cy=510)


def answers(t, s):
    k = [v.at('日本でいちばん早い'), v.at('2つ目は山の上'), v.at('3つ目は離島')]
    return C.places(C.backdrop().copy(), [('本土の平地', '', None), ('山の上', '', None), ('離島', '', None)], [C.ramp(t, x) for x in (v.at('3つに分かれ'), k[1], k[2])])


def islands(t, s):
    """本土の 4 つの島。"""
    im = wide.frame(330)
    d = C.draw(im)
    for n, la, lo, side in (('北海道', 43.4, 142.6, 'l'), ('本州', 36.6, 138.0, 'l'), ('四国', 33.7, 133.4, 'd'), ('九州', 32.6, 130.9, 'l')):
        x, y = wide.xy(la, lo)
        C.pin(d, float(x), float(y), n, '', side, C.ramp(t, v.at(n)), C.WHITE)
    C.text(d, (90, 400), '本土の平地で', 88, kind='serif', stroke=6)
    C.text(d, (90, 515), 'くらべる', 88, kind='serif', a=C.ramp(t, v.at('くらべて')), stroke=6)
    return im


def nosa(t, s):
    m = C.lerp(400, 409.17, C.ease(s / (v.at('6時49分') - t_nosa + 0.4)))
    im = C.sea(C.lerp(-3, 0.8, C.clamp((m - 408.2) / 2 + 0.3)), r=130, sx=0.7, hz=0.66)
    d = C.draw(im)
    C.text(d, (112, 190), '北海道根室市', 64, kind='serif', stroke=5)
    C.text(d, (110, 275), '納沙布岬', 120, kind='serif', stroke=5)
    C.text(d, (100, 420), C.hm(m), 250, kind='black', stroke=6)
    return im


def inub(t, s):
    im = C.photo('inubo', s / (t_race - t_inub), fy=0.4)
    C.shade(im, (0, 140, 900, 700), 0.72)
    d = C.draw(im)
    C.text(d, (112, 190), '千葉県銚子市', 64, kind='serif', stroke=5)
    C.text(d, (110, 275), '犬吠埼', 120, kind='serif', stroke=5)
    C.bigtime(d, 100, 420, 406, 250, a=C.ramp(t, v.at('6時46分')), anchor='la', stroke=6)
    return im


def two(d, mp, m, a, b, na, nb, ra, rb):
    for p, n, r, side in ((a, na, ra, 'l'), (b, nb, rb, 'l')):
        x, y = mp.xy(*p)
        C.pin(d, float(x), float(y), n, C.hm(r) if m >= r else '', side, 1, C.SUN if m >= r else C.WHITE)


def race(t, s):
    """日の出の線が進み、犬吠埼、納沙布岬の順に触れる。"""
    m = C.lerp(401.5, 409.6, C.clamp(s / (t_why - t_race - 1.0)))
    im = near.frame(m)
    d = C.draw(im)
    two(d, near, m, NOSA, INUB, '納沙布岬', '犬吠埼', 409.17, 406.1)
    C.text(d, (90, 170), C.hm(m), 190, kind='black', stroke=6)
    a = C.ramp(t, v.at('3分早く'))
    C.text(d, (90, 440), '西の犬吠埼が', 84, C.SUN, 'serif', a=a, stroke=6)
    C.text(d, (84, 540), '3分早い', 170, C.SUN, 'black', a=a, stroke=6)
    return im


def tilt(t, s):
    """地球を外から見る。冬の太陽は南寄りで、夜と朝の境目が斜めになる。"""
    im = C.backdrop().copy()
    globe.frame(im, C.subsolar(C.lerp(350, 412, C.clamp(s / (t_sap - t_why)))), 1.1, 0.42)
    d = C.draw(im)
    a = C.ramp(t, v.at('なぜ、西'))
    C.text(d, (100, 170), 'なぜ西が勝つ？', 96, kind='serif', a=a)
    a = C.ramp(t, v.at('夜と朝の境目'))
    d.line((104, 390, 260, 390), fill=C.rgba(C.SUN, a), width=12)
    C.text(d, (290, 390), '日の出の線', 80, C.SUN, 'serif', 'lm', a)
    C.text(d, (100, 480), '太陽は南寄り', 80, kind='serif', a=C.ramp(t, v.at('冬の太陽は')))
    C.text(d, (100, 600), '線は斜めに傾く', 80, kind='serif', a=C.ramp(t, v.at('斜めに傾いて')))
    C.text(d, (100, 720), '南にも早く届く', 80, C.SUN, 'serif', a=C.ramp(t, v.at('南にある場所にも')))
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
            C.pin(d, float(x), float(y), '札幌' if p is SAPP else '京都', txt, 'l', 1, C.SUN)
    C.text(d, (90, 300), C.hm(m), 190, kind='black', stroke=6)
    return im


def natsu(t, s):
    m = C.lerp(208, 261.9, C.ease((t - v.at('夏至の日の出') + 1.2) / (v.at('犬吠埼が4時21分') + 1.6 - v.at('夏至の日の出') + 1.2)))
    im = summer.frame(m)
    d = C.draw(im)
    two(d, summer, m, NOSA, INUB, '納沙布岬', '犬吠埼', 216, 260.72)
    if m >= 260.72:
        x, y = summer.xy(*INUB)
        C.pin(d, float(x), float(y), '犬吠埼', '4:21', 'l', 1, C.SUN)
    C.text(d, (90, 140), '夏至', 88, kind='serif', stroke=6)
    C.text(d, (90, 235), C.hm(m), 170, kind='black', stroke=6)
    C.text(d, (90, 460), '夏は納沙布岬が', 80, C.SUN, 'serif', a=C.ramp(t, v.at('夏は、納沙布岬')), stroke=6)
    C.text(d, (84, 550), '45分早い', 160, C.SUN, 'black', a=C.ramp(t, v.at('45分も')), stroke=6)
    return im


def win(t, s):
    im = C.photo('inubo', 1 - s / 12, fy=0.4)
    C.shade(im, (0, 120, 1100, 860), 0.76)
    d = C.draw(im)
    C.text(d, (110, 150), '本土の平地で', 80, kind='serif', a=C.ramp(t, v.at('本土の平地でいちばん早い初日')))
    C.text(d, (110, 250), 'いちばん早い初日の出', 80, kind='serif', a=C.ramp(t, v.at('いちばん早い初日の出は、犬吠埼')))
    a = C.ramp(t, v.at('犬吠埼の6時46分'))
    C.text(d, (110, 375), '犬吠埼', 140, kind='black', a=a, stroke=4)
    C.bigtime(d, 100, 545, 406, 250, a=a, anchor='la', stroke=5)
    return im


L = f'{C.CREDIT_NAO}  |  {C.CREDIT_CALC}  |  {C.CREDIT_COAST}'
P = f'{C.CREDIT_NAO}  |  {C.photo_credit("inubo")}'
C.chapter(1, '本土の平地で、いちばん早いのは？', [
    (0, answers, C.CREDIT_NAO), (t_map, islands, C.CREDIT_COAST), (t_nosa, nosa, f'{C.CREDIT_NAO}  |  海と太陽は模式図'),
    (t_inub, inub, P), (t_race, race, L), (t_why, tilt, f'出典: 国立天文台 暦Wiki「日の出入りの早い場所・遅い場所」  |  {C.CREDIT_CALC}  |  {C.CREDIT_EARTH}'), (t_sap, sapporo, L),
    (t_sum, natsu, L), (t_win, win, P)], v, lambda t: (1, 3, '答え'))
