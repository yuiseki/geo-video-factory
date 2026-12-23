"""海の無い県のつながりと、海までの距離を測る。

再現の手順 (リポジトリの根で実行。10 分ほどかかる):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/landlocked-nara/trial/01_distances.py <jp-admin-2026-09 の data フォルダ>
入力: jp-admin-2026-09 (CC BY 4.0、2020 年国勢調査の小地域境界から作った都道府県の面)
出力: tmp/.cache/landlocked-nara/ に中間の面、trial/out/ に distances.json

海岸線の決め方: 47 都道府県を 1 つに合わせた面の外側の線。湖は面の内側にあるので海に数えない。
測り方: 正距方位図法を各県の中心に置き直して測る。
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely
from pyproj import Geod
from shapely.geometry import LineString
from shapely.ops import nearest_points

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/landlocked-nara"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
SRC = Path(sys.argv[1]) / "prefectures.parquet"
EXPECT = ["栃木県", "群馬県", "埼玉県", "山梨県", "長野県", "岐阜県", "滋賀県", "奈良県"]
geod = Geod(ellps="GRS80")

g = gpd.read_parquet(SRC)
name = next(c for c in ["pref_name", "pref", "name", "pref_ja"] if c in g.columns)
# 本州の計算に関わる範囲だけ (対馬海峡から東北の南まで)
g = g[g["pref_code"].astype(int).between(7, 35)][["pref_code", name, "geometry"]].rename(columns={name: "pref"})
crs = "+proj=laea +lat_0=36 +lon_0=137.5 +ellps=GRS80 +units=m"
g = g.to_crs(crs)
g["geometry"] = shapely.make_valid(shapely.set_precision(g.geometry.values, 0.1))
land = shapely.union_all(shapely.buffer(g.geometry.values, 15)) # 小地域の細いすき間を閉じる
land = shapely.buffer(land, -15)
main = max(land.geoms, key=lambda p: p.area)
print("本州の面積 km2", main.area / 1e6, "内側の穴", len(main.interiors),
      sorted([round(shapely.Polygon(r).area / 1e6, 2) for r in main.interiors])[-8:])
for r in main.interiors:
    p = shapely.Polygon(r)
    if p.area > 1e5:
        c = gpd.GeoSeries([p.representative_point()], crs=crs).to_crs(4326)[0]
        print("  穴", round(p.area / 1e6, 2), c.y, c.x)
coast = shapely.union_all([p.exterior for p in land.geoms])
P = dict(zip(g.pref, g.geometry))

# 海に面しているか: 外側の線からの距離
landlocked = [k for k, v in P.items() if v.distance(coast) > 100]
print("海岸線から 100 m より離れている県:", landlocked)
assert sorted(landlocked) == sorted(EXPECT), "前提が違う"


def ll(p):
    q = gpd.GeoSeries([p], crs=crs).to_crs(4326)[0]
    return q.x, q.y


res = {"borders_km": {}, "coast": {}, "gaps": {}}
for a, b in combinations(EXPECT, 2):
    d = P[a].distance(P[b])
    if d < 30:
        L = shapely.length(shapely.intersection(shapely.boundary(P[a]), shapely.buffer(P[b], 15)))
        res["borders_km"][f"{a}-{b}"] = round(L / 1000, 1)
for k in EXPECT[:-1]:
    a, b = nearest_points(P["奈良県"], P[k])
    A, B = ll(a), ll(b)
    res["gaps"][k] = {"km": round(geod.inv(*A, *B)[2] / 1000, 2), "from": A[::-1], "to": B[::-1]}

muni = gpd.read_parquet(SRC.parent / "municipalities.parquet")
muni = muni[muni["pref_code"].astype(int).between(7, 35)].to_crs(crs)
muni = muni[~muni.geometry.isna() & ~muni.geometry.is_empty].reset_index(drop=True)
muni["geometry"] = shapely.simplify(muni.geometry.values, 10)
mcol = "name"


def where(p):
    d = shapely.distance(muni.geometry.values, p)
    return [f"{muni[mcol][i]} {d[i]:.0f}m" for i in np.argsort(d)[:3]]


shapely.prepare(coast)
coast_s = shapely.union_all(shapely.simplify(coast, 20))  # 格子を絞り込む間だけ使う粗い線
shapely.prepare(coast_s)
# 奈良県と滋賀県の最短の線が通る市町村
a, b = nearest_points(P["奈良県"], P["滋賀県"])
line = LineString([a, b])
hit = muni[muni.geometry.intersects(line)]
res["nara_shiga_between"] = {f"{r['pref']}{r['name']}": round(r.geometry.intersection(line).length / 1000, 2) for _, r in hit.iterrows()}
print(res["nara_shiga_between"])
for k in EXPECT:
    a, b = nearest_points(P[k], coast)
    A, B = ll(a), ll(b)
    near = {"km": round(geod.inv(*A, *B)[2] / 1000, 2), "from": A[::-1], "from_muni": where(a), "to": B[::-1], "to_muni": where(b)}
    # 県の中で海から最も遠い点: 格子を 3 段で細かくする
    x0, y0, x1, y1 = P[k].bounds
    step, best = 2000, None
    shapely.prepare(P[k])
    while step >= 20:
        xs, ys = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
        pts = shapely.points(xs.ravel(), ys.ravel())
        pts = pts[shapely.contains(P[k], pts)]
        d = shapely.distance(pts, coast_s)
        i = d.argmax()
        best = pts[i]
        x0, x1, y0, y1 = best.x - 2 * step, best.x + 2 * step, best.y - 2 * step, best.y + 2 * step
        step /= 5
    q = nearest_points(best, coast)[1]
    F, Q = ll(best), ll(q)
    far = {"km": round(geod.inv(*F, *Q)[2] / 1000, 2), "at": F[::-1], "at_muni": where(best)[:1], "to": Q[::-1], "to_muni": where(q)[:1]}
    res["coast"][k] = {"nearest": near, "farthest": far}
json.dump(res, open(OUT / "distances.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
g.simplify(100).to_frame("geometry").assign(pref=g.pref.values).to_file(CACHE / "pref_simple.gpkg")
