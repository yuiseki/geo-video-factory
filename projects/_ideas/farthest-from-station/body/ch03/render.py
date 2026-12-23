"""3 章: 鹿屋市の駅は、なぜ消えた？ 大隅線 (1972〜1987)、国鉄再建法と輸送密度 4,000 人、白糠線、83 線。国鉄の外の駿遠線と十和田観光電鉄。

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(3)
T, J, Z = v.T, C.J(), C.Z()
JP = C.Cam(37.9, 137.3, 47, 1180, 540)
WIDE = C.Cam(31.9, 130.9, 420, 1250, 540)
OSUMI = C.Cam(31.50, 130.88, 1150, 1250, 540)
SUNEN = C.Cam(34.74, 138.10, 2300, 1250, 540)
TOWADA = C.Cam(40.665, 141.25, 3000, 1380, 560)
KANOYA = C.city('鹿屋市')
SHIBUSHI, KANOYA_ST, KOKUBU = (131.098, 31.473), (130.852, 31.378), (130.762, 31.742)
SHIRANUKA = (144.07, 42.96)
SHICHINOHE, TOWADASHI, MISAWA = (141.157, 40.720), (141.217, 40.612), (141.353, 40.668)


def _param(r):
    """大隅線の線の切れ端が、志布志から国分までのどのあたりか (0..1)。線を志布志から順に描くため。"""
    x, y = r[:, 0].mean() - 130.93, r[:, 1].mean() - 31.55
    a = math.degrees(math.atan2(y * 111, x * 95))
    a = a - 360 if a > 90 else a
    return (-25 - a) / 205


OS = sorted(C.osumi(), key=_param)
OSP = np.array([_param(r) for r in OS])
OLD_ALL = np.concatenate(C.polys('old')[0])
# 駿遠線: OpenStreetMap に線が無いので、主な駅の位置を結んだ模式図
SUN = np.array([(138.257, 34.872), (138.252, 34.849), (138.270, 34.820), (138.275, 34.795), (138.258, 34.768), (138.222, 34.740), (138.215, 34.715), (138.203, 34.685),
                (138.215, 34.632), (138.180, 34.625), (138.130, 34.640), (138.080, 34.655), (138.000, 34.680), (137.960, 34.686), (137.948, 34.705), (137.925, 34.745)])
TOW = C.old_lines(141.15, 40.5, 141.45, 40.75, '十和田観光電鉄')
TOW = sorted(TOW, key=lambda r: -r[:, 0].mean())


def osumi_map(cam, f=1.0, gone=0.0, dots=True):
    """大隅半島。f: 線を志布志からどこまで描くか。gone: 破線 (廃止) への変わり具合。"""
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], fill=C.mix(C.LAND, C.FAR, 0.3))
    if dots:
        im = C.mesh_dots(im, cam, None, C.WHITE, 0.8)
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], line=C.FAR, w=5)
    for r, p in zip(OS, OSP):
        if p <= f:
            C.path(d, cam, r, C.GONE, 8, dash=(16, 12) if p <= gone else None)
    return im, d


def had(t, s):
    """鹿屋市には、かつて駅があった。"""
    cam = C.move(WIDE, OSUMI, s / 2.2)
    im, d = osumi_map(cam, 0)
    C.pin(d, *cam.pt(KANOYA_ST), '鹿屋', side='d', a=C.ramp(s, 1.6), col=C.GONE, size=46, dot=12)
    label(d, (90, 190), '鹿屋市には', 64)
    big(d, (80, 290), 'かつて', 120)
    big(d, (80, 440), '駅があった', 120, C.GONE, C.ramp(s, 1.4, 0.2))
    return im


def line(t, s):
    """大隅線が、志布志から国分まで伸びる。"""
    u = C.ease((t - v.at('志布志から鹿屋')) / 4.6)
    im, d = osumi_map(OSUMI, u)
    for p, n, sd, k in ((SHIBUSHI, '志布志', 'r', '志布志から鹿屋'), (KANOYA_ST, '鹿屋', 'd', '鹿屋を通って'), (KOKUBU, '国分', 'r', '国分まで')):
        C.pin(d, *OSUMI.pt(p), n, side=sd, a=C.ramp(t, v.at(k)), col=C.GONE, size=46, dot=12)
    C.shade(im, (40, 150, 760, 620), 0.8)
    d = C.draw(im)
    label(d, (90, 190), '国鉄 大隅線', 64)
    big(d, (80, 290), f'{98.3 * u:.1f} km', 150, C.GONE)
    label(d, (90, 500), '志布志 〜 国分', 56)
    return im


def years(t, s):
    """1972 年に全通、14 年半後の 1987 年に廃止。線が破線に変わる。"""
    t2 = T[3]
    g = C.ease((t - v.at('1987年に') - 0.3) / 2.4) if t > t2 else 0
    im, d = osumi_map(OSUMI, 1, g * 1.02 - 0.01, dots=False)
    C.shade(im, (40, 150, 1060, 900), 0.86)
    d = C.draw(im)
    label(d, (90, 190), '大隅線', 64)
    C.timeline(d, 190, 900, 420, 1972, 1987, [(1972, '全通'), (1987, '廃止')], (t - t2 - 0.6) / 3.0 if t > t2 else 0)
    a = C.ramp(t, v.at('わずか14年半'))
    label(d, (90, 610), '全通から', 56, a=a)
    big(d, (80, 690), '14年半', 170, C.GONE, a)
    return im


def law(t, s):
    """1980 年の国鉄再建法。利用の少ない路線をバスなどへ。全国の線路の地図に、札を重ねる。"""
    cam = C.Cam(37.9, 137.3 + 0.12 * s, 47 + 0.5 * s, 1180, 540)
    im = C.rails(C.base(cam), cam)
    d = C.draw(im)
    label(d, (90, 190), '1980年 成立', 60)
    big(d, (80, 290), '国鉄再建法', 130)
    a = C.ramp(t, v.at('利用の少ない路線'))
    label(d, (90, 560), '利用の少ない路線は', 60, a=a)
    big(d, (80, 650), 'バスなどへ', 120, C.GONE, C.ramp(t, v.at('バスなどに')))
    return im


def density(t, s):
    """線引きは輸送密度 4,000 人。白糠線は 94 人。棒は 0 から。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    label(d, (110, 170), '輸送密度（1日1キロあたりの利用者）', 50)
    x0, x1, y0 = 320, 1500, 840
    px = lambda val: y0 - 420 * val / 4000
    d.line((x0, y0, x1, y0), fill=C.rgba(C.SOFT), width=4)
    label(d, (x0 - 30, y0), '0', 44, C.SOFT, anchor='rm')
    u = C.ease(s / 1.4)
    yl = px(4000)
    d.line((x0, yl, x0 + (x1 - x0) * u, yl), fill=C.rgba(C.WHITE), width=8)
    big(d, (x0, yl - 20), '線引き  4,000人', 96, a=C.ramp(s, 0.6), anchor='ls')
    ts = v.at('最初に廃止された')
    if t > ts:
        q = C.ease((t - v.at('輸送密度が、わずか')) / 1.2)
        d.rectangle((560, px(94 * q) - 4, 860, y0), fill=C.rgba(C.GONE))
        label(d, (710, y0 + 50), '白糠線（北海道）', 50, anchor='mm')
        big(d, (900, y0 - 30), f'{94 * q:.0f}人', 150, C.GONE, C.ramp(t, v.at('輸送密度が、わずか')), 'ls')
        label(d, (1260, 600), '1983年 廃止', 50, C.SOFT, C.ramp(t, ts))
    return im


def cost(t, s):
    """100 円を稼ぐのに 3,000 円以上。同じ物差しの 2 本の棒。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    label(d, (110, 170), '白糠線の収入と経費（1982年度）', 50)
    C.rows(d, [('収入', 100, C.WHITE, 1, s / 0.8), ('経費', 3000, C.GONE, C.ramp(s, 1.0), (s - 1.0) / 1.6)], y=330, h=120, gap=110, vmax=3200, unit='円', name_w=260, size=64)
    label(d, (1500, 720), '以上', 56, C.GONE, C.ramp(s, 2.6))
    return im


def lines83(t, s):
    """83 の路線。うち 45 はバスに替わった。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    t2 = v.at('そのうち45')
    n = int(83 * C.ease((s - 0.3) / 1.8))
    m = int(45 * C.ease((t - t2 - 0.2) / 1.6)) if t > t2 else 0
    for i in range(n):
        x, y = 880 + (i % 12) * 80, 250 + (i // 12) * 84
        d.rounded_rectangle((x, y, x + 60, y + 60), 8, fill=C.rgba(C.GONE if i < m else C.RAIL))
    label(d, (110, 190), '国鉄から切り離された路線', 50)
    big(d, (100, 280), f'{n}', 230)
    a = C.ramp(t, t2)
    label(d, (110, 600), 'バスに替わった路線', 50, C.GONE, a)
    big(d, (100, 670), f'{m}', 170, C.GONE, a)
    label(d, (880, 846), f'鉄道で残った路線 {83 - 45}', 50, C.RAIL, C.ramp(t, t2 + 2.0))
    return im


def not_only(t, s):
    """国鉄の赤字だけではない。OpenStreetMap に廃線として描かれた線を、全国の地図に重ねる。"""
    cam = C.move(C.Cam(37.9, 137.3, 47, 1180, 540), C.Cam(36.2, 138.6, 64, 1180, 540), s / (T[12] - T[11]))
    im = C.rails(C.base(cam), cam, a=0.45)
    im = C.specks(im, cam, OLD_ALL[:, 0], OLD_ALL[:, 1], C.GONE, 1, C.ramp(s, 0.2, 0.8))
    d = C.draw(im)
    label(d, (90, 190), '鉄道が消えた理由は', 60)
    big(d, (80, 290), '国鉄の赤字', 110)
    big(d, (80, 430), 'だけではない', 110, C.GONE, C.ramp(s, 2.0, 0.2))
    C.legend(d, 100, 800, [(C.GONE, '廃線として地図に残る線', 'line')], 40)
    return im


def sunen(t, s):
    """静岡鉄道 駿遠線 (模式図)。1948 年に全通、1970 年に全線廃止。"""
    t2 = T[13]
    cam = C.move(C.Cam(35.0, 138.3, 600, 1250, 540), SUNEN, s / 2.0)
    im = C.base(cam)
    d = C.draw(im)
    for c in ('御前崎市', '牧之原市'):
        C.shape(d, cam, C.city(c)['rings'], fill=C.mix(C.LAND, C.FAR, 0.3))
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    for c in ('御前崎市', '牧之原市'):
        C.shape(d, cam, C.city(c)['rings'], line=C.FAR, w=5)
        x, y = cam.pt(C.city(c)['centre'])
        label(d, (x, y), c, 46, anchor='mm', a=C.ramp(t, v.at(c)))
    g = C.ease((t - v.at('1970年に全線')) / 2.0) if t > t2 else 0
    C.path(d, cam, SUN, C.GONE, 8, C.ease((t - v.at('静岡鉄道の')) / 2.6))
    if g > 0:
        C.path(d, cam, SUN, C.mix(C.LAND, C.FAR, 0.15), 10, g)  # 実線を地の色で消してから、破線を重ねる
        C.path(d, cam, SUN, C.GONE, 8, g, dash=(16, 12))
    C.shade(im, (40, 150, 800, 900), 0.84)
    d = C.draw(im)
    label(d, (90, 190), '静岡鉄道', 60)
    big(d, (80, 280), '駿遠線', 150, C.GONE)
    if t > t2:
        C.timeline(d, 170, 660, 650, 1948, 1970, [(1948, '全通'), (1970, '全線廃止')], (t - t2 - 0.3) / 3.2, size=48)
    label(d, (90, 830), '線は主な駅を結んだ模式図', 40, C.SOFT)
    return im


def towada(t, s):
    """十和田観光電鉄 (2012 年廃止) と、東北新幹線の七戸十和田駅 (2010 年開業)。"""
    t2, t3 = T[15], T[16]
    cam = C.move(C.Cam(40.6, 141.2, 900, 1380, 560), TOWADA, s / 2.0)
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, C.city('十和田市')['rings'], fill=C.mix(C.LAND, C.FAR, 0.3))
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    C.shape(d, cam, C.city('十和田市')['rings'], line=C.FAR, w=5)
    g = C.ease((t - v.at('2012年に廃止')) / 1.8)
    for i, r in enumerate(TOW):
        C.path(d, cam, r, C.GONE, 8, dash=(16, 12) if (i + 1) / len(TOW) <= g else None)
    C.pin(d, *cam.pt(TOWADASHI), '十和田市駅', side='d', a=C.ramp(s, 1.2), col=C.GONE, size=42, dot=11)
    C.pin(d, *cam.pt(MISAWA), '三沢駅', side='d', a=C.ramp(s, 1.6), col=C.RAIL, size=42, dot=11)
    if t > t2:
        x, y = cam.pt(SHICHINOHE)
        r = 26 + 8 * math.sin((t - t2) * 5)
        d.ellipse((x - r, y - r, x + r, y + r), outline=C.rgba(C.RAIL), width=6)
        C.pin(d, x, y, '七戸十和田駅', '2010年12月 開業', 'r', C.ramp(t, t2), C.RAIL, 42, 12)
    C.shade(im, (40, 150, 800, 900), 0.84)
    d = C.draw(im)
    label(d, (90, 190), '青森県 十和田市', 56)
    big(d, (80, 270), '十和田', 110, C.GONE)
    big(d, (80, 400), '観光電鉄', 110, C.GONE)
    big(d, (80, 560), '2012年 廃止', 84, a=C.ramp(t, v.at('2012年に廃止')))
    if t > t3:
        label(d, (90, 700), '新幹線の駅ができても', 52, a=C.ramp(t, t3))
        label(d, (90, 780), '近くの鉄道が残るとは限らない', 52, C.GONE, C.ramp(t, v.at('近くの鉄道が残る')))
    elif t > t2:
        label(d, (90, 700), '新幹線の駅の開業から', 52, a=C.ramp(t, t2))
        big(d, (80, 770), '1年4か月後', 80, C.GONE, C.ramp(t, v.at('1年あまり')))
    return im


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  線路と廃線: © OpenStreetMap contributors'
WP = '運輸白書 昭和58年版（運輸省）'
C.chapter(3, '鹿屋市の駅は、なぜ消えた？', [
    (0, had, SRC), (T[1], line, SRC), (T[2], years, SRC), (T[4], law, f'{C.CREDIT_LAND}  |  {C.CREDIT_OSM}'), (T[6], density, WP), (T[8], cost, WP),
    (T[9], lines83, '特定地方交通線 83 線（うちバス転換 45 線、鉄道で存続 38 線）'), (T[11], not_only, f'{C.CREDIT_LAND}  |  線路と廃線: © OpenStreetMap contributors'),
    (T[12], sunen, f'{SRC}  |  駿遠線は模式図'), (T[14], towada, SRC)], v)
