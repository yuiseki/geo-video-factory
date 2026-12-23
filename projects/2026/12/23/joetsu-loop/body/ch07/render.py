"""あなたの町の遠回りは、何メートルを稼いでいる？ まとめと結び。

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch07.jpg)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(7)
L = [l['start'] for l in v.lines] + [v.total]
OLD = S.OLD
K0, K1 = C.YUBISO


def loop(t, s, fade=1.0, az0=20, name='yubiso', cy=700):
    az = 46 + 10 * math.sin(0.25 * t + az0) if name == 'yubiso' else az0 + 4 * t  # 湯檜曽は、下絵の端が見えない向きの中だけで振る
    cam = S.loop_cam(name, az, 58, 0.74, exag=3, cy=cy)  # 輪は、上の札に隠れないように下へ寄せる
    im = cam.image(fade=fade)
    S.loop_rail(im, cam, name, a=max(fade, 0.6))
    if name == 'yubiso':
        S.runner(im, cam, OLD, K1 - (K1 - K0) * ((t / 7.0) % 1))
    return im, C.draw(im)


def answer(t, s):
    im, d = loop(t, s)
    C.tag(d, 960, 275, '鉄道は、急な坂を登れない', 84, a=C.ramp(t, v.at('鉄道が急な坂') - 0.3), kind='black')
    C.tag(d, 960, 405, 'だから、1周して高さを稼ぐ', 84, C.OLD, C.ramp(t, v.at('登れないから') - 0.1), kind='black')
    C.exag_tag(d, 3)
    return im


def slopes(t, s):
    im = C.blank()
    d = C.draw(im)
    for i, (name, pm, col, key) in enumerate((('湯檜曽 まっすぐ', 58, C.WHITE, '58パーミルと'), ('松川 まっすぐ', 86, C.WHITE, '86パーミル。'), ('輪を描く', 20, C.OLD, '20パーミル'))):
        x = 130 + 600 * i
        g = C.seg(t, v.at(key) - 0.5, v.at(key) + 0.3)
        C.slope(d, x, 800, 480, pm, C.MUTED if i < 2 else col, 3.9, grow=g, fillop=1)
        a = C.ramp(t, v.at(key) - 0.5)
        C.text(d, (x + 240, 260), name, C.MIN, kind='serif', anchor='mm', a=a)
        C.text(d, (x + 240, 375), f'{pm}‰', 160, col, 'black', 'mm', a=a)
    C.text(d, (40, 168), 'まっすぐの線は計算の上の線。高さを強調した模式図', C.MIN, C.SOFT, anchor='lm')
    return im


def tunnels(t, s):
    im = C.blank()
    gs = [1, C.seg(t, v.at('13.5キロ') - 0.5, v.at('13.5キロ') + 0.4), C.seg(t, v.at('22.2キロと') - 0.5, v.at('22.2キロと') + 0.4)] if t >= L[3] else [C.seg(s, 0.3, 1.5), 0, 0]
    sh = [1, 1 if gs[1] > 0 else 0, 1 if gs[2] > 0 else 0]
    seg, Y = S.mountain(im, box=(160, 240, 1240, 800), show=sh, grow=gs, labels=False, zr=(380, 1100))
    d = C.draw(im)
    for i, ((name, year, km, z, col), sg) in enumerate(zip(S.TUNNELS, seg)):
        if sg:
            y = 168 + 228 * i
            C.text(d, (1285, y), f'{year}年', C.MIN, C.SOFT, anchor='lm')
            C.text(d, (1285, y + 105), f'{km}km', 160, col, 'black', 'lm')
    if t < L[3]:
        C.text(d, (60, 172), '短いトンネルで山を越える工夫', 80, kind='serif', anchor='lm', a=C.ramp(t, v.at('短いトンネルで') - 0.2))
    else:
        C.text(d, (60, 172), '長くなるたびに、輪は不要に', 80, kind='serif', anchor='lm', a=C.ramp(t, v.at('輪は要らなく') - 0.3))
    return im


def still(t, s):
    cam = S.wide_cam(0.082 * (1 + 0.004 * s), tilt=66, az=40 + 0.8 * s)
    im, d = S.wide_base(cam, 1.0, 0.6)
    S.runner(im, cam, OLD, OLD[-1, 0] * (1 - C.clamp(s / (L[5] - L[4]))))
    for i, p in enumerate(S.loops_xy(cam)):
        C.ring(im, p[0], p[1], 54 + 8 * math.sin(s * 5 + i), C.WHITE, 7)
    C.tag(C.draw(im), 960, 280, '東京へ向かう列車は、いまも2つの輪を回る', 80, C.OLD, C.ramp(s, 0.4), kind='black')
    C.exag_tag(C.draw(im), 2)
    return im


def ask(t, s):
    im, d = loop(t, s, 0.5, 120, 'matsukawa')
    C.text(d, (960, 250), 'あなたの町の遠回りは', 96, kind='serif', anchor='mm', a=C.ramp(s, 0.3))
    C.bignum(d, 960, 420, '何メートルを稼いでいる？', 130, a=C.ramp(t, L[6] + 0.2))
    return im


def bye(t, s):
    im, d = loop(t, s, 0.5, 200)
    C.tag(d, 960, 230, 'チャンネル登録・高評価', 100, a=C.ramp(t, v.at('チャンネル登録') - 0.3), kind='black')
    C.tag(d, 960, 380, '調べてほしい地理のアイデアは、コメント欄へ', 80, a=C.ramp(t, L[8] + 0.3), kind='black')
    return im


if __name__ == '__main__':
    C.chapter(7, 'あなたの町の遠回りは、何メートルを稼いでいる？', [
        (0, answer, C.CREDIT_MAP), (L[1], slopes, f'{C.CREDIT_CALC}  |  20‰: 土木学会関東支部'),
        (L[2], tunnels, C.CREDIT_JSCE), (L[4], still, C.CREDIT_MAP), (L[5], ask, C.CREDIT_MAP), (L[7], bye, C.CREDIT_MAP)], v)
