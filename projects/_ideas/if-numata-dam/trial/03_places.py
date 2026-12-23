"""標高 375 m の水面の下に入る、いまの駅、線路、国道、学校、寺社、温泉、発電所。段丘の段ごとの広さ。

手順: 02_sensitivity.py のあとで、手元の OpenStreetMap の抽出 (japan-260831.osm.pbf、ODbL) から切り出す。
  osmium extract -b 138.90,36.54,139.20,36.82 -s smart -o numata.osm.pbf japan-260831.osm.pbf
  osmium tags-filter で railway、highway、amenity、natural=hot_spring などを抜き、osmium export で lin.geojson と poi.geojson にする
  (どれも tmp/.cache/if-numata-dam/ に置く)
橋の上は、標高モデルの地面が水の下でも、路面は水の上のことがある。橋とトンネルは別に数える。
"""
import json
from collections import defaultdict

import geopandas as gpd
import numpy as np

from lakelib import CACHE, cell_area, px

d = np.load(CACHE / "lake375.npz")
h, m, ox, oy = d["h"], d["m"], int(d["ox"]), int(d["oy"])


def at(lon, lat):
    x, y = px(lat, lon); c, r = int(x - ox), int(y - oy)
    if 0 <= r < h.shape[0] and 0 <= c < h.shape[1]:
        return float(h[r, c]), bool(m[r, c])
    return float("nan"), False


L = json.load(open(CACHE / "lin.geojson"))["features"]
seen = set()
print("駅")
for f in L:
    p = f["properties"]
    if p.get("railway") in ("station", "halt") and p.get("name") not in seen:
        seen.add(p.get("name"))
        c = np.array(f["geometry"]["coordinates"], dtype=object)
        lon, lat = f["geometry"]["coordinates"] if f["geometry"]["type"] == "Point" else gpd.GeoSeries.from_wkt([__import__("shapely.geometry", fromlist=["shape"]).shape(f["geometry"]).centroid.wkt]).iloc[0].coords[0]
        e, i = at(lon, lat); print(" ", p.get("name"), round(e, 1), "水の下" if i else "水の上", round(lat, 4), round(lon, 4))

km = defaultdict(lambda: [0.0, 0.0, 0.0])
from shapely.geometry import shape
for f in L:
    p = f["properties"]
    if f["geometry"]["type"] != "LineString": continue
    key = ("線路 " + str(p.get("name"))) if p.get("railway") == "rail" else ("道 " + str(p.get("highway")) + " " + str(p.get("ref"))) if p.get("highway") else None
    if not key: continue
    c = f["geometry"]["coordinates"]
    slot = 2 if p.get("tunnel") not in (None, "no") else 1 if p.get("bridge") not in (None, "no") else 0
    for (a, b), (a2, b2) in zip(c, c[1:]):
        D = np.hypot((a2 - a) * 111.32 * np.cos(np.radians(b)), (b2 - b) * 110.95)
        n = max(1, int(D / .01))
        for t in (np.arange(n) + .5) / n:
            if at(a + (a2 - a) * t, b + (b2 - b) * t)[1]: km[key][slot] += D / n
print("湖に入る長さ km (地面、橋、トンネル)。複線と上下線は別々に数える")
for k, v in sorted(km.items(), key=lambda z: -sum(z[1])):
    if sum(v) > .15: print(" ", k, [round(x, 1) for x in v])

P = json.load(open(CACHE / "poi.geojson"))["features"]
cat = defaultdict(dict)
for f in P:
    p = f["properties"]; g = shape(f["geometry"]).centroid
    k = p.get("amenity") or p.get("natural") or p.get("power") or p.get("waterway") or p.get("tourism") or ("onsen" if "onsen" in str(p) else "historic")
    if k == "place_of_worship": k += "/" + str(p.get("religion"))
    e, i = at(g.x, g.y)
    if e == e: cat[k][(p.get("name") or "名前なし", round(g.x, 3), round(g.y, 3))] = (e, i)
for k, v in cat.items():
    s = [(n[0], round(e)) for n, (e, i) in v.items() if i]
    near = [(n[0], round(e)) for n, (e, i) in v.items() if not i and 375 < e < 440 and "学" in n[0]]
    print(k, "範囲の中", len(v), " 水の下", len(s), sorted(s, key=lambda z: z[1])[:40], ("水の上の近く", near[:25]) if near else "")

A = cell_area(h, oy)
print("標高の帯ごとの、湖の中の広さ ha")
for a in range(250, 375, 10): print(" ", a, a + 10, round(((m & (h > a) & (h <= a + 10)) * A).sum() / 1e4))
print("沼田の断面 (北緯 36.645 度、西から東、標高 m)")
print([(round(lo, 3), round(at(lo, 36.645)[0])) for lo in np.arange(139.00, 139.09, .003)])
for n, (la, lo) in {"沼田城跡 (沼田公園)": (36.6497, 139.0393), "沼田市役所 (テラス沼田)": (36.6460, 139.0443), "月夜野の矢瀬遺跡": (36.6873, 138.9875)}.items(): print(n, at(lo, la))
