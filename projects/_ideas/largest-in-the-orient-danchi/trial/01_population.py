"""団地の人口を、2020 年国勢調査の 250 m メッシュから見積もる。

再現: リポジトリの一番上で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/largest-in-the-orient-danchi/trial/01_population.py <メッシュの parquet のフォルダ> <OSM の住宅地 geojsonl>
住宅地の geojsonl は、osm-japan-src-2026-08 の pbf から landuse=residential を
osmium tags-filter と osmium export で取り出した物 (属性に @type と @id を付ける)。

やり方: メッシュの 1 辺は約 250 m で、団地の端とは合わない。そこで 2 通り出す。
  面積割り: メッシュの人口を、団地の面と重なる面積の割合で分ける
  中心: メッシュの中心が団地の面に入るときだけ数える
2 つの差が、メッシュの粗さの目安になる。
"""
import json, math, sys
import duckdb
from pyproj import Geod
from shapely.geometry import Point, box, shape
from shapely.ops import unary_union

ID = {"花見川団地": ["way/1190262183"], "みさと団地": ["relation/20186512"], "常盤平団地": ["way/1190910805", "way/1190910806"],
      "習志野台団地": ["relation/12360130"], "都営村山アパート": ["way/388244377"], "コンフォール松原 (草加松原の後)": ["relation/15756586"]}
G = Geod(ellps="GRS80")
polys = {k: [] for k in ID}
for line in open(sys.argv[2]):
    f = json.loads(line)
    i = f"{f['properties'].get('@type')}/{f['properties'].get('@id')}"
    for k, v in ID.items():
        if i in v:
            polys[k].append(shape(f["geometry"]).buffer(0))


def mesh(c):
    lat, lon = int(c[:2]) / 1.5, 100 + int(c[2:4])
    lat += int(c[4]) / 12 + int(c[6]) / 120
    lon += int(c[5]) / 8 + int(c[7]) / 80
    dy, dx = 1 / 120, 1 / 80
    for q in c[8:]:
        dy, dx = dy / 2, dx / 2
        lat += dy * (q in "34")
        lon += dx * (q in "24")
    return box(lon, lat, lon + dx, lat + dy)


con = duckdb.connect()
rows = con.sql(f"select KEY_CODE, HTKSYORI, T001142001 from '{sys.argv[1]}/T001142.parquet' where KEY_CODE[1:4] in ('5339','5340','5239','5240')").fetchall()
cells = [(mesh(c), h, int(n) if n.isdigit() else 0, c) for c, h, n in rows if len(c) == 10]
print("団地,面積ha,面積割りの人口,中心で数えた人口,重なるメッシュ数,秘匿か合算のメッシュ数")
for k, p in polys.items():
    assert len(p) == len(ID[k]), (k, len(p))
    u = unary_union(p)
    hit = [(b, h, n) for b, h, n, c in cells if b.intersects(u)]
    a = sum(n * b.intersection(u).area / b.area for b, h, n in hit)
    m = sum(n for b, h, n in hit if u.contains(b.centroid))
    print(k, round(abs(G.geometry_area_perimeter(u)[0]) / 1e4, 1), round(a), m, len(hit), sum(h != "0" for _, h, _ in hit), sep=",")
