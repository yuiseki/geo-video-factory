"""黒部川の大回り、親不知、東京と甲府の昔の国道のショートの線を取り出す。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/old-hokuriku/trial/01_paths.py <osm-japan-src-2026-08 の data/parquet のフォルダ>
入力:
  北陸街道と甲州道中: 江戸主要街道データセット edo-road-v4.gpkg (CODH、CC BY 4.0、doi:10.20676/00000452)。
    北陸街道 (R400) は黒部川で愛本を通る山側の道、北陸街道【支路】(R400-2、別名「下街道、冬往来」) は泊から三日市への海側の道
  宿場: 江戸宿場データセット post.geojson (CODH、CC BY 4.0、doi:10.20676/00000477)
  黒部川、親不知の国道 8 号と北陸自動車道: OpenStreetMap の日本の抽出 2026-08-31 (ODbL)。公開サーバーへは問い合わせない
昔の国道 (大月〜富士吉田〜御坂峠〜石和〜甲府) は線のデータが無いので取り出さない。works/old_hokuriku.py に地名を結んだ目安の点を置く。
出力: projects/2026/12/24/shorts-ideas/out/data/old-hokuriku-paths.json (公開リポジトリには入れない)
"""

import json
import sys
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import box
from shapely.ops import linemerge

ROOT = Path(__file__).resolve().parents[4]
CODH = ROOT / "tmp/.cache/tokaido-post-town-stations/codh"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data/old-hokuriku-paths.json"
POSTS = {"R400": "三日市 入善 浦山 舟見 泊 市振 外波 歌 青海".split(), "R003": "大月 黒野田 駒飼 勝沼 石和 甲府柳町".split()}


def km(p):
    p = np.asarray(p)
    d = np.diff(p, axis=0) * [111.32 * np.cos(np.radians(p[:, 1].mean())), 110.95]
    return float(np.hypot(*d.T).sum())


def near(p, q):
    return int(np.argmin(np.hypot(*((p - q) * [0.8, 1]).T)))


def part(p, a, b):
    i, j = near(p, a), near(p, b)
    return p[i : j + 1] if i <= j else p[j : i + 1][::-1]


GO, BACK = (Transformer.from_crs(a, b, always_xy=True) for a, b in ((4326, 3857), (3857, 4326)))


def osm(src, table, bbox, where):
    (x0, y0), (x1, y1) = GO.transform(*bbox[:2]), GO.transform(*bbox[2:])
    con = duckdb.connect()
    con.sql("load spatial; set threads=2; set memory_limit='2GB'")
    rows = con.execute(
        f"""select st_aswkb(way) from '{src}/{table}.parquet' where bbox.xmax > {x0} and bbox.xmin < {x1}
        and bbox.ymax > {y0} and bbox.ymin < {y1} and {where}"""
    ).fetchall()
    g = [shapely.transform(shapely.from_wkb(bytes(r[0])), lambda v: np.stack(BACK.transform(v[:, 0], v[:, 1]), 1)) for r in rows]
    print(table, where, len(g), "本")
    return g


def merged(g):
    g = linemerge([q for x in g for q in getattr(x, "geoms", [x])])
    return sorted(([list(q[:2]) for q in x.coords] for x in getattr(g, "geoms", [g])), key=len, reverse=True)


if __name__ == "__main__":
    src = sys.argv[1]
    posts = {}
    for f in json.loads((CODH / "post.geojson").read_text())["features"]:
        q = f["properties"]
        if q["name"] in POSTS.get(q["road_id"], []):
            posts[q["name"]] = f["geometry"]["coordinates"][:2]
    assert len(posts) == sum(map(len, POSTS.values())), posts.keys()
    r = gpd.read_file(CODH / "gpkg/geopackage/edo-road-v4.gpkg").set_index("numbering")
    print(r.loc[["R400", "R400-2", "R003"], ["name", "alt_name", "start", "end"]])

    def clip(key, *b):
        c = r.geometry[key].intersection(box(*b))
        c = c if c.geom_type == "LineString" else linemerge(c)
        c = max(getattr(c, "geoms", [c]), key=lambda q: q.length)
        return np.array([q[:2] for q in c.coords])

    hill = part(clip("R400", 137.35, 36.75, 138.0, 37.2), posts["三日市"], posts["泊"])
    sea = part(clip("R400-2", 137.35, 36.75, 138.0, 37.2), posts["三日市"], posts["泊"])
    for n, p in (("山側 (愛本回り)", hill), ("海側 (下街道)", sea)):
        ends = [round(km([p[i], posts[q]]), 2) for i, q in ((0, "三日市"), (-1, "泊"))]
        print(n, "三日市〜泊", round(km(p), 1), "km、端と宿場の間", ends, "km")
    oya = part(clip("R400", 137.55, 36.9, 137.95, 37.2), posts["市振"], posts["青海"])
    print("市振〜青海", round(km(oya), 1), "km")
    koshu = part(clip("R003", 138.4, 35.4, 139.05, 35.8), posts["大月"], posts["甲府柳町"])
    print("甲州道中 大月〜甲府", round(km(koshu), 1), "km")
    kb, ob = (137.40, 36.78, 137.65, 37.0), (137.62, 36.96, 137.82, 37.06)
    river = merged(osm(src, "planet_osm_line", kb, "waterway = 'river' and name = '黒部川'"))
    water = shapely.unary_union(osm(src, "planet_osm_polygon", (137.44, 36.84, 137.60, 36.95), "\"natural\" = 'water' and way_area > 3000 and coalesce(water, '') = 'river'"))
    ring = lambda q: [list(v[:2]) for v in q.coords]  # noqa: E731
    polys = [q for q in getattr(water, "geoms", [water]) if q.geom_type == "Polygon"]
    print("黒部川の線", [(len(q), round(km(q), 1), np.round(q[0] + q[-1], 3).tolist()) for q in river[:4]], "川の面", len(polys))
    r8 = merged(osm(src, "planet_osm_line", ob, "highway = 'trunk' and ref like '8%'"))
    exp = merged(osm(src, "planet_osm_line", ob, "highway = 'motorway' and name like '北陸自動車道%'"))
    print("国道 8 号", [round(km(q), 1) for q in r8[:6]], "北陸自動車道", [round(km(q), 1) for q in exp[:6]])
    OUT.write_text(json.dumps(dict(
        posts=posts, hill=hill.tolist(), sea=sea.tolist(), oya=oya.tolist(), koshu=koshu.tolist(), river=river[:4],
        water=[ring(q.exterior) for q in polys], r8=r8, exp=exp), ensure_ascii=False))  # fmt: skip
