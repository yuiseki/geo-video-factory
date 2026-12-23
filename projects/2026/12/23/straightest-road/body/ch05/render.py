"""国道12号はなぜまっすぐか: 1886 年の上川道路。報告書は「なるべく直線の道にする」。工事を担ったのは樺戸集治監の囚人たち。

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch05.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(5)
D = C.DATA()
t_year = v.at('1886年')
t_88 = v.at('いまの三笠市')
t_taka = v.at('測量を担当した')
t_quote = v.at('重要な道なので')
t_aim = v.at('国道12号の直線は、偶然')
t_flat = v.at('石狩川に沿った')
t_elev = v.at('まっすぐな区間の標高')
t_shu = v.at('工事を担ったのは')
t_may = v.at('原野を切り開く')
t_era = v.at('この時代')
t_kita = v.at('続く北見道路')
t_mon = v.at('砂川市の神社')
t_29 = v.at('29キロの直線の大部分は')
t_next = v.at('では、十勝の')

R12F = [(la, lo) for lo, la in D['r12full']]
i0 = min(range(len(R12F)), key=lambda i: abs(R12F[i][0] - 43.245) + (0 if R12F[i][1] > 141.7 else 9))
KAMI = R12F[i0:]            # いまの三笠市のあたりから旭川まで
ROUTE = C.fit(141.0, 42.95, 142.75, 43.9, (640, 150, 1840, 960))
SOR = C.fit(141.5, 43.27, 142.3, 43.585, (760, 150, 1840, 960))
HK = C.fit(139.6, 41.5, 145.9, 45.5, (500, 150, 1860, 960))
TSUKI = (43.3367, 141.6692)   # 月形町 (樺戸集治監があった町)
SUNA = (43.4948, 141.9035)    # 砂川市
ASAHI, ABASHIRI = (43.7707, 142.3650), (44.0206, 144.2734)


def base(c, dim=1.0):
    return C.over(C.shot('hokkaido', c, dim), 'sorachi', c, C.clamp((c[2] - 700) / 700) * dim)


def kamikawa(t, s):
    """上川道路。いまの三笠市から旭川市まで。"""
    c = C.zoom(ROUTE, 1 + 0.03 * C.clamp(s / 12))
    im = base(c)
    C.stroke(im, [C.pt(c, p) for p in R12F], C.mix(C.BG, C.R12, 0.45), 5, 1, 3)
    f = C.clamp((s - 0.4) / 3.5)
    pts = [C.pt(c, p) for p in KAMI]
    C.stroke(im, C.cut(pts, C.ease(f)), C.R12, 10)
    d = C.draw(im)
    C.plate(d, *pts[0], '三笠市', 56, side='l', a=C.ramp(t, t_88 - 0.2))
    C.plate(d, *pts[-1], '旭川市', 56, side='r', a=C.ramp(t, t_88 + 0.8))
    C.text(d, (110, 215), '国道12号のもとになった道', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 340), '上川道路', 110, C.R12, 'black', 'ls', stroke=8)
    g = C.ramp(t, t_year - 0.2)
    C.num(d, 110, 530, '1886', '年', 170, C.WHITE, g)
    C.text(d, (110, 615), '明治19年', 56, C.WHITE, 'black', 'ls', C.ramp(t, t_year + 1.0), 6)
    g = C.ramp(t, t_88 + 1.4)
    C.num(d, 110, 830, 'およそ88', 'km', 160, C.R12, g)
    return im


def report(t, s):
    """報告書の趣旨: なるべく直線の道にする。"""
    c = C.move(ROUTE, SOR, s / 2.0)
    im = base(c, 0.55)
    C.stroke(im, [C.pt(c, p) for p in KAMI], C.mix(C.BG, C.R12, 0.6), 6, 1, 0)
    if t >= t_aim - 0.2:
        C.chord(im, c, 'r12', C.R12, 14, C.clamp((t - t_aim) / 1.6))
    d = C.draw(im)
    C.text(d, (110, 300), '測量を担当した 高畑利宜の報告', 56, C.WHITE, 'black', 'ls', stroke=6)
    if t >= t_quote - 0.3:
        g = C.ramp(t, t_quote - 0.3)
        C.panel(d, (100, 380, 1180, 700), g, line=C.R12, w=5)
        n1 = int(len('重要な道なので、') * C.clamp((t - t_quote) / 0.9) + 0.5)
        n2 = int(len('なるべく直線の道にする') * C.clamp((t - t_quote - 1.1) / 1.4) + 0.5)
        C.text(d, (150, 500), '重要な道なので、'[:n1], 72, C.WHITE, 'serif', 'ls', g)
        C.text(d, (150, 630), 'なるべく直線の道にする'[:n2], 88, C.R12, 'serif', 'ls', g)
        C.text(d, (110, 725), '報告書の趣旨（言い換え）', 56, C.WHITE, a=g)
    C.text(d, (110, 895), '直線は最初から目指したもの', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('最初から目指した') - 0.2), 7)
    return im


def flat(t, s):
    """石狩川に沿った平野。標高は 20〜43 m。"""
    c = C.zoom(C.fit(141.5, 43.27, 142.3, 43.585, (900, 130, 1840, 540)), 1 + 0.03 * C.clamp(s / 9))   # 下半分は断面図。道の線を数字の裏に通さない
    im = C.shot('sorachi', c)
    C.chord(im, c, 'r12', C.R12, 12)
    C.shade(im, (0, 540, W, 1100), 1.0, 110)
    d = C.draw(im)
    C.text(d, (110, 300), '石狩川に沿った平野', 64, C.WHITE, 'black', 'ls', stroke=6)
    if t >= t_elev - 0.3:
        f = C.clamp((t - t_elev) / 3.0)
        box = (140, 610, 1170, 785)
        x, y, q = C.profile(im, box, D['profile']['r12'], C.R12, C.ease(f), 130)
        C.marker(im, x, y, C.WHITE, 9)
        d = C.draw(im)
        C.text(d, (140, 585), '国道12号の直線 29kmの標高', 56, C.WHITE, 'black', 'ls')
        C.text(d, (140, 846), '美唄市 光珠内', 56, C.WHITE, anchor='ls')
        C.text(d, (1170, 846), '滝川市', 56, C.WHITE, anchor='rs')
        C.text(d, (140, 912), '縦を大きく引きのばした模式図', 56, C.WHITE, anchor='ls')
        C.num(d, 1230, 740, '20〜43', 'm', 160, C.R12, C.ramp(t, v.at('20メートルから') - 0.2))
        C.text(d, (1240, 840), 'ほとんど平ら', 64, C.WHITE, 'black', 'ls', C.ramp(t, v.at('間に収まります') - 0.3))
    return im


def convicts(t, s):
    """工事を担ったのは、樺戸集治監の囚人たち。5 月に着工、8 月に開通。"""
    c = C.zoom(ROUTE, 1.25 + 0.04 * C.clamp(s / 10))
    im = base(c, 0.8)
    pts = [C.pt(c, p) for p in KAMI]
    C.stroke(im, pts, C.mix(C.BG, C.R12, 0.5), 6, 1, 0)
    if t >= t_may:
        C.stroke(im, C.cut(pts, C.ease((t - t_may) / 4.2)), C.R12, 10)
    x, y = C.pt(c, TSUKI)
    C.marker(im, x, y, C.WHITE, 12)
    d = C.draw(im)
    C.plate(d, x, y, '樺戸集治監（月形町）', 56, side='l')
    C.text(d, (110, 330), '工事を担ったのは', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 440), '樺戸と空知の集治監の囚人たち', 76, C.WHITE, 'black', 'ls', C.ramp(t, v.at('樺戸と空知の') - 0.2), 7)
    if t >= t_may:
        C.text(d, (110, 640), '5月 着工', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('5月に着工') - 0.2), 7)
        C.text(d, (110, 760), '8月 開通', 84, C.R12, 'black', 'ls', C.ramp(t, v.at('8月に開通') - 0.2), 7)
        C.text(d, (110, 850), '原野を切り開く仮の道', 56, C.SOFT, 'black', 'ls', stroke=5)
    return im


def era(t, s):
    """この時代の北海道の道。北見道路では 200 人を超える人が亡くなったとされる。"""
    c = C.zoom(HK, 1 + 0.04 * C.clamp(s / 11))
    im = C.shot('hokkaido', c, 0.75)
    C.stroke(im, [C.pt(c, p) for p in KAMI], C.R12, 7, 1, 0)
    a, b = C.pt(c, ASAHI), C.pt(c, ABASHIRI)
    if t >= t_kita - 0.2:
        f = C.ease((t - t_kita) / 2.2)
        C.Pen().dash(a, (C.lerp(a[0], b[0], f), C.lerp(a[1], b[1], f)), 6).put(im, C.WHITE)
        C.marker(im, *a, C.WHITE, 9)
        C.marker(im, *b, C.WHITE, 9, C.ramp(f, 0.9, 0.1))
        d = C.draw(im)
        C.plate(d, *a, '旭川', 56, side='l')
        C.plate(d, *b, '網走', 56, side='r', a=C.ramp(f, 0.9, 0.1))
    d = C.draw(im)
    C.text(d, (110, 330), '明治の北海道の新しい道', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 440), '多くが囚人の労働', 76, C.WHITE, 'black', 'ls', C.ramp(t, v.at('囚人の労働で') - 0.3), 7)
    if t >= t_kita - 0.2:
        C.text(d, (110, 570), '北見道路の工事', 56, C.WHITE, 'black', 'ls', stroke=6)
        g = C.ramp(t, v.at('200人を超える') - 0.2, 0.6)
        C.text(d, (110, 650), '亡くなった人', 56, C.WHITE, 'black', 'ls', g, 6)
        C.num(d, 110, 795, '200', '人', 160, C.WHITE, g)
        C.text(d, (110, 885), 'を超えるとされる', 72, C.WHITE, 'black', 'ls', g, 7)
        C.text(d, (1830, 815), '破線は旭川と網走を結んだだけで、', 56, C.WHITE, anchor='rs', stroke=6)
        C.text(d, (1830, 890), '道の形ではない', 56, C.WHITE, anchor='rs', stroke=6)
    return im


def monument(t, s):
    """砂川市の碑。29 km の直線は、その道の上にある。"""
    c = C.zoom(SOR, 1 + 0.05 * C.clamp(s / 9))
    im = C.shot('sorachi', c, 0.9)
    C.stroke(im, [C.pt(c, p) for p in KAMI], C.mix(C.BG, C.R12, 0.5), 6, 1, 0)
    if t >= t_29 - 0.2:
        C.chord(im, c, 'r12', C.R12, 14, C.clamp((t - t_29) / 2.2))
    x, y = C.pt(c, SUNA)
    C.Pen().ring(x, y, 26, 6).put(im, C.WHITE)
    d = C.draw(im)
    C.plate(d, x + 14, y, '砂川市', 56, side='r')
    C.text(d, (110, 330), '砂川市の神社', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 440), '上川道路 開鑿記念碑', 68, C.WHITE, 'black', 'ls', C.ramp(t, t_mon + 0.6), 7)
    C.text(d, (110, 530), '工事の犠牲者を慰める', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('犠牲者を慰める') - 0.2), 6)
    if t >= t_29 - 0.2:
        C.num(d, 110, 790, C.count((t - t_29) / 2.2, 29.4), 'km', 170, C.R12)
        C.text(d, (110, 880), '直線の大部分は、その道の上', 80, C.WHITE, 'black', 'ls', stroke=6)
    return im


TOK = C.fit(142.95, 43.02, 143.75, 43.335, (700, 150, 1840, 960))


def nxt(t, s):
    """では、十勝のまっすぐな道は。"""
    c = C.move(C.fit(141.3, 42.85, 144.0, 43.8, (700, 150, 1840, 960)), TOK, s / 2.2)
    im = C.over(C.shot('hokkaido', c), 'tokachi', c, C.clamp((c[2] - 800) / 500))
    C.road(im, c, 'h5', C.FINE, 10, 27.1 * C.clamp((s - 0.8) / 1.6))
    C.road(im, c, 'h6', C.WHITE, 8, 24.7 * C.clamp((s - 1.2) / 1.6))
    d = C.draw(im)
    C.text(d, (110, 420), '十勝の', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (110, 530), 'まっすぐな道', 72, C.FINE, 'black', 'ls', stroke=7)
    C.text(d, (110, 680 + 6 * math.sin(s * 5)), '誰が引いた？', 96, C.WHITE, 'black', 'ls', C.ramp(t, v.at('誰が引いた') - 0.3), 8)
    return im


SRC = '上川道路: 北海道開発協会「北海道を支えたインフラ事業の150年」、Wikipedia「国道12号」'
C.chapter(5, '国道12号は、なぜまっすぐ？', [
    (0, kamikawa, f'{SRC}  |  {C.MAPC}'), (t_taka, report, f'{SRC}  |  {C.MAPC}'),
    (t_flat, flat, f'標高: 国土地理院 地理院タイル（標高）を 100 m ごとに読んだ値  |  {C.CREDIT_OSM}'),
    (t_shu, convicts, f'{SRC}  |  {C.MAPC}'),
    (t_era, era, f'北海道開発協会「北海道を支えたインフラ事業の150年」、Wikipedia「囚人道路」  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}'),
    (t_mon, monument, f'碑: Wikipedia「国道12号」  |  {C.CREDIT_CALC}  |  {C.MAPC}'),
    (t_next, nxt, f'{C.CREDIT_CALC}  |  {C.MAPC}')], v)
