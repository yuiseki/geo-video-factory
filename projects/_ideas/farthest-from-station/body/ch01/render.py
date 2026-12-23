"""1 章: 住民が暮らす町では、どこがいちばん遠い？ 南鳥島の暮らし、小笠原村 (父島 900 km、母島 950 km)、直線距離の断り。

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(1)
T, J, Z = v.T, C.J(), C.Z()
MT = (J['farthest'][0]['lon'], J['farthest'][0]['lat'])
ONJUKU, SHIMODA = tuple(J['station_xy']['御宿']), tuple(J['station_xy']['伊豆急下田'])
TOKYO, TAKESHIBA = (139.767, 35.681), (139.762, 35.655)
CHICHI, HAHA = (142.19375, 27.0958), (142.15625, 26.6375)
KM_C, KM_H = C.km(CHICHI, SHIMODA), C.km(HAHA, SHIMODA)
LINE = C.arc(ONJUKU, MT)
PAC = C.Cam(30.3, 138.0, 62, 960, 520)       # 冒頭の終わりと同じ地図
EAST = C.Cam(29.75, 146.5, 64, 1150, 520)
ISLE = C.Cam(MT[1] - 0.001, MT[0] - 0.004, 26000, 1250, 540)
OGA = C.Cam(31.3, 140.6, 80, 1250, 510)
JP = C.Cam(37.9, 137.3, 47, 1180, 540)


def sea(cam):
    return C.rails(C.base(cam), cam, a=0.75)


def far_line(im, cam, name='南鳥島'):
    d = C.draw(im)
    C.path(d, cam, LINE, C.FAR, 8)
    C.pin(d, *cam.pt(ONJUKU), '', col=C.RAIL, dot=10)
    C.pin(d, *cam.pt(MT), name, side='l', col=C.FAR, size=46, dot=12)
    return d


def staff(t, s):
    """冒頭と同じ太平洋の地図から、南鳥島の形まで寄る。"""
    cam = C.move(PAC, ISLE, (s - 0.6) / 2.6)
    im = sea(cam) if cam.k < 400 else C.base(cam, land=C.mix(C.LAND, C.FAR, 0.4))
    d = far_line(im, cam, '南鳥島' if cam.k < 2000 else '') if cam.k < 2000 else C.draw(im)
    a = C.ramp(t, v.at('気象庁などの職員'))
    label(d, (90, 190), '南鳥島にいるのは', 60, a=a)
    big(d, (80, 280), '気象庁などの', 100, a=a)
    big(d, (80, 410), '職員だけ', 100, a=a)
    a = C.ramp(t, v.at('一般の人は'))
    big(d, (80, 620), '一般の人は', 84, C.FAR, a)
    big(d, (80, 730), '上陸できない', 84, C.FAR, a)
    return im


def supply(t, s):
    """週に 1 度の航空機 (線は模式図)。"""
    cam = C.move(ISLE, EAST, s / 1.4)
    im = sea(cam)
    d = C.draw(im)
    C.pin(d, *cam.pt(MT), '南鳥島', side='l', col=C.FAR, size=46, dot=12)
    u = ((s - 1.0) / 2.6) % 1.0 if s > 1.0 else 0
    C.path(d, cam, LINE, C.WHITE, 5, 1, dash=(10, 14))
    x, y = cam.pt(LINE[int(u * (len(LINE) - 1))])
    d.polygon([(x + 22, y + 4), (x - 16, y - 12), (x - 16, y + 18)], fill=C.rgba(C.WHITE))
    label(d, (90, 190), '食料と物資は', 60)
    big(d, (80, 280), '週に1度', 150, C.WHITE, C.ramp(t, v.at('週に1度')))
    label(d, (90, 500), '自衛隊の航空機', 60, a=C.ramp(t, v.at('自衛隊の')))
    label(d, (90, 820), '航空機の線は模式図', 40, C.SOFT)
    return im


def where(t, s):
    """住民が暮らす町では？ 伊豆と小笠原が入る地図へ移る。"""
    cam = C.move(EAST, OGA, s / 2.2)
    im = sea(cam)
    d = C.draw(im)
    label(d, (90, 190), '住民が暮らす町では', 60)
    big(d, (80, 290), 'どこが', 130)
    big(d, (80, 450), '遠い？', 130, C.FAR, C.ramp(s, 1.6, 0.2))
    return im


def ogasawara(t, s):
    """答えは小笠原村。父島 900 km、母島 950 km の線が、順に伸びる。"""
    im = sea(OGA)
    d = C.draw(im)
    tc, th = v.at('父島から、いちばん'), v.at('母島からは')
    C.pin(d, *OGA.pt(SHIMODA), '伊豆急下田駅', side='l', a=C.ramp(t, v.at('伊豆急下田駅')), col=C.RAIL, size=44, dot=11)
    uc = C.ease((t - tc - 1.2) / 2.2)
    uh = C.ease((t - th - 0.2) / 1.6)
    if t > tc:
        C.path(d, OGA, C.arc(SHIMODA, CHICHI), C.FAR, 8, uc)
    if t > th:
        C.path(d, OGA, C.arc(SHIMODA, HAHA), C.FAR_SOFT, 6, uh)
    C.pin(d, *OGA.pt(CHICHI), '父島', side='r', col=C.FAR, size=46, dot=11, sub=f'{round(KM_C * uc, -1):,.0f} km' if t > tc + 1.2 else '')
    C.pin(d, *OGA.pt(HAHA), '母島', side='l', a=C.ramp(t, th - 0.2), col=C.FAR, size=46, dot=11, sub=f'{round(KM_H * uh, -1):,.0f} km' if t > th else '')
    label(d, (90, 190), '住民が暮らす、いちばん遠い町', 50)
    big(d, (80, 280), '小笠原村', 150, C.FAR, C.ramp(t, v.at('小笠原村です') - 0.2, 0.2))
    label(d, (90, 500), '東京都', 60, a=C.ramp(t, v.at('同じ東京都')))
    a = C.ramp(t, tc + 1.0)
    label(d, (90, 640), '最寄りの駅まで（計算）', 46, a=a)
    tp = v.at('父島と母島には')
    if t < tp:
        big(d, (80, 710), f'約 {900 if t < th + 0.6 else 950} km', 120, C.FAR, a)
    else:
        C.shade(im, (60, 600, 800, 900), 1.0)
        d = C.draw(im)
        label(d, (90, 640), '父島と母島に暮らす人', 46)
        big(d, (80, 710), '約' + C.count((t - tp - 0.8) / 1.2, 2600) + '人', 120)
    return im


def ship(t, s):
    """竹芝から 24 時間の船。点が航路 (模式図) を進み、時間が数え上がる。"""
    im = sea(OGA)
    d = C.draw(im)
    route = C.arc(TAKESHIBA, CHICHI)
    u = ((s - 0.5) / 3.0) % 1.0 if s > 3.5 else C.ease((s - 0.5) / 3.0)
    C.path(d, OGA, route, C.WHITE, 6, 1 if s > 3.5 else u, dash=(14, 10))
    x, y = OGA.pt(route[int(u * (len(route) - 1))])
    d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=C.rgba(C.WHITE))
    C.pin(d, *OGA.pt(TAKESHIBA), '東京・竹芝', side='l', col=C.WHITE, size=44, dot=10)
    C.pin(d, *OGA.pt(CHICHI), '父島', side='r', col=C.FAR, size=46, dot=11)
    label(d, (90, 190), '父島へ行く手段は', 60)
    big(d, (80, 280), '船だけ', 130)
    big(d, (80, 450), f'{24 * (1 if s > 3.5 else u):.0f}時間', 190, C.WHITE)
    a = C.ramp(t, v.at('船が出るのは'))
    label(d, (90, 720), '船が出るのは', 50, a=a)
    big(d, (80, 780), 'ほぼ週に1便', 84, a=C.ramp(t, v.at('ほぼ1週間')))
    label(d, (700, 860), '船の線は模式図', 40, C.SOFT)
    return im


def straight(t, s):
    """この動画の距離は直線距離。道のりではない (模式図)。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    a, b = (360, 620), (1560, 620)
    u = C.ease(s / 1.2)
    d.line((a[0], a[1], a[0] + (b[0] - a[0]) * u, a[1]), fill=C.rgba(C.FAR), width=12)
    q = C.ease((t - v.at('道のりでは')) / 1.3)
    xs = np.linspace(a[0], a[0] + (b[0] - a[0]) * q, 80)
    if q > 0.02:
        d.line([(x, 620 - 150 * np.sin((x - a[0]) / 1200 * np.pi * 3) * np.sin((x - a[0]) / 1200 * np.pi)) for x in xs], fill=C.rgba(C.MUTED), width=8)
    for p, n in ((a, '家'), (b, '駅')):
        d.ellipse((p[0] - 26, p[1] - 26, p[0] + 26, p[1] + 26), fill=C.rgba(C.RAIL if n == '駅' else C.WHITE))
        label(d, (p[0], p[1] + 80), n, 64, anchor='mm')
    big(d, (W / 2, 250), 'すべて直線距離', 130, C.FAR, anchor='mm')
    aa = C.ramp(t, v.at('道のりでは'))
    label(d, (W / 2, 400), '道のりではありません', 72, C.SOFT, aa, 'mm')
    label(d, (W / 2, 840), '模式図', 40, C.SOFT, anchor='mm')
    return im


def cities(t, s):
    """何万人もが暮らす市では？ 列島に、人の多いマスが灯る。"""
    cam = C.move(OGA, JP, s / 1.8)
    im = C.mesh_dots(sea(cam), cam, None, C.WHITE, C.ramp(s, 0.4, 1.0))
    d = C.draw(im)
    label(d, (90, 190), '何万人もが暮らす市では', 56)
    big(d, (80, 290), 'どこが', 130)
    big(d, (80, 450), '遠い？', 130, C.FAR, C.ramp(s, 2.2, 0.2))
    return im


SRC = f'{C.CREDIT_BASE}  |  {C.CREDIT_OSM}'
C.chapter(1, '住民が暮らす町では、どこがいちばん遠い？', [
    (0, staff, f'南鳥島: 気象庁 南鳥島気象観測所「よくある質問」  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}'),
    (T[1], supply, f'南鳥島: 気象庁 南鳥島気象観測所「よくある質問」  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}'),
    (T[2], where, SRC), (T[3], ogasawara, SRC),
    (v.at('父島へ行く手段'), ship, f'船: 東京都公式観光サイト GO TOKYO「父島」  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}'),
    (v.at('この動画の距離'), straight, '模式図'), (v.at('では、何万人も'), cities, SRC)], v)
