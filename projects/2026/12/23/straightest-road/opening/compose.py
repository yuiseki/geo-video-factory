"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

画は 3 種だけ: 地図に線が伸びる、大きな数字、2 つを並べて比べる。題の問いは上に出したまま動かさない。
30.7 km の道の食い違いは見せない (本編の 2 章で見せる)。
"""
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.Voice(HERE / 'out')
BOX = (60, 250, W - 60, 900)
t_len = v.at('長さは、30.7')
t_q = v.at('日本一まっすぐ')
t_all = v.at('全国の道と線路')
t_r12 = v.at('地図の線から測ると')
t_same = v.at('公表の29.2キロ')
t_where = v.at('では、30.7キロの道は')
t_toka = v.at('場所は、北海道')
t_field = v.at('畑の中を')
t_cmp = v.at('計算では')
t_swap = v.at('日本一は、入れ替わる')
t_odd = v.at('ところが、空から')
t_ruler = v.at('さらに、物差し')
t_why = v.at('長い直線は、なぜ')
t_end = v.at('本当の日本一と')

HOK = C.fit(139.3, 41.35, 146.0, 45.6, BOX)
MID = C.fit(141.3, 42.85, 144.0, 43.8, (60, 250, 1250, 900))
SOR = C.fit(141.45, 43.26, 142.35, 43.60, (60, 250, 1100, 900))
TOK = C.fit(142.9, 43.02, 143.7, 43.34, (60, 250, 1100, 900))
JP = C.fit(128.6, 30.6, 146.4, 45.7, (60, 240, 1100, 910))
PH = C.fit(143.14, 43.03, 143.44, 43.32, (60, 250, 1100, 900))
D = C.DATA()
R12F = D['r12full']


def r12_all(im, c, a=1.0, w=5):
    C.stroke(im, [C.pt(c, (la, lo)) for lo, la in R12F], C.mix(C.BG, C.R12, 0.55), w, a, 3)


def found(t, s):
    """最初のコマから北海道と国道12号。すぐに寄って、十勝に 30.7 km の線が伸びる。"""
    c = C.zoom(C.move(HOK, MID, (t - 0.15) / 1.3), 1 + 0.04 * C.clamp((t - 1.4) / 6))
    im = C.shot('hokkaido', c)
    r12_all(im, c)
    C.chord(im, c, 'r12', C.R12, 9)
    f = C.clamp((t - 0.5) / 1.5)
    d = C.draw(im)
    x, y = C.pt(c, C.chord_pts('r12')[1])
    C.plate(d, x, y, '国道12号 29.2km', 56, C.R12, 'r')
    if f > 0:
        tip = C.chord(im, c, 'tok30', C.RIVAL, 9, C.ease(f))
        C.marker(im, *tip, C.WHITE, 9)
        if f >= 1:
            C.Pen().ring(*tip, 26 + 22 * ((t * 0.9) % 1), 5).put(im, C.WHITE, 1 - (t * 0.9) % 1)
        d = C.draw(im)
        C.num(d, 1180, 560, C.count(f, 30.7), 'km', 210, C.RIVAL)
        C.text(d, (1186, 610), 'まっすぐな道', 64, C.WHITE, 'black', stroke=6, a=C.ramp(t, 1.2))
        g = C.ease((t - t_len - 0.2) / 0.6)
        C.text(d, (1186, 700 + 30 * (1 - g)), '国道12号の29.2kmより', 56, C.R12, 'black', stroke=6, a=g)
        C.text(d, (1186, 780 + 30 * (1 - g)), '長い', 96, C.WHITE, 'black', stroke=7, a=C.ease((t - t_len - 0.9) / 0.5))
    return im


def question(t, s):
    """同じ地図のまま、2 本を同じ物差しの棒で比べる。"""
    c = C.zoom(MID, 1.04 + 0.03 * C.clamp(s / 5))   # found の終わりの寄りから続ける
    im = C.shot('hokkaido', c)
    r12_all(im, c)
    C.chord(im, c, 'r12', C.R12, 9)
    C.chord(im, c, 'tok30', C.RIVAL, 9)
    C.shade(im, (1150, 250, W, 900), 0.8)
    d = C.draw(im)
    for i, (n, val, col) in enumerate((('国道12号（公表）', 29.2, C.R12), ('見つかった道', 30.7, C.RIVAL))):
        g = C.ease((s - 0.2 - 0.5 * i) / 0.9)
        y = 320 + 325 * i
        C.text(d, (1230, y - 16), n, 56, C.WHITE, 'black', 'ls', stroke=5)
        d.rounded_rectangle((1230, y, 1230 + max(10, 600 * val / 30.7 * g), y + 56), 8, fill=C.rgba(col))
        C.num(d, 1230, y + 192, f'{val * g:.1f}', 'km', 160, col, stroke=6)
    C.text(d, (1805, 480 + 8 * math.sin(t * 5)), '？', 170, C.WHITE, 'black', 'mm', C.ramp(t, v.at('本当に')), 8)
    return im


def all_roads(t, s):
    """全国の区間が北から現れ、数が 589 万まで上がる。"""
    c = C.zoom(JP, 1 + 0.05 * C.clamp(s / 4.6))
    im = C.shot('japan', c)
    m = C.shot('japan_roads', c).convert('L').point(lambda x: max(0, x - 26) * 2)
    f = C.clamp(s / 2.0)
    wipe = Image.new('L', (W, H), 0)
    wipe.paste(255, (0, 0, W, int(250 + 680 * f)))
    im.paste(C.WHITE, (0, 0), Image.composite(m, Image.new('L', (W, H), 0), wipe))
    C.shade(im, (1150, 250, W, 900), 0.6)
    d = C.draw(im)
    C.text(d, (1180, 400), '調べた道路と線路', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 1180, 640, f'{589 * C.ease(f):.0f}', '万区間', 200, C.WHITE)
    return im


def measure(t, s):
    """国道12号を測る。数が 29.4 km で止まり、公表の値と並ぶ。"""
    c = C.zoom(C.move(C.fit(141.2, 43.1, 142.6, 43.75, (60, 250, 1100, 900)), SOR, s / 1.2), 1 + 0.04 * C.clamp(s / 8))
    im = C.shot('sorachi', c)
    r12_all(im, c)
    f = C.clamp((s - 0.2) / 1.9)
    tip = C.chord(im, c, 'r12', C.R12, 14, C.ease(f))
    C.marker(im, *tip, C.WHITE, 11)
    C.shade(im, (1100, 250, W, 900), 0.75)
    d = C.draw(im)
    a, b = (C.pt(c, p) for p in C.chord_pts('r12'))
    C.plate(d, *a, '美唄市', 56, side='l')
    C.plate(d, *b, '滝川市', 56, side='l', a=C.ramp(f, 0.9, 0.1))
    C.text(d, (1200, 400), '国道12号（地図の線から）', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 1200, 600, C.count(f, 29.4), 'km', 220, C.R12)
    g = C.ramp(t, t_same)
    C.text(d, (1200, 720), '公表の値', 56, C.WHITE, 'black', 'ls', g, 6)
    C.num(d, 1200, 870, '29.2', 'km', 160, C.WHITE, g)
    C.text(d, (1480, 725), 'ほぼ同じ', 80, C.R12, 'black', 'ls', C.ramp(t, v.at('ほぼ同じ')), 6)
    return im


def where(t, s):
    """30.7 km の道はどこか。北海道の全体から、十勝へ寄る。"""
    u = (t - t_toka + 0.6) / 2.0
    c = C.move(HOK, TOK, u)
    q = C.clamp((c[2] - 900) / 600)
    im = C.over(C.shot('hokkaido', c), 'tokachi', c, q)
    r12_all(im, c)
    C.chord(im, c, 'r12', C.R12, 9)
    C.chord(im, c, 'tok30', C.RIVAL, 9 + 5 * q)
    x, y = C.pt(c, C.chord_pts('tok30', 3)[1])
    if t < t_toka:
        C.Pen().ring(x, y, 34 + 14 * math.sin(s * 7), 7).put(im, C.WHITE)
    d = C.draw(im)
    if t < t_toka:
        C.text(d, (x + 70, y), 'どこ？', 110, C.WHITE, 'black', 'lm', stroke=8)
    else:
        C.text(d, (1240, 460), '北海道', 76, C.WHITE, 'black', 'ls', stroke=7)
        C.text(d, (1240, 640), '十勝平野', 150, C.RIVAL, 'black', 'ls', stroke=8)
    return im


def field(t, s):
    """空中写真の畑の中を、道が北から南へ伸びる。"""
    c = C.zoom(PH, 1 + 0.04 * C.clamp(s / 4))
    im = C.shot('tokachi14', c)
    f = C.clamp((s - 0.1) / 1.6)
    C.road(im, c, 'tok30', C.RIVAL, 9, 30.74 * C.ease(f))
    C.shade(im, (1150, 250, W, 900), 0.8)
    d = C.draw(im)
    a, b = (C.pt(c, p) for p in C.chord_pts('tok30'))
    C.plate(d, *a, '上士幌町', 56, side='r')
    C.plate(d, b[0], b[1] - 30, '音更町', 56, side='r', a=C.ramp(f, 0.9, 0.1))
    C.num(d, 1200, 620, C.count(f, 30.7), 'km', 210, C.RIVAL)
    C.text(d, (1206, 400), '畑の中を南北に', 60, C.WHITE, 'black', 'ls', stroke=6)
    return im


def compare(t, s):
    """2 本を同じ縮尺で縦に並べる。差は 1.36 km。札「日本一」が行き来する。"""
    im = Image.new('RGB', (W, H), C.BG)
    k = 520 / 30.74  # 1 km あたりの画素
    y1 = 880
    g = C.ease(s / 0.8)
    for x, n, val, col in ((560, '国道12号', 29.38, C.R12), (1100, '十勝の道', 30.74, C.RIVAL)):
        C.stroke(im, [(x, y1), (x, y1 - val * k * g)], col, 22, 1, 0)
    d = C.draw(im)
    for x, n, val, col in ((560, '国道12号', 29.38, C.R12), (1100, '十勝の道', 30.74, C.RIVAL)):
        C.text(d, (x - 40, y1 - 40), n, 56, C.WHITE, 'black', 'rs')
        C.num(d, x - 40, y1 - 110, f'{val * g:.1f}', 'km', 160, col, anchor='r', stroke=0)
    a = C.ramp(t, v.at('1キロあまり') - 0.3)
    ya, yb = y1 - 29.38 * k, y1 - 30.74 * k
    d.line((1150, ya, 1400, ya), fill=C.rgba(C.WHITE, a), width=5)
    d.line((1150, yb, 1400, yb), fill=C.rgba(C.WHITE, a), width=5)
    C.num(d, 1350, ya + 190, '+1.36', 'km', 150, C.WHITE, a, stroke=0)
    C.text(d, (1350, ya + 250), '同じ縮尺で並べた図', 56, C.WHITE, a=a)
    if t >= t_swap:
        u = 0.5 - 0.5 * math.cos((t - t_swap) * 3.4)
        x = C.lerp(560, 1100, u)
        C.plate(d, x, 240, '日本一？', 72, C.WHITE, 'd', gap=10, kind='black')
    return im


def odd(t, s):
    """空中写真へ寄る。食い違いの場所に輪を出すが、形が分かるほどは寄らない。"""
    c = C.move(PH, C.cam(43.1652, 143.2798, PH[2] * 3.2, 600, 560), s / 4.2)
    im = C.shot('tokachi14', c)
    C.road(im, c, 'tok30', C.RIVAL, 7, a=0.9)
    x, y = C.pt(c, (43.1652, 143.2798))
    C.Pen().ring(x, y, 70 + 10 * math.sin(s * 6), 8).put(im, C.WHITE)
    C.shade(im, (1150, 250, W, 900), 0.8)
    d = C.draw(im)
    C.text(d, (1240, 480), '空から見ると', 76, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (1240, 660), '妙な所', 170, C.RIVAL, 'black', 'ls', C.ramp(t, v.at('妙な所') - 0.2), 8)
    return im


def ruler(t, s):
    """物差しの帯が細くなり、順位の札が入れ替わる。"""
    im = Image.new('RGB', (W, H), C.BG)
    u = C.ease((s - 0.9) / 1.4)
    wd = C.lerp(150, 38, u)
    C.Pen().poly([(120, 560 - wd), (1000, 560 - wd), (1000, 560 + wd), (120, 560 + wd)]).put(im, C.WHITE, 0.22)
    pts = [(120 + i * 8.8, 560 + 46 * math.sin(i * 0.13) * math.sin(i * 0.031 + 1)) for i in range(101)]
    C.stroke(im, pts, C.R12, 12, 1, 0)
    d = C.draw(im)
    C.text(d, (120, 330), '物差しの幅', 56, C.WHITE, 'black', 'ls')
    C.num(d, 450, 345, f'{C.lerp(40, 10, u):.0f}', 'm', 160, C.WHITE, stroke=0)
    C.text(d, (120, 800), '模式図', 56, C.WHITE)
    g = C.ease((t - v.at('順位が') + 0.2) / 0.7)
    for i, (n, col) in enumerate((('国道12号', C.R12), ('別の道', C.FINE))):
        j = C.lerp(i, 1 - i, g)
        y = 400 + 220 * j
        q = C.clamp(abs(1 - 2 * g) * 1.6 - 0.6)   # すれ違うあいだは消して、名前どうしを重ねない
        C.panel(d, (1180, y, 1800, y + 170), q, line=col, w=6)
        C.text(d, (1215, y + 85), n, 84, col, 'black', 'lm', q)
    for i in range(2):
        C.text(d, (1160, 485 + 220 * i), f'{i + 1}位', 64, C.WHITE, 'black', 'rm')
    return im


def why(t, s):
    """10 km 以上の直線の候補 197 本。190 本が北海道。"""
    c = C.zoom(JP, 1 + 0.05 * C.clamp(s / 4.4))
    im = C.shot('japan', c)
    f = C.clamp(s / 2.0)
    n = int(197 * C.ease(f))
    hp, wp = C.Pen(), C.Pen()
    for lo1, la1, lo2, la2, km, hk in D['runs'][:n]:
        (hp if hk else wp).line([C.pt(c, (la1, lo1)), C.pt(c, (la2, lo2))], 5)
    hp.put(im, C.HOKKAI)
    wp.put(im, C.WHITE)
    C.shade(im, (1150, 250, W, 900), 0.6)
    d = C.draw(im)
    C.text(d, (1230, 380), '10km以上の直線', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 1230, 560, f'{n}', '本', 170, C.WHITE)
    a = C.ramp(t, v.at('なぜ北海道') - 0.2)
    C.text(d, (1230, 660), 'うち北海道', 60, C.HOKKAI, 'black', 'ls', a, 6)
    C.num(d, 1230, 850, '190', '本', 190, C.HOKKAI, a)
    return im


def promise(t, s):
    """日本の地図から国道12号へ寄り、そのまま本編の最初の地図になる。"""
    end = C.fit(141.2, 43.1, 142.6, 43.75, (700, 150, 1840, 960))
    c = C.move(C.fit(139.3, 41.35, 146.0, 45.6, (800, 250, 1840, 900)), end, s / (v.total - t_end - 0.3))
    q = C.clamp((c[2] - 700) / 700)
    im = C.over(C.shot('hokkaido', c), 'sorachi', c, q)
    r12_all(im, c)
    C.chord(im, c, 'r12', C.R12, 9 + 4 * q)
    d = C.draw(im)
    C.text(d, (110, 480), '本当の日本一は？', 84, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (110, 660), 'なぜ、まっすぐ？', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('まっすぐな理由') - 0.2), 8)
    return im


MAP = C.MAPC
CALC = f'{C.CREDIT_CALC}  |  {C.CREDIT_OSM}'
if __name__ == '__main__':
    C.run(HERE, 'opening', None, [
        (0, found, f'{CALC}  |  {C.CREDIT_GSI}'), (t_q, question, f'{CALC}  |  {C.CREDIT_GSI}'), (t_all, all_roads, MAP),
        (t_r12, measure, f'{CALC}  |  {C.CREDIT_GSI}'), (t_where, where, MAP), (t_field, field, f'{C.CREDIT_PHOTO}  |  {CALC}'),
        (t_cmp, compare, CALC), (t_odd, odd, f'{C.CREDIT_PHOTO}  |  {C.CREDIT_OSM}'), (t_ruler, ruler, '物差しの帯と順位の入れ替わりの模式図'),
        (t_why, why, f'{CALC}  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}'), (t_end, promise, MAP)], v, big=True)
