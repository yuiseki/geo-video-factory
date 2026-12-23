"""習慣: 始まりの史料は見つからないこと、1803 年の江戸の本の引用、1885 年の新聞、2027 年の特急「犬吠初日の出」。

  python3 body/ch08/render.py            body/ch08/candidates/ch08.mp4 を書き出す
  python3 body/ch08/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch08.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(8)
t_no = v.at('初日の出を拝む習慣')
t_edo = v.at('ただ、江戸時代には')
t_quote = v.at('「深川洲崎にて')
t_rail = v.at('明治になると')
t_trains = v.at('鉄道会社は')
t_jr = v.at('2027年の元日に')
t_wait = v.at('犬吠埼の初日の出まで')
mp = C.SunMap(35.62, 140.05, 760, 960, 470)
TAKAO, CHOSHI, INUB = (35.6420, 139.2822), (35.7294, 140.8278), (35.7076, 140.8689)


def why(t, s):
    im = C.photo('hatsuhi', 0.4 + s / 14)
    C.shade(im, (0, 120, W, 440), 0.6)
    d = C.draw(im)
    C.text(d, (W / 2, 290), 'なぜ人は初日の出を見に行く？', 92, kind='serif', anchor='mm', stroke=5)
    return im


def unknown(t, s):
    im = C.photo('hatsuhi', 0.8 + s / 40)
    im.paste(C.BG, (0, 0), Image.new('L', (W, H), 165))
    d = C.draw(im)
    C.text(d, (W / 2, 380), '初日の出を拝む習慣の始まり', 78, kind='serif', anchor='mm')
    C.text(d, (W / 2, 560), 'はっきり示す史料は見つからず', 104, C.WHITE, 'serif', 'mm', C.ramp(t, v.at('はっきり示す史料')))
    return im


def edo(t, s):
    """1803 年の本の引用。原文は枠と「」で地の文と分け、本の名を添える。海は模式図。"""
    im = C.sea(C.lerp(-6.4, -2.0, C.ease(s / (t_rail - t_edo))), sx=0.80, r=110, hz=0.70)
    d = C.draw(im)
    C.text(d, (110, 170), '江戸の人も初日の出を待っていた', 72, kind='serif', stroke=5, a=C.ramp(t, t_edo))
    C.text(d, (110, 280), '1803年『増補江戸年中行事』', 60, C.CLOCK, 'serif', stroke=5, a=C.ramp(t, v.at('1803年')))
    a = C.ramp(t, t_quote)
    C.panel(d, (110, 390, 1810, 640), a, line=C.SOFT, op=0.9)
    C.text(d, (160, 460), '「深川洲崎にて日の出を拝する人、', 76, kind='serif', anchor='lm', a=a)
    C.text(d, (236, 565), '明七ツ時頃より群集す。」', 76, kind='serif', anchor='lm', a=a)
    C.text(d, (110, 700), '深川洲崎 = いまの東京都江東区', 54, kind='serif', stroke=5, a=C.ramp(t, v.at('いまの東京都江東区')))
    return im


def rail(t, s):
    """新橋、川崎、横浜の 3 駅の線。ふだん通り過ぎる川崎に、三が日だけ停まる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    a = C.ramp(t, v.at('1885年'))
    C.text(d, (110, 200), '1885年の新聞', 90, kind='serif', a=a)
    C.text(d, (900, 190), '「初詣」', 110, C.WHITE, 'serif', a=C.ramp(t, v.at('初詣という言葉')))
    C.text(d, (110, 210), '鉄道が元日を変えた', 90, kind='serif', a=1 - a)
    y = 600
    xs = {'新橋': 300, '川崎': 1130, '横浜': 1620}
    b = C.ramp(s, 0.2, 1.2)
    d.line((300, y, C.lerp(300, 1620, b), y), fill=C.rgba(C.SOFT, b), width=14)
    for n, x in xs.items():
        k = C.ramp(t, v.at('川崎駅') if n == '川崎' else t_rail + 0.3)
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=C.rgba(C.BG, k), outline=C.rgba(C.WHITE, k), width=9)
        C.text(d, (x, y + 90), n, 64, kind='serif', anchor='mm', a=k)
    tt = v.at('新橋と横浜')
    stop = v.at('川崎駅')
    x = C.lerp(300, 1130, C.ease((t - tt - 0.5) / (stop - tt)))
    if t > tt - 0.2:
        d.rounded_rectangle((x - 120, y - 130, x + 120, y - 44), 16, fill=C.CLOCK)
        for q in range(4):
            d.rounded_rectangle((x - 98 + q * 52, y - 114, x - 62 + q * 52, y - 80), 5, fill=C.BG)
        C.text(d, (x, y - 172), '急行', 46, C.CLOCK, anchor='mm')
    C.text(d, (1130, 810), '三が日だけ停まる', 70, kind='serif', anchor='mm', a=C.ramp(t, v.at('停まるという')))
    return im


def trains(t, s):
    im = C.photo('hatsuhi2', s / 9)
    C.shade(im, (0, 120, W, 520), 0.62)
    d = C.draw(im)
    C.text(d, (110, 220), '初詣のための臨時列車', 80, kind='serif', stroke=5)
    C.text(d, (110, 350), '初日の出のための列車も走る', 80, kind='serif', a=C.ramp(t, v.at('初日の出のための列車')), stroke=5)
    return im


def jr(t, s):
    """夜の関東を、高尾から銚子へ。線路の形ではなく、駅と駅を結ぶ線。"""
    im = mp.frame(200)
    d = C.draw(im)
    x0, y0 = (float(q) for q in mp.xy(*TAKAO))
    x1, y1 = (float(q) for q in mp.xy(*CHOSHI))
    a0, a1 = v.at('午前1時30分に'), v.at('午前4時8分')
    u = C.ease((t - a0) / (a1 - a0 + 0.6))
    d.line((x0, y0, x1, y1), fill=C.rgba(C.MUTED, C.ramp(t, v.at('東京の高尾駅'))), width=6)
    d.line((x0, y0, C.lerp(x0, x1, u), C.lerp(y0, y1, u)), fill=C.rgba(C.CLOCK), width=12)
    C.pin(d, x0, y0, '高尾駅', '1:30', 'd', C.ramp(t, v.at('東京の高尾駅')), C.CLOCK, 46, 13)
    C.pin(d, x1, y1, '銚子駅', '4:08', 'd', C.ramp(t, v.at('千葉県の銚子駅')), C.CLOCK, 46, 13)
    m = C.lerp(90, 248, u)
    C.text(d, (110, 170), '特急「犬吠初日の出」', 72, kind='serif', a=C.ramp(t, v.at('特急、犬吠')), stroke=6)
    C.text(d, (1810, 170), C.hm(m), 150, C.CLOCK, 'black', 'ra', C.ramp(t, a0), 6)
    return im


def wait(t, s):
    im = C.sea(C.lerp(-6.4, -2.6, C.ease(s / 8)), sx=0.68, r=130, hz=0.66)
    d = C.draw(im)
    C.text(d, (110, 220), '銚子駅 4:08', 72, C.CLOCK, 'black', stroke=5)
    C.text(d, (110, 330), '犬吠埼の初日の出 6:46', 72, C.SUN_SOFT, 'black', stroke=5)
    C.text(d, (110, 480), '残り 2時間38分', 120, kind='serif', a=C.ramp(t, v.at('残りは2時間')), stroke=5)
    return im


EDO = '引用: 『増補江戸年中行事』享和3年版（三田村鳶魚『江戸年中行事』春陽堂、1927年、173頁。国立国会図書館デジタルコレクション）'
JR = '出典: JR東日本「お正月の風物詩『初詣』誕生と鉄道会社のかかわり」'
JT = '出典: JR東日本「【2027】特急『犬吠初日の出』で行く！」'
C.chapter(8, '初日の出を見る習慣は、いつから？', [
    (0, why, C.photo_credit('hatsuhi')), (t_no, unknown, C.photo_credit('hatsuhi')), (t_edo, edo, f'{EDO}  |  海は模式図'), (t_rail, rail, f'{JR}（平山昇『鉄道が変えた社寺参詣』から）  |  駅の間隔は実際の距離の比'), (t_trains, trains, f'{JR}  |  {C.photo_credit("hatsuhi2")}'),
    (t_jr, jr, f'{JT}  |  駅と駅を直線で結んだ図  |  {C.CREDIT_COAST}'), (t_wait, wait, f'{JT}  |  {C.CREDIT_NAO}  |  海は模式図')], v)
