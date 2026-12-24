"""最初の場面の地図に使う形を、手元のデータから切り出して out/data/opening-*.json に置く。

先に、日本の OpenStreetMap の抽出 (japan-260831.osm.pbf) から範囲を切り出しておく。置き場は tmp/.cache/shorts-openings。
  osmium extract -b 139.752,35.660,139.778,35.681 <抽出> -o ginza.osm.pbf        && osmium export ginza.osm.pbf -o ginza.geojson
  osmium extract -b 139.635,35.775,139.690,35.805 <抽出> -o takashima.osm.pbf    && osmium export takashima.osm.pbf -o takashima.geojson
"""

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[4] / "tmp/.cache"
OUT = HERE / "out/data"
MAJOR = ("motorway", "trunk", "primary", "secondary", "tertiary")


def rings(shape):
    return [[[round(x, 6), round(y, 6)] for x, y in g.exterior.coords] for g in getattr(shape, "geoms", [shape]) if g.geom_type == "Polygon"]


def lines(shape):
    return [[[round(x, 6), round(y, 6)] for x, y in g.coords] for g in getattr(shape, "geoms", [shape]) if "Line" in g.geom_type]


def save(name, data):
    (OUT / f"opening-{name}.json").write_text(json.dumps(data, ensure_ascii=False))
    print(name, {k: len(v) for k, v in data.items()})


def osm(name):
    d = gpd.read_file(CACHE / f"shorts-openings/{name}.geojson")
    b = d[d.building.notna() & d.geom_type.isin(["Polygon", "MultiPolygon"])].to_crs(6677)
    r = d[d.highway.notna() & d.geom_type.isin(["LineString", "MultiLineString"])]
    return b, r[~r.highway.isin(["footway", "steps", "path", "cycleway", "corridor", "elevator", "proposed", "construction"])]


def tokyo():
    d = pd.read_parquet(CACHE / "estat-boundary-2020/r2ka13.parquet")
    return gpd.GeoDataFrame(d.drop(columns="geometry"), geometry=gpd.GeoSeries.from_wkb(d.geometry), crs=4326)


def ginza():
    b, r = osm("ginza")
    s = r[(r.name == "中央通り") & r.highway.isin(MAJOR)].clip((139.7612, 35.6677, 139.7686, 35.6748))
    near = b[b.intersects(s.to_crs(6677).union_all().buffer(24))]
    save("ginza", dict(street=[p for g in s.geometry for p in lines(g)], front=[p for g in near.to_crs(4326).geometry for p in rings(g)],
                       other=[p for g in b[~b.index.isin(near.index)].to_crs(4326).geometry for p in rings(g)]))


def takashima():
    b, r = osm("takashima")
    t = tokyo()
    area = t[t.S_NAME.isin(["高島平二丁目", "高島平三丁目"])].to_crs(6677).union_all()
    on = b[b.centroid.within(area) & (b.area > 500)]
    save("takashima", dict(danchi=[p for g in on.to_crs(4326).geometry for p in rings(g)], road=[p for g in r[r.highway.isin(MAJOR)].geometry for p in lines(g)],
                           other=[p for g in b[~b.index.isin(on.index)].to_crs(4326).geometry for p in rings(g)]))


def danchi():
    """東京都の団地の町丁字の形と、65 歳以上の割合 (2010、2015、2020、2025 年)。4 回ともそろう団地だけ。"""
    d = pd.read_parquet(CACHE / "newtown-same-age/result.parquet")
    t = tokyo()
    shape = t.dissolve("KEY_CODE").geometry
    got = []
    for x in d[d.pref == "東京都"].itertuples():
        rate = [100 * getattr(x, f"o65_{y}") / getattr(x, f"n_{y}") for y in (2010, 2015, 2020, 2025)]
        keys = [k for k in x.keys.split(",") if k in shape.index]
        if keys and not any(pd.isna(rate)):
            got.append(dict(name=x.name, rate=[round(v, 1) for v in rate], shape=[p for k in keys for p in rings(shape[k].simplify(0.00005))]))
    save("danchi", dict(danchi=got))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    ginza()
    takashima()
    danchi()
