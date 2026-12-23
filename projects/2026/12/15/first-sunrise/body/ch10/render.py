"""まとめ: 3 つの答え、早さを決める 2 つの向き、自分の街の調べ方、登録とコメントのお願い。

  python3 body/ch10/render.py            body/ch10/candidates/ch10.mp4 を書き出す
  python3 body/ch10/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch10.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(10)
t_law = v.at('初日の出の早さは')
t_your = v.at('あなたの街の初日の出の時刻は')
t_ask = v.at('この動画が面白かった')
t_bye = v.at('地理異変探索室でした')
mp = C.SunMap(36.2, 136.6, 41, 1180, 560, people=True)


def three(t, s):
    k = [v.at('本土の平地は'), v.at('山の上は'), v.at('離島は')]
    return C.places(C.backdrop().copy(), [('本土の平地', '犬吠埼', 406), ('山の上', '富士山頂', 402), ('離島', '南鳥島', 327)], [C.ramp(t, x) for x in k])


def law(t, s):
    """地図に、早くなる向きを 2 本の矢で示す。高さは縦の矢。"""
    im = mp.frame(C.lerp(400, 424, C.clamp(s / (t_your - t_law))))
    C.shade(im, (0, 130, 760, 860), 0.8)
    d = C.draw(im)
    C.text(d, (100, 190), '東にあるだけでは', 84, kind='serif', a=C.ramp(t, t_law))
    C.text(d, (100, 300), '決まらない', 84, kind='serif', a=C.ramp(t, v.at('決まりません')))
    C.text(d, (100, 480), '南ほど早い', 120, C.SUN, 'serif', a=C.ramp(t, v.at('南にあるほど早く')))
    C.text(d, (100, 640), '高いほど早い', 120, C.SUN, 'serif', a=C.ramp(t, v.at('高いほど早い')))
    return im


def your(t, s):
    im = C.photo('hatsuhi2', s / 14)
    C.shade(im, (0, 120, 1500, 800), 0.68)
    d = C.draw(im)
    C.text(d, (100, 180), 'あなたの街の時刻は', 88, kind='serif', stroke=5)
    a = C.ramp(t, v.at('国立天文台のホーム'))
    C.text(d, (100, 320), '国立天文台', 110, kind='serif', a=a, stroke=5)
    C.text(d, (100, 460), '「各地のこよみ」', 110, C.WHITE, 'serif', a=C.ramp(t, v.at('各地のこよみ')), stroke=5)
    C.text(d, (100, 690), '東に山や建物があれば遅くなる', 88, kind='serif', a=C.ramp(t, v.at('東に山や建物')), stroke=5)
    return im


def ask(t, s):
    im = C.photo('hatsuhi2', 1)
    im.paste(C.BG, (0, 0), Image.new('L', (W, H), 150))
    d = C.draw(im)
    for y, h, b, k in ((140, 'チャンネル登録と高評価', 'お願いします', v.at('チャンネル登録')), (395, 'あなたの街の時刻と異変', 'コメントで教えてください', v.at('あなたの街の初日の出の時刻と')), (650, '次に調べてほしい地理の謎', 'コメント欄で待っています', v.at('次に調べて'))):
        a = C.ramp(t, k)
        C.panel(d, (260, y, 1660, y + 235), a, op=0.9)
        C.text(d, (320, y + 75), h, 92, kind='serif', anchor='lm', a=a)
        C.text(d, (320, y + 175), b, 64, C.SOFT, anchor='lm', a=a)
    return im


def bye(t, s):
    im = C.sea(C.lerp(-1.2, 1.5, C.ease(s / max(4, v.total - t_bye))), r=150, hz=0.68)
    d = C.draw(im)
    C.text(d, (W / 2, 220), C.SERIES, 110, kind='serif', anchor='mm', stroke=5)
    return im


C.chapter(10, 'あなたの街の初日の出は、何時何分？', [
    (0, three, '時刻: 国立天文台暦計算室（富士山頂は標高 3776 m、ほかは 0 m）'), (t_law, law, f'{C.CREDIT_CALC}  |  {C.CREDIT_POP}  |  {C.CREDIT_COAST}'),
    (t_your, your, C.photo_credit('hatsuhi2')), (t_ask, ask, C.photo_credit('hatsuhi2')), (t_bye, bye, '海と太陽は模式図')], v)
