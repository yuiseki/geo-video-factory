"""海面を何 m 上げると本州が 2 つに切れるか。

入力: tmp/.cache/watershed-japan/main_{e,w}_z10.npz (地理院の標高タイル dem_png をズーム 10 でつないだ物。1 マス 約 125 m。
      _ideas/watershed-japan/trial の fetch_dem.py と watershed.py で作る。出典: 国土地理院、地理院タイル)
出力: trial/out/rise.json、標準出力
方法: 海とつながる低い所だけを水にする (海とつながらない低地は乾いたまま)。陸は上下左右、水は斜めもつなぐ。
      本州のかたまりが割れた時の、いちばん大きい 2 つの広さを出す。「2 つに切れる」は、2 番目が 1 万 km2 を超えた時とする。
実行: 上限を付けて python3 -I 05_rise.py
"""
import json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

H = Path(__file__).resolve().parent
C = H.parents[3] / 'tmp/.cache/watershed-japan'


def main():
    z = {k: np.load(C / f'main_{k}_z10.npz') for k in 'ew'}
    x0 = min(int(z[k]['origin'][0]) for k in z); y0 = min(int(z[k]['origin'][1]) for k in z)
    s = {k: z[k]['dem'].shape for k in z}
    X = max(int(z[k]['origin'][0]) - x0 + s[k][1] // 256 for k in z); Y = max(int(z[k]['origin'][1]) - y0 + s[k][0] // 256 for k in z)
    M = np.full((Y * 256, X * 256), np.nan, np.float32)
    for k in 'we':
        r, c = (int(z[k]['origin'][1]) - y0) * 256, (int(z[k]['origin'][0]) - x0) * 256
        v = M[r:r + s[k][0], c:c + s[k][1]]; d = z[k]['dem']; np.copyto(v, d, where=~np.isnan(d))
    n = 256 * 1024
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (np.arange(M.shape[0]) + y0 * 256 + .5) / n))))
    ca = (40075.017 / n * np.cos(np.radians(lat))) ** 2
    ll = lambda r, c: (round((c + x0 * 256) / n * 360 - 180, 3), round(float(lat[int(r)]), 3))
    sea0 = np.isnan(M); out = []
    def px(lon, la): return (int((1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n) - y0 * 256, int((lon + 180) / 360 * n) - x0 * 256)
    seed = px(142.0, 37.0)
    def split(h):
        w = sea0 | (M <= h)
        lab, _ = ndi.label(w, np.ones((3, 3), int)); w = lab == lab[seed]; del lab
        lab, m = ndi.label(~w)
        hon = lab[px(138.0, 36.2)]
        A = np.bincount(lab.ravel(), np.repeat(ca, M.shape[1]), m + 1); A[0] = 0
        return lab, A, hon
    base, A0, hon0 = split(-50); mask = base == hon0
    print('いまの本州のかたまり', round(A0[hon0])); prev = None; done = False
    for h in [2, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90] + [round(94 + .5 * i, 1) for i in range(6)] + [98, 100]:
        lab, A, _ = split(h)
        ids = np.unique(lab[mask]); ids = ids[ids > 0]; o = ids[np.argsort(-A[ids])][:4]
        r = dict(上げ=h, かたまり=[(round(A[i]), *ll(*[int(np.median(q)) for q in np.nonzero(lab == i)])) for i in o])
        out.append(r); print(r, flush=True)
    json.dump(out, open(H / 'out/rise.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
