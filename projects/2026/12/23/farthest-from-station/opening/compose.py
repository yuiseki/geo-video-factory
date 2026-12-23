"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

Shorts の文法で作る: 上に題の問いを出し続け、字幕は大きく 1 行。画は「地図に線が伸びる」「大きな数字」「2 つを比べる」の 3 種だけ。
3 つの輪: (1) 東京都なのに 1,785 km → 半分は 1 km 以内、358 万人は 10 km 以上。(2) 島はどこ → 南鳥島、上海と同じ → 9 人。
(3) 大勢が暮らす町では → 14 万人で駅 0 → 消えた鉄道と来なかった鉄道、あなたの県。終わりは 1 章と同じ太平洋の地図。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import W, H  # noqa: E402,F401

v = C.Voice(HERE / 'out')
J, Z = C.J(), C.Z()
T = [l['start'] for l in v.lines] + [v.total]
MT = (J['farthest'][0]['lon'], J['farthest'][0]['lat'])
ONJUKU = tuple(J['station_xy']['御宿'])
TOKYO, SHANGHAI = (139.767, 35.681), (121.47, 31.23)
KM = J['farthest'][0]['km']
KM_SH = C.km(TOKYO, SHANGHAI)
LINE, LINE_SH = C.arc(ONJUKU, MT), C.arc(TOKYO, SHANGHAI)

PAC = C.Cam(30.3, 138.0, 62, 960, 490)      # 上海から南鳥島まで
JP = C.Cam(37.9, 137.3, 47, 1180, 520)      # 日本列島 (左に数字を置く)
KANTO = C.Cam(35.72, 139.72, 760, 1250, 520)
EAST = C.Cam(29.75, 146.5, 64, 1080, 500)     # 御宿駅と南鳥島
ISLE = C.Cam(MT[1] - 0.001, MT[0] - 0.004, 26000, 1250, 520)
OSUMI = C.Cam(31.50, 130.86, 900, 480, 540)
BANDO = C.Cam(35.98, 139.78, 640, 1440, 540)
ST_ORDER = np.argsort(-Z['st'][:, 0])        # 駅を東から順に灯す
FAR10 = Z['dist'] >= 10
NEAR1 = Z['dist'] < 1
SHARE = {p['code']: p['share5'] for p in J['prefs']}
PREF = {k: C.mix(C.LAND, C.FAR, (s / 0.53) ** 0.6) for k, s in SHARE.items()}


def big(d, xy, s, size, col=C.WHITE, a=1.0, anchor='la'):
    C.text(d, xy, s, size, col, 'black', anchor, a, stroke=10)


def label(d, xy, s, size=56, col=C.WHITE, a=1.0, anchor='la'):
    C.text(d, xy, s, size, col, 'sans', anchor, a, stroke=8)


def ocean(cam, rail=True):
    im = C.base(cam)
    return C.rails(im, cam, a=0.75) if rail else im


def far_line(im, cam, f, name=None, a=1.0):
    d = C.draw(im)
    C.path(d, cam, LINE, C.FAR, 9, f)
    C.pin(d, *cam.pt(ONJUKU), '', col=C.RAIL, dot=11)
    if f >= 0.999:
        C.pin(d, *cam.pt(MT), name or '', side='l', col=C.FAR, size=56, dot=14, a=a)
    return d


def s1(t, s):
    """東京都なのに 1,785 km: 駅から島へ線が伸び、数が上がって止まる。"""
    u = s / 2.3
    im = ocean(PAC)
    d = far_line(im, PAC, C.ease(u))
    C.pin(d, *PAC.pt(TOKYO), '東京', side='l', col=C.WHITE, size=56, dot=9)
    label(d, (90, 520), 'いちばん近い駅まで', 60)
    big(d, (80, 600), C.count(u, KM) + ' km', 200, C.FAR)
    return im


def s2(t, s):
    """題の問い: 太平洋から日本列島へ寄り、人の住むマスが灯る。"""
    cam = C.move(PAC, JP, s / (T[2] - T[1]))
    im = ocean(cam)
    im = C.mesh_dots(im, cam, a=0.9 * C.ramp(s, 0.5, 1.2))
    d = C.draw(im)
    big(d, (90, 200), 'どこ？', 200, C.FAR, C.ramp(s, 1.3, 0.25))
    return im


def s3(t, s):
    """8,789 か所の駅が、東から順に灯る。"""
    u = C.clamp(s / 1.9)
    n = int(len(ST_ORDER) * C.ease(u))
    places = int(J['station_places'] * C.ease(u))  # 乗り換え駅は 1 つにまとめて数える
    im = C.base(JP)
    st = Z['st'][ST_ORDER[:n]]
    im = C.specks(im, JP, st[:, 0], st[:, 1], C.RAIL, 1)
    d = C.draw(im)
    label(d, (90, 180), '全国の駅', 64)
    big(d, (80, 260), f'{places:,}', 200, C.RAIL)
    label(d, (90, 545), 'すべての駅から', 56, a=C.ramp(s, 2.0))
    label(d, (90, 625), '直線距離を計算', 56, a=C.ramp(s, 2.0))
    return im


def s4(t, s):
    """半分は 1 km 以内: 関東に寄り、駅のまわり 1 km のマスだけが白く残る。"""
    cam = C.move(JP, KANTO, s / 1.6)
    im = C.base(cam)
    im = C.mesh_dots(im, cam, ~NEAR1, C.MUTED, 0.55 * (1 - 0.7 * C.ramp(s, 1.4, 0.8)))
    im = C.mesh_dots(im, cam, NEAR1, C.WHITE, 0.95)
    im = C.stations(im, cam, r=2 if cam.k > 300 else 0)
    C.shade(im, (0, 130, 800, 900), 0.78)
    d = C.draw(im)
    label(d, (90, 170), '日本人の半分は', 64)
    big(d, (80, 250), '駅から', 110)
    big(d, (80, 390), '1 km', 250, C.RAIL, C.ramp(s, 0.5, 0.25))
    label(d, (90, 700), '以内に住む（計算）', 64, a=C.ramp(s, 1.2))
    C.hbar(d, 90, 800, 620, 44, 0.5 * C.ease((s - 1.4) / 0.9), C.WHITE)
    return im


def s5(t, s):
    """それでも 358 万人は 10 km 以上: 列島に引き、遠いマスが朱で残る。"""
    cam = C.move(KANTO, JP, s / 1.3)
    im = C.base(cam)
    im = C.mesh_dots(im, cam, ~FAR10, C.MUTED, 0.45)
    im = C.mesh_dots(im, cam, FAR10, C.FAR, C.ramp(s, 0.6, 0.5), pop=False)
    d = C.draw(im)
    u = (s - 0.7) / 1.5
    label(d, (90, 180), '駅まで 10 km 以上', 64, C.FAR)
    big(d, (80, 270), C.count(u, 358) + '万人', 190, C.FAR, C.ramp(s, 0.7, 0.2))
    return im


def s6(t, s):
    """では 1,785 km の島は: 太平洋へ引き、線がもう一度、東へ伸びる。"""
    d6 = T[6] - T[5]
    cam = C.move(JP, EAST, s / 1.6)
    im = ocean(cam)
    d = far_line(im, cam, C.ease((s - 0.9) / (d6 - 1.2)))
    big(d, (90, 520), '1,785 km', 160, C.FAR)
    big(d, (90, 710), 'の島は、どこ？', 100, a=C.ramp(s, 0.5))
    return im


def s7(t, s):
    """答えは南鳥島。"""
    im = ocean(EAST)
    d = far_line(im, EAST, 1, '南鳥島')
    x, y = EAST.pt(MT)
    r = 30 + 26 * (1 - C.ramp(s, 0, 0.5)) + 6 * np.sin(s * 5)
    d.ellipse((x - r, y - r, x + r, y + r), outline=C.rgba(C.FAR), width=7)
    big(d, (90, 480), '南鳥島', 210, C.FAR, C.ramp(s, 0.9, 0.2))
    label(d, (100, 760), '東京都小笠原村', 64, a=C.ramp(s, 1.4))
    return im


def s8(t, s):
    """いちばん近い駅は御宿駅: 島から駅へ、点が線の上を走る。"""
    im = ocean(EAST)
    d = far_line(im, EAST, 1, '南鳥島')
    u = C.ease(s / 1.8)
    p = LINE[::-1][min(len(LINE) - 1, int(u * (len(LINE) - 1)))]
    x, y = EAST.pt(p)
    d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=C.rgba(C.WHITE))
    C.pin(d, *EAST.pt(ONJUKU), '御宿駅', '千葉県', 'd', C.ramp(s, 1.5, 0.25), C.RAIL, 56, 14)
    mx, my = EAST.pt(LINE[len(LINE) // 2])
    big(d, (mx, my + 90), '1,785 km', 110, C.FAR, anchor='mm')
    return im


def s9(t, s):
    """東京から上海までと、ほぼ同じ: 2 本の線と、2 本の棒。"""
    cam = C.move(EAST, PAC, s / 0.9)
    im = ocean(cam)
    d = far_line(im, cam, 1, '南鳥島')
    u = C.ease((s - 0.7) / 1.4)
    C.path(d, cam, LINE_SH, C.WHITE, 9, u)
    C.pin(d, *cam.pt(TOKYO), '', col=C.WHITE, dot=9)
    C.pin(d, *cam.pt(SHANGHAI), '上海', '', 'r', C.ramp(s, 2.0, 0.2), C.WHITE, 56, 12)
    C.shade(im, (40, 600, 1330, 890), 0.85 * C.ramp(s, 0.4))
    d = C.draw(im)
    for y, n, val, col, t0 in ((630, '南鳥島 → 御宿駅', KM, C.FAR, 0.4), (760, '東京 → 上海', KM_SH, C.WHITE, 0.9)):
        q = C.ease((s - t0) / 1.2)
        label(d, (70, y + 50), n, 56, a=C.ramp(s, t0), anchor='lm')
        C.hbar(d, 570, y + 16, 390, 68, val / 2000 * q, col, C.ramp(s, t0))
        big(d, (990, y + 50), f'{val * q:,.0f} km', 80, col, C.ramp(s, t0), 'lm')
    return im


def s10(t, s):
    """ただし 9 人: 島の形まで寄る。"""
    cam = C.move(PAC, ISLE, s / 1.4)
    im = C.base(cam, land=C.mix(C.LAND, C.FAR, 0.45 * C.ramp(s, 0.9)))
    d = C.draw(im)
    if cam.k < 2000:
        C.path(d, cam, LINE, C.FAR, 9)
        C.pin(d, *cam.pt(MT), '', col=C.FAR, dot=12)
    label(d, (90, 180), '南鳥島に数えられた人', 68)
    big(d, (80, 270), '9人', 330, C.FAR, C.ramp(s, 1.0, 0.2))
    label(d, (90, 720), '2020年 国勢調査', 56, a=C.ramp(s, 2.0))
    return im


def s11(t, s):
    """では大勢が暮らす町では: 列島へ引き、人の多いマスほど明るく灯る。"""
    cam = C.move(PAC, JP, s / 1.5)
    im = C.base(cam)
    im = C.mesh_dots(im, cam, None, C.WHITE, C.ramp(s, 0.3, 0.8))
    d = C.draw(im)
    label(d, (90, 190), '大勢が暮らす町では', 68, a=C.ramp(s, 0.6))
    big(d, (80, 290), 'どこ？', 200, C.FAR, C.ramp(s, 1.8, 0.2))
    return im


OKI = C.city('沖縄市')
SIL = C.Cam(OKI['centre'][1], OKI['centre'][0], 5200, 1380, 520)


def s12(t, s):
    """人口 14 万人なのに駅 0: 市の形 (名前は 2 章で出す) と、2 つの数字。"""
    im = Image.new('RGB', (W, H), C.SEA)
    d = C.draw(im)
    C.shape(d, SIL, OKI['rings'], fill=C.LAND)
    m = Z['muni'] == J['muni_names'].index('沖縄県|沖縄市')
    im = C.mesh_dots(im, SIL, m, C.WHITE, C.ramp(s, 0.1, 0.6))
    d = C.draw(im)
    C.shape(d, SIL, OKI['rings'], line=C.FAR, w=7)
    label(d, (90, 180), '人口', 68)
    big(d, (80, 260), C.count(s / 1.2, 14) + '万人', 200)
    a = C.ramp(s, 1.9, 0.2)
    label(d, (90, 560), '駅の数', 68, a=a)
    big(d, (80, 640), '0', 230, C.FAR, a)
    return im


def s13(t, s):
    """消えた鉄道と、来なかった鉄道を、左右に並べる。"""
    d13 = T[13] - T[12]
    L = C.base(OSUMI)
    dl = C.draw(L)
    u = C.ease((s - 0.2) / 1.6)
    for r in OLD:
        C.path(dl, OSUMI, r, C.mix(C.RAIL, C.GONE, u), 7, 1, dash=(14, 4 + 12 * u) if u > 0.05 else None)
    R = C.base(BANDO)
    R = C.rails(R, BANDO, a=0.55)
    dr = C.draw(R)
    C.path(dr, BANDO, PLAN, C.GONE, 8, C.ease((s - d13 * 0.45) / 1.4), dash=(5, 12))
    im = Image.new('RGB', (W, H), C.BG)
    im.paste(L.crop((0, 0, W // 2, H)), (0, 0))
    im.paste(R.crop((W // 2, 0, W, H)), (W // 2, 0))
    d = C.draw(im)
    d.rectangle((W // 2 - 4, 130, W // 2 + 4, 900), fill=C.rgba(C.WHITE))
    big(d, (480, 210), '消えた鉄道', 100, C.GONE, anchor='mm')
    big(d, (1440, 210), '来なかった鉄道', 100, C.GONE, C.ramp(s, d13 * 0.42, 0.2), 'mm')
    return im


OLD = C.osumi()
PLAN = np.array([(140.205, 36.072), (139.993, 36.02), (139.795, 36.108), (139.677, 36.066), (139.522, 36.066), (139.403, 35.957), (139.318, 35.856)])


def s14(t, s):
    """この動画では: 列島に、駅から遠いマスと線路を重ねる。"""
    cam = C.move(C.Cam(33.0, 131.5, 150, 1180, 520), JP, s / (T[14] - T[13]))
    im = ocean(cam)
    im = C.mesh_dots(im, cam, FAR10, C.FAR, 0.95, pop=False)
    d = C.draw(im)
    label(d, (90, 190), '駅から遠い町を', 72)
    big(d, (80, 290), '地図でたどる', 120, C.FAR, C.ramp(s, 1.0))
    return im


def s15(t, s):
    """あなたの県の順位: 47 都道府県が、駅から 5 km 以上に住む人の割合で、北から順に塗られる。終わりは 1 章と同じ太平洋の地図。"""
    d15 = v.total - T[14]
    cam = C.move(JP, PAC, (s - d15 * 0.55) / (d15 * 0.45))
    n = int(48 * C.clamp(s / 1.6))
    back = 1 - C.ramp(s, d15 * 0.62, d15 * 0.3)
    im = C.base(cam, pref={k: C.mix(C.LAND, c, back) for k, c in PREF.items() if k <= n})
    if back < 0.6:
        nxt = ocean(cam)
        far_line(nxt, cam, 1, '南鳥島' if cam.pt(MT)[1] < 880 else None)
        im = Image.blend(im, nxt, 1 - back / 0.6)
    d = C.draw(im)
    a = back
    label(d, (90, 190), 'あなたの県は', 72, a=a)
    big(d, (80, 290), '何位？', 200, C.FAR, a * C.ramp(s, 0.5, 0.2))
    label(d, (90, 590), '47都道府県を後半で', 56, a=a * C.ramp(s, 1.3))
    return im


SRC = f'{C.CREDIT_EKI}  |  {C.CREDIT_POP}  |  {C.CREDIT_LAND}  |  {C.CREDIT_OSM}  |  距離は直線距離（計算）'
if __name__ == '__main__':
    C.run(HERE, 'opening', None, [(T[i], f, SRC) for i, f in enumerate([s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15])], v, big=True)
