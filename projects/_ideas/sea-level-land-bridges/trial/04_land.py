"""海面を下げるごとの、日本の陸の広さ、海岸線の長さ、都市から海までの距離、湾が湖になる深さを求める。

入力: 02 と同じ格子と、yuiseki/jp-admin-2026-09 の prefectures.parquet (都道府県の境界、CC BY 4.0。元は国勢調査 2020 の境界)
      JP_ADMIN に置き場所を書いて渡す
出力: trial/out/land.json、標準出力
方法: 日本の陸がいちばん近いマスを日本の側と数える (帰属の争いがある島と、そのまわりは数えない)。
      海は、太平洋とつながっている海のマスだけとする (斜めもつながると見る)。
      海岸線は、その海と日本の側の陸の境目の辺を足し、格子の階段で長くなる分を円周率/4 で直す。長さは格子の粗さで変わる。
実行: 上限を付けて JP_ADMIN=<parquet> python3 -I 04_land.py
"""
import importlib.util, json, os
from pathlib import Path
import geopandas as gpd, numpy as np
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy import ndimage as ndi

H = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('links', H / '02_links.py'); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
W, E_, S, N = 121.0, 150.0, 22.5, 48.5
CITY = {'東京駅': (139.7671, 35.6812), '大阪駅': (135.4959, 34.7025), '名古屋駅': (136.8816, 35.1709), '博多駅': (130.4207, 33.5898),
        '広島駅': (132.4753, 34.3978), '新潟駅': (139.0613, 37.9122), '仙台駅': (140.8824, 38.2601), '函館駅': (140.7263, 41.7737)}
BAY = {'東京湾': (139.85, 35.5), '大阪湾': (135.25, 34.5), '播磨灘': (134.5, 34.5), '備讃瀬戸の東': (134.2, 34.45), '伊勢湾': (136.75, 34.8), '陸奥湾': (140.8, 41.05),
       '鹿児島湾の奥': (130.73, 31.65), '有明海': (130.35, 32.95), '富山湾': (137.3, 36.95), '日本海': (135.0, 40.0), '噴火湾': (140.6, 42.3)}
PAC = (146.0, 34.0)
EIGHT = np.ones((3, 3), int)


def main():
    _, _, d = L.load()
    r0, c0 = L.rc(W, N); r1, c1 = L.rc(E_, S); D = d[r0:r1, c0:c1]
    lat = N - (np.arange(D.shape[0]) + .5) * L.RES
    ky = 111.2 * L.RES; kx = 111.2 * L.RES * np.cos(np.radians(lat)); ca = ky * kx
    pf = gpd.read_parquet(os.environ['JP_ADMIN'])
    jp = rasterize(pf.geometry, D.shape, transform=from_origin(W, N, L.RES, L.RES), all_touched=True).astype(bool)
    land0 = D == 0
    # 県の境界に触れる陸のかたまりのマスを日本とする。ほかの陸のかたまりは日本の外
    idx = ndi.distance_transform_edt(~land0, sampling=(1, .8), return_distances=False, return_indices=True)
    side = (jp & land0)[idx[0], idx[1]]; del idx
    pc = lambda p: (int((N - p[1]) / L.RES), int((p[0] - W) / L.RES))
    rows = []
    for lv in [0, 5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 125, 130, 134, 140]:
        land = D <= lv
        lab, _ = ndi.label(~land, EIGHT); sea = lab == lab[pc(PAC)]; del lab
        a = float(((land & side).sum(1) * ca).sum())
        J = land & side
        v = ((J[:-1] & sea[1:]).sum(1) * kx[:-1]).sum() + ((sea[:-1] & J[1:]).sum(1) * kx[:-1]).sum()
        h = ((J[:, :-1] & sea[:, 1:]).sum() + (sea[:, :-1] & J[:, 1:]).sum()) * ky
        r = dict(下げ=lv, 陸km2=round(a), 海岸線km=round(float(v + h) * np.pi / 4))
        yy, xx = np.nonzero(sea)
        for c, p in CITY.items():
            q = np.hypot((yy + .5) * -L.RES + N - p[1], ((xx + .5) * L.RES + W - p[0]) * np.cos(np.radians(p[1])))
            k = q.argmin(); r[c] = round(float(q[k]) * 111.2, 1)
            if c == '東京駅' or c == '大阪駅': r[c + 'の海'] = [round(W + (xx[k] + .5) * L.RES, 2), round(N - (yy[k] + .5) * L.RES, 2)]
        for b, p in BAY.items(): r[b] = '海' if sea[pc(p)] else '陸' if land[pc(p)] else '湖'
        rows.append(r); print(r, flush=True)
    neg = (12000 - D.astype(np.int32)).astype(np.int16)
    o = np.argsort(neg.ravel(), kind='stable').astype(np.int32)
    sill = {}
    for b, p in BAY.items():
        rep = np.full(D.size, -1, np.int32)
        y, x = pc(p); rep[y * D.shape[1] + x] = 0; y, x = pc(PAC); rep[y * D.shape[1] + x] = 1
        c, _, _, i = L.kruskal(neg, o, rep, True)[0]; y, x = divmod(i, D.shape[1])
        sill[b] = (12000 - c, round(W + (x + .5) * L.RES, 3), round(N - (y + .5) * L.RES, 3)); print(b, sill[b], flush=True)
    json.dump(dict(rows=rows, sill=sill), open(H / 'out/land.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
