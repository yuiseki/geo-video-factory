"""地図の読み込み。年ごとの市区町村の形 (Geoshape) と、2020 年国勢調査の 250 m メッシュ。

置き場はリポジトリの直下から決める。公開データの場所は、環境変数 HF_PUBLISHED で渡す。
"""
import json
import os
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import shapely

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/towns-that-changed-prefecture"
OUT = Path(__file__).resolve().parent / "out"
AEA = "+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137 +datum=WGS84"


def published() -> Path:
    if "HF_PUBLISHED" not in os.environ:
        raise SystemExit("HF_PUBLISHED に公開データの置き場を入れてください")
    return Path(os.environ["HF_PUBLISHED"])


def year(y: str) -> gpd.GeoDataFrame:
    """TopoJSON を開き、pref、gun、city、geometry (等積) の表にする。"""
    d = json.load(open(CACHE / "topo" / f"{y}.json"))
    s, t = d["transform"]["scale"], d["transform"]["translate"]
    arcs = [np.cumsum(np.array(a, float), axis=0) * s + t for a in d["arcs"]]

    def ring(r):
        out = []
        for i in r:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.append(a if not out else a[1:])
        return np.concatenate(out)

    rows, gs = [], []
    for g in d["objects"]["city"]["geometries"]:
        if g.get("type") is None:
            continue
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        ps = []
        for p in polys:
            rr = [r for r in (ring(r) for r in p) if len(r) >= 4]
            if rr:
                ps.append(shapely.Polygon(rr[0], rr[1:]))
        if not ps:
            continue
        q = g["properties"]
        rows.append((q.get("N03_001"), q.get("N03_003") or "", q.get("N03_004") or ""))
        gs.append(shapely.make_valid(shapely.MultiPolygon(ps)))
    df = gpd.GeoDataFrame(rows, columns=["pref", "gun", "city"], geometry=gs, crs=4326)
    df = df[df.pref.notna()]
    df["pref"] = df.pref.str.replace("東京府", "東京都").str.split("/").str[0]
    df = df.to_crs(AEA)
    df["geometry"] = df.geometry.make_valid()
    return df


def mesh(bbox) -> gpd.GeoDataFrame:
    """bbox (度) に入る 250 m メッシュの四角と人口。"""
    x0, y0, x1, y1 = bbox
    f = published() / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    k = "KEY_CODE"
    lat = f"""(cast(substr({k},1,2) as double)/1.5 + cast(substr({k},5,1) as double)/12
      + cast(substr({k},7,1) as double)/120
      + floor((cast(substr({k},9,1) as int)-1)/2)/240 + floor((cast(substr({k},10,1) as int)-1)/2)/480)"""
    lon = f"""(cast(substr({k},3,2) as double)+100 + cast(substr({k},6,1) as double)/8
      + cast(substr({k},8,1) as double)/80
      + ((cast(substr({k},9,1) as int)-1)%2)/160.0 + ((cast(substr({k},10,1) as int)-1)%2)/320.0)"""
    df = duckdb.sql(
        f"select * from (select {k} as mkey, {lat} lat, {lon} lon, try_cast(T001102001 as int) pop from '{f}')"
        f" where lon between {x0} and {x1} and lat between {y0} and {y1} and pop>0"
    ).df()
    df = df.groupby("mkey", as_index=False).agg({"lat": "first", "lon": "first", "pop": "sum"})
    g = gpd.GeoDataFrame(
        df, geometry=shapely.box(df.lon, df.lat, df.lon + 1 / 320, df.lat + 1 / 480), crs=4326
    )
    return g.to_crs(AEA)


def people(geom) -> float:
    """形の中に住む人。メッシュが境にかかる時は、面積の割合で分ける。"""
    b = gpd.GeoSeries([geom], crs=AEA).to_crs(4326).total_bounds
    m = mesh((b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01))
    m = m[m.intersects(geom)]
    share = shapely.area(shapely.intersection(m.geometry.values, geom)) / m.area.values
    return float((m["pop"].values * share).sum())
