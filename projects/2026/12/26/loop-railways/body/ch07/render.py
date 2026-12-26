"""計画された大きな輪: 東京、横浜、京都。長さ、お金、人の動き

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(7)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

T8, YK, KY = (D['plans'][k]['ring'] for k in ('エイトライナーとメトロセブン', '横浜環状鉄道', '京都 LRT 大環状線'))


def tokyo(t, s):
    c = C.fit_ring(None, C.LEFT, pts=T8)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.18)
    C.stroke(im, C.on(c, C.ring_pts('山手線')), C.LOOP, 11)
    C.dashed(im, C.cut(C.on(c, T8), C.ease((s - 0.6) / 3.5)), C.PLAN, 13)
    d = C.side(im)
    C.text(d, C.pt(c, (35.68, 139.735)), '山手線', 56, C.LOOP, 'black', 'mm', stroke=6)
    C.text(d, (1190, 330), 'メトロセブン', 88, C.WHITE, 'black', 'ls', R(t, 'メトロセブンと'), 8)
    C.text(d, (1190, 440), 'エイトライナー', 88, C.WHITE, 'black', 'ls', R(t, 'エイトライナーです'), 8)
    C.num(d, 1190, 680, '73.3', 'km', 200, C.PLAN, R(t, '73.3'))
    C.text(d, (1190, 820), '山手線の2倍超', 88, C.WHITE, 'black', 'ls', R(t, '2倍を'), 8)
    return im


def cost(t, s):
    im = C.blank()
    d = C.draw(im)
    C.text(d, (960, 330), '2000年の国会で示された試算', 72, C.WHITE, 'black', 'ms')
    C.num(d, 960, 640, '1兆6千', '億円', 300, C.PLAN, R(t, '1兆6千'), 'm')
    return im


def radial(t, s, words=True):
    """都心へ向かう動き (白) と、輪の方向の動き (藤色の点線)。量は表さない図。"""
    im = C.blank()
    cx, cy = 600, 530
    p = C.Pen()
    for k in range(12):
        a = math.radians(30 * k + 8)
        p.line([(cx + 60 * math.cos(a), cy + 60 * math.sin(a)), (cx + 340 * math.cos(a), cy + 340 * math.sin(a))], 5)
    p.put(im, C.WHITE, 0.45)
    q = C.Pen()
    for k in range(12):
        a = math.radians(30 * k + 8)
        for j in range(3):
            r = 340 - ((s * 95 + j * 93) % 280)
            q.dot(cx + r * math.cos(a), cy + r * math.sin(a), 11)
    q.put(im, C.WHITE)
    late = R(t, '輪の方向に')
    if late > 0:
        C.dashed(im, [(cx + 250 * math.cos(math.radians(i)), cy + 250 * math.sin(math.radians(i))) for i in range(0, 361, 8)], C.PLAN, 12, late, 22, 14)
    d = C.draw(im)
    C.plate(d, cx, cy, '都心', 60, side='u', gap=-40)
    if not words:
        return im
    C.text(d, (1080, 420), '人の動きは', 88, C.WHITE, 'black', 'ls')
    C.text(d, (1080, 550), '放射状に集中', 116, C.WHITE, 'black', 'ls', R(t, '放射状に'))
    C.text(d, (1080, 720), '輪の方向は？', 100, C.PLAN, 'black', 'ls', late)
    return im


def yokohama(t, s):
    c = C.fit_ring(None, C.LEFT, pts=YK)
    im = C.rails(C.shot('yokohama', c), 'yokohama', c, a=0.2)
    g = C.ease((t - at('計画の中で') + 0.2) / 1.5)
    q = C.on(c, YK)   # 2 番目と 3 番目の点が、日吉と中山。開業した区間は、点線を消して線路を描く
    if g > 0:
        C.dashed(im, q[:2], C.PLAN, 12)
        C.dashed(im, q[2:], C.PLAN, 12)
        C.dashed(im, q[1:3], C.PLAN, 12, 1 - g)
    else:
        C.dashed(im, C.cut(q, C.ease((s + 0.3) / 3)), C.PLAN, 12)
    if g > 0:
        for l in D['lines']['green']:
            C.stroke(im, C.on(c, l), C.WHITE, 15, g)
    d = C.side(im)
    C.text(d, (1190, 440), '横浜', 116, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 600), '開業したのは', 84, C.WHITE, 'black', 'ls', R(t, '計画の中で'), 8)
    C.text(d, (1190, 720), 'グリーンラインだけ', 72, C.WHITE, 'black', 'ls', R(t, 'グリーンライン'), 8)
    for n, p, z in (('中山', (35.5148, 139.5396), 'd'), ('日吉', (35.5537, 139.6470), 'd')):
        C.plate(d, *C.pt(c, p), n, side=z, a=R(t, '中山と'))
    return im


def kyoto(t, s):
    c = C.fit_ring(None, C.LEFT, pts=KY)
    im = C.rails(C.shot('kyoto', c), 'kyoto', c, a=0.2)
    q = C.on(c, KY + [KY[0]])
    C.dashed(im, C.cut(q, C.ease((s + 0.3) / 3)), C.PLAN, 13)
    d = C.side(im)
    C.text(d, (1190, 320), '京都 2005年の案', 76, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 520, '22.2', 'km', 170, C.PLAN, R(t, '22.2'))
    C.num(d, 1190, 690, '約598', '億円', 150, C.WHITE, R(t, 'およそ598'))
    C.text(d, (1190, 840), '車の流れに大きな影響', 60, C.WHITE, 'black', 'ls', R(t, '車の流れに'), 7)
    return im


def reason(t, s):
    im = radial(at('国は、首都圏') + 0.5, s, False)
    C.dashed(im, [(600 + 250 * math.cos(math.radians(i)), 530 + 250 * math.sin(math.radians(i))) for i in range(0, 361, 8)], C.PLAN, 12, 1, 22, 14)
    d = C.draw(im)
    C.text(d, (1080, 400), '輪は長くて高い', 100, C.PLAN, 'black', 'ls')
    C.text(d, (1080, 560), '人は中心へ', 116, C.WHITE, 'black', 'ls', R(t, '街の中心へ'))
    C.text(d, (1080, 740), 'ほかの街も同じ？', 84, C.WHITE, 'black', 'ls', R(t, 'ほかの街に'))
    return im


def ask(t, s):
    im = C.blank()
    K = D['plans']['神戸 市営地下鉄']
    c = C.fit_ring(None, (400, 170, 1520, 690), pts=K['ring'])
    C.stroke(im, C.on(c, K['ring'][:K['split']]), C.WHITE, 15, 1, 0)
    C.stroke(im, C.on(c, K['ring'][K['split']:]), C.WHITE, 15, 1, 0)
    d = C.draw(im)
    C.text(d, (960, 860), '2本できたのに、輪にならない', 104, C.GAP, 'black', 'ms')
    return im


X = f'{C.CITY}  |  計画の線は経由地を結んだ概略'
C.chapter(7, '計画された大きな輪は、なぜ増えない？', [(0, tokyo, X), (at('2000年の国会'), cost, '国会会議録 2000年2月28日 衆議院予算委員会第七分科会'), (at('国は、首都圏'), radial, '国会会議録 2000年2月28日 衆議院予算委員会第七分科会  |  動きの向きを表す図（量は表さない）'),
          (at('横浜にも'), yokohama, f'{X}  |  運輸政策審議会 答申第18号'), (at('京都市は'), kyoto, f'{X}  |  京都市 LRTの調査（2005年）'),
          (at('輪の鉄道は、長くて'), reason, '動きの向きを表す図（量は表さない）'), (at('ところが、線路が'), ask, C.CREDIT_RAIL)], v)
