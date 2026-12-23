"""移った土地を、2020 年国勢調査の小地域の境 (CC BY 4.0) で作り直す。

Geoshape の形は、どの小地域が入るかを選ぶ時だけに使い、地図の線には使わない。
人口も小地域の合計で数え直し、メッシュの数と比べる。02_people.py の後に、同じ上限で走らせる。
"""
import csv

import duckdb
import geopandas as gpd
import shapely

import geo

CODE = {"東京都": 13, "兵庫県": 28, "茨城県": 8, "大阪府": 27, "岐阜県": 21, "群馬県": 10, "愛知県": 23, "栃木県": 9}
g = gpd.read_file(geo.CACHE / "moved_shapes.gpkg")
rows, out = [], []
for pref, sub in g.groupby("new"):
    f = geo.published() / f"estat-boundary-2020/data/parquet/r2ka{CODE[pref]:02d}.parquet"
    r = duckdb.sql(f"select CITY_NAME, S_NAME, cast(JINKO as int), geometry from '{f}' where HCODE='8101'").fetchall()
    s = gpd.GeoDataFrame({"city": [x[0] for x in r], "s": [x[1] for x in r], "pop": [x[2] for x in r]},
                         geometry=shapely.make_valid(shapely.from_wkb([bytes(x[3]) for x in r])), crs=4612).to_crs(geo.AEA)
    for m in sub.itertuples():
        t = s[s.intersects(m.geometry)]
        share = shapely.area(shapely.intersection(t.geometry.values, m.geometry)) / t.area.values
        t = t[share > 0.5]
        rows.append([m.tag, m.name, m.day, m.old, m.new, round(t.area.sum() / 1e6, 2), int(t["pop"].sum()), m.people])
        out.append(dict(tag=m.tag, name=m.name, day=m.day, old=m.old, new=m.new, people=int(t["pop"].sum()), geometry=t.union_all()))
        print(rows[-1], len(t), sorted(set(t.city))[:3], flush=True)
rows.sort(key=lambda r: r[2])
with open(geo.OUT / "people_check.csv", "w", newline="") as fo:
    w = csv.writer(fo, lineterminator="\n")
    w.writerow(["札", "名", "移った日", "もとの県", "移った先", "小地域の面積km2", "小地域の人口", "メッシュの人口"])
    w.writerows(rows)
gpd.GeoDataFrame(out, crs=geo.AEA).to_file(geo.CACHE / "moved_estat.gpkg")
print("A の合計 小地域", sum(r[6] for r in rows if r[0] == "A"), "メッシュ", sum(r[7] for r in rows if r[0] == "A"))
