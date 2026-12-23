"""5 章: 東京の近くにも、駅の無い市がある？ 武蔵村山市、綾瀬市、神栖市。坂東市と土飯線 (模式図)。消えた鉄道と来なかった鉄道。

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(5)
T, J, Z = v.T, C.J(), C.Z()
JP = C.Cam(37.9, 137.3, 47, 1180, 540)
KANTO = C.Cam(35.76, 139.95, 760, 1250, 540)
TOKYO = (139.767, 35.681)
MM, AY, KM_, BD = C.city('武蔵村山市'), C.city('綾瀬市'), C.city('神栖市'), C.city('坂東市')
NONE, NBB = C.polys('none')
PLAN = np.array([(140.205, 36.072), (139.993, 36.02), (139.795, 36.108), (139.677, 36.066), (139.522, 36.066), (139.403, 35.957), (139.318, 35.856)])
STOPS = ['土浦', '水海道', '境', '久喜', '鴻巣', '坂戸', '飯能']
t_three, t_names = v.at('実は、首都圏にも'), v.at('東京都の武蔵村山市')
t_ay, t_km, t_mm, t_sep, t_bd = v.at('綾瀬市には東海道'), v.at('神栖市にあるのは'), v.at('ただし、武蔵村山市'), v.at('駅が無いことと'), v.at('一方、茨城県の')
t_plan, t_dohan, t_war, t_schema, t_two = v.at('坂東市には、鉄道の計画'), v.at('土浦から埼玉県'), v.at('戦時中に工事'), v.at('画面の線は'), v.at('消えた鉄道と、来なかった')


def cmap(cam, cities=(), dots=False, none=False):
    im = C.base(cam)
    d = C.draw(im)
    if none:
        w, s, e, n = cam.box()
        for r, b in zip(NONE, NBB):
            if b[2] >= w and b[0] <= e and b[3] >= s and b[1] <= n:
                C.shape(d, cam, [r], fill=C.SOFT)
    for c in cities:
        C.shape(d, cam, c['rings'], fill=C.mix(C.LAND, C.WHITE, 0.55))
    if dots:
        im = C.mesh_dots(im, cam, None, C.WHITE, 0.3)
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    for c in cities:
        C.shape(d, cam, c['rings'], line=C.WHITE, w=5)
    return im, d


def far(t, s):
    """駅の無い市は、遠い地方だけの話？ 全国から関東へ寄る。"""
    cam = C.move(JP, KANTO, (s - 0.8) / 2.6)
    im, d = cmap(cam, none=True)
    label(d, (90, 190), '駅の無い市は', 60)
    big(d, (80, 290), '遠い地方', 120)
    big(d, (80, 440), 'だけの話？', 120, C.FAR, C.ramp(s, 1.8, 0.2))
    d.rectangle((90, 838, 130, 878), fill=C.rgba(C.SOFT))
    label(d, (150, 858), '駅の無い市町村', 40, anchor='lm')
    return im


def three(t, s):
    """首都圏の駅の無い市は 3 つ。名前を呼ぶ順に、形が白く浮かぶ。"""
    ks = [('東京都の武蔵村山市', MM, '武蔵村山市', 'l'), ('神奈川県の綾瀬市', AY, '綾瀬市', 'l'), ('茨城県の神栖市', KM_, '神栖市', 'u')]
    on = [c for k, c, n, sd in ks if t >= v.at(k)] if t >= t_names else []
    im, d = cmap(KANTO, on)
    for k, c, n, sd in ks:
        if t >= t_names and t >= v.at(k):
            C.pin(d, *KANTO.pt(c['centre']), n, side=sd, a=C.ramp(t, v.at(k)), col=C.WHITE, size=46, dot=10)
    C.pin(d, *KANTO.pt(TOKYO), '東京駅', side='r', col=C.RAIL, size=40, dot=9)
    label(d, (90, 190), '首都圏の', 60)
    label(d, (90, 270), '駅の無い市', 60)
    big(d, (80, 360), f'{len(on)} / 3' if t >= t_names else '3つ', 220, a=C.ramp(s, 1.4, 0.2))
    return im


def close(t, s):
    """綾瀬市 (新幹線が通る)、神栖市 (貨物の駅だけ、1978 年から 5 年間の旅客列車)。"""
    if t < t_km:
        c, cam0, cam1, t0 = AY, KANTO, C.Cam(AY['centre'][1], AY['centre'][0], 5500, 1300, 540), t_ay
    else:
        c, cam0, cam1, t0 = KM_, C.Cam(AY['centre'][1], AY['centre'][0], 5500, 1300, 540), C.Cam(35.87, 140.68, 3200, 1300, 540), t_km
    cam = C.move(cam0, cam1, (t - t0) / 1.8)
    im, d = cmap(cam, [c])
    C.shade(im, (40, 150, 800, 900), 0.86)
    d = C.draw(im)
    if t < t_km:
        big(d, (80, 180), '綾瀬市', 150)
        label(d, (90, 400), '神奈川県  8.4万人', 52)
        label(d, (90, 540), '東海道新幹線が通る', 56, C.RAIL, C.ramp(t, v.at('東海道新幹線が')))
        big(d, (80, 640), '駅は無い', 110, C.FAR, C.ramp(t, v.at('駅はありません')))
    else:
        big(d, (80, 180), '神栖市', 150)
        label(d, (90, 400), '茨城県  9.5万人', 52)
        if t < v.at('神栖市の線路では'):
            big(d, (80, 560), '貨物の駅だけ', 96, C.RAIL, C.ramp(t, v.at('貨物の駅')))
        else:
            label(d, (90, 540), '旅客列車が走ったのは', 52)
            big(d, (80, 620), '1978年から', 96, a=C.ramp(t, v.at('1978年から')))
            big(d, (80, 750), '5年間だけ', 96, C.GONE, C.ramp(t, v.at('5年間だけ')))
    return im


MMCAM = C.Cam(MM['centre'][1], MM['centre'][0], 5500, 1300, 540)
_st = Z['st'].astype('f8')
NEAR = _st[np.argsort(np.hypot((_st[:, 0] - MM['centre'][0]) * 90, (_st[:, 1] - MM['centre'][1]) * 111))[:5]]


def musashi(t, s):
    """武蔵村山市: 駅は無いが、隣の市の駅がすぐ近く。平均 1.7 km。モノレールの延伸計画。"""
    cam = C.move(C.Cam(35.87, 140.68, 3200, 1300, 540), MMCAM, s / 2.0)
    im, d = cmap(cam, [MM])
    t2 = v.at('隣の市の駅が')
    if t >= t2:
        for i, p in enumerate(NEAR):
            C.path(d, cam, [MM['centre'], p], C.RAIL, 6, C.ease((t - t2 - 0.25 * i) / 0.9))
    C.shade(im, (40, 150, 800, 900), 0.86)
    d = C.draw(im)
    big(d, (80, 180), '武蔵村山市', 110)
    label(d, (90, 340), '東京都  7.1万人', 52)
    t3 = v.at('武蔵村山市には、多摩')
    if t < t3:
        label(d, (90, 480), '住民から駅まで 平均', 52, a=C.ramp(t, v.at('平均1.7キロ') - 0.6))
        big(d, (80, 560), '1.7 km', 190, C.RAIL, C.ramp(t, v.at('平均1.7キロ')))
        label(d, (90, 800), '隣の市の駅が近い', 52, a=C.ramp(t, t2))
    else:
        label(d, (90, 480), '多摩都市モノレールが', 52)
        big(d, (80, 560), '延びる計画', 110, C.RAIL, C.ramp(t, v.at('延びる計画')))
    return im


def separate(t, s):
    """駅が無いことと、駅から遠いことは別。4 つの市の平均の距離を、同じ物差しで並べる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    label(d, (110, 170), '駅の無い市  住民から駅までの平均の直線距離（計算）', 46)
    items = [(n, c['mean_km'], col, 1.0, (s - 0.25 * i) / 1.0) for i, (n, c, col) in enumerate((('武蔵村山市', MM, C.RAIL), ('綾瀬市', AY, C.RAIL), ('神栖市', KM_, C.RAIL), ('鹿屋市', C.city('鹿屋市'), C.FAR)))]
    C.rows(d, items, y=270, h=90, gap=60, vmax=25, unit=' km', fmt='{:.1f}', name_w=420)
    return im


BDCAM = C.Cam(36.0, 139.88, 1500, 1300, 540)
WIDE = C.Cam(35.97, 139.76, 900, 1220, 540)


def bando(t, s):
    """坂東市: 都心から 40 km ほどなのに、平均 7.9 km。"""
    cam = C.move(KANTO, BDCAM, s / 2.2)
    im, d = cmap(cam, [BD], dots=True)
    C.path(d, cam, C.around(TOKYO, 40), C.WHITE, 4, C.ease((t - v.at('都心から40キロ') + 0.3) / 1.5), dash=(10, 10))
    C.shade(im, (40, 150, 800, 900), 0.86)
    d = C.draw(im)
    big(d, (80, 180), '坂東市', 150)
    label(d, (90, 400), '茨城県  5.2万人', 52)
    label(d, (90, 500), '東京駅から 40 km の円の近く', 46, a=C.ramp(t, v.at('都心から40キロ')))
    a = C.ramp(t, v.at('駅まで平均7.9'))
    label(d, (90, 610), '住民から駅まで 平均', 52, a=a)
    big(d, (80, 680), '7.9 km', 170, C.FAR, a)
    return im


def plan(t, s):
    """土飯線 (模式図)。土浦から飯能へ点線が伸び、戦時中の工事のあと、完成しなかった。"""
    cam = C.move(BDCAM, WIDE, (t - t_plan) / 2.2)
    im, d = cmap(cam, [BD])
    f = C.ease((t - t_dohan) / 3.2)
    C.path(d, cam, PLAN, C.GONE, 9, f, dash=(6, 13))
    if t >= t_dohan:
        for i, (p, n) in enumerate(zip(PLAN, STOPS)):
            if n in ('土浦', '飯能'):
                C.pin(d, *cam.pt(p), n, side='u', a=C.ramp(t, t_dohan + (0.2 if n == '土浦' else 2.6)), col=C.GONE, size=44, dot=11)
            elif f > i / 6:
                C.pin(d, *cam.pt(p), '', col=C.GONE, dot=8)
    C.pin(d, *cam.pt(BD['centre']), '坂東市', side='d', col=C.WHITE, size=44, dot=10)
    C.shade(im, (40, 150, 760, 900), 0.86)
    d = C.draw(im)
    if t < t_dohan:
        label(d, (90, 190), '坂東市には', 60)
        big(d, (80, 290), '鉄道の計画', 110, C.GONE)
        big(d, (80, 430), 'があった', 110)
    elif t < t_war:
        label(d, (90, 190), '土浦 〜 飯能', 56)
        big(d, (80, 280), '土飯線', 170, C.GONE)
        label(d, (90, 520), '鉄道敷設法の予定線', 48, a=C.ramp(t, t_dohan + 1.0))
    elif t < t_schema:
        label(d, (90, 190), '戦時中に工事が始まった', 52)
        label(d, (90, 260), 'とされるが', 52)
        big(d, (80, 360), '完成せず', 150, C.GONE, C.ramp(t, v.at('線路は完成')))
    else:
        label(d, (90, 190), '画面の線は', 56)
        big(d, (80, 280), '模式図', 170)
        label(d, (90, 500), '経由地を直線で結んだ線', 48)
        label(d, (90, 580), '土浦、水海道、境、久喜、', 44, C.GONE)
        label(d, (90, 650), '鴻巣、坂戸、飯能', 44, C.GONE)
        label(d, (90, 750), '当時の計画の線そのもの', 44, C.SOFT)
        label(d, (90, 815), 'ではありません', 44, C.SOFT)
    return im


OSCAM = C.Cam(31.50, 130.88, 950, 480, 560)
BDHALF = C.Cam(35.98, 139.78, 640, 1440, 560)


def two(t, s):
    """消えた鉄道 (大隅線) と、来なかった鉄道 (土飯線) を、左右に並べる。"""
    L = C.base(OSCAM)
    dl = C.draw(L)
    C.shape(dl, OSCAM, C.city('鹿屋市')['rings'], fill=C.mix(C.LAND, C.FAR, 0.3), line=C.FAR, w=4)
    u = C.ease((s - 0.2) / 1.8)
    for r in C.osumi():
        C.path(dl, OSCAM, r, C.GONE, 7, 1, dash=(14, 4 + 10 * u) if u > 0.05 else None)
    R = C.rails(C.base(BDHALF), BDHALF, a=0.5)
    dr = C.draw(R)
    C.shape(dr, BDHALF, BD['rings'], fill=C.mix(C.LAND, C.WHITE, 0.5), line=C.WHITE, w=4)
    C.path(dr, BDHALF, PLAN, C.GONE, 8, C.ease((t - v.at('来なかった鉄道')) / 1.6), dash=(6, 13))
    im = Image.new('RGB', (W, H), C.BG)
    im.paste(L.crop((0, 0, W // 2, H)), (0, 0))
    im.paste(R.crop((W // 2, 0, W, H)), (W // 2, 0))
    d = C.draw(im)
    d.rectangle((W // 2 - 4, 110, W // 2 + 4, 940), fill=C.rgba(C.WHITE))
    big(d, (480, 210), '消えた鉄道', 96, C.GONE, anchor='mm')
    label(d, (480, 300), '鹿屋市と大隅線', 48, anchor='mm')
    a = C.ramp(t, v.at('来なかった鉄道'))
    big(d, (1440, 210), '来なかった鉄道', 96, C.GONE, a, 'mm')
    label(d, (1440, 300), '坂東市と土飯線（模式図）', 48, a=a, anchor='mm')
    a = C.ramp(t, v.at('2つの歴史'))
    big(d, (W / 2, 840), '2つの歴史', 110, a=a, anchor='mm')
    return im


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}'
C.chapter(5, '東京の近くにも、駅の無い市がある？', [
    (0, far, SRC), (t_three, three, SRC), (t_ay, close, SRC), (t_mm, musashi, SRC), (t_sep, separate, f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_CALC}'),
    (t_bd, bando, SRC), (t_plan, plan, f'{SRC}  |  土飯線は経由地を結んだ模式図'), (t_two, two, f'{C.CREDIT_LAND}  |  線路と廃線: © OpenStreetMap contributors  |  土飯線は模式図')], v)
