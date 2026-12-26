"""計画、両側からの工事、1980 年の法律、引き受けた会社

  python3 body/ch01/render.py            書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(1)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def plan(t, s):
    c = C.zoom(C.AWA, 1 + 0.03 * C.clamp(s / 10))
    im = C.ground(c)
    f = C.ease((s - 0.3) / 3)
    C.dots(im, C.on(c, C.EAST + C.MISS + C.WEST[::-1]), C.WHITE, 11, f)
    d = C.side(im)
    for n, p in (('徳島', C.EAST[0]), ('高知', C.WEST[0])):
        C.marker(im, *C.pt(c, p[::-1]), C.WHITE)
        C.plate(d, *C.pt(c, p[::-1]), n, 64, side='u' if n == '高知' else 'l')
    C.words(d, t, v, [(420, '計画の始まり', 84, C.WHITE, '計画が')])
    C.num(d, 1190, 640, '1922', '年', 210, C.WHITE, R(t, '1922年'))
    return im


def build(t, s):
    c = C.zoom(C.AWA, 1.03)
    im = C.ground(c)
    C.dots(im, C.on(c, C.MISS), C.WHITE, 9, 1, 0.5)
    f = 0.25 + 0.6 * C.ease(s / 4)
    C.tracks(im, c, f, f)
    d = C.side(im)
    C.words(d, t, v, [(480, '両方の端から', 100, C.WHITE, None), (620, '造り始める', 120, C.RAIL, None)])
    return im


def law(t, s):
    c = C.zoom(C.AWA, 1.03)
    im = C.ground(c, dim=0.6)
    C.dots(im, C.on(c, C.MISS), C.WHITE, 9, 1, 0.4)
    C.tracks(im, c, 0.85, 0.85)
    a = R(t, '工事は、翌年')
    for q in (C.EAST, C.WEST):
        C.cross(im, *C.along(C.on(c, q), 0.85), a)
    d = C.side(im)
    C.num(d, 1190, 420, '1980', '年', 210, C.WHITE)
    C.words(d, t, v, [(560, '国鉄を立て直す', 88, C.WHITE, '赤字が'), (670, '法律ができる', 88, C.WHITE, '赤字が'), (840, '工事が止まる', 108, C.GAP, '工事は、翌年')])
    return im


def rescue(t, s):
    im = C.blank()
    d = C.draw(im)
    if t < at('県や市町村') - 0.15:
        C.text(d, (960, 400), '工事は止まった。でも', 110, C.WHITE, 'black', 'mm')
        C.text(d, (960, 620), '続きの道がある', 170, C.RAIL, 'black', 'mm', R(t, '続きの道'))
        return im
    a = R(t, '県や市町村')
    for i, n in enumerate(('県', '市', '町', '村')):
        x = 270 + 190 * i
        C.panel(d, (x - 80, 330, x + 80, 490), a, C.PANEL, C.WHITE)
        C.text(d, (x, 410), n, 100, C.WHITE, 'black', 'mm', a)
        d.line((x, 500, 555 + (x - 555) * 0.3, 610), fill=C.rgba(C.WHITE, a), width=7)
    b = R(t, '会社を')
    C.panel(d, (255, 620, 855, 800), b, C.PANEL, C.RAIL, w=6)
    C.text(d, (555, 710), '新しい会社', 100, C.RAIL, 'black', 'mm', b)
    C.words(d, t, v, [(430, '引き受ければ', 100, C.WHITE, '引き受ければ'), (600, '工事を再開', 120, C.RAIL, '工事を再開')], 1120)
    return im


def takeover(t, s):
    c = C.zoom(C.GAPCAM, 0.62 + 0.03 * C.clamp(s / 14))
    im = C.ground(c)
    e, w = R(t, '東側では'), R(t, '西側では')
    none = R(t, 'そして、甲浦')
    C.tracks(im, c, 1, 1)
    if none > 0:
        C.dots(im, C.on(c, C.MISS), C.GAP, 14, none, 0.6 + 0.4 * abs(math.cos(s * 2.5)))
    d = C.side(im)
    C.ends(im, c)
    if t < at('そして、甲浦') - 0.2:
        C.words(d, t, v, [(330, '東側', 64, C.WHITE, '東側では'), (420, '阿佐海岸鉄道', 88, C.RAIL, '東側では'), (520, '甲浦駅まで', 80, C.WHITE, '東側では'),
                          (690, '西側', 64, C.WHITE, '西側では'), (780, '土佐くろしお鉄道', 80, C.RAIL, '西側では'), (880, '奈半利駅まで', 80, C.WHITE, '西側では')])
    else:
        C.words(d, t, v, [(430, '甲浦と奈半利の間', 80, C.WHITE, None), (580, 'だれも', 120, C.GAP, 'だれも'), (720, '引き受けない', 112, C.GAP, 'だれも')])
        C.words(d, t, v, [(860, '止まった理由', 88, C.WHITE, 'これが')])
    return im


def viaduct(t, s):
    now = t > at('いまは、線路と') - 0.1
    c = C.cam(33.5470, 134.2884, C._layers()['kannoura18']['k'] * (1.25 + 0.02 * s), 600, 540)
    im = C.shot('kannoura18', c, 0.9)
    q = C.on(c, C.L['海部甲浦'])
    C.stroke(im, q, C.RAIL, 14)
    x, y = C.pt(c, C.CUT[::-1])
    C.Pen().ring(x, y, 70 + 6 * math.sin(s * 5), 8).put(im, C.WHITE if now else C.GAP)
    d = C.side(im, 0.85)
    C.words(d, t, v, [(330, '甲浦駅', 110, C.WHITE, None)])
    if not now:
        C.words(d, t, v, [(520, '高架の途中で', 96, C.WHITE, '高架の'), (670, '切れていた', 124, C.GAP, 'ぷつりと')])
    else:
        C.words(d, t, v, [(520, 'いまは', 96, C.WHITE, None), (650, '道路へ下りる坂', 96, C.ROAD, '道路へ')])
    return im


def ask(t, s):
    c = C.zoom(C.AWA, 1 + 0.04 * C.clamp(s / 8))
    im = C.ground(c)
    C.tracks(im, c, 1, 1, 1)
    d = C.side(im)
    C.num(d, 1190, 460, '58', '年', 260, C.WHITE)
    C.words(d, t, v, [(630, 'なぜ真ん中まで', 92, C.WHITE, 'なぜ'), (770, '届かなかった？', 96, C.GAP, 'なぜ')])
    return im


C.chapter(1, '線路は、なぜ真ん中だけつながらなかった？', [
    (0, plan, C.MODEL), (at('線路は、東の'), build, C.MODEL), (at('ところが、1980'), law, C.MODEL), (at('ただし'), rescue, '国鉄再建法（1980年 法律第111号）の仕組みを図にした'),
    (at('東側では'), takeover, C.MODEL + '  |  阿佐海岸鉄道、土佐くろしお鉄道の会社案内'), (at('甲浦駅の線路は'), viaduct, C.PHOTO), (at('では、58'), ask, C.MODEL)], v)
