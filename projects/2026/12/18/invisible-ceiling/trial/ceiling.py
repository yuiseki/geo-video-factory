"""空港の制限表面 (航空法の「見えない天井」) の高さ (標高, m, T.P.) を任意の地点で計算する。

定義 (原文は /home/yuiseki/Workspaces/tmp/_research/imozuru/invisible-ceiling/sources/egov-koku-ho.md, egov-koku-kisoku.md):
- 進入表面 (法 2 条 8 項、7 項、規則 2 条): 着陸帯の短辺から外へ 3,000 m、勾配 1/50 (ILS の着陸帯)。
  幅は短辺 (着陸帯の幅) から、3,000 m 先で中心線から 600 m (ILS) まで広がる台形。
- 延長進入表面 (法 56 条 2 項): 進入表面と同じ平面を、内側底辺から 15,000 m まで延ばし、斜辺も同じ割合で広げる。
- 水平表面 (法 2 条 9 項、規則 3 条): 標点の真上 45 m の水平面、半径は着陸帯の等級で決まる (A 級 4,000 m)。
- 転移表面 (法 2 条 10 項): 着陸帯の長辺と進入表面の斜辺から、中心線に直角な向きに 1/7 で上がり、水平表面の高さで終わる。
- 円錐表面 (法 56 条 3 項、規則 96 条): 水平表面の外縁から 1/50 で上がり、標点から 16,500 m まで (ILS 空港)。
- 外側水平表面 (法 56 条 4 項、規則 96 条の 2): 円錐表面の上縁 (標点 + 45 + 250 = +295 m) の水平面、標点から 24,000 m まで。
- 物件はどの表面の上にも出てはならないので、ここでは「その地点の上にある表面のうち最も低いもの」を天井とする。

単純化と限界:
- 円錐表面と外側水平表面は、告示で「必要な部分」だけが指定され、羽田 (H16)、伊丹 (H18)、宮崎 (H17) では一部が削除され、
  羽田は R1 (2019) に新飛行経路のため拡張された。この関数はその削除と拡張を知らない (全円とする)。福岡と那覇は H16 の
  検証で見直し不要とされた (koku-002048499 の 11 枚目)。福岡と那覇は全円。伊丹は関西エアポートの概略図から方位の範囲
  (conical_sector, outer_sector) と「延長進入表面の帯の中には置かない」で近似した。羽田は形が読み切れないので内側の 3 表面だけ。
- 着陸帯は滑走路の両端から 60 m 延ばし、幅 300 m とした。滑走路端の座標と標高は OurAirports (runways.csv) の値。
- 地点の座標は標点を原点とする平面直角の近似 (正距円筒) で計算する。24 km の範囲で誤差は 0.1% 程度。
- 特例承認 (法 49 条 1 項ただし書、規則 92 条の 5) で表面の上に出てよい建物があり、天神などはエリアごとの目安で緩和されている。
使い方:
  from ceiling import AIRPORTS, ceiling_tp
  ceiling_tp(AIRPORTS['RJFF'], lon, lat) -> (天井の標高, 効いている表面の名前)
  python3 ceiling.py   # 既知の値 (福岡市の資料) との突き合わせを表示
"""
from __future__ import annotations
import math
import numpy as np

FT = 0.3048


def rw(lat1, lon1, el1_ft, lat2, lon2, el2_ft, ils=True, strip_half=150.0, ext=60.0, ext_ends='ab'):
    """ext_ends: 延長進入表面を付ける端 ('a' は 1 つ目の端の外側、'b' は 2 つ目の端の外側)。"""
    return dict(a=(lon1, lat1), b=(lon2, lat2), ea=el1_ft * FT, eb=el2_ft * FT, ils=ils, strip_half=strip_half, ext=ext, ext_ends=ext_ends)


# 標点 (ARP) の座標は OurAirports、標点の標高は資料の値。runways は OurAirports runways.csv の両端。
AIRPORTS = {
    'RJFF': dict(name='福岡空港', arp=(130.4510040283203, 33.585899353027344), arp_elev=9.1, r_h=4000,  # 9.1 m: chisou-140827-fukuoka (水平表面 54.1 m)
                 conical=True, outer=True, extended=True,
                 runways=[rw(33.596901, 130.442993, 15, 33.575001, 130.457993, 32),
                          rw(33.59597, 130.441223, 23, 33.576405, 130.45459, 23, ils=False)]),  # 2025-03-20 供用の 16R/34L。ILS の着陸帯として扱うと進入表面の下の既存建物 39 棟が突き抜けるが、ILS 以外 (1/40、375 m) とすると 18 棟に減る。どちらかは未照合
    'RJOO': dict(name='大阪国際空港', arp=(135.440829, 34.780853), arp_elev=12.0, r_h=4000,  # 12 m: 外側水平表面「概ね海抜 307 m」(2007 年の国土交通省資料) - 295
                 conical=True, outer=True, extended=True,
                 # 円錐表面は南西側だけ、外側水平表面は南東の一部だけ (関西エアポートの概略図 sources/minoh-koukuhou.pdf 1 ページを目で読んだ方位、未照合)
                 conical_sector=(140, 300), outer_sector=(115, 190), conical_outside_approach=True,
                 runways=[rw(34.795269, 135.428686, 50, 34.7836, 135.442993, 34, ils=False),
                          rw(34.791325, 135.428706, 46, 34.772202, 135.451996, 31, ext_ends='b')]),  # 延長進入表面は南東側だけ (同じ概略図)
    'RJTT': dict(name='東京国際空港', arp=(139.786958, 35.549678), arp_elev=6.4, r_h=4000,  # 6.4 m: 大田区資料 水平表面 AP+52.5 m (AP = TP-1.134 m、未照合)
                 # 円錐表面と外側水平表面は H16 に一部削除、R1 に都心上空ルートのため拡張され、形を資料の図から読み切れないので、ここでは入れない。
                 # 延長進入表面 (15 km、突出不可) も滑走路ごとの指定が図でしか分からないので入れない。内側の 3 表面だけを計算する。
                 conical=False, outer=False, extended=False,
                 runways=[rw(35.549015, 139.761274, 19, 35.567459, 139.777114, 35),
                          rw(35.524003, 139.803464, 46, 35.540598, 139.822125, 55),
                          rw(35.565897, 139.786553, 22, 35.539694, 139.805136, 28),
                          rw(35.559986, 139.769067, 20, 35.5366, 139.785669, 18)]),
    'ROAH': dict(name='那覇空港', arp=(127.639804, 26.192437), arp_elev=3.7, r_h=4000,  # 標点標高は未照合 (OurAirports の 12 ft)
                 conical=True, outer=True, extended=True,
                 runways=[rw(26.209342, 127.645233, 11, 26.182289, 127.646503, 9),
                          rw(26.203056, 127.6324, 16, 26.178706, 127.633547, 14)]),
    'RJSS': dict(name='仙台空港', arp=(140.917007, 38.139702), arp_elev=4.6, r_h=4000,  # 未照合 (OurAirports の 15 ft)
                 conical=True, outer=True, extended=True,
                 runways=[rw(38.138772, 140.898722, 11, 38.142272, 140.932656, 15),
                          rw(38.139458, 140.914747, 6, 38.134399, 140.927002, 5, ils=False)]),
}


def _local(ap, lon, lat):
    lon0, lat0 = ap['arp']
    k = math.cos(math.radians(lat0))
    return (np.asarray(lon) - lon0) * 111320.0 * k, (np.asarray(lat) - lat0) * 110574.0


def ceiling_tp(ap, lon, lat):
    """天井の標高 (m, T.P.) と、効いている表面の名前。lon, lat は配列でよい。天井が無いところは inf。"""
    x, y = _local(ap, lon, lat)
    x = np.atleast_1d(np.asarray(x, float)); y = np.atleast_1d(np.asarray(y, float))
    h0 = ap['arp_elev'] + 45.0
    r = np.hypot(x, y)
    cands = {}
    cands['水平表面'] = np.where(r <= ap['r_h'], h0, np.inf)
    bearing = np.degrees(np.arctan2(x, y)) % 360   # 北から時計回り

    def in_sector(sec):
        if sec is None:
            return np.ones_like(x, bool)
        a, b = sec
        return ((bearing >= a) & (bearing <= b)) if a <= b else ((bearing >= a) | (bearing <= b))
    if ap.get('conical'):
        cands['円錐表面'] = np.where((r > ap['r_h']) & (r <= 16500) & in_sector(ap.get('conical_sector')), h0 + (r - ap['r_h']) / 50.0, np.inf)
    if ap.get('outer'):
        top = h0 + (16500 - ap['r_h']) / 50.0
        cands['外側水平表面'] = np.where((r > 16500) & (r <= 24000) & in_sector(ap.get('outer_sector')), top, np.inf)
    appr = np.full_like(x, np.inf); trans = np.full_like(x, np.inf)
    in_appr_proj = np.zeros_like(x, bool)
    for w in ap['runways']:
        ax, ay = _local(ap, *w['a']); bx, by = _local(ap, *w['b'])
        L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
        # 着陸帯: 滑走路の両端から ext 延ばす。s は着陸帯の a 側の端からの距離、t は中心線からの横の距離
        sax, say = ax - ux * w['ext'], ay - uy * w['ext']
        S = L + 2 * w['ext']
        s = (x - sax) * ux + (y - say) * uy
        t = np.abs(-(x - sax) * uy + (y - say) * ux)
        hw = w['strip_half']
        slope, half_end = (1 / 50, 600.0) if w['ils'] else (1 / 40, 375.0)
        flare = (half_end - hw) / 3000.0
        for d, e, end in ((-s, w['ea'], 'a'), (s - S, w['eb'], 'b')):   # d: 着陸帯の短辺から外向きの距離
            length = 15000.0 if ap.get('extended') and w['ils'] and end in w['ext_ends'] else 3000.0
            half = hw + flare * np.clip(d, 0, None)
            inside = (d >= 0) & (d <= length) & (t <= half)
            h_app = e + d * slope
            appr = np.where(inside, np.minimum(appr, h_app), appr)
            in_appr_proj |= inside
            # 進入表面の斜辺からの転移表面 (水平表面の高さまで)
            side = (d >= 0) & (d <= length) & (t > half)
            h_tr = h_app + (t - half) / 7.0
            trans = np.where(side & (h_tr <= h0), np.minimum(trans, h_tr), trans)
        # 着陸帯の長辺からの転移表面 (着陸帯の標高は両端の線形補間)
        along = (s >= 0) & (s <= S) & (t > hw)
        e_strip = w['ea'] + (w['eb'] - w['ea']) * np.clip(s / S, 0, 1)
        h_tr = e_strip + (t - hw) / 7.0
        trans = np.where(along & (h_tr <= h0), np.minimum(trans, h_tr), trans)
        on_strip = (s >= 0) & (s <= S) & (t <= hw)
        appr = np.where(on_strip, np.minimum(appr, e_strip), appr)
    if ap.get('conical_outside_approach'):
        # 伊丹の概略図では、円錐表面と外側水平表面は延長進入表面の帯の外にだけ描かれている
        for k in ('円錐表面', '外側水平表面'):
            if k in cands:
                cands[k] = np.where(in_appr_proj, np.inf, cands[k])
    cands['進入表面'] = appr
    cands['転移表面'] = trans
    names = list(cands)
    stack = np.vstack([cands[n] for n in names])
    i = np.argmin(stack, axis=0)
    return stack[i, np.arange(stack.shape[1])], np.array(names, dtype=object)[i]


def distance_m(ap, lon, lat):
    x, y = _local(ap, lon, lat)
    return np.hypot(x, y)


if __name__ == '__main__':
    ap = AIRPORTS['RJFF']
    checks = [  # 地点, lon, lat, 地盤の標高の目安 (m), 資料の値
        ('天神 明治通り (天神交差点付近)', 130.3990, 33.5915, 2.5, '2014 年 11 月以前 約 67 m (地上) / 資料: H = GL + 65～75 m'),
        ('博多駅', 130.4207, 33.5897, 5.0, '資料: H = GL + 50 m'),
        ('福岡市役所', 130.4017, 33.5902, 2.5, '避雷針 約 76 m'),
        ('旧大名小学校跡地', 130.3946, 33.5888, 3.0, '2017 年 7 月 76 m -> 115 m'),
        ('ヒルトン福岡シーホーク', 130.3605, 33.5934, 3.0, '約 143.3 m (地上)'),
        ('福岡タワー', 130.3514, 33.5933, 3.0, '約 234 m (地上)'),
    ]
    for name, lon, lat, gl, note in checks:
        c, s = ceiling_tp(ap, lon, lat)
        print(f'{name}: 天井 {c[0]:.1f} m (T.P.), 地上から約 {c[0]-gl:.1f} m, {s[0]}, 標点から {distance_m(ap, lon, lat):.0f} m / {note}')
