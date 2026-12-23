"""6 章: あなたの県では、何%が駅から遠い？ 距離の帯 (1 km 未満 49.8 %、5 km 以上 6.7 %)、47 都道府県の順位。

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W, big, label  # noqa: E402,F401

v = C.chapter_voice(6)
T, J, Z = v.T, C.J(), C.Z()
JP = C.Cam(37.9, 137.3, 47, 1250, 540)
KANTO = C.Cam(35.8, 139.7, 420, 1250, 540)
OKI = C.Cam(26.45, 127.9, 1000, 1300, 540)
DIST = Z['dist']
EDGES = [0, 1, 2, 5, 10, 1e9]
BCOL = [C.WHITE, (188, 184, 190), (128, 124, 134), C.FAR_SOFT, C.FAR]
BNAME = ['1 km 未満', '1〜2 km', '2〜5 km', '5〜10 km', '10 km 以上']
BAND = np.digitize(DIST, EDGES[1:-1])
COLS = np.array(BCOL, 'f4')[BAND]
SHARE = [b['people'] / J['people'] for b in J['bands']]
RANK = sorted(J['prefs'], key=lambda p: -p['share5'])          # 1 位から
PREF = {p['code']: C.mix(C.LAND, C.FAR, (p['share5'] / 0.53) ** 0.6) for p in J['prefs']}
t_cnt, t_calc, t_1, t_2, t_5, t_10, t_cmp = T[1], T[2], T[3], T[4], T[5], T[6], T[7]
t_low, t_low2, t_high, t_3rd, t_2nd, t_1st, t_half, t_iba, t_fuk, t_you = T[8], T[9], T[10], T[11], T[12], T[13], T[14], T[15], T[16], T[17]


def whole(t, s):
    """日本の全体。17 万 8 千のマスが灯り、距離の帯の色に変わる。"""
    cam = C.move(KANTO, JP, s / 2.4)
    im = C.base(cam)
    u = C.ramp(t, t_calc + 0.6, 1.2)
    col = COLS if u >= 1 else (np.array(C.WHITE, 'f4') * (1 - u) + COLS * u)
    im = C.mesh_dots(im, cam, None, col, 0.95, pop=u < 1)
    d = C.draw(im)
    if t < t_calc:
        label(d, (90, 190), '人が住む 1 km 四方のマス', 56, a=C.ramp(t, t_cnt - 0.3))
        big(d, (80, 280), C.count((t - t_cnt - 0.4) / 2.0, 177859), 160, a=C.ramp(t, t_cnt))
        label(d, (90, 480), 'およそ17万8000', 56, a=C.ramp(t, v.at('およそ17万')))
    else:
        label(d, (90, 190), 'いちばん近い駅までの', 56)
        label(d, (90, 260), '直線距離（計算）', 56)
        for i, (c, n) in enumerate(zip(BCOL, BNAME)):
            a = C.ramp(t, t_calc + 0.6 + 0.25 * i)
            d.rectangle((90, 370 + i * 80, 140, 420 + i * 80), fill=C.rgba(c, a))
            label(d, (165, 395 + i * 80), n, 56, a=a, anchor='lm')
    return im


def bands(t, s):
    """距離の帯ごとの人の割合。語りに合わせて、帯が左から足されていく。"""
    k = 0 if t < t_2 else 1 if t < t_5 else 2
    im = C.base(JP)
    if t < t_5:
        sel = BAND <= k
        im = C.mesh_dots(im, JP, ~sel, C.MUTED, 0.25, pop=False)
        im = C.mesh_dots(im, JP, sel, COLS[sel], 0.95, pop=False)
    else:
        sel = BAND >= (3 if t < t_10 else 4)
        im = C.mesh_dots(im, JP, ~sel, C.MUTED, 0.25, pop=False)
        im = C.mesh_dots(im, JP, sel, COLS[sel], 1.0, pop=False)
    d = C.draw(im)
    # 100 % の横棒 (軸は 0 から)
    x0, wbar, y = 90, 760, 720
    label(d, (x0, y - 80), '日本の人口 100 %', 56, C.SOFT)
    x = x0
    for i, sh in enumerate(SHARE):
        t0 = [t_1, t_2, t_5 - 0.6, t_5, t_10][i]
        u = C.ease((t - t0 - 0.3) / 0.9)
        d.rectangle((x, y, x + wbar * sh * u, y + 70), fill=C.rgba(BCOL[i]))
        x += wbar * sh
    d.rectangle((x0, y, x0 + wbar, y + 70), outline=C.rgba(C.SOFT), width=2)
    if t < t_2:
        label(d, (90, 190), '駅から 1 km 未満', 60)
        big(d, (80, 290), C.count((t - t_1 - 0.3) / 1.2, 49.8, '{:.1f}') + '%', 220)
    elif t < t_5:
        label(d, (90, 190), '駅から 2 km 未満', 60)
        big(d, (80, 290), C.count((t - t_2 - 0.2) / 1.0, 77) + '%', 220)
    elif t < t_10:
        label(d, (90, 190), '駅から 5 km 以上  およそ', 60, C.FAR_SOFT)
        big(d, (80, 280), C.count((t - v.at('全国でおよそ840万人') + 0.3) / 1.0, 840) + '万人', 170, C.FAR_SOFT)
        big(d, (80, 490), '6.7%', 120, C.FAR_SOFT, C.ramp(t, v.at('6.7パーセント')))
    else:
        label(d, (90, 190), '駅から 10 km 以上', 60, C.FAR)
        big(d, (80, 280), C.count((t - t_10 - 0.2) / 1.2, 358) + '万人', 190, C.FAR)
    return im


def compare(t, s):
    """47 都道府県でくらべる。北から順に、5 km 以上の人の割合で塗る。"""
    n = int(48 * C.clamp(s / 2.6))
    im = C.base(JP, pref={k: c for k, c in PREF.items() if k <= n})
    d = C.draw(im)
    label(d, (90, 190), '駅から 5 km 以上に住む人の割合', 56)
    big(d, (80, 280), '47都道府県', 120)
    big(d, (80, 430), 'でくらべる', 120, C.FAR, C.ramp(s, 1.4))
    label(d, (90, 820), '色が濃い県ほど、割合が高い', 56, C.SOFT)
    return im


def rank_rows(d, items, title, t):
    """順位の行を大きく並べる。items: [(順位, 出る秒)]。5 行までは 1 列、それより多ければ 2 列。棒は 0 から。"""
    label(d, (70, 140), title, 60, C.SOFT)
    two = len(items) > 5
    wid = 880 if two else 1700
    now = [r for r, tt in items if t >= tt]
    last = max(((tt, r) for r, tt in items if t >= tt), default=(0, None))[1]
    for k, (r, tt) in enumerate(items):
        x, y = 70 + (k // 5) * 920, 236 + (k % 5) * 134
        if r not in now:
            d.rounded_rectangle((x, y + 8, x + wid, y + 116), 10, fill=C.rgba(C.PANEL, 0.6))
            C.text(d, (x + 142, y + 62), f'{r}位', 60, C.MUTED, anchor='rm')
            continue
        p, h = RANK[r - 1], r == (HOT(t) or last)
        d.rounded_rectangle((x, y + 8, x + wid, y + 116), 10, fill=C.rgba(C.PANEL), outline=C.rgba(C.WHITE) if h else None, width=5)
        C.text(d, (x + 142, y + 62), f'{r}位', 60, C.SOFT, anchor='rm')
        C.text(d, (x + 160, y + 62), p['name'], 64, anchor='lm')
        full = wid - 420 - 285
        d.rectangle((x + 420, y + 36, x + 420 + max(4, full * p['share5'] / 0.55), y + 88), fill=C.rgba(C.FAR))
        C.text(d, (x + wid - 16, y + 62), f'{p["share5"] * 100:.1f}%', 80, C.FAR if h else C.WHITE, 'black', 'rm')


def HOT(t):
    return 6 if t >= t_iba else None


def lowest(t, s):
    """割合の低い 5 都府県。語りの順に出る。"""
    im = C.backdrop().copy()
    items = [(47, v.at('東京都、次が')), (46, v.at('次が大阪府')), (45, v.at('神奈川県、埼玉県')), (44, v.at('埼玉県、愛知県')), (43, v.at('愛知県が続き'))]
    rank_rows(C.draw(im), items, '駅から 5 km 以上に住む人の割合が低い', t)
    return im


def highest(t, s):
    """割合の高い 10 県。10 位から 4 位までを続けて出し、3 位からは語りに合わせる。"""
    im = C.backdrop().copy()
    at = {3: t_3rd, 2: t_2nd, 1: t_1st}
    items = [(r, at.get(r, t_high + 0.4 + 0.4 * (10 - r))) for r in range(1, 11)]
    rank_rows(C.draw(im), items, '駅から 5 km 以上に住む人の割合が高い', t)
    return im


KYUSHU = {'福岡県', '佐賀県', '長崎県', '熊本県', '大分県', '宮崎県', '鹿児島県'}


def tiles(t, s):
    """47 都道府県の札を、1 位から順に全部並べる。地の色は割合 (前の地図と同じ色)。はじめは九州の 7 県だけを明るくし、最後に全部を明るくする。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    allon = C.ramp(t, t_you - 0.4, 0.5)
    for r, p in enumerate(RANK, 1):
        x, y = 36 + ((r - 1) % 8) * 232, 126 + ((r - 1) // 8) * 132
        on = 1.0 if p['name'] in KYUSHU else max(0.0, allon)
        col = C.mix(C.PANEL, PREF[p['code']], on)
        hot = p['name'] == '福岡県' and t < t_you
        d.rounded_rectangle((x, y, x + 222, y + 126), 8, fill=C.rgba(col), outline=C.rgba(C.WHITE) if hot else None, width=6)
        fg = C.mix(C.MUTED, C.WHITE, on)
        C.text(d, (x + 111, y + 34), p['name'] if p['name'] == '北海道' else p['name'][:-1], 56, fg, anchor='mm')
        C.text(d, (x + 111, y + 91), f'{r}位', 56, fg, 'black', 'mm')
    label(d, (36 + 7 * 232 + 111, 126 + 5 * 132 + 63), '割合の順', 56, C.SOFT, anchor='mm')
    return im


def half(t, s):
    """沖縄県では 2 人に 1 人が、駅から 5 km 以上。"""
    cam = C.move(C.Cam(27.5, 128.6, 300, 1300, 540), OKI, s / 2.0)
    im = C.base(cam)
    sel = DIST >= 5
    im = C.mesh_dots(im, cam, ~sel, C.WHITE, 0.8)
    im = C.mesh_dots(im, cam, sel, C.FAR, 0.9)
    im = C.stations(C.rails(im, cam), cam)
    d = C.draw(im)
    label(d, (90, 190), '沖縄県', 64)
    big(d, (80, 290), '2人に1人', 160, C.FAR, C.ramp(t, v.at('2人に1人')))
    label(d, (90, 520), '駅から 5 km 以上', 56, a=C.ramp(t, v.at('駅から5キロ以上')))
    C.legend(d, 100, 690, [(C.FAR, '駅から 5 km 以上のマス', 'dot'), (C.WHITE, '5 km 未満のマス', 'dot'), (C.RAIL, 'ゆいレール', 'line')], 56)
    return im


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  {C.CREDIT_CALC}'
NUM = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_CALC}'
C.chapter(6, 'あなたの県では、何%が駅から遠い？', [
    (0, whole, SRC), (t_1, bands, SRC), (t_cmp, compare, SRC), (t_low, lowest, NUM), (t_high, highest, NUM),
    (t_half, half, f'{SRC}  |  {C.CREDIT_OSM}'), (t_iba, highest, NUM), (t_fuk, tiles, NUM)], v)
