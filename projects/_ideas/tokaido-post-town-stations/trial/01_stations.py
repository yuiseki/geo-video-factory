"""東海道の 53 の宿場から、いちばん近い駅までの距離を測る。

再現の手順 (リポジトリの根で実行する)
  CACHE=tmp/.cache/tokaido-post-town-stations
  1. 江戸宿場データセット post.geojson を $CACHE/codh/ に置く
     https://geoshape.ex.nii.ac.jp/edo/post/post.geojson (CC BY 4.0、doi:10.20676/00000477)
  2. 江戸主要街道データセット edo-road-v4.gpkg を $CACHE/codh/gpkg/geopackage/ に置く
     https://codh.rois.ac.jp/historical-gis/edo-road/ (CC BY 4.0、doi:10.20676/00000452)
  3. 国土数値情報 鉄道 2025 年度 (N02-25、CC BY 4.0) を tmp/.cache/lost-rail-cities/n02/ に置く
  4. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
距離は平面直角座標でなく、中央子午線 137.5 度の横メルカトルで測る (縮尺の誤差は 0.03 % 未満)。
駅は国土数値情報の駅の線 (ホームの長さ) の、いちばん近い点まで。
出力: $CACHE/posts.parquet、research/posts.csv、画面に集計
"""
from pathlib import Path
import json
import geopandas as gpd
import pandas as pd
from shapely.ops import linemerge

C = Path("tmp/.cache/tokaido-post-town-stations")
OUT = Path(__file__).resolve().parents[1] / "research"
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
N02 = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")


def load():
    p = gpd.read_file(C / "codh/post.geojson")
    return p


if __name__ == "__main__":
    import re, html
    # 東海道だけの並びは街道のページの表から取る (GeoJSON は全街道が混ざる)
    t = (C / "web/r001.html").read_text()
    rows = []
    for tr in re.findall(r"<tr.*?</tr>", t, flags=re.S):
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<td.*?</td>", tr, flags=re.S)]
        if len(c) >= 8 and c[0].startswith("R001-"):
            rows.append((c[1], c[3], c[4], c[5], float(c[6]), float(c[7])))
    df = pd.DataFrame(rows, columns=["no", "name", "yomi", "gun", "lat", "lon"])
    assert len(df) == 55, len(df)
    g = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.lon, df.lat), crs=4326).to_crs(TM)
    st = gpd.read_file(N02 / "N02-25_Station.geojson").to_crs(TM)
    ln = gpd.read_file(N02 / "N02-25_RailroadSection.geojson").to_crs(TM)
    st = st[st.intersects(g.union_all().envelope.buffer(20000))]
    shin = st.N02_002 == "1"
    tkd = (st.N02_003 == "東海道線") & ~shin
    sets = {"any": st, "tokaido": st[tkd], "other": st[~tkd & ~shin], "shinkansen": st[shin],
            "jr": st[st.N02_002.isin(["1", "2"])]}
    tl = ln[(ln.N02_003 == "東海道線") & (ln.N02_002 != "1")].union_all()
    for k, s in sets.items():
        d = g.geometry.apply(lambda q: s.distance(q))
        i = d.idxmin(axis=1)
        g[f"d_{k}"] = d.min(axis=1).round(0).astype(int)
        g[f"n_{k}"] = [f"{s.N02_005[j]}({s.N02_004[j]} {s.N02_003[j]})" for j in i]
    g["d_line"] = g.distance(tl).round(0).astype(int)
    road = gpd.read_file(C / "codh/gpkg/geopackage/edo-road-v4.gpkg")
    road = road[road.numbering == "R001"].to_crs(TM)
    line = road.geometry.union_all()
    g["d_road"] = g.distance(line).round(0).astype(int)
    print(road[["name", "start", "end"]], road.length.sum() / 1000, line.geom_type)
    g.to_parquet(C / "posts.parquet")
    g.drop(columns="geometry").to_csv(OUT / "posts.csv", index=False)
    s = g[~g.no.isin(["S", "E"])]
    assert len(s) == 53
    pd.set_option("display.width", 250, "display.max_rows", 100)
    print(s[["no", "name", "d_any", "n_any", "d_tokaido", "n_tokaido", "d_line", "d_shinkansen", "d_road"]].to_string())
    for r in (500, 800, 1000, 1500, 2000, 3000, 5000):
        far = s[s.d_any > r]
        print(r, "駅なし", len(far), " ".join(far.name), "| 東海道線なし", (s.d_tokaido > r).sum(), "| 新幹線あり", (s.d_shinkansen <= r).sum())
