"""海峡を 1 つずつ小さな窓で切り、直接わたる道の深さと、海面を下げた時に残る海の幅を求める。

入力: 02_links.py と同じ。出力: trial/out/straits.json、標準出力
方法: 深さは 02 と同じ (窓の外を通る道は使わない)。
      残る幅は、陸からの距離の格子で同じ計算をし、途中の最大の距離の 2 倍を、いちばん広い 1 回の渡りとする。飛び石の島も使う。
      格子の粗さの影響は、2 マス角と 4 マス角の平均に落とした格子で見る。
実行: 上限を付けて python3 -I 03_straits.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

H = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('links', H / '02_links.py'); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)

S = {  # 名前: (西、東、南、北、片側の点、反対側の点)
    '関門海峡': (130.6, 131.2, 33.7, 34.2, (131.1, 34.1), (130.9, 33.78)),
    '本州と四国 (瀬戸内海)': (132.0, 135.2, 33.3, 35.0, (134.0, 34.9), (133.6, 33.8)),
    '明石海峡': (134.7, 135.3, 34.3, 34.9, (135.0, 34.8), (134.85, 34.4)),
    '四国と九州 (豊後水道)': (131.6, 132.8, 32.5, 33.9, (132.7, 33.4), (131.7, 33.1)),
    '津軽海峡': (139.0, 143.0, 40.2, 42.4, (140.8, 40.5), (140.4, 42.0)),
    '宗谷海峡': (140.8, 143.6, 44.6, 47.0, (142.0, 45.0), (142.3, 46.9)),
    '間宮海峡': (139.5, 143.5, 50.0, 54.0, (140.2, 51.0), (142.8, 51.0)),
    '対馬海峡東水道 (九州と対馬)': (128.4, 131.6, 32.8, 35.0, (130.4, 33.4), (129.25, 34.25)),
    '対馬海峡西水道 (対馬と朝鮮半島)': (127.0, 131.0, 33.6, 36.5, (129.25, 34.25), (128.6, 35.5)),
    '佐渡海峡': (137.5, 140.0, 36.9, 39.0, (138.9, 37.3), (138.35, 38.05)),
    '奥尻海峡': (138.8, 140.6, 41.6, 42.8, (140.2, 42.2), (139.45, 42.17)),
    '大隅海峡 (九州と種子島)': (130.0, 131.8, 30.0, 31.8, (130.9, 31.4), (130.95, 30.55)),
    'トカラ (九州と奄美大島)': (127.0, 132.0, 27.9, 32.2, (130.7, 31.8), (129.4, 28.3)),
    '沖縄島と宮古島': (124.5, 129.0, 23.8, 27.2, (128.0, 26.6), (125.3, 24.8)),
    '与那国島と台湾': (120.5, 123.3, 23.0, 25.8, (123.0, 24.46), (121.3, 24.3)),
    '本州と伊豆大島': (138.5, 140.2, 34.2, 35.6, (139.0, 35.4), (139.4, 34.73)),
}


def run(cost, a, b, eight, W, N, res):
    rep = np.full(cost.size, -1, np.int32); rep[a] = 0; rep[b] = 1
    o = np.argsort(cost.ravel(), kind='stable').astype(np.int32)
    ev = L.kruskal(cost, o, rep, eight)
    c, _, _, i = ev[0]
    y, x = divmod(i, cost.shape[1])
    return c, round(W + (x + .5) * res, 3), round(N - (y + .5) * res, 3), i


def main():
    e, tid, d = L.load()
    out = {}
    for k, (w, ea, s, n, p, q) in S.items():
        r0, c0 = L.rc(w, n); r1, c1 = L.rc(ea, s)
        D, T, E = d[r0:r1, c0:c1].copy(), tid[r0:r1, c0:c1], e[r0:r1, c0:c1]
        W, N = L.W + c0 * L.RES, L.N - r0 * L.RES
        def cell(pt, f=1, M=D):
            y, x = int((N - pt[1]) / (L.RES * f)), int((pt[0] - W) / (L.RES * f))
            m = np.argwhere(M == 0); m = m[((m - (y, x)) ** 2).sum(1).argmin()]
            return m[0] * M.shape[1] + m[1]
        rec = {}
        for eight in (False, True):
            v = run(D, cell(p), cell(q), eight, W, N, L.RES)
            rec['8方向' if eight else '4方向'] = v[0]
            if not eight:
                y, x = divmod(v[3], D.shape[1]); rec['所'] = v[1:3]
                near = T[max(0, y - 12):y + 13, max(0, x - 12):x + 13]
                rec['まわりのTID'] = {int(a): int(b) for a, b in zip(*np.unique(near, return_counts=True))}
        for f in (2, 4):  # 平均で粗くする
            h, g = D.shape[0] // f * f, D.shape[1] // f * f
            M = D[:h, :g].reshape(h // f, f, g // f, f).mean((1, 3)).round().astype(np.int16)
            l = (D[:h, :g] == 0).reshape(h // f, f, g // f, f).mean((1, 3)) >= .5
            M = np.where(l, 0, np.maximum(M, 1)).astype(np.int16)
            rec[f'{f}マス角の平均'] = run(M, cell(p, f, M), cell(q, f, M), False, W, N, L.RES * f)[0]
        ky = 111.2 * L.RES; kx = ky * np.cos(np.radians((s + n) / 2))
        for lv in (0, 60, 100, 110, 120, 125, 130, 134):
            if lv >= rec['4方向']: rec[f'残る幅{lv}m'] = 0; continue
            land = D <= lv
            dist = ndi.distance_transform_edt(~land, sampling=(ky, kx))
            c = np.where(land, 0, np.maximum((dist * 100).round(), 1)).astype(np.int16)
            # 片側と反対側の代表のマスは元の陸から選ぶ
            rec[f'残る幅{lv}m'] = round(run(c, cell(p), cell(q), True, W, N, L.RES)[0] / 50, 1)
        out[k] = rec; print(k, rec)
    json.dump(out, open(H / 'out/straits.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
