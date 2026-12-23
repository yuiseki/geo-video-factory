"""冒頭の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

答えの場所の名前は出さない。「もっと西の海岸」は名前を伏せる。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import W, H  # noqa: E402

v = C.Voice(HERE / 'out')
t_race = v.at('もっと西の海岸に')
t_ihen = v.at('元日の日本に')
t_ask = v.at('では、日本で')
NOSAPPU, WEST = 409.17, 406.1  # 日の出 (午前 0 時からの分)。国立天文台の 6 時 49 分と 6 時 46 分
east = C.SunMap(41.2, 143.0, 92, 1130, 560)
# 最初の画を暗く見せない。まだ夜の陸を、本編の地図より明るくする
lift = np.array((64, 60, 62)) * (1 - np.clip(np.arange(-1000, 1001) / 24.0, 0, 1))[:, None]
east.lut_land = np.clip(east.lut_land + lift, 0, 255).astype('u1')
japan = C.SunMap(36.2, 136.6, 41, 1330, 560, people=True)


def nosappu(t, s):
    """最初の 1 コマから、納沙布岬の印と、海を渡ってくる日の出の線がある。線は岬より先に、もっと西の陸へ近づく。"""
    m = C.lerp(394, 405.6, C.clamp(t / t_race))
    im = east.frame(m)
    C.shade(im, (0, 40, 800, 860), 0.75)
    d = C.draw(im)
    x, y = east.xy(43.3853, 145.8167)
    C.pin(d, float(x), float(y), '本土のいちばん東', '納沙布岬', 'd', 1, C.WHITE, 56, 13)  # 札は海の側に置き、根室半島を隠さない
    lx, ly = east.line(m, np.array([39.4]))[0]
    d.line((lx + 6, ly, lx + 60, ly), fill=C.BG, width=5)
    C.text(d, (lx + 72, ly), '日の出の線', 60, C.BG, anchor='lm')
    a = C.ramp(t, v.at('日本でいちばん早い'))
    for i, (s_, c) in enumerate((('日本でいちばん早い', C.WHITE), ('初日の出は', C.WHITE), ('納沙布岬に来ない', C.SUN_SOFT))):
        C.text(d, (80, 90 + 105 * i), s_, 80, c, 'serif', a=a, stroke=5)
    a = C.ramp(t, 3.9)
    C.text(d, (80, 480), 'もっと西の海岸が', 80, kind='serif', a=a, stroke=5)
    C.text(d, (80, 580), '3分早い', 200, C.SUN_SOFT, 'black', a=a, stroke=5)
    return im


def race(t, s):
    """同じ時計で、2 つの海を並べる。西の海岸に先に日が昇り、3 分後に納沙布岬に昇る。「異変」は、昇り終えた画に重ねる。"""
    m = C.lerp(405.4, 409.35, C.clamp(s / (t_ihen - t_race - 0.5)))
    w = W // 2
    up = lambda r: C.lerp(-2.3, 0.75, C.clamp((m - r) / 1.6 + 0.35))
    im = Image.new('RGB', (W, H), C.BG)
    im.paste(C.sea(up(WEST), w, H, r=120, hz=0.66), (0, 0))
    im.paste(C.sea(up(NOSAPPU), w, H, r=120, hz=0.66), (w, 0))
    d = C.draw(im)
    d.rectangle((w - 3, 0, w + 3, H), fill=C.WHITE)
    for x, n in ((w / 2, 'もっと西の海岸'), (w * 1.5, '納沙布岬')):
        C.text(d, (x, 285), n, 84, kind='serif', anchor='mm')
    C.panel(d, (w - 260, 40, w + 260, 225), fill=C.BG, op=1, line=C.WHITE)
    C.text(d, (w, 130), C.hm(m), 170, kind='black', anchor='mm')
    if m >= WEST:
        C.text(d, (w / 2, 415), '3分早い' if m >= NOSAPPU else '日の出', 160, C.WHITE, 'black', 'mm', C.ramp(m, WEST, 0.25), stroke=5)
    if m >= NOSAPPU:
        C.text(d, (w * 1.5, 415), '日の出', 130, C.WHITE, 'black', 'mm', C.ramp(m, NOSAPPU, 0.12), stroke=5)
    a = C.ramp(t, t_ihen, 0.2)
    if a > 0.01:
        C.panel(d, (w - 520, 755, w + 520, 905), a, C.BG, C.SUN, op=0.94)
        C.text(d, (w, 828), '元日の日本に起きる異変', 88, kind='serif', anchor='mm', a=a)
    return im


def ask(t, s):
    """日の出の線が日本を渡り、日の出を迎えた人の点が朱に変わる。問いは出したまま動かさない。"""
    m = C.lerp(385, 452, C.ease(s / (v.total - t_ask)))
    im = japan.frame(m)
    C.shade(im, (0, 120, 900, 800), 0.85)
    d = C.draw(im)
    n = C.QUESTION.index('初日の出')
    C.text(d, (80, 140), C.QUESTION[:n], 96, kind='serif', stroke=5)
    C.text(d, (80, 270), C.QUESTION[n:], 96, kind='serif', stroke=5)
    C.text(d, (80, 480), C.hm(m), 230, kind='black', stroke=5)
    return im


if __name__ == '__main__':
    C.run(HERE, 'opening', None, [
        (0, nosappu, f'{C.CREDIT_NAO}  |  {C.CREDIT_CALC}  |  {C.CREDIT_COAST}'),
        (t_race, race, f'{C.CREDIT_NAO}  |  海と太陽は時刻に合わせた模式図'),
        (t_ask, ask, f'{C.CREDIT_CALC}  |  {C.CREDIT_POP}  |  {C.CREDIT_COAST}')], v)
