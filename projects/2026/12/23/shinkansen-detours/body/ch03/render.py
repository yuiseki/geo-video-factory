"""関ケ原: まっすぐ結ぶと鈴鹿山脈の 807 m の壁。いちばん低い切れ目は 181 m の関ケ原。

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch03.jpg)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(3)
t_104 = v.at('名古屋と京都をまっすぐ結ぶと')
t_suzuka = v.at('まっすぐの線の先には')
t_prof = v.at('まっすぐ結んだ線の下の地面は')
t_16 = v.at('標高200メートルを超える所')
t_jsce = v.at('1964年の土木学会誌')
t_reason = v.at('山が高くて')
t_note = v.at('ここで、1つ断って')
t_where = v.at('では、鈴鹿山脈をよけるなら')
t_search = v.at('名古屋のある濃尾平野から')
t_ans = v.at('答えは、関ケ原です')
t_kabuto = v.at('2番目に低い越え方')
t_three = v.at('東海道新幹線も、東海道本線も')
t_wall = t_three

AREA = (700, 150, 1880, 900)
NK = C.fit(135.5, 34.6, 137.15, 35.65, AREA)
NAGOYA, KYOTO = C.station('東海道', '名古屋'), C.station('東海道', '京都')
SEKI, KABUTO = (136.4169, 35.3468), (136.2830, 34.8456)
S = json.loads((C.ROUTE / 'sekigahara_profiles.json').read_text(encoding='utf-8'))
P = np.array(S['straight']['profile'])
GAP = json.loads((C.CACHE / 'gap_lines.json').read_text(encoding='utf-8'))


def ends(d, cam, a=1.0):
    C.place(d, cam, NAGOYA, '名古屋', 'd', a, r=12)
    C.place(d, cam, KYOTO, '京都', 'd', a, r=12)


def route(t, s):
    """名古屋から北西へ、関ケ原を越えて京都へ。まっすぐなら 104 km、線路は 134 km。"""
    cam = C.drift(NK, s / (t_suzuka - 0), 0.05)
    a = C.shot('nagoya', cam, 0.95)
    ft = C.ease(s / (t_104 - 0.8))
    fc = C.ease((t - t_104 - 0.2) / 1.5)
    p = C.detour(a, cam, '東海道', '名古屋', '京都', fc, max(ft, 0.02), C.ramp(t, v.at('30キロの遠回り'), 0.8), 13)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    ends(d, cam)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'u', C.ramp(t, v.at('関ケ原を越えて')), r=0, dy=-14)
    C.place(d, cam, (136.08, 35.28), '琵琶湖', 'u', C.ramp(t, v.at('関ケ原を越えて')), 56, C.SOFT, r=0)
    C.number(d, (80, 340), C.count((t - t_104 - 0.5) / 1.0, 104), 'km', 160, C.WHITE, C.ramp(t, t_104 + 0.5), label='まっすぐ結ぶと')
    q = v.at('線路は134キロ')
    C.number(d, (80, 600), C.count((t - q - 0.2) / 1.0, 134), 'km', 160, C.TRACK, C.ramp(t, q + 0.2), label='線路')
    q = v.at('30キロの遠回り')
    C.number(d, (80, 860), '+' + C.count((t - q - 0.1) / 0.8, 30), 'km', 160, C.EXTRA, C.ramp(t, q + 0.1), label='遠回り')
    return im


def suzuka(t, s):
    """まっすぐの線の先の鈴鹿山脈。標高 400 m より上を塗る。"""
    cam = C.move(C.drift(NK, 1, 0.05), C.fit(135.9, 34.75, 137.05, 35.5, AREA), C.ease(s / 2.5))
    a = C.shot('nagoya', cam, 0.95)
    C.above(a, 'nagoya', cam, 400, C.PEAK, 0.75 * C.ramp(s, 0.3, 1.0))
    C.detour(a, cam, '東海道', '名古屋', '京都', 1, 1, 0, 11)
    C.dot(a, *C.cut(C.xy(cam, C.chord('東海道', '名古屋', '京都')), 0, C.ease(s / 2.5) * 0.42)[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    ends(d, cam)
    C.place(d, cam, (136.42, 35.02), '鈴鹿山脈', 'd', C.ramp(s, 0.8), 64, C.WHITE, r=0, dy=40)
    C.text(d, (80, 320), 'まっすぐの線の先に', 64, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 430), '鈴鹿山脈', 110, C.PEAK, 'black', 'lm', C.ramp(s, 0.8), 8)
    d.rectangle((84, 560, 134, 610), fill=C.rgba(C.PEAK))
    C.text(d, (154, 585), '標高 400 m より上', 56, C.WHITE, 'black', 'lm', 1, 5)
    return im


def section(t, s):
    """まっすぐの線の下の地面。最高 807 m、200 m を超える所が 16 km 続く。"""
    im = C.backdrop()
    d = C.draw(im)
    box = (290, 330, 1700, 670)
    lv = 200 if t >= t_16 - 0.2 else None
    X, Y = C.profile(d, box, P[:, 0], P[:, 1], C.ease(s / 2.6), 1000, level=lv, ticks=(200, 800))
    if s > 2.6:
        C.sweep(d, X, Y, P[:, 0], P[:, 1], s - 2.6, 7.0)
    C.text(d, (290, 725), '名古屋', 56, C.WHITE, 'black', 'mm')
    C.text(d, (1700, 725), '京都', 56, C.WHITE, 'black', 'mm', C.ramp(s, 2.3))
    C.text(d, (290, 180), '模式図（高さを強調）', 56, C.SOFT, 'sans', 'lm')
    i = int(P[:, 1].argmax())
    q = C.ramp(t, v.at('いちばん高い所で'))
    C.number(d, (X(P[i, 0]) + 40, 300), '807', 'm', 160, C.WHITE, q)
    C.text(d, (X(P[i, 0]) + 430, 252), '鈴鹿山脈', 80, C.WHITE, 'black', 'lm', q)
    if lv:
        x0, x1 = X(36.8), X(52.5)
        q = C.ramp(t, t_16 + 0.4)
        g = C.ease((t - t_16 - 0.4) / 0.9)
        d.rectangle((x0, 800, x0 + (x1 - x0) * g, 870), fill=C.rgba(C.PEAK, q))
        C.text(d, (x0 - 20, 835), '200 m を超える所', 56, C.PEAK, 'black', 'rm', q)
        C.number(d, (x1 + 24, 896), C.count((t - t_16 - 0.4) / 0.9, 16), 'km', 160, C.PEAK, q)
    return im


def jsce(t, s):
    """1964 年の土木学会誌の理由。山が高く、途中から掘れない。片側からだけ掘る模式図。"""
    im = C.backdrop()
    d = C.draw(im)
    C.text(d, (120, 170), '土木学会誌 1964年10月号「線路選定」', 56, C.SOFT, 'sans', 'lm')
    ks = [('山が高くて'), ('15キロを超える'), ('工期の上で不可能')]
    rows = ['「山が高いために途中斜坑も立坑も設置できず」', '「15kmを越す長大トンネルを名古屋方から片勾配で掘削」', '「工期的に不可能」']
    for i, (r, k) in enumerate(zip(rows, ks)):
        C.text(d, (120, 260 + 82 * i), r, 60, C.WHITE, 'serif', 'lm', C.ramp(t, v.at(k)))
    # 模式図: 山と、名古屋の側からだけ進むトンネル
    x0, x1, y1 = 300, 1620, 880
    pts = [(x0, y1), (x0 + 250, y1 - 50), (700, y1 - 200), (960, y1 - 260), (1220, y1 - 190), (x1 - 220, y1 - 40), (x1, y1)]
    d.polygon(pts, fill=C.rgba(C.SOFT, 0.5))
    g = C.clamp((t - t_reason - 1.0) / (t_note - t_reason - 1.5))
    for x_ in (760, 1160):  # 作れない穴の印は、脈を打ち続ける
        r_ = 44 + 10 * math.sin(s * 5)
        d.ellipse((x_ - r_, y1 - 220 - r_, x_ + r_, y1 - 220 + r_), outline=C.rgba(C.TRACK, C.ramp(t, v.at('途中から掘るための穴'))), width=6)
    d.line((x0 + 120, y1 - 16, x0 + 120 + (x1 - x0 - 240) * 0.55 * g, y1 - 16), fill=C.rgba(C.TRACK), width=20)
    q = C.ramp(t, v.at('途中から掘るための穴'))
    for x in (760, 1160):
        d.line((x, y1 - 30, x, y1 - 320), fill=C.rgba(C.MUTED, q), width=8)
        d.line((x - 26, y1 - 250, x + 26, y1 - 190), fill=C.rgba(C.WHITE, q), width=8)
        d.line((x - 26, y1 - 190, x + 26, y1 - 250), fill=C.rgba(C.WHITE, q), width=8)
    C.text(d, (960, y1 - 360), '途中から掘る穴を作れない', 56, C.WHITE, 'black', 'mm', q)
    C.text(d, (60, y1 - 90), '名古屋の側', 56, C.TRACK, 'black', 'lm')
    C.text(d, (x1 + 180, 560), '模式図', 56, C.SOFT, 'sans', 'rm')
    return im


def note(t, s):
    """断り: 計算で引いた線は、国鉄の案の線ではない。"""
    cam = C.drift(C.fit(135.9, 34.75, 137.05, 35.5, AREA), s / (t_where - t_note), 0.05)
    a = C.shot('nagoya', cam, 0.9)
    C.above(a, 'nagoya', cam, 400, C.PEAK, 0.6)
    C.line(a, C.xy(cam, C.chord('東海道', '名古屋', '京都')), C.WHITE, 8, C.ease(s / 1.5), C.DASH)
    if s > 1.5:
        C.tracer(a, C.xy(cam, C.chord('東海道', '名古屋', '京都')), s - 1.5, 0.3, 13)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    ends(d, cam)
    C.text(d, (80, 300), '点線は、計算で引いた', 60, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 390), 'まっすぐの線', 80, C.WHITE, 'black', 'lm', 1, 6)
    q = C.ramp(t, v.at('国鉄が調べた案の線とは'))
    C.text(d, (80, 560), '国鉄が調べた案の線', 60, C.SOFT, 'black', 'lm', q, 6)
    C.text(d, (80, 650), 'とは別の物', 80, C.TRACK, 'black', 'lm', C.ramp(t, v.at('別の物です')), 6)
    return im


WALL = C.fit(135.75, 34.55, 137.1, 35.6, AREA)


def lowest(t, s):
    """濃尾平野から近江盆地へ。水位のように標高の線を下げていくと、最後に残る切れ目が関ケ原。"""
    cam = C.drift(WALL, s / (t_three - t_where), 0.04)
    a = C.shot('nagoya', cam, 0.95)
    lv = C.lerp(700, 181, C.ease((t - t_search) / (t_ans - t_search))) if t < t_kabuto else C.lerp(181, 318, C.ease((t - t_kabuto - 1.2) / 1.5)) if t < t_wall else C.lerp(318, 181, C.ease((t - t_wall) / 1.2))
    C.above(a, 'nagoya', cam, lv, C.PEAK, 0.7 * C.ramp(t, t_where + 0.5, 1.0))
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    C.place(d, cam, (136.75, 35.25), '濃尾平野', 'd', C.ramp(t, v.at('濃尾平野から')), 56, C.WHITE, r=0)
    C.place(d, cam, (136.1, 35.08), '近江盆地', 'd', C.ramp(t, v.at('近江盆地へ')), 56, C.WHITE, r=0)
    if t < t_kabuto:  # 2 番目の越え方と比べる間は、問いを下げて、2 つの標高と差を縦に並べる
        for i, s_ in enumerate(('どこを通れば', 'いちばん低く', '越えられる？')):
            C.text(d, (80, 180 + 90 * i), s_, 80, C.WHITE, 'black', 'lm', 1, 6)
    q, y = C.ramp(t, t_search), 480 if t < t_kabuto else 165
    d.rectangle((84, y - 25, 134, y + 25), fill=C.rgba(C.PEAK, q))
    C.text(d, (154, y), f'標高 {lv:.0f} m より上', 56, C.WHITE, 'black', 'lm', q, 5)
    q = C.ramp(t, t_ans + 0.3)
    C.place(d, cam, SEKI, '関ケ原', 'u', q, 60, C.WHITE, r=14)
    C.number(d, (80, 760 if t < t_kabuto else 412), '181', 'm', 160, C.WHITE, q, label='関ケ原')
    if t >= t_kabuto:
        q = C.ramp(t, t_kabuto + 0.4)
        C.place(d, cam, KABUTO, '加太越え', 'l', q, 56, C.WHITE, r=12)
        q = C.ramp(t, v.at('318メートル'))
        C.number(d, (80, 657), '318', 'm', 160, C.SOFT, q, label='2番目: 加太越え')
        C.text(d, (490, 625), '56 km 南', 56, C.SOFT, 'black', 'lm', q, 5)
        C.number(d, (80, 900), '+137', 'm', 160, C.PEAK, C.ramp(t, v.at('関ケ原より137')), label='関ケ原より')
    return im


def three(t, s):
    """新幹線、東海道本線、名神高速が、同じ切れ目に集まる。"""
    cam = C.move(C.drift(WALL, 1, 0.04), C.drift(C.fit(136.2, 35.24, 136.72, 35.46, AREA), s / (v.total - t_three), 0.18), C.ease(s / 2.5))
    a = C.shot('nagoya', cam, 0.95)
    C.above(a, 'nagoya', cam, 181, C.PEAK, 0.55)
    for key, col, t0 in (('名神高速道路', C.SOFT, v.at('名神高速道路も')), ('東海道本線', C.WHITE, v.at('東海道本線も'))):
        q = C.ramp(t, t0, 0.6)
        if q > 0.01:
            b = a.copy()
            for seg in GAP[key]:
                C.line(b, C.xy(cam, seg), col, 5, halo=False)
            a = (a * (1 - q) + b * q).astype('u1')
    C.line(a, C.xy(cam, C.between('東海道', '名古屋', '京都')), C.TRACK, 11)
    C.tracer(a, C.xy(cam, C.between('東海道', '名古屋', '京都')), s, 0.15)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    C.place(d, cam, SEKI, '関ケ原', 'u', 1, 60, C.WHITE, r=0, dy=-80)
    for i, (n, col, k) in enumerate((('東海道新幹線', C.TRACK, '東海道新幹線も'), ('東海道本線', C.WHITE, '東海道本線も'), ('名神高速道路', C.SOFT, '名神高速道路も'))):
        q = C.ramp(t, v.at(k))
        d.line((84, 330 + 110 * i, 184, 330 + 110 * i), fill=C.rgba(col, q), width=12)
        C.text(d, (210, 330 + 110 * i), n, 60, col, 'black', 'lm', q, 6)
    for i, s_ in enumerate(('同じ切れ目に', '集まる')):
        C.text(d, (80, 710 + 100 * i), s_, 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('この同じ切れ目')), 6)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(3, '東海道新幹線は、なぜ関ケ原へ回るのか？', [
    (0, route, N), (t_suzuka, suzuka, M), (t_prof, section, f'断面: 名古屋駅と京都駅を結ぶ直線の下の標高  |  {C.GSI}'),
    (t_jsce, jsce, '土木学会誌 49巻10号（1964年10月）「東海道新幹線 5. 線路選定」'),
    (t_note, note, M), (t_where, lowest, f'いちばん低い越え方: 地理院の標高タイルから計算（±10 m ほどの目安）  |  {C.GSI}'),
    (t_three, three, f'{C.OSM}  |  {C.GSI}')], v)
