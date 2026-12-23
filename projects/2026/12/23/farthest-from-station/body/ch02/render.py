"""2 章: 何万人もが暮らす市では、どこが遠い？ 駅の無い 489 市町村、人口の順位 (沖縄市、うるま市、鹿屋市)、平均の距離 (鹿屋市 22.6 km)。

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(2)
T, J, Z = v.T, C.J(), C.Z()
JP = C.Cam(37.9, 137.3, 47, 1180, 540)
KII = C.Cam(34.25, 135.85, 330, 1180, 540)
KYU = C.Cam(31.47, 130.86, 1050, 1250, 540)
OKI = C.Cam(26.37, 127.86, 1900, 1350, 540)
NONE, NBB = C.polys('none')
ORDER = np.argsort(-NBB[:, 3])  # 北から順に塗る
KANOYA, URUMA, OKINAWA = C.city('鹿屋市'), C.city('うるま市'), C.city('沖縄市')
PREF = {p['code']: C.mix(C.LAND, C.FAR, (p['share5'] / 0.53) ** 0.6) for p in J['prefs']}
POP = [('鹿屋市', KANOYA, 3), ('うるま市', URUMA, 2), ('沖縄市', OKINAWA, 1)]


def none_map(cam, n=None, a=1.0, col=C.SOFT):
    """駅の無い市町村を塗った地図。n: 北から何個まで。"""
    im = C.base(cam)
    d = C.draw(im)
    w, s, e, nn = cam.box()
    for i in ORDER[:n]:
        b = NBB[i]
        if b[2] >= w and b[0] <= e and b[3] >= s and b[1] <= nn:
            C.shape(d, cam, [NONE[i]], fill=col, a=a)
    return C.rails(im, cam, a=0.8)


def count(t, s):
    """1,741 の市町村のうち、489 に駅が無い。北から順に塗り、数が上がって止まる。"""
    t2, t3 = T[1], T[2]
    u = C.clamp((t - t2 - 0.3) / 2.2)
    im = none_map(JP, int(len(ORDER) * C.ease(u)) if t > t2 else 0)
    d = C.draw(im)
    label(d, (90, 170), '日本の市町村', 56)
    big(d, (80, 240), C.count(s / 1.6, 1741), 150)
    label(d, (90, 420), '北方領土の村を除く', 40, C.SOFT)
    a = C.ramp(t, t2)
    label(d, (90, 500), '駅が1つも無い市町村', 56, a=a)
    big(d, (80, 570), C.count(u, 489), 190, C.SOFT, a)
    if t > t3:
        C.shade(im, (60, 150, 800, 820), 1.0 * C.ramp(t, t3))
        d = C.draw(im)
        label(d, (90, 240), '駅の無い市町村に住む人', 56)
        big(d, (80, 330), C.count((t - t3 - 0.3) / 1.4, 630) + '万人', 190)
    d.rectangle((90, 838, 130, 878), fill=C.rgba(C.SOFT))
    label(d, (150, 858), '駅の無い市町村', 40, anchor='lm')
    return im


def mountain(t, s):
    """素朴な説: 山奥の小さな村ばかり？ 紀伊半島に寄る。"""
    cam = C.move(JP, KII, s / 2.6)
    im = none_map(cam)
    d = C.draw(im)
    label(d, (90, 190), '駅が無いのは', 60)
    big(d, (80, 290), '山奥の', 120)
    big(d, (80, 440), '小さな村', 120)
    big(d, (80, 590), 'ばかり？', 120, C.FAR, C.ramp(s, 2.4, 0.2))
    return im


def not_only(t, s):
    """489 のうち 64 は市。"""
    cam = C.move(KII, JP, s / 1.6)
    im = none_map(cam)
    C.shade(im, (60, 150, 800, 900), 0.85)
    d = C.draw(im)
    label(d, (90, 190), '駅の無い 489 市町村のうち', 50)
    u = (t - v.at('489のうち')) / 1.4
    big(d, (80, 280), C.count(u, 64), 260, C.WHITE, C.ramp(t, v.at('489のうち')))
    big(d, (420, 400), 'は市', 110, a=C.ramp(t, v.at('64は、市') + 0.5))
    C.hbar(d, 90, 640, 660, 56, 64 / 489 * C.ease(u), C.WHITE)
    label(d, (90, 740), '0', 40, C.SOFT)
    label(d, (750, 740), '489', 40, C.SOFT, anchor='ra')
    return im


def ranking(t, s):
    """駅の無い市の人口の順位。3 位から順に、棒と地図が出る。"""
    tk = [v.at('3位は、鹿児島県'), v.at('2位は、沖縄県'), v.at('1位は、沖縄県')]
    k = sum(t >= x for x in tk)
    cams = [JP, KYU, OKI, OKI]
    if k == 0:
        cam = JP
    else:
        cam = C.move(cams[k - 1] if k != 3 else OKI, cams[k], (t - tk[k - 1]) / 1.5)
    im = C.base(cam)
    im = C.mesh_dots(im, cam, None, C.WHITE, 0.85)
    im = C.rails(im, cam)
    d = C.draw(im)
    for i, (n, c, rank) in enumerate(POP):
        if t >= tk[i]:
            C.shape(d, cam, c['rings'], line=C.FAR, w=6)
    C.shade(im, (40, 150, 900, 900), 0.9)
    d = C.draw(im)
    label(d, (80, 170), '駅の無い市  人口の順位', 50)
    for i, (n, c, rank) in enumerate(POP):
        y = 280 + (rank - 1) * 200
        on = t >= tk[i]
        label(d, (80, y + 40), f'{rank}位', 60, C.SOFT, anchor='lm')
        if on:
            u = (t - tk[i]) / 1.2
            label(d, (220, y + 40), n, 64, anchor='lm')
            big(d, (560, y + 40), f'{c["pop_admin"] * C.ease(u) / 1e4:.1f}万人', 72, anchor='lm')
            C.hbar(d, 80, y + 100, 780, 44, c['pop_admin'] / 150000 * C.ease(u), C.WHITE)
    label(d, (80, 860), '人口: 2020年 国勢調査', 40, C.SOFT)
    return im


DIST = [('沖縄市', 12.8, '沖縄市は平均'), ('うるま市', 18.3, 'うるま市は18'), ('鹿屋市', 22.6, 'そして鹿屋市')]


def distance(t, s):
    """住民から駅までの平均の直線距離。棒は 0 から。最後にハーフマラソンと比べる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    label(d, (110, 170), '住民から最寄り駅までの直線距離（人口で平均、計算）', 46)
    items = [(n, val, C.FAR, C.ramp(t, v.at(k)), (t - v.at(k)) / 1.1) for n, val, k in DIST]
    th = v.at('ハーフマラソン')
    items.append(('ハーフマラソン', 21.1, C.WHITE, C.ramp(t, th), (t - th) / 1.1))
    C.rows(d, items, y=270, h=90, gap=60, vmax=25, unit=' km', fmt='{:.1f}', name_w=480)
    return im


def answer(t, s):
    """人口 10 万人を超える市で、駅からいちばん遠いのは鹿屋市。大隅半島に寄り、最寄りの駅までの線が伸びる。"""
    cam = C.move(C.Cam(31.9, 130.9, 420, 1250, 540), KYU, s / 2.4)
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], fill=C.mix(C.LAND, C.FAR, 0.35))
    im = C.mesh_dots(im, cam, None, C.WHITE, 0.9)
    im = C.rails(im, cam)
    im = C.stations(im, cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], line=C.FAR, w=6)
    u = C.ease((s - 2.0) / 1.6)
    C.path(d, cam, [KANOYA['centre'], KANOYA['nearest_xy']], C.FAR, 8, u)
    if s > 3.4:
        C.pin(d, *cam.pt(KANOYA['nearest_xy']), '志布志駅', side='r', a=C.ramp(s, 3.4), col=C.RAIL, size=42, dot=11)
    C.shade(im, (40, 150, 800, 900), 0.82)
    d = C.draw(im)
    label(d, (80, 180), '人口10万人を超える市で', 50)
    label(d, (80, 250), '駅からいちばん遠い', 50)
    big(d, (70, 340), '鹿屋市', 190, C.FAR)
    label(d, (80, 600), '鹿児島県', 56)
    big(d, (70, 690), '平均 22.6 km', 96, C.FAR)
    return im


def notes(t, s):
    """数え方の断り。"""
    cam = C.Cam(31.47, 130.86 - 0.02 * s, 1050, 1250, 540)
    im = C.base(cam)
    im = C.mesh_dots(im, cam, None, C.WHITE, 0.9)
    im = C.stations(C.rails(im, cam), cam)
    C.shade(im, (40, 150, 1100, 900), 0.88)
    d = C.draw(im)
    label(d, (80, 190), '数え方', 60, C.SOFT)
    label(d, (80, 320), '人口', 52, C.SOFT)
    big(d, (80, 390), '2020年 国勢調査', 84)
    a = C.ramp(t, v.at('駅には、路面'))
    label(d, (80, 560), '駅', 52, C.SOFT, a)
    big(d, (80, 630), '路面電車、モノレールの', 72, a=a)
    big(d, (80, 730), '停留場も含む', 72, a=a)
    return im


def why(t, s):
    cam = C.move(KYU, C.Cam(31.42, 130.86, 1700, 1250, 540), s / 3.5)
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], fill=C.mix(C.LAND, C.FAR, 0.35), line=C.FAR, w=6)
    im = C.mesh_dots(im, cam, None, C.WHITE, 0.9)
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    label(d, (90, 190), '10万人の市に', 64)
    big(d, (80, 290), 'なぜ', 170)
    big(d, (80, 490), '駅が無い？', 130, C.FAR, C.ramp(s, 1.6, 0.2))
    return im


def promise(t, s):
    """あなたの県の順位は後半で。47 都道府県を、北から順に塗る。"""
    n = int(48 * C.clamp(s / 2.4))
    im = C.base(JP, pref={k: c for k, c in PREF.items() if k <= n})
    d = C.draw(im)
    label(d, (90, 190), 'あなたの県の順位は', 60)
    big(d, (80, 290), '後半で', 150, C.FAR)
    label(d, (90, 520), '47都道府県を並べます', 56, a=C.ramp(s, 1.5))
    label(d, (90, 820), '色が濃い県ほど、駅から遠い人が多い', 40, C.SOFT, C.ramp(s, 2.0))
    return im


SRC = f'{C.CREDIT_BASE}  |  {C.CREDIT_OSM}'
C.chapter(2, '何万人もが暮らす市では、どこが遠い？', [
    (0, count, SRC), (T[3], mountain, SRC), (T[4], not_only, SRC), (T[5], ranking, SRC), (T[9], distance, f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  ハーフマラソンは 21.0975 km'),
    (v.at('人口10万人を超える市の中で'), answer, SRC), (v.at('人口は、2020年'), notes, SRC), (v.at('では、なぜ10万人'), why, SRC), (v.at('あなたの県の順位'), promise, SRC)], v)
