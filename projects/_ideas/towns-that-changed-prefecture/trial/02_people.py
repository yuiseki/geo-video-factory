"""移った町村の土地に、2020 年に何人が住むかを数える。

使い方 (リポジトリの直下で。必ず上限を付ける):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env HF_PUBLISHED=<公開データの置き場> python3 projects/_ideas/towns-that-changed-prefecture/trial/02_people.py
出力: trial/out/people_2020.csv、移った土地の形は tmp/.cache の moved_shapes.gpkg
"""
import csv
import duckdb
import geopandas as gpd
import shapely

import geo

# (札, 名, 移った日, もとの県, 移った先の県, 形の年, 郡, 町村の名の先頭, 切り取り方)
W = [
    ("A", "榑橋村 (のちの大泉村の形)", "1891-06-15", "埼玉県", "東京都", "19201231", "北豊島郡", "大泉", None),
    ("A", "多摩の3郡 91町村", "1893-04-01", "神奈川県", "東京都", "19201231", "多摩", None, None),
    ("A", "石井村", "1896-04-01", "岡山県", "兵庫県", "19201231", "佐用郡", "石井", None),
    ("A", "十余島村", "1899-04-01", "千葉県", "茨城県", "19201231", "稲敷郡", "十余島", None),
    ("Aほぼ", "金江津村", "1899-04-01", "千葉県", "茨城県", "19201231", "稲敷郡", "金江津", None),
    ("Aほぼ", "本新島村", "1899-04-01", "千葉県", "茨城県", "19201231", "稲敷郡", "本新島", None),
    ("A", "保谷村", "1907-04-01", "埼玉県", "東京都", "19201231", "北多摩郡", "保谷", None),
    ("A", "樫田村", "1958-04-01", "京都府", "大阪府", "19571231", "南桑田郡", "樫田", "移った先"),
    ("A", "元狭山村", "1958-10-15", "埼玉県", "東京都", "19571231", "入間郡", "元狭山", "移った先"),
    ("A", "石徹白村", "1958-10-15", "福井県", "岐阜県", "19571231", "大野郡", "石徹白", "移った先"),
    ("A", "神坂村", "1958-10-15", "長野県", "岐阜県", "e-Stat", "21", "神坂", None),
    ("A", "菱村", "1959-01-01", "栃木県", "群馬県", "19571231", "足利郡", "菱", "移った先"),
    ("A", "山口村", "2005-02-13", "長野県", "岐阜県", "e-Stat", "21", "山口|馬籠", None),
    ("B", "浮間 (横曽根村の一部)", "1926-10-01", "埼玉県", "東京都", "19251231", "北足立郡", "横曽根", "移った先"),
    ("B", "三濃村の一部", "1955-04-01", "岐阜県", "愛知県", "19541231", "恵那郡", "三濃", "移った先"),
    ("B", "牧と寺田 (亀岡市の一部)", "1958-04-01", "京都府", "大阪府", "19571231", "", "亀岡", "移った先"),
    ("B", "矢場川村の東部", "1960-07-01", "群馬県", "栃木県", "19551001", "山田郡", "矢場川", "移った先"),
    ("B", "福浦 (日生町の一部)", "1963-09-01", "岡山県", "兵庫県", "19621231", "和気郡", "日生", "移った先"),
]


def main():
    geo.OUT.mkdir(exist_ok=True)
    f = geo.published() / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    print("メッシュの人口の合計", duckdb.sql(f"select sum(try_cast(T001102001 as bigint)) from '{f}'").fetchone())
    now = geo.year("20230101")
    cache, rows, shapes = {}, [], []
    for tag, name, day, old, new, y, gun, city, cut in W:
        if y != "e-Stat" and y not in cache:
            cache[y] = geo.year(y)
        d = cache.get(y)
        if y == "e-Stat":  # Geoshape の形が合わない 2 つは、2020 年国勢調査の小地域の境で代える
            s = small(gun, city)
        elif name.startswith("多摩"):
            s = d[(d.pref == "東京都") & (d.gun.str.contains("[北南西]多摩") | d.city.str.startswith("八王子")) & ~d.city.str.startswith("保谷")]
        else:
            s = d[d.gun.str.contains(gun) & d.city.str.startswith(city)]
        assert len(s) >= 1, name
        g = s.union_all()
        if cut == "移った先":
            n = now[now.pref == new]
            n = n[n.intersects(g)]
            g = g.intersection(n.union_all().buffer(0))
        if name.startswith("多摩"):
            # Geoshape では、西多摩郡調布村 (青梅市) に、荏原郡調布村 (大田区の田園調布) の形が混ざっている。離れた塊を捨てる
            parts = sorted(g.geoms, key=lambda p: p.area) if hasattr(g, "geoms") else [g]
            print("捨てた塊 km2", [round(p.area / 1e6, 2) for p in parts[:-1] if p.area > 1e5])
            g = parts[-1]
        g = g.buffer(-30).buffer(30)  # 2 つの年の線のずれで出る細い帯を落とす
        p = geo.people(g)
        rows.append([tag, name, day, old, new, len(s), round(g.area / 1e6, 2), round(p)])
        shapes.append(dict(tag=tag, name=name, day=day, old=old, new=new, people=round(p), geometry=g))
        print(rows[-1], sorted(s.city)[:4], flush=True)
    with open(geo.OUT / "people_2020.csv", "w", newline="") as fo:
        w = csv.writer(fo, lineterminator="\n")
        w.writerow(["札", "名", "移った日", "もとの県", "移った先の県", "使った形の数", "面積km2", "2020年の人口"])
        w.writerows(rows)
    gpd.GeoDataFrame(shapes, crs=geo.AEA).to_file(geo.CACHE / "moved_shapes.gpkg")
    for t in (("A",), ("A", "Aほぼ")):
        print(t, sum(r[7] for r in rows if r[0] in t))
    tama = next(r[7] for r in rows if r[1].startswith("多摩"))
    pref = dict(duckdb.sql(
        f"select prefecture, sum(try_cast(T001102001 as int)) from '{f}' where prefecture in ('13','14') group by 1"
    ).fetchall())
    print("多摩が移らなかったら 東京都", pref["13"] - tama, "神奈川県", pref["14"] + tama, "いま", pref)


def small(pref, names):
    f = geo.published() / f"estat-boundary-2020/data/parquet/r2ka{pref}.parquet"
    r = duckdb.sql(f"select S_NAME city, geometry from '{f}' where CITY_NAME='中津川市' and regexp_matches(S_NAME,'^({names})$')").fetchall()
    return gpd.GeoDataFrame({"city": [a for a, _ in r]}, geometry=shapely.from_wkb([bytes(b) for _, b in r]), crs=4612).to_crs(geo.AEA)


main()
