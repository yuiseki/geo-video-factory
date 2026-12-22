"""冒頭の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

答えの場所の名前は出さない。「もっと西の海岸」は名前も位置も伏せる。
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import W, H  # noqa: E402

v = C.Voice(HERE / 'out')
t_ihen = v.at('元日の日本に')
t_nosa = v.at('本土のいちばん東')
t_race = v.at('もっと西の海岸に')
t_pop = v.at('この動画では')
t_half = v.at('日本人の半分')
t_end = v.at('初日の出を迎える時刻')
east = C.SunMap(41.2, 143.0, 92, 980, 560)
japan = C.SunMap(36.2, 136.6, 41, 1180, 560, people=True)


def dawn(t, s):
    """水平線から日が昇る。題の問いを大きく出す。"""
    im = C.sea(C.lerp(-1.9, 0.9, C.ease(t / (t_ihen + 0.8))), sx=0.5, r=150, hz=0.68)
    d = C.draw(im)
    a = C.ramp(t, 0.25, 0.4)
    C.text(d, (W / 2, 210), C.QUESTION[:9], 118, kind='serif', anchor='mm', a=a)
    C.text(d, (W / 2, 350), C.QUESTION[9:], 118, kind='serif', anchor='mm', a=a)
    return im


def ihen(t, s):
    im = C.sea(0.9, sx=0.5, r=150, hz=0.68)
    im.paste(C.BG, (0, 0), Image.new('L', (W, H), int(150 * C.ramp(s, 0, 0.3))))
    d = C.draw(im)
    C.text(d, (W / 2, 330), '元日の日本に', 104, kind='serif', anchor='mm')
    a = C.ramp(t, v.at('異変が起きます'), 0.12)
    z = 1 + 0.35 * (1 - C.ramp(t, v.at('異変が起きます'), 0.18))
    C.text(d, (W / 2, 560), '異変', 270 * z, C.SUN, 'serif', 'mm', a)
    return im


def nosappu(t, s):
    """本土の東の端に印。日の出の線は、そこより先に、下 (南) の陸へ近づく。"""
    im = east.frame(C.lerp(388, 404.2, C.ease(s / (t_race - t_nosa))))
    d = C.draw(im)
    x, y = east.xy(43.3853, 145.8167)
    C.pin(d, float(x), float(y), '納沙布岬', '本土のいちばん東', 'l', C.ramp(s, 0.5), C.WHITE, 40)
    a = C.ramp(t, v.at('最初の朝は来ない'))
    C.text(d, (90, 480), '最初の朝は', 76, kind='serif', a=a, stroke=6)
    C.text(d, (90, 580), 'ここに来ない', 76, C.SUN, 'serif', a=a, stroke=6)
    return im


def race(t, s):
    """同じ時計で、2 つの海を並べる。西の海岸に先に日が昇り、3 分後に納沙布岬に昇る。"""
    m = C.lerp(405.2, 409.35, C.clamp(s / (t_pop - t_race - 0.6)))
    w = W // 2
    up = lambda r: C.lerp(-2.3, 0.75, C.clamp((m - r) / 1.6 + 0.35))
    im = Image.new('RGB', (W, H), C.BG)
    im.paste(C.sea(up(406.1), w, H, r=120, hz=0.66), (0, 0))
    im.paste(C.sea(up(409.17), w, H, r=120, hz=0.66), (w, 0))
    d = C.draw(im)
    d.rectangle((w - 3, 0, w + 3, H), fill=C.WHITE)
    for x, n in ((w / 2, 'もっと西の海岸'), (w * 1.5, '納沙布岬')):
        C.text(d, (x, 225), n, 68, kind='serif', anchor='mm')
    C.panel(d, (w - 190, 300, w + 190, 430), fill=C.BG, op=1, line=C.WHITE)
    C.text(d, (w, 365), C.hm(m), 96, kind='black', anchor='mm')
    if m >= 406.1:
        C.text(d, (w / 2, 400), '日の出', 84, C.SUN_SOFT, 'black', 'mm', C.ramp(m, 406.1, 0.25))
    if m >= 409.17:
        C.text(d, (w * 1.5, 400), '3分遅れ', 84, C.SUN_SOFT, 'black', 'mm', C.ramp(m, 409.17, 0.12))
    return im


def people(t, s):
    m = C.lerp(385, 452, C.ease(s / (v.total - t_pop)))
    im = japan.frame(m)
    C.shade(im, (0, 140, 760, 860), 0.8)
    d = C.draw(im)
    C.text(d, (90, 170), C.hm(m), 150, kind='black')
    C.text(d, (90, 420), 'いちばん早い場所は？', 62, kind='serif', a=C.ramp(t, v.at('いちばん早い場所と')))
    a = C.ramp(t, t_half)
    C.text(d, (90, 540), '日本人の半分が', 62, kind='serif', a=a)
    C.text(d, (90, 624), '迎えるのは何時何分？', 62, kind='serif', a=a)
    a = C.ramp(t, t_end)
    C.text(d, (90, 760), C.SERIES, 66, C.SUN, 'serif', a=a)
    return im


SEA = '海と太陽は時刻に合わせた模式図'
CALC = f'{C.CREDIT_NAO}  |  {C.CREDIT_CALC}'
if __name__ == '__main__':
    C.run(HERE, 'opening', None, [
        (0, dawn, SEA), (t_ihen, ihen, SEA), (t_nosa, nosappu, f'{C.CREDIT_CALC}  |  {C.CREDIT_COAST}'),
        (t_race, race, f'{C.CREDIT_NAO}  |  {SEA}'),
        (t_pop, people, f'{C.CREDIT_CALC}  |  {C.CREDIT_POP}  |  {C.CREDIT_COAST}')], v)
