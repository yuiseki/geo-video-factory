"""公開してよい画 2 枚を trial/out/ に作る。(1) 全国の図、(2) 名前を出せる 6 か所の空中写真。個人の家の場所は出さない。
使い方: python3 -I 11_maps.py <C> <trial/out>     先に 02、05、10 を走らせる。
(1) の点は、県境の線の上に描かれた建物 (候補) を 10 km のますでまとめた数。1 棟ずつの場所は出さない。
(2) の赤は地理院の地図の都府県界。真の位置と十数 m ずれることがある。アマンディだけ、登記所備付地図の筆から引いた境を白の破線で重ねる。
"""
import collections, importlib.util, pathlib, pickle, sys
import numpy as np, shapely
C, O = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
sp = importlib.util.spec_from_file_location("chips", pathlib.Path(__file__).with_name("04_chips.py")); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H); plt = H.plt
R = 6378137.0
D = pickle.load(open(C / "table.pkl", "rb")); L = pickle.load(open(C / "border.pkl", "rb"))["lines"]; lt = shapely.STRtree(L)
def xy(la, lo): return np.radians(lo) * R, np.arcsinh(np.tan(np.radians(la))) * R
cnt = collections.Counter()
for r in D:
    if r["depth"] >= 5:
        c = r["geom"].centroid; w = 10000 * np.cosh(c.y / R); cnt[(round(c.x / 12500), round(c.y / 12500))] += 1
fig, a = plt.subplots(figsize=(16, 9), dpi=120); fig.patch.set_facecolor("#0f1720"); a.set_facecolor("#0f1720")
for l in L: a.plot(*l.xy, color="#6f8296", lw=.7)
P = np.array([(k[0] * 12500, k[1] * 12500, v) for k, v in cnt.items()]); P = P[P[:, 2].argsort()]
a.scatter(P[:, 0], P[:, 1], s=P[:, 2] * 9 + 8, c="#ffb000", alpha=.75, lw=0)
x0, y0 = xy(30.9, 127.2); x1, y1 = xy(41.7, 145); a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect("equal"); a.axis("off")
n = sum(cnt.values())
a.text(.02, .95, "県境の線の上に、建物が描かれている所", transform=a.transAxes, color="w", fontsize=24, va="top")
a.text(.02, .885, f"両側へ 5 m 以上入る建物 {n} 棟。約 10 km のますごとの数\nただし地図の線は土地の境から十数 m ずれることがあり、\n実際にまたぐ棟数ではない", transform=a.transAxes, color="#cfd8e3", fontsize=14, va="top")
for i, v in enumerate((1, 10, 50)):
    a.scatter([.05], [.60 - i * .06], s=v * 9 + 8, c="#ffb000", transform=a.transAxes, lw=0); a.text(.09, .60 - i * .06, f"{v} 棟", transform=a.transAxes, color="w", fontsize=13, va="center")
a.text(.98, .02, "国土地理院 最適化ベクトルタイルを加工して作成", transform=a.transAxes, color="#cfd8e3", fontsize=11, ha="right")
fig.subplots_adjust(0, 0, 1, 1); fig.savefig(O / "japan_candidates.png"); plt.close(fig)

S = [("イオンモール高の原 (京都府 / 奈良県)", 34.72536, 135.79053, 190), ("大阪国際空港ターミナルビル (大阪府 / 兵庫県)", 34.7905, 135.4412, 330), ("筑紫野温泉アマンディ (福岡県 / 佐賀県)", 33.43971, 130.53581, 75),
     ("熊野皇大神社と熊野神社 (長野県 / 群馬県)", 36.36962, 138.65625, 32), ("渋峠ホテル (群馬県 / 長野県)", 36.66675, 138.5341, 70), ("槍ヶ岳山荘 (長野県 / 岐阜県)", 36.34098, 137.64571, 60)]
par = pickle.load(open(C / "parcels.pkl", "rb")); am = next((r for r in D if any(t.get("name") and "アマンディ" in t["name"] for t, _ in r["osm"])), None)
fig, ax = plt.subplots(2, 3, figsize=(16, 11.4), dpi=120); fig.patch.set_facecolor("#0f1720")
for a, (t, la, lo, half) in zip(ax.flat, S):
    x, y = xy(la, lo); k = np.cosh(y / R); h = half * k; box = (x - h, y - h, x + h, y + h); im, e = H.photo(C, box, 18 if half < 160 else 17); a.imshow(im, extent=e)
    for i in lt.query(shapely.box(*box), predicate="intersects"): a.plot(*L[i].xy, color="#ff1f3d", lw=2.4)
    if "アマンディ" in t and am and am["id"] in par:
        by = collections.defaultdict(list)
        for p, q in par[am["id"]]: by[p].append(q)
        U = [shapely.union_all(v) for v in by.values()]
        for q in shapely.get_parts(shapely.intersection(U[0].boundary, U[1].boundary.buffer(.5 * k))):
            if q.geom_type == "LineString": a.plot(*q.xy, color="w", lw=2.2, ls=(0, (3, 1.5)))
        a.text(.03, .1, "白の破線: 登記所の地図の境", transform=a.transAxes, color="w", fontsize=11, bbox=dict(fc="#0f1720", ec="none", alpha=.8))
    m = 50 if half > 100 else 20 if half > 40 else 10; a.plot([box[0] + .06 * h, box[0] + .06 * h + m * k], [box[1] + .08 * h] * 2, color="w", lw=5); a.text(box[0] + .06 * h, box[1] + .11 * h, f"{m} m", color="w", fontsize=12)
    a.set_xlim(box[0], box[2]); a.set_ylim(box[1], box[3]); a.axis("off"); a.set_title(t, color="w", fontsize=14, y=1.0)
fig.text(.01, .012, "赤: 国土地理院の地図の都府県界 (十数 m ずれることがある)。写真: 国土地理院 全国最新写真 (シームレス)。境: 最適化ベクトルタイル、登記所備付地図データ (法務省) を加工", color="#cfd8e3", fontsize=11)
fig.subplots_adjust(.005, .035, .995, .965, .015, .06); fig.savefig(O / "six_sites.png")
