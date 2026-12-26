"""名城線: 1961 年の計画から 2004 年の輪まで。区間は開いた年の順に描く

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(4)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

CASTLE = (35.18553, 136.89907)   # 天守の屋根 (地理院タイルの空中写真で読んだ)
T = {2003: v.end('次の区間が') - 0.1}   # 台本で言わない 2003 年の区間は、2000 年の文のあとに描く
STEPS = ((1965, '1965年です'), (1967, '街の中心から'), (1971, 'そして東へ'), (1974, '1974年に'), (2000, '次の区間が'), (2003, '次の区間が'), (2004, '最後の区間'))


def cam(s):
    return C.zoom(C.fit_ring('名城線', C.LEFT), 1 + 0.03 * C.clamp(s / 45))


def base(s):
    c = cam(s)
    return c, C.rails(C.shot('nagoya', c), 'nagoya', c, a=0.18)


def plan(t, s):
    c, im = base(s)
    q = C.on(c, C.ring_pts('名城線'))
    f = C.cut(q, C.ease((s + 0.3) / 3))
    k = max(1, len(q) // 60)
    p = C.Pen()
    for i in range(0, len(f) - k, 2 * k):
        p.line(f[i:i + k + 1], 11)
    p.put(im, C.PLAN)
    d = C.side(im)
    C.text(d, (1190, 330), '名古屋の地下鉄', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (1190, 460), '名城線', 120, C.WHITE, 'black', 'ls', stroke=8)
    C.num(d, 1190, 690, '1961', '年', 180, C.WHITE, R(t, '1961年'))
    C.text(d, (1190, 830), '輪に決まる', 104, C.PLAN, 'black', 'ls', R(t, '環状線を'), 8)
    return im


def grow(t, s):
    c, im = base(s + 12)
    q = C.on(c, C.ring_pts('名城線'))
    k = max(1, len(q) // 60)
    p = C.Pen()
    for i in range(0, len(q) - k, 2 * k):
        p.line(q[i:i + k + 1], 7)
    p.put(im, C.PLAN, 0.7)
    now, first = 1961, True
    for (y, key), (y2, parts, _) in zip(STEPS, D['meijo']):
        t0 = T.get(y, at(key) - 0.2)
        if t > t0:
            now = y
            last = y == 2004
            for l in parts:
                C.stroke(im, C.cut(C.on(c, l), C.ease((t - t0) / 1.2)), C.GAP if last and t < at('名城線は、とうとう') else C.LOOP, 15)
    d = C.side(im)
    if t > at('1974年に') - 0.1:
        C.plate(d, *C.pt(c, D['stations']['名城線']['新瑞橋'][::-1]), '新瑞橋', side='l', a=R(t, '1974年に'))
    if now > 1961:
        C.num(d, 1190, 500, f'{2004 if t > at("2004年10月") - 0.2 else now}', '年', 220, C.WHITE)
    C.text(d, (1190, 660), '残りは東側', 100, C.PLAN, 'black', 'ls', R(t, '残りは') * (1 - R(t, '次の区間が')), 8)
    C.text(d, (1190, 660), '26年ぶりに開業', 86, C.WHITE, 'black', 'ls', R(t, '次の区間が') * (1 - R(t, '2004年10月')), 8)
    C.text(d, (1190, 660), '輪になった', 120, C.LOOP, 'black', 'ls', R(t, 'とうとう'), 8)
    return im


def years(t, s):
    c, im = base(s + 34)
    q = C.on(c, C.ring_pts('名城線'))
    C.stroke(im, q, C.LOOP, 15)
    if t > at('地下鉄の電車が') - 0.1:
        for k in range(4):
            C.train(im, *C.along(q, (s / 9 + k / 4) % 1), r=12)
    d = C.side(im)
    C.num(d, 1190, 560, '43', '年', 330, C.LOOP)
    C.text(d, (1190, 740), '全国で初めて', 100, C.WHITE, 'black', 'ls', R(t, '全国で初めて'), 8)
    return im


def castle(t, s):
    full = C.fit_ring('名城線', C.LEFT)
    near = C.cam(CASTLE[0], CASTLE[1] + 0.003, 52000, 620, 540)
    c = C.move(full, near, s / 2)
    im = C.over(C.shot('nagoya', c), 'castle', c, C.clamp((c[2] - 22000) / 14000))
    C.shade(im, (0, 0, C.W, C.H), 0.3)
    C.stroke(im, C.on(c, C.ring_pts('名城線')), C.LOOP, 15)
    x, y = C.pt(c, CASTLE)
    C.marker(im, x, y, C.WHITE, 15)
    ring = C.on(c, C.ring_pts('名城線'))
    p = min(ring, key=lambda q: abs(q[1] - y) + (1e6 if q[0] < x else 0) + abs(q[0] - x) * 0.2)
    d = C.side(im)
    C.plate(d, x, y, '名古屋城', 64, side='u', a=C.ramp(s, 1.6))
    if t > at('名古屋城は、線路') - 0.1:
        C.Pen().dash((x, y), (p[0], y), 8, 18, 12).put(im, C.WHITE)
        C.num(d, 1190, 720, '約500', 'm', 190, C.WHITE)
    C.text(d, (1190, 480), '輪の外側', 124, C.WHITE, 'black', 'ls', R(t, '輪の外側に'), 8)
    return im


def ask(t, s):
    c, im = base(s + 40)
    q = C.on(c, C.ring_pts('名城線'))
    C.Pen().poly(q).put(im, C.LOOP, 0.35)
    C.stroke(im, q, C.LOOP, 13)
    d = C.side(im)
    C.text(d, C.pt(c, (35.155, 136.935)), '中', 150, C.WHITE, 'black', 'mm', stroke=8)
    C.text(d, (1190, 520), '人が多いのは、', 88, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 670), '中？ 外？', 150, C.LOOP, 'black', 'ls', stroke=8)
    return im


N = f'{C.CITY}  |  開業年: 国土数値情報 鉄道時系列データ'
C.chapter(4, '輪として計画された地下鉄は、何年でできた？', [(0, plan, f'{C.CITY}  |  計画: 名古屋市営交通百年史'), (at('最初の区間'), grow, N), (at('計画が決まって'), years, f'{C.CITY}  |  名古屋市営交通百年史'),
          (at('名城線という'), castle, f'{C.CITY}  |  {C.CREDIT_PHOTO}'), (at('では、輪の中と'), ask, C.CITY)], v)
