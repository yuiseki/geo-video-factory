"""対象 64 地区の人口の中心と、いちばん近い駅までの距離、2000 年と 2020 年の人口を計算する。

再現の手順 (リポジトリの根で。数え方は trial/rules.txt):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/newtowns-without-rail/trial/02_distance.py <手元の公開データの根>
使う物: 国土交通省「主な大規模ニュータウン」(300 ha 以上)、国勢調査の小地域の境界と 250 m メッシュ (2020)、
国土数値情報 N02 (2025 年度)。街に当たる町丁字は trial/towns.tsv に自分で書いた。
"""
import json, re, sys, warnings
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from shapely.geometry import Point, box

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[4]
P = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
C = ROOT / "tmp/.cache/newtowns-without-rail"
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"


def mesh_box(k):
    k = str(k); la = int(k[:2]) / 1.5; lo = int(k[2:4]) + 100
    la += int(k[4]) / 12; lo += int(k[5]) / 8
    la += int(k[6]) / 120; lo += int(k[7]) / 80
    h, w = 1 / 120, 1 / 80
    for c in k[8:10]:
        h /= 2; w /= 2; c = int(c) - 1
        la += h * (c // 2); lo += w * (c % 2)
    return lo, la, lo + w, la + h


def crs(lon):  # 近い所の横メルカトル
    return f"+proj=tmerc +lat_0=35 +lon_0={lon:.3f} +k=1 +ellps=GRS80 +units=m"


def main():
    st = gpd.read_file(N02).to_crs(6668)
    st["lab"] = st.N02_005 + " (" + st.N02_004 + " " + st.N02_003 + ")"
    plan = pd.read_excel(C / "mlit/001257050.xlsx", sheet_name=0, header=None).iloc[6:70]
    assert len(plan) == 64
    T = pd.read_csv(HERE / "towns.tsv", sep="\t", dtype=str)
    import pyarrow.parquet as pq
    m = pq.read_table(P / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet", columns=["KEY_CODE", "T001142001"]).to_pandas()
    m["n"] = pd.to_numeric(m.T001142001, errors="coerce"); m = m[m.n > 0]
    b = np.array([mesh_box(k) for k in m.KEY_CODE])
    m["x"] = (b[:, 0] + b[:, 2]) / 2; m["y"] = (b[:, 1] + b[:, 3]) / 2
    cache, rows, polys = {}, [], []
    for t in T.itertuples():
        g = []
        for p in t.pref.split(","):
            if p not in cache:
                d = pd.read_parquet(P / f"estat-boundary-2020/data/parquet/r2ka{p}.parquet")
                d = gpd.GeoDataFrame(d.drop(columns="geometry"), geometry=gpd.GeoSeries.from_wkb(d.geometry), crs=6668)
                d["cty"] = d.CITY_NAME.fillna(""); cache[p] = d
            d = cache[p]
            for s in t.sel.split(";"):
                c, r = s.split(":")
                q = d[d.cty.str.endswith(c) & d.S_NAME.fillna("").str.contains(r, regex=True)]
                g.append(q)
        g = pd.concat(g)
        if len(g) == 0:
            print("NONE", t.name); continue
        lon = g.geometry.representative_point().x.mean(); cr = crs(lon)
        u = g.to_crs(cr).union_all()
        ug = gpd.GeoSeries([u], crs=cr).to_crs(6668)
        x0, y0, x1, y1 = ug.total_bounds
        c = m[(m.x > x0 - .01) & (m.x < x1 + .01) & (m.y > y0 - .01) & (m.y < y1 + .01)]
        pt = gpd.GeoSeries(gpd.points_from_xy(c.x, c.y), crs=6668).to_crs(cr)
        half = [box(a.x - 125, a.y - 125, a.x + 125, a.y + 125).intersection(u).area / 62500 for a in pt]
        w = c.n.values * np.array(half); k = w > 0
        px, py, w = pt.x.values[k], pt.y.values[k], w[k]
        cx, cy = np.average(px, weights=w), np.average(py, weights=w)
        s = st[(st.geometry.bounds.minx.between(x0 - .4, x1 + .4)) & (st.geometry.bounds.miny.between(y0 - .4, y1 + .4))].to_crs(cr)
        d0 = s.distance(Point(cx, cy)); i = d0.idxmin()
        cells = gpd.GeoSeries(gpd.points_from_xy(px, py), crs=cr)
        dd = np.array([s.distance(a).min() for a in cells]); o = np.argsort(dd)
        med = dd[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]
        inside = s[s.distance(u) < 500]
        cc = gpd.GeoSeries([Point(cx, cy)], crs=cr).to_crs(6668)[0]
        r = plan.iloc[int(t.id) - 1]
        rows.append(dict(id=int(t.id), name=t.name, mlit=re.sub(r"\s+", " ", str(r[0])), start=r[5], plan_ha=r[2], plan_pop=pd.to_numeric(r[10], errors="coerce"),
             ha=round(u.area / 1e4), n_town=len(g), pop2020=int(pd.to_numeric(g.JINKO, errors="coerce").fillna(0).sum()), lon=round(cc.x, 5), lat=round(cc.y, 5),
             station=s.lab[i], km=round(d0[i] / 1000, 2), km_median=round(med / 1000, 2),
             within1=round((w[dd <= 1000].sum() / w.sum()), 2), in_or_500m=";".join(sorted(set(inside.N02_005)))))
        polys.append(dict(id=int(t.id), name=t.name, geometry=ug[0]))
    R = pd.DataFrame(rows); R.to_csv(HERE.parent / "research/towns.csv", index=False)
    gpd.GeoDataFrame(polys, crs=6668).to_file(C / "towns.geojson", driver="GeoJSON")
    print(R.sort_values("km", ascending=False)[["id", "name", "start", "plan_ha", "ha", "plan_pop", "pop2020", "km", "km_median", "station", "in_or_500m"]].to_string())


main()
