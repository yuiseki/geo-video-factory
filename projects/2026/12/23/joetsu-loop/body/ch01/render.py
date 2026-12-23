"""鉄道は、どれだけの坂なら登れる？ 輪の寸法、20 パーミルの決まり、まっすぐ結ぶと 58 と 86 パーミル、題の問いの答え。

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch01.jpg)
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(1)
L = [l['start'] for l in v.lines] + [v.total]
OLD = S.OLD


def between(t, s):
    """冒頭の終わりと同じ広い地形から。2 つの輪と 2 つの駅。"""
    cam = S.wide_cam(0.082 * (1 + 0.01 * s))
    im, d = S.wide_base(cam)
    for i, (p, n) in enumerate(zip(S.loops_xy(cam), ('湯檜曽の輪（群馬県）', '松川の輪（新潟県）'))):
        a = C.ramp(s, 0.4 + 0.5 * i)
        C.ring(im, p[0], p[1], (62 + 6 * math.sin(s * 5 + i)) * a + 1, C.WHITE, 8, a)
        C.tag(d, p[0], p[1] - 134, n, C.MIN, C.WHITE, a)
    C.exag_tag(d, 2)
    return im


def half(name, cx, s, tilt=0.0):
    cam = S.loop_cam(name, 0, tilt, 0.42, cy=440, cx=cx, exag=1)
    im = cam.image()
    return im, cam


def size(t, s):
    """2 つの輪を真上から並べる。半径 402 m、1 周 約 2.6 km、高低差。"""
    im = C.blank()
    lap = C.seg(t, v.at('1周およそ') - 0.6, v.at('1周およそ') + 1.8)
    for k, (name, x) in enumerate((('yubiso', 0), ('matsukawa', W // 2))):
        part, cam = half(name, W / 2, s)
        im.paste(part.crop((W // 4, 0, W * 3 // 4, H)), (x, 0))
        cam.cx = x + W / 4
        Lp = S.LOOPS[name]
        S.loop_rail(im, cam, name, a=0.55, w=8)
        lo, hi = Lp['span']
        m = OLD[(OLD[:, 0] >= lo) & (OLD[:, 0] <= lo + (hi - lo) * max(lap, 0.02))]
        C.stroke(im, cam.xy(m[:, 3], m[:, 4]), C.OLD, 13, 1, halo=3)
        c = cam.xy(*Lp['centre'])
        d = C.draw(im)
        a = C.ramp(t, v.at('半径402') - 0.3)
        if a > 0:
            ang = math.radians(-35 + 25 * math.sin(s * 0.8))
            e = c + 402 * cam.s * np.array([math.cos(ang), math.sin(ang)])
            C.stroke(im, [c, e], C.WHITE, 6, a, halo=2)
            C.dot(im, c[0], c[1], 9, C.WHITE, a=a)
            C.tag(d, c[0], c[1] + 60, '半径 402m', C.MIN, C.WHITE, a)
        C.tag(d, x + W / 4, 170, Lp['name'], 60, C.WHITE, 1, kind='serif')
        # 1 周の長さを読み終えたら、同じ場所を高さの差に替える
        a = C.ramp(t, v.at('1周およそ') - 0.6) * (1 - C.ramp(t, L[2] - 0.1, 0.25))
        C.text(d, (x + W / 4, 706), '1周の長さ', 64, anchor='mm', a=a, stroke=6)
        C.bignum(d, x + W / 4, 820, f'約{2.6 * lap:.1f}km', 160, a=a)
        a = C.ramp(t, L[2] + 0.3 if k == 0 else v.at('約44メートル') - 0.3)
        C.text(d, (x + W / 4, 706), '1周で変わる高さ', 64, anchor='mm', a=a, stroke=6)
        C.bignum(d, x + W / 4, 820, f'約{Lp["rise"]:g}m', 160, C.OLD, a)
    C.draw(im).rectangle((W / 2 - 3, 130, W / 2 + 3, 940), fill=C.BG)
    return im


RX0, RX1, RY = 200, 1220, 820


def ramp_scene(t, s):
    """坂が苦手な鉄道。坂を立てていくと、電車が滑り落ちる。"""
    im = C.blank()
    d = C.draw(im)
    deg = C.lerp(3, 24, C.seg(s, 0.3, 2.8))
    top = RY - math.tan(math.radians(deg)) * (RX1 - RX0)
    d.polygon([(RX0, RY), (RX1, RY), (RX1, top)], fill=C.rgba(C.SOFT))
    f = 0.25 + 0.3 * C.seg(s, 0, 2.2) - 0.42 * C.clamp((s - 2.8) / 1.6) ** 2
    x = RX0 + max(f, 0.09) * (RX1 - RX0)
    C.train(d, x, RY - (x - RX0) * math.tan(math.radians(deg)), deg, 0.95, C.WHITE, 2)
    C.bignum(d, 1560, 360, '鉄の車輪', 96, a=C.ramp(s, 0.2))
    C.bignum(d, 1560, 480, '×', 96, a=C.ramp(s, 0.6))
    C.bignum(d, 1560, 600, '鉄のレール', 96, a=C.ramp(s, 1.0))
    C.bignum(d, 1560, 760, '滑りやすい', 84, C.OLD, C.ramp(t, v.at('滑りやすく') - 0.2))
    C.text(d, (60, 168), '模式図', C.MIN, C.SOFT, anchor='lm')
    return im


PX0, PX1, PY, PK = 120, 1000, 800, 12.0


def permil(t, s):
    """パーミル: 1000 m 進んで何 m 登るか。限度は 20。"""
    im = C.blank()
    d = C.draw(im)
    g = C.seg(t, v.at('1000メートル進んで'), v.at('何メートル登るか') + 1.0)
    lim = t >= L[5] - 0.1
    n = 20 if lim else 20 * g
    C.slope(d, PX0, PY, PX1 - PX0, 20, C.OLD if lim else C.SOFT, PK, grow=1.0 if lim else max(g, 0.02), fillop=1)
    d.line((PX0, PY + 30, PX1, PY + 30), fill=C.WHITE, width=5)
    for x in (PX0, PX1):
        d.line((x, PY + 12, x, PY + 48), fill=C.WHITE, width=5)
    C.text(d, ((PX0 + PX1) / 2, PY + 32), ' 1000m ', 56, anchor='mm', stroke=14)
    a = C.ramp(t, v.at('何メートル登るか') - 0.2)
    xr = PX0 + (PX1 - PX0) * (1.0 if lim else max(g, 0.02))
    d.line((xr + 26, PY, xr + 26, PY - n * PK), fill=C.rgba(C.WHITE, a), width=5)
    C.text(d, (xr + 50, PY - n * PK / 2), f'{n:.0f}m', 130, kind='black', anchor='lm', a=a)
    C.bignum(d, 1600, 330, f'{n:.0f}‰', 250, C.OLD if lim else C.WHITE, a, stroke=0)
    C.text(d, (1600, 500), 'パーミル', 60, C.SOFT, anchor='mm', a=C.ramp(s, 0.3))
    if lim:
        z = 1 + 0.2 * (1 - C.ramp(t, v.at('坂の限度を') - 0.2, 0.4))
        C.bignum(d, 1600, 640, '当時の限度', 84 * z, C.OLD, C.ramp(t, v.at('坂の限度を') - 0.2), stroke=0)
        C.text(d, (1600, 740), '機関車の力から', C.MIN, C.SOFT, anchor='mm', a=C.ramp(t, v.at('当時の機関車') - 0.2))
    C.text(d, (60, 168), '高さを強調した模式図', C.MIN, C.SOFT, anchor='lm')
    return im


def direct(name, t0, label, val):
    def f(t, s):
        """輪の入口と出口をまっすぐ結ぶ (計算の上の線)。"""
        cam = S.loop_cam(name, (35 if name == 'yubiso' else 200) + 3 * s, 52, 0.60 * (1 + 0.012 * s), cy=530, cx=690)
        im = cam.image()
        S.loop_rail(im, cam, name, a=0.6, w=9)
        g = C.seg(t, t0 - 1.4, t0 + 0.2)
        S.straight(im, cam, name, g)
        d = C.draw(im)
        C.tag(d, 60, 270, S.LOOPS[name]['name'], 64, C.WHITE, 1, 'lm', 'serif')
        a = C.ramp(t, t0 - 0.2)
        C.bignum(d, 1450, 300, f'{val * C.seg(t, t0 - 0.2, t0 + 0.7):.0f}‰', 260, a=a)
        C.tag(d, 1450, 470, label, C.MIN, C.WHITE, a)
        C.exag_tag(d, 3)
        return im
    return f


def estimate(t, s):
    """線路の高さの図。トンネルの中 (破線) は補間。"""
    im = C.blank()
    X, Y = S.profile(im, (240, 260, 1780, 780), grow=C.seg(s, 0, 2.6), zr=(380, 770))
    d = C.draw(im)
    C.text(d, (240, 170), '線路の高さ（地形のデータから）', 56, kind='serif', anchor='lm')
    a = C.ramp(t, v.at('トンネルの中の高さ') - 0.2)
    C.tag(d, X(13.5), Y(733), '破線: トンネルの中（前後からの見積もり）', C.MIN, C.WHITE, a)
    return im


BARS = [('当時の限度', 20, C.OLD, 0), ('湯檜曽をまっすぐ（計算）', 58, C.WHITE, 0), ('碓氷峠（歯車の線路）', 66.7, C.MUTED, 1), ('松川をまっすぐ（計算）', 86, C.WHITE, 0)]
BK = 9.6  # 1‰ の棒の長さ (px)


def usui(t, s):
    """棒で比べる。碓氷峠は 66.7、松川をまっすぐ結ぶと 86。"""
    im = C.blank()
    d = C.draw(im)
    t_u = v.at('66.7パーミル') - 0.8
    for i, (name, val, col, late) in enumerate(BARS):
        y = 170 + 165 * i
        g = C.seg(t, t_u, t_u + 0.9) if late else C.seg(s, 0.1 + 0.1 * i, 0.7 + 0.1 * i)
        C.text(d, (706, y + 50), name, C.MIN, anchor='rm')
        C.bar(d, 730, y, BK * val * g, 100, col)
        C.text(d, (730 + BK * val * g + 20, y + 50), f'{val * g:.1f}‰' if val % 1 else f'{val * g:.0f}‰', 130, col if col != C.MUTED else C.WHITE, 'black', 'lm', a=1 if g > 0.02 else 0)
    d.line((730, 150, 730, 780), fill=C.WHITE, width=4)
    a = C.ramp(t, L[11] + 0.6)
    if a > 0:
        y = 170 + 165 * 3
        d.rounded_rectangle((710, y - 14, 730 + BK * 86 + 325, y + 126), 12, outline=C.rgba(C.WHITE, a), width=6)
        C.text(d, (1880, 866), '松川は、碓氷峠より急', 88, C.WHITE, 'black', 'rm', a=a)
    return im


def fits(t, s):
    """輪を描くと、同じ高さを 3.5 km あまりかけて登れる。"""
    cam = S.loop_cam('yubiso', 40 + 3.5 * s, 58, 0.66, cx=690)
    im = cam.image()
    S.loop_rail(im, cam, a=0.5, w=9)
    lo, hi = C.YUBISO
    g = C.seg(s, 0.2, 3.6)
    p = C.rail(im, cam, S.LOOPS['yubiso']['near'][S.LOOPS['yubiso']['near'][:, 0] >= lo - 0.5], C.OLD, 13, upto=lo - 0.5 + g * (hi - lo + 1.0))
    if p is not None:
        C.dot(im, p[0], p[1], 17, C.WHITE)
    d = C.draw(im)
    C.bignum(d, 1470, 280, f'{3.6 * g:.1f}km', 200, a=C.ramp(s, 0.2))
    C.tag(d, 1450, 420, '輪を描いた線路（湯檜曽、計算）', C.MIN, a=C.ramp(s, 0.2))
    a = C.ramp(t, v.at('およそ20パーミル') - 0.3)
    C.bignum(d, 1470, 640, '約20‰', 180, C.OLD, a)
    C.tag(d, 1470, 790, '限度に収まる', 80, C.WHITE, a)
    C.exag_tag(d, 3)
    return im


def answer(t, s):
    """題の問いの答え。輪で高さだけを稼ぐ。"""
    u = C.seg(s, 0, 1.4)
    cam = S.loop_cam('yubiso', 54 + 4 * s, 62, C.lerp(0.66, 1.0, u), cy=C.lerp(560, 620, u), cx=C.lerp(690, 560, u), at=(C.lerp(S.LOOPS['yubiso']['centre'][0], S.LOOPS['yubiso']['cross'][0], u * 0.6), C.lerp(S.LOOPS['yubiso']['centre'][1], S.LOOPS['yubiso']['cross'][1], u * 0.6)))
    im = cam.image(fade=C.lerp(1, 0.6, u))
    S.loop_rail(im, cam, w=12)
    p0, p1 = S.gap(im, cam, a=u)
    lo, hi = C.YUBISO
    S.runner(im, cam, OLD, lo + ((s / 4.0) % 1) * (hi - lo))
    d = C.draw(im)
    C.tag(d, p0[0] + 70, p0[1] - 12, '約46.5m', 160, C.WHITE, u, 'lm', 'black')
    C.shade(im, (1060, 180, 1900, 560), 0.75)
    d = C.draw(im)
    C.text(d, (1480, 250), '坂は 20‰ のまま', 84, kind='serif', anchor='mm', a=C.ramp(t, v.at('決まりの坂のまま') - 0.3))
    C.text(d, (1480, 400), '高さだけを稼ぐ', 110, C.OLD, 'serif', 'mm', a=C.ramp(t, v.at('高さだけを稼ぐ') - 0.3))
    C.exag_tag(d, 3)
    return im


def wall(t, s):
    """谷川岳の壁と、ほぼ同じ高さの 2 つの駅。線路の高さの柱が立つ。"""
    cam = S.wide_cam(0.082 * (1 + 0.006 * s), tilt=C.lerp(60, 66, C.seg(s, 0, 3)))
    im, d = S.wide_base(cam, labels=())
    lon, lat = C.PLACES['谷川岳']
    p = cam.xy(lon, lat, 1977)
    C.tag(d, p[0], p[1] - 50, '谷川岳', 64, C.WHITE, C.ramp(s, 0.5), kind='serif')
    rows = np.array(C.lines()['old'], float)
    g = C.seg(t, L[15] - 0.5, L[15] + 3.0)
    n = int(len(rows) * g)
    if n > 1:
        top, foot = cam.xy(rows[:n, 3], rows[:n, 4], rows[:n, 1] + 260), cam.xy(rows[:n, 3], rows[:n, 4], rows[:n, 1])
        for a, b in zip(foot[::2], top[::2]):
            d.line((a[0], a[1], b[0], b[1]), fill=C.rgba(C.WHITE, 0.5), width=2)
    for name, z, key in (('水上駅', 488, '標高488'), ('越後中里駅', 479, '479メートル')):
        lon, lat = C.PLACES[name]
        q = cam.xy(lon, lat, z)
        C.dot(im, q[0], q[1], 12, C.WHITE)
        a = C.ramp(t, v.at(key) - 0.3)
        C.tag(d, q[0], q[1] + C.LABEL_DY.get(name, 60), name)
        if name == '水上駅':
            C.tag(d, q[0] - 120, q[1] + 60, f'{z}m', 160, C.WHITE, a, 'rm', 'black')
        else:
            C.tag(d, q[0], q[1] + 256, f'{z}m', 160, C.WHITE, a, kind='black')
    C.exag_tag(d, 2)
    return im


def promise(t, s):
    """東京へ向かう列車だけが輪を回る。新潟へ向かう列車は？"""
    cam = S.wide_cam(0.082 * (1 + 0.006 * (L[16] - L[14])), tilt=66)
    q2 = t >= L[17] - 0.1
    im, d = S.wide_base(cam, 0.5)
    if not q2:
        g = C.clamp(s / (L[17] - L[16] - 0.4))
        km = OLD[-1, 0] * (1 - g)
        C.rail(im, cam, OLD, C.OLD, 12, since=km)
        S.runner(im, cam, OLD, km)
        C.bignum(d, 1500, 300, '東京へ ▶', 130, a=C.ramp(s, 0.3))
    else:
        s2 = t - L[17]
        m = S.NEW[S.NEW[:, 0] < 3.4]
        p = C.rail(im, cam, m, C.NEW, 12, upto=3.4 * C.seg(s2, 0.1, 2.2) + 0.05, tunnel=False)
        if p is not None:
            C.dot(im, p[0], p[1], 18, C.WHITE)
        for i, f in enumerate((0.3, 0.5, 0.7)):
            r = S.NEW[int(len(S.NEW) * f)]
            q = cam.xy(r[3], r[4], 620)
            C.bignum(d, q[0], q[1] - 30, '？', 170 * (1 + 0.12 * math.sin(s2 * 5 + i)), C.NEW, C.ramp(s2, 1.0 + 0.5 * i))
        C.bignum(d, 420, 300, '◀ 新潟へ', 130, a=C.ramp(s2, 0.2))
    C.exag_tag(d, 2)
    return im


CALC = C.CREDIT_CALC
if __name__ == '__main__':
    C.chapter(1, '鉄道は、どれだけの坂なら登れる？', [
        (0, between, C.CREDIT_MAP), (L[1], size, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}'),
        (L[3], ramp_scene, '模式図'), (L[4], permil, f'坂の限度 20‰: {C.CREDIT_NIIGATA}'),
        (L[6], direct('yubiso', v.at('58パーミル'), '湯檜曽をまっすぐ結ぶと（計算）', 58), f'{CALC}'),
        (L[8], direct('matsukawa', v.at('86パーミル'), '松川をまっすぐ結ぶと（計算）', 86), f'{CALC}'),
        (L[9], estimate, CALC), (L[10], usui, f'{CALC}  |  碓氷峠 66.7‰: Wikipedia「碓氷峠」、土木学会関東支部（1/15）'),
        (L[12], fits, f'{CALC}  |  {C.CREDIT_MAP}'), (L[13], answer, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}'),
        (L[14], wall, f'駅の標高: 国土地理院の標高タイルから  |  {C.CREDIT_MAP}'), (L[16], promise, C.CREDIT_MAP)], v)
