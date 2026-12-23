"""7 章: 駅から遠い町の足は？ 車 (福井 1.67 台、東京 0.4 台)、バス (白糠線の 7 駅が 29 のバス停に)。答えのまとめと結び。

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(7)
T, J, Z = v.T, C.J(), C.Z()
JP = C.Cam(37.9, 137.3, 47, 1250, 540)
KYU = C.Cam(31.47, 130.86, 1050, 1250, 540)
PAC = C.Cam(30.3, 138.0, 62, 990, 430)
MT = (J['farthest'][0]['lon'], J['farthest'][0]['lat'])
ONJUKU, SHIMODA = tuple(J['station_xy']['御宿']), tuple(J['station_xy']['伊豆急下田'])
CHICHI = (142.19375, 27.0958)
KANOYA = C.city('鹿屋市')
FAR10 = Z['dist'] >= 10
EDGES = (1.0, 2.0, 5.0, 10.0)   # 距離の帯の境目 (km)
COLS = np.array([C.WHITE, (188, 184, 190), (128, 124, 134), C.FAR_SOFT, C.FAR], 'f4')[np.digitize(Z['dist'], EDGES)]
ST_ORDER = np.argsort(-Z['st'][:, 0])
t_car, t_tokyo, t_fukui, t_avg, t_1996, t_bus, t_shira, t_trip = T[1], T[2], T[3], T[4], T[5], T[6], T[7], T[8]
t_sum, t_a1, t_a2, t_a3, t_home, t_sub, t_com = T[9], T[10], T[11], T[12], T[13], T[14], T[15]


def legs(t, s):
    """駅から遠い町では、何が足になっているのか。鹿屋市のまわりを見る。"""
    cam = C.move(KYU, C.Cam(31.42, 130.86, 1500, 1250, 540), s / (t_car - 0.0))
    im = C.base(cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], fill=C.mix(C.LAND, C.FAR, 0.3))
    im = C.mesh_dots(im, cam, None, C.WHITE, 0.6)
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    C.shape(d, cam, KANOYA['rings'], line=C.FAR, w=5)
    label(d, (90, 190), '駅から遠い町の', 60)
    big(d, (80, 290), '暮らしの', 120)
    big(d, (80, 440), '足は？', 120, C.FAR, C.ramp(s, 1.8, 0.2))
    return im


def cars(t, s):
    """1 世帯あたりの自家用乗用車。東京都、全国、福井県の棒 (0 から)。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    if t < t_tokyo:
        big(d, (W / 2, 420), '1つ目は', 90, anchor='mm')
        big(d, (W / 2, 620), '車', 300, C.WHITE, C.ramp(s, 0.5, 0.2), 'mm')
        return im
    label(d, (110, 170), '1世帯あたりの自家用乗用車（2025年3月末）', 56)
    items = [('東京都', 0.405, C.WHITE, 1.0, (t - t_tokyo - 0.3) / 1.0), ('福井県', 1.670, C.FAR, C.ramp(t, t_fukui), (t - t_fukui - 0.6) / 1.2),
             ('全国の平均', 1.009, C.SOFT, C.ramp(t, t_avg), (t - t_avg - 0.3) / 1.0)]
    C.rows(d, items, y=270, h=96, gap=56, vmax=2.0, unit='台', fmt='{:.3f}', name_w=420)
    a = C.ramp(t, v.at('東京都の4倍'))
    if t < t_1996:
        big(d, (110, 770), '福井県は東京都の 4.1 倍', 84, C.FAR, a)
    else:
        label(d, (110, 760), '全国で、1世帯に1台に届いた年', 56)
        big(d, (1000, 700), '1996年', 160, a=C.ramp(t, v.at('1996年')))
    return im


def bus(t, s):
    """白糠線: 7 つの駅が 29 か所のバス停に、3 往復が 4 往復に (模式図)。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    if t < t_shira:
        big(d, (W / 2, 420), '2つ目は', 90, anchor='mm')
        big(d, (W / 2, 620), 'バス', 300, C.WHITE, C.ramp(s, 0.5, 0.2), 'mm')
        return im
    label(d, (110, 170), '北海道 白糠線がバスに替わったとき（1983年、模式図）', 56)
    x0, x1 = 300, 1480
    tb = v.at('29か所のバス停')
    for y, n, cnt, col, t0, r in ((360, '鉄道', 7, C.GONE, v.at('7つの駅'), 20), (620, 'バス', 29, C.WHITE, tb, 13)):
        a = C.ramp(t, t0 - 0.3)
        d.line((x0, y, x1, y), fill=C.rgba(col, a), width=6)
        label(d, (110, y), n, 56, a=a, anchor='lm')
        k = int(cnt * C.ease((t - t0) / 1.4))
        for i in range(k):
            x = x0 + (x1 - x0) * i / (cnt - 1)
            d.ellipse((x - r, y - r, x + r, y + r), fill=C.rgba(col))
        big(d, (x1 + 60, y), f'{k}', 120, col, a, 'lm')
        label(d, (x1 + 60 + (80 if cnt == 7 else 150), y + 10), '駅' if cnt == 7 else 'か所', 56, a=a, anchor='lm')
    if t >= t_trip:
        big(d, (240, 730), '1日 3往復', 100, C.GONE, C.ramp(t, t_trip))
        big(d, (900, 730), '→  4往復', 100, C.WHITE, C.ramp(t, v.at('4往復に')))
    return im


def summary(t, s):
    """答えのまとめ。太平洋の地図に、3 つの答えが順に出る。"""
    im = C.rails(C.base(PAC), PAC, a=0.75)
    d = C.draw(im)
    if t >= t_a1:
        C.path(d, PAC, C.arc(ONJUKU, MT), C.FAR, 8, C.ease((t - t_a1) / 1.6))
        C.pin(d, *PAC.pt(MT), '南鳥島', side='l', a=C.ramp(t, t_a1 + 1.4), col=C.FAR, size=56, dot=12)
    if t >= t_a2:
        C.path(d, PAC, C.arc(SHIMODA, CHICHI), C.FAR_SOFT, 6, C.ease((t - t_a2) / 1.0))
        C.pin(d, *PAC.pt(CHICHI), '小笠原村', side='r', a=C.ramp(t, t_a2 + 0.8), col=C.FAR, size=56, dot=12)
    if t >= t_a3:
        x, y = PAC.pt(KANOYA['centre'])
        r = 22 + 30 * (1 - C.ramp(t, t_a3, 0.6))
        d.ellipse((x - r, y - r, x + r, y + r), outline=C.rgba(C.FAR), width=6)
        C.pin(d, x, y, '鹿屋市', side='u', a=C.ramp(t, t_a3 + 0.4), col=C.FAR, size=56, dot=12)
    C.shade(im, (40, 415, 1060, 922), 0.92)
    d = C.draw(im)
    label(d, (80, 150), '日本でいちばん駅から遠い', 56)
    if t < t_a1:
        big(d, (80, 240), '答えは 3つ', 130, a=C.ramp(s, 0.4, 0.3))
        for i in range(3):
            label(d, (90, 500 + i * 162), f'{i + 1}', 84, C.MUTED, C.ramp(s, 0.8 + 0.4 * i), 'lm')
    rows = [(t_a1, '人がいる場所', '南鳥島', '1,785 km'), (t_a2, '住民が暮らす町', '小笠原村', '約900 km'), (t_a3, '人口10万人を超える市', '鹿屋市', '平均22.6 km')]
    for i, (tt, a_, b_, c_) in enumerate(rows):
        a = C.ramp(t, tt)
        y = 422 + i * 164
        label(d, (80, y), a_, 56, C.SOFT, a)
        big(d, (80, y + 58), b_, 80, a=a)
        big(d, (1030, y + 58), c_, 80, C.FAR, a, 'ra')
    return im


def home(t, s):
    """あなたの家から、いちばん近い駅までは何キロ？ 距離の帯で塗った日本。"""
    cam = C.move(PAC, JP, s / 1.6)
    im = C.mesh_dots(C.base(cam), cam, None, COLS, 0.95 * C.ramp(s, 0.4, 1.0), pop=False)
    d = C.draw(im)
    label(d, (90, 190), 'あなたの家から', 60)
    label(d, (90, 270), 'いちばん近い駅まで', 60)
    big(d, (80, 370), '何 km？', 190, C.FAR, C.ramp(t, v.at('何キロ')))
    C.legend(d, 100, 720, [(C.WHITE, '駅から 1 km 未満', 'dot'), (C.FAR, '10 km 以上', 'dot')], 56)
    return im


def outro(t, s):
    """結び。列島に、駅が東から順に灯りつづける。"""
    cam = C.Cam(37.9, 137.3 - 0.05 * s, 47 + 0.6 * s, 1250, 540)
    im = C.mesh_dots(C.base(cam), cam, None, COLS, 0.5, pop=False)
    n = int(len(ST_ORDER) * C.clamp((s % 6.0) / 4.5))
    st = Z['st'][ST_ORDER[:n]]
    im = C.specks(im, cam, st[:, 0], st[:, 1], C.RAIL, 1)
    d = C.draw(im)
    if t < t_com:
        big(d, (80, 250), 'チャンネル登録', 100, a=C.ramp(t, v.at('チャンネル登録')))
        big(d, (80, 400), '高評価', 100, a=C.ramp(t, v.at('高評価')))
        label(d, (90, 570), 'よろしくお願いします', 56, a=C.ramp(t, v.at('よろしく')))
    else:
        label(d, (90, 230), '調べてほしい地理のアイデアは', 56)
        big(d, (80, 330), 'コメント欄へ', 120, C.FAR, C.ramp(t, v.at('ぜひコメント欄')))
    return im


def progress(t):
    if t_car <= t < t_sum:
        return (1 if t < t_bus else 2), 2, '暮らしの足'
    if t_a1 <= t < t_home:
        return 1 + (t >= t_a2) + (t >= t_a3), 3, '答え'


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}  |  {C.CREDIT_CALC}'
C.chapter(7, '駅から遠い町の足は？', [
    (0, legs, SRC), (t_car, cars, '自家用乗用車の世帯当たり普及台数: 自動車検査登録情報協会（令和7年3月末）'), (t_bus, bus, '運輸白書 昭和58年版（運輸省）  |  模式図'),
    (t_sum, summary, SRC), (t_home, home, SRC), (t_sub, outro, SRC)], v, progress)
