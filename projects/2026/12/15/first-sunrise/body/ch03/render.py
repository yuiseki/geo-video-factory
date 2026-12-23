"""離島: 時計を巻き戻しながら南へたどり、南鳥島に着く。題の問いの答え。

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch03.jpg)
"""
import sys
from pathlib import Path

from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(3)
TOKYO, AOGA, CHICHI, MINAMI = (35.6581, 139.7414), (32.4666, 139.7639), (27.0946, 142.1918), (24.2867, 153.9806)
t_ans = v.at('日本でいちばん早い初日の出を迎える場所')
t_dist = v.at('南鳥島は、東京から')
t_shape = v.at('島の形は')
t_hist = v.at('1896年')
t_now = v.at('いま南鳥島に')
t_three = v.at('これで、3つの')
t_rest = v.at('では、残りの')
mp = C.SunMap(31.0, 144.8, 56, 960, 470)
jp = C.SunMap(36.2, 136.6, 41, 1180, 560, people=True)


def rewind(t, s):
    """朝の線を東へ巻き戻す。線が触れた島に時刻が出る。"""
    ks = [(0, 410.7), (v.at('東京から南へ'), 410.7), (v.at('6時42分') + 0.3, 402.4), (v.at('小笠原諸島'), 402.4), (v.at('6時20分') + 0.3, 380.5), (v.at('父島から東へ'), 380.5), (t_ans - 0.4, 328.5), (1e9, 328.5)]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            m = C.lerp(x, y, C.ease((t - a) / (b - a)))
    im = mp.frame(m)
    d = C.draw(im)
    for p, n, r, tt, side in ((TOKYO, '東京', '6:50', v.at('東京から南へ'), 'l'), (AOGA, '青ヶ島', '6:42', v.at('伊豆諸島の青ヶ島'), 'l'), (CHICHI, '父島', '6:20', v.at('小笠原諸島の父島'), 'l')):
        x, y = mp.xy(*p)
        lit = t >= {'東京': tt, '青ヶ島': v.at('6時42分'), '父島': v.at('6時20分')}[n]
        C.pin(d, float(x), float(y), n, r if lit else '', side, C.ramp(t, tt), C.SUN if lit else C.WHITE)
    x, y = (float(q) for q in mp.xy(*MINAMI))
    a = C.ramp(t, v.at('小さな島があります'))
    r = 46 + 60 * (1 - a)
    d.ellipse((x - r, y - r, x + r, y + r), outline=C.rgba(C.WHITE, a), width=6)
    C.text(d, (x, y - 84), '？', 110, kind='black', anchor='mm', a=a, stroke=6)
    C.text(d, (80, 150), C.hm(m), 170, kind='black', stroke=6)
    a = C.ramp(t, v.at('南東にある島ほど'))
    C.text(d, (84, 400), '南東の島ほど早い', 80, C.SUN, 'serif', a=a * (1 - C.ramp(t, v.at('伊豆諸島') - 0.45)), stroke=6)
    return im


def answer(t, s):
    """答え。名前を言うまで写真だけを見せて待つ。"""
    im = C.photo('minami', s / (t_dist - t_ans), z=0.08, fx=0.6)
    C.shade(im, (0, 0, 1240, 900), 0.66 * C.ramp(t, v.at('、南鳥島です') - 0.3))
    d = C.draw(im)
    a = C.ramp(t, v.at('、南鳥島です'), 0.15)
    C.text(d, (100, 130), '南鳥島', 150, kind='serif', a=a, stroke=6)
    C.bigtime(d, 92, 290, 327, 250, a=C.ramp(t, v.at('5時27分'), 0.15), anchor='la', stroke=7)
    a = C.ramp(t, v.at('犬吠埼より、1時間19分'))
    C.text(d, (100, 585), '犬吠埼より', 80, kind='serif', a=a, stroke=6)
    C.text(d, (94, 675), '1時間19分早い', 160, kind='black', a=a, stroke=6)
    return im


def dist(t, s):
    im = mp.frame(329)
    d = C.draw(im)
    x0, y0 = (float(q) for q in mp.xy(*TOKYO))
    x1, y1 = (float(q) for q in mp.xy(*MINAMI))
    u = C.ease((s - 0.4) / 2.6)
    d.line((x0, y0, C.lerp(x0, x1, u), C.lerp(y0, y1, u)), fill=C.WHITE, width=7)
    C.pin(d, x0, y0, '東京', '', 'l', 1, C.WHITE)
    C.pin(d, x1, y1, '南鳥島', '日本のいちばん東', 'u', C.ramp(t, v.at('日本のいちばん東の島')), C.SUN)
    C.text(d, (1880, 170), f'約 {int(1860 * u):,} km', 165, anchor='ra', kind='black', a=C.ramp(s, 0.4), stroke=7)
    return im


def shape(t, s):
    im = C.photo('minami', 0.5 + s / 20, z=0.08, fx=0.6)
    C.shade(im, (0, 0, 1000, 420), 0.6)
    d = C.draw(im)
    C.text(d, (100, 150), 'いちばん高い所でも', 84, kind='serif', a=C.ramp(t, v.at('いちばん高い所でも')), stroke=5)
    C.text(d, (96, 250), '標高 9 m', 190, kind='black', a=C.ramp(t, v.at('標高は9')), stroke=6)
    return im


def person(d, x, y, k, a, c=C.WHITE):
    if a > 0.01:
        d.ellipse((x - 15 * k, y - 58 * k, x + 15 * k, y - 28 * k), fill=C.rgba(c, a))
        d.rounded_rectangle((x - 19 * k, y - 24 * k, x + 19 * k, y + 30 * k), 12 * k, fill=C.rgba(c, a))


def hist(t, s):
    """46 人が移り住み、1933 年に引き揚げる。人の形で数える。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    out = C.ramp(t, v.at('全員が引き揚げ'), 1.2)
    C.text(d, (110, 150), '1933年' if t >= v.at('しかし1933年') else '1896年', 170, kind='black')
    n = 46
    for i in range(n):
        a = C.ramp(t, t_hist + 0.4 + i * 0.05, 0.2)
        x = 180 + (i % 16) * 104
        y = 470 + (i // 16) * 130
        person(d, x + 900 * out * (0.6 + i % 5 / 8), y, 1.1, a * (1 - out))
    a = C.ramp(t, v.at('46人が')) * (1 - C.ramp(t, v.at('しかし1933年')))
    C.text(d, (1810, 250), '46人', 190, C.WHITE, 'black', 'rm', a)
    C.text(d, (1810, 250), '全員が引き揚げ', 88, C.WHITE, 'serif', 'rm', C.ramp(t, v.at('全員が引き揚げ')))
    return im


def now(t, s):
    im = C.backdrop().copy()
    d = C.draw(im)
    C.text(d, (110, 200), 'いま南鳥島にいる人', 84, kind='serif')
    for i in range(25):
        person(d, 190 + (i % 13) * 128, 510 + (i // 13) * 170, 1.45, C.ramp(t, t_now + 0.3 + i * 0.12, 0.2), C.SUN if t >= v.at('日本でいちばん早い初日の出は、およそ') else C.WHITE)
    C.text(d, (1810, 245), '約25人', 180, C.WHITE, 'black', 'rm', C.ramp(t, v.at('およそ25人です')))
    C.text(d, (110, 775), '一般の人は上陸できない', 84, kind='serif', a=C.ramp(t, v.at('一般の人は')))
    return im


def three(t, s):
    return C.places(C.backdrop().copy(), [('本土の平地', '犬吠埼', 406), ('山の上', '富士山頂', 402), ('離島', '南鳥島', 327)],
                    [C.ramp(t, v.at('本土の平地は')), C.ramp(t, v.at('山の上は')), C.ramp(t, v.at('離島は南鳥島'))])


def rest(t, s):
    im = jp.frame(C.lerp(388, 409, C.clamp(s / (v.total - t_rest))))
    C.shade(im, (0, 130, 820, 800), 0.75)
    d = C.draw(im)
    C.text(d, (84, 145), '1億2600万人は', 160, kind='black', stroke=6)
    C.text(d, (90, 355), 'いつ迎える？', 120, C.SUN, 'serif', a=C.ramp(t, v.at('いつ初日の出')))
    C.text(d, (90, 590), 'あなたの街は', 88, kind='serif', a=C.ramp(t, v.at('あなたの街の')))
    C.text(d, (90, 700), '何番目？', 88, kind='serif', a=C.ramp(t, v.at('あなたの街の')))
    return im


PH = C.photo_credit('minami') + '、1987年'
MAP = f'{C.CREDIT_NAO}  |  {C.CREDIT_CALC}  |  {C.CREDIT_COAST}'
GOV = '出典: 国土交通省「南鳥島の概要」、気象庁 南鳥島気象観測所「南鳥島の位置」「よくある質問」'
C.chapter(3, '離島まで入れると、どこまで早くなる？', [
    (0, rewind, MAP), (t_ans, answer, f'{C.CREDIT_NAO}  |  {PH}'), (t_dist, dist, f'{GOV}  |  {C.CREDIT_COAST}'), (t_shape, shape, f'{GOV}  |  {PH}'),
    (t_hist, hist, GOV), (t_now, now, GOV), (t_three, three, '時刻: 国立天文台暦計算室（富士山頂は標高 3776 m、ほかは 0 m）'),
    (t_rest, rest, f'{C.CREDIT_CALC}  |  {C.CREDIT_POP}  |  {C.CREDIT_COAST}')], v, lambda t: (3, 3, '答え'))
