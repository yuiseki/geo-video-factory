"""ベクトルタイルの都府県界と、国土数値情報 N03 (2021) の県境の線が、どれだけ離れているかを測る。
使い方: python3 -I 03_check_line.py <C>   (02_count.py gsi の後)
N03 の線の上に 50 m おきに点を打ち、ベクトルタイルの線までの距離を出す。逆向きも出す。"""
import pathlib, pickle, sys
import numpy as np, shapely
C = pathlib.Path(sys.argv[1]); R = 6378137.0
L = pickle.load(open(C / "border.pkl", "rb"))["lines"]
N = pickle.load(open(C / "lines.pkl", "rb"))
def m(g): return shapely.transform(g, lambda c: np.stack([np.radians(c[:, 0]) * R, np.arcsinh(np.tan(np.radians(c[:, 1]))) * R], 1))
n = [q for g, _ in N.values() for q in shapely.get_parts(m(g))]
def pts(ls):
    P = []
    for l in ls:
        P.append(shapely.get_coordinates(shapely.line_interpolate_point(l, np.arange(0, l.length, 60))))
    return np.concatenate(P)
for a, A, B in (("N03 からタイル", n, L), ("タイルから N03", L, n)):
    p = pts(A); d = shapely.STRtree(B).query_nearest(shapely.points(p), return_distance=True, all_matches=False)[1] / np.cosh(p[:, 1] / R)
    print(a, len(p), "点 中央値", round(np.median(d), 2), "m、2 m 以内", round((d < 2).mean(), 4), "10 m 以内", round((d < 10).mean(), 4), "50 m 超", round((d > 50).mean(), 4))
print("線の長さ km", round(sum(l.length / np.cosh(l.centroid.y / R) for l in L) / 1000), "N03", round(sum(k for _, k in N.values())))
