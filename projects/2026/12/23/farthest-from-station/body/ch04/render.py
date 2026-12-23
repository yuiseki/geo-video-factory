"""4 章: 沖縄市には、なぜ駅が無い？ 沖縄県営鉄道 (1914〜1945)、ゆいレール (2003)、58 年、嘉手納線は沖縄市に届いていなかった。

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(4)
T, J, Z = v.T, C.J(), C.Z()
ISLAND = C.Cam(26.45, 127.85, 900, 1300, 540)
OKI = C.Cam(26.245, 127.76, 2500, 1300, 540)
CITY = C.city('沖縄市')
TOP = (CITY['top_mesh']['lon'], CITY['top_mesh']['lat'])
TEDAKO = tuple(J['station_xy']['てだこ浦西'])
NAHA, KOHAGURA, KOKUBA, YONABARU, KADENA, ITOMAN = (127.679, 26.212), (127.690, 26.203), (127.705, 26.197), (127.755, 26.200), (127.757, 26.362), (127.667, 26.127)
# 沖縄県営鉄道: OpenStreetMap に線が無いので、起点、終点、主な駅の位置を結んだ模式図
L_YONA = np.array([NAHA, KOHAGURA, KOKUBA, (127.728, 26.190), YONABARU])
L_KADE = np.array([KOHAGURA, (127.692, 26.211), (127.697, 26.222), (127.705, 26.243), (127.715, 26.255), (127.725, 26.265), (127.735, 26.272), (127.742, 26.280),
                   (127.748, 26.288), (127.760, 26.308), (127.762, 26.320), (127.757, 26.335), (127.755, 26.352), KADENA])
L_ITO = np.array([KOKUBA, (127.712, 26.185), (127.735, 26.165), (127.722, 26.152), (127.690, 26.135), ITOMAN])
t_1914, t_3 = v.at('1914年に開業'), v.at('那覇から、与那原')
t_44, t_45, t_post = v.at('ところが、1944年'), v.at('1945年3月'), v.at('戦後、沖縄県営')
t_03, t_58, t_q = v.at('沖縄に再び鉄道'), v.at('鉄道の無い時代'), v.at('では、沖縄市の駅')
t_end, t_19, t_17, t_13 = v.at('県営鉄道の終点'), v.at('ゆいレールは、2019年'), v.at('いまのゆいレール'), v.at('それでも、沖縄市')


def omap(cam, t, yui=0.0, dots=True):
    """沖縄本島の中南部。県営鉄道 (模式図) は時刻に合わせて伸び、止まると破線になり、戦後は薄れる。yui: ゆいレールの濃さ。"""
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, CITY['rings'], fill=C.mix(C.LAND, C.FAR, 0.3))
    if dots:
        im = C.mesh_dots(im, cam, None, C.WHITE, 0.3)
    if yui > 0:
        im = C.stations(C.rails(im, cam, a=yui, w=6), cam, a=yui)
    d = C.draw(im)
    C.shape(d, cam, CITY['rings'], line=C.FAR, w=5)
    stop = C.ease((t - t_45 - 0.6) / 2.0)
    fade = 1 - 0.55 * C.ramp(t, t_post, 2.0)
    ext = [C.ease((t - t_1914 - 0.3) / 1.6), C.ease((t - v.at('嘉手納、糸満')) / 1.4), C.ease((t - v.at('糸満へ')) / 1.2)]
    if t < t_3:
        ext[1] = ext[2] = 0
    for ln, f in zip((L_YONA, L_KADE, L_ITO), ext):
        if f > 0:
            C.path(d, cam, ln, C.GONE, 8, f, dash=(16, 12) if stop >= 1 else None, a=fade)
            if 0 < stop < 1:
                C.path(d, cam, ln, C.mix(C.LAND, C.BG, 0.3), 10, stop)
                C.path(d, cam, ln, C.GONE, 8, stop, dash=(16, 12))
    return im, d


def intro(t, s):
    """駅の無い市で人口が日本一の沖縄市。本島の全体から、中南部へ寄る。"""
    cam = C.move(ISLAND, OKI, (s - 2.0) / 3.0)
    im, d = omap(cam, 0)
    x, y = cam.pt(CITY['centre'])
    C.pin(d, x, y, '沖縄市', side='r', col=C.FAR, size=48, dot=12)
    label(d, (90, 190), '駅の無い市で 人口が日本一', 50)
    big(d, (80, 270), '沖縄市', 170, C.FAR)
    big(d, (80, 500), '14.3万人', 110, a=C.ramp(s, 1.0))
    a = C.ramp(t, v.at('沖縄にも、かつて'))
    label(d, (90, 690), '沖縄にも、かつて', 56, a=a)
    big(d, (80, 770), '鉄道があった', 96, C.GONE, a)
    return im


def kenei(t, s):
    """1914 年に開業した沖縄県営鉄道。3 つの路線が順に伸びる。1944 年の空襲、1945 年の運行停止、戦後。"""
    im, d = omap(OKI, t)
    pins = [(NAHA, '那覇', 'l', t_1914), (YONABARU, '与那原', 'r', v.at('与那原、嘉手納') if t >= t_3 else t_1914 + 1.4), (KADENA, '嘉手納', 'l', v.at('嘉手納、糸満') + 0.9), (ITOMAN, '糸満', 'l', v.at('糸満へ') + 0.9)]
    for p, n, sd, tt in pins:
        C.pin(d, *OKI.pt(p), n, side=sd, a=C.ramp(t, tt), col=C.GONE, size=44, dot=11)
    if t_44 <= t < t_45 + 1.5:
        x, y = OKI.pt(NAHA)
        r = 34 + 10 * math.sin((t - t_44) * 6)
        d.ellipse((x - r, y - r, x + r, y + r), outline=C.rgba(C.FAR, C.ramp(t, v.at('那覇駅が焼け'))), width=8)
    C.shade(im, (40, 150, 820, 900), 0.86)
    d = C.draw(im)
    label(d, (90, 180), '沖縄県営鉄道', 64, C.GONE)
    if t < t_44:
        big(d, (80, 270), '1914年 開業', 110)
        if t < t_3:
            a = C.ramp(t, v.at('線路の幅は'))
            label(d, (90, 450), '線路の幅', 50, a=a)
            for k, (n, mm, col) in enumerate((('県営鉄道', 762, C.GONE), ('JRの在来線', 1067, C.RAIL), ('新幹線', 1435, C.RAIL))):
                aa = a if k == 0 else C.ramp(t, v.at('県民からは') + 0.4 * k)
                y = 520 + k * 84
                label(d, (90, y + 28), n, 40, a=aa, anchor='lm')
                C.hbar(d, 330, y, 300, 56, mm / 1435 * C.ease((t - v.at('線路の幅は') - 0.2 * k) / 1.0), col, aa)
                label(d, (650, y + 28), f'{mm:,} mm', 44, col, aa, 'lm')
            label(d, (90, 800), '通称 ケービン', 56, a=C.ramp(t, v.at('ケービンと')))
        else:
            n = 1 + (t >= v.at('嘉手納、糸満')) + (t >= v.at('糸満へ'))
            label(d, (90, 470), '那覇から延びた路線', 50)
            big(d, (80, 540), f'{n} / 3', 200, C.GONE)
    elif t < t_45:
        big(d, (80, 270), '1944年10月', 110)
        label(d, (90, 450), '空襲で', 60, a=C.ramp(t, v.at('空襲で')))
        big(d, (80, 540), '那覇駅が焼失', 96, C.FAR, C.ramp(t, v.at('那覇駅が焼け')))
    elif t < t_post:
        big(d, (80, 270), '1945年3月', 110)
        big(d, (80, 450), '運行が止まる', 96, C.GONE, C.ramp(t, v.at('列車の運行')))
    else:
        big(d, (80, 270), '戦後', 130)
        label(d, (90, 470), '県営鉄道は', 60)
        big(d, (80, 560), '復旧しなかった', 92, C.GONE, C.ramp(t, v.at('復旧することは')))
    label(d, (840, 860), '県営鉄道の線は模式図', 40, C.SOFT)
    return im


def yui(t, s):
    """2003 年、ゆいレール。鉄道の無い 58 年。"""
    im, d = omap(OKI, t, yui=C.ramp(s, 0.6, 1.2))
    C.pin(d, *OKI.pt(tuple(J['station_xy']['那覇空港'])), '那覇空港', side='l', a=C.ramp(s, 1.5), col=C.RAIL, size=44, dot=11)
    C.shade(im, (40, 150, 820, 900), 0.86)
    d = C.draw(im)
    label(d, (90, 180), 'ゆいレール', 64, C.RAIL)
    big(d, (80, 270), '2003年 開業', 110, a=C.ramp(t, v.at('2003年')))
    if t >= t_58 - 0.3:
        C.timeline(d, 170, 700, 560, 1945, 2003, [(1945, '運行停止'), (2003, 'ゆいレール')], (t - t_58 + 0.2) / 1.6, C.FAR, 50)
        big(d, (80, 660), C.count((t - t_58) / 1.4, 58) + '年', 150, C.FAR, C.ramp(t, t_58))
        label(d, (90, 860), '鉄道の無い時代', 44, a=C.ramp(t, t_58 + 0.6), anchor='lm')
    return im


def question(t, s):
    """沖縄市の駅は戦争で消えたのか → そうではない。嘉手納線の終点は嘉手納。"""
    cam = C.move(OKI, C.Cam(26.33, 127.78, 4200, 1300, 540), s / 2.5)
    im, d = omap(cam, t, yui=0.0)
    C.pin(d, *cam.pt(KADENA), '嘉手納（終点）', side='l', a=C.ramp(t, t_end), col=C.GONE, size=44, dot=12)
    C.pin(d, *cam.pt(CITY['centre']), '沖縄市', side='r', col=C.FAR, size=48, dot=12)
    if t >= t_end + 1.5:
        C.path(d, cam, [KADENA, CITY['centre']], C.WHITE, 5, C.ease((t - t_end - 1.5) / 1.2), dash=(8, 10))
    C.shade(im, (40, 150, 800, 900), 0.86)
    d = C.draw(im)
    if t < t_end:
        label(d, (90, 190), '沖縄市の駅は', 60)
        big(d, (80, 290), '戦争で', 120)
        big(d, (80, 440), '消えた？', 120, C.FAR, C.ramp(s, 1.6, 0.2))
        big(d, (80, 650), 'そうではない', 100, C.WHITE, C.ramp(t, v.at('実は、そうでは')))
    else:
        label(d, (90, 190), '県営鉄道の終点は', 56)
        big(d, (80, 280), '嘉手納', 150, C.GONE)
        label(d, (90, 520), 'いまの沖縄市には', 56, a=C.ramp(t, v.at('いまの沖縄市には')))
        big(d, (80, 610), 'もともと', 100, a=C.ramp(t, v.at('もともと駅が')))
        big(d, (80, 740), '駅が無かった', 100, C.FAR, C.ramp(t, v.at('もともと駅が') + 0.5))
    label(d, (840, 860), '県営鉄道の線は模式図', 40, C.SOFT)
    return im


def today(t, s):
    """2019 年にてだこ浦西まで。いま 17 km、19 駅。沖縄市の中心からは、まだ 13 km。"""
    im, d = omap(OKI, 1e6, yui=1.0)
    C.pin(d, *OKI.pt(TEDAKO), 'てだこ浦西駅', side='l', a=C.ramp(s, 1.2), col=C.RAIL, size=44, dot=12)
    u = C.ease((t - t_13 - 0.8) / 1.8)
    if t >= t_13:
        C.path(d, OKI, [TEDAKO, TOP], C.FAR, 9, u)
        C.pin(d, *OKI.pt(TOP), '沖縄市の中心', side='r', a=1, col=C.FAR, size=44, dot=12)
    C.shade(im, (40, 150, 800, 900), 0.86)
    d = C.draw(im)
    label(d, (90, 180), 'ゆいレール', 64, C.RAIL)
    if t < t_17:
        big(d, (80, 270), '2019年', 130)
        label(d, (90, 460), 'てだこ浦西駅まで延伸', 56, a=C.ramp(s, 1.2))
    elif t < t_13:
        big(d, (80, 270), C.count((t - t_17) / 1.0, 17) + ' km', 150, C.RAIL)
        big(d, (80, 500), C.count((t - v.at('19の駅')) / 0.8, 19) + '駅', 150, C.RAIL, C.ramp(t, v.at('19の駅')))
    else:
        label(d, (90, 290), '沖縄市の中心から', 56)
        label(d, (90, 370), 'いちばん近い駅まで（直線）', 46)
        big(d, (80, 450), C.count(u, 13) + ' km', 220, C.FAR)
    return im


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}  |  県営鉄道は模式図'
C.chapter(4, '沖縄市には、なぜ駅が無い？', [(0, intro, SRC), (t_1914, kenei, SRC), (t_03, yui, SRC), (t_q, question, SRC), (t_19, today, SRC)], v)
