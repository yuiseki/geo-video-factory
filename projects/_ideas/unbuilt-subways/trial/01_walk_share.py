"""駅まで歩ける人の割合を、地下鉄のある街とない街で比べる。もしも計画の線ができていたら、何人増えるかも数える。

再現の手順 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env CENSUS_DIR=<estat-census-mesh-250m-2020 の data/parquet> ADMIN=<jp-admin-2026-09 の data/municipalities.parquet> \
    python3 projects/_ideas/unbuilt-subways/trial/01_walk_share.py
入力: 国勢調査 2020 の 250 m メッシュ (T001142、JGD2011)、国土数値情報 N02 (2025 年度版)、市の境界
条件は計算の前に research/findings.md の「比べる条件」に書いた。
"""
import os
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely import contains_xy, prepare

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
N02 = CACHE / "lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"

SUBWAY = ["札幌市", "仙台市", "東京23区", "横浜市", "名古屋市", "京都市", "大阪市", "神戸市", "福岡市"]
PLANNED = ["川崎市", "広島市", "北九州市"]
OTHER = ["千葉市", "相模原市", "新潟市", "静岡市", "浜松市", "岡山市", "熊本市"]
BORROWED = ["さいたま市", "堺市"]  # 隣の街から続く地下鉄の駅が市内にある
# 路面電車 (電停)。地下鉄の一部も軌道法なので、区分の番号でなく会社と線で決める
TRAM_OPS = {
    "一般社団法人札幌市交通事業振興公社": None, "函館市": None, "富山地方鉄道": "富山(軌道|都心|港)|本線|支線|安野屋|呉羽|上滝", "万葉線": None,
    "豊橋鉄道": "東田", "京福電気鉄道": "嵐山|北野", "阪堺電気軌道": None, "岡山電気軌道": None,
    "広島電鉄": "^(?!宮島)", "とさでん交通": None, "伊予鉄道": "環状|城南|城北|本町|大手町|花園",
    "長崎電気軌道": None, "熊本市": None, "鹿児島市": None, "福井鉄道": "福武", "東急電鉄": "世田谷",
    "東京都": "荒川", "宇都宮ライトレール": None, "京阪電気鉄道": "京津|石山坂本",
}


def is_tram(op, line):
    if op not in TRAM_OPS:
        return False
    pat = TRAM_OPS[op]
    if pat is None:
        return not re.search("号線|南北線|東西線|東豊線", line)
    return bool(re.search(pat, line))


def mesh_center(code):
    """250 m メッシュの 10 桁の番号から中心の緯度と経度を出す"""
    c = code.astype(str)
    d = lambda a, b: c.str.slice(a, b).astype(int).to_numpy()
    lat = d(0, 2) / 1.5 + d(4, 5) / 12 + d(6, 7) / 120
    lon = d(2, 4) + 100 + d(5, 6) / 8 + d(7, 8) / 80
    h, q = d(8, 9) - 1, d(9, 10) - 1
    lat = lat + (h // 2) / 240 + (q // 2) / 480 + 1 / 960
    lon = lon + (h % 2) / 160 + (q % 2) / 320 + 1 / 640
    return lat, lon


def main():
    adm = gpd.read_parquet(os.environ["ADMIN"]).to_crs(6668)
    tokyo = adm[(adm.pref == "東京都") & adm.city.str.endswith("区")]
    want = SUBWAY + PLANNED + OTHER + BORROWED
    rows = []
    for c in want:
        g = tokyo if c == "東京23区" else adm[(adm.city == c) & adm.ward.isna()]
        assert len(g) == (23 if c == "東京23区" else 1), (c, len(g))
        rows.append({"city": c, "geometry": g.geometry.union_all()})
    cities = gpd.GeoDataFrame(rows, crs=6668)

    m = pd.read_parquet(Path(os.environ["CENSUS_DIR"]) / "T001142.parquet", columns=["prefecture", "KEY_CODE", "T001142001"])
    m["pop"] = pd.to_numeric(m.T001142001)
    m["lat"], m["lon"] = mesh_center(m.KEY_CODE)
    m = m[["pop", "lat", "lon"]]
    parts = []
    for c, geom in zip(cities.city, cities.geometry):
        x0, y0, x1, y1 = geom.bounds
        q = m[m.lon.between(x0, x1) & m.lat.between(y0, y1)]
        prepare(geom)
        parts.append(q[contains_xy(geom, q.lon.to_numpy(), q.lat.to_numpy())].assign(city=c))
    m = pd.concat(parts)

    st = gpd.read_file(N02)
    p = st.geometry.interpolate(0.5, normalized=True)
    st["lon"], st["lat"] = p.x, p.y
    st = st[~st.N02_001.isin(["13", "17"])]  # ケーブルカーとトロリーバスを除く
    st["tram"] = [is_tram(o, l) for o, l in zip(st.N02_004, st.N02_003)]
    st[st.tram].groupby(["N02_004", "N02_003"]).size().to_csv(OUT / "tram_lines.csv")
    st[["N02_003", "N02_004", "N02_005", "N02_005g", "lon", "lat", "tram"]].to_csv(CACHE / "unbuilt-subways/stations.csv", index=False)

    # 街の中では平面で足りる。街ごとに正距の座標へ移す
    res = []
    plans = pd.read_csv(Path(__file__).parent / "plan_stations.csv", comment="#")
    whatif = []
    for c, g in m.groupby("city"):
        t = Transformer.from_crs(6668, f"+proj=aeqd +lat_0={g.lat.mean()} +lon_0={g.lon.mean()} +ellps=GRS80", always_xy=True)
        xy = np.c_[t.transform(g.lon, g.lat)]
        near = st[(st.lon - g.lon.mean()).abs().lt(0.8) & (st.lat - g.lat.mean()).abs().lt(0.6)]

        def dist(s):
            return cKDTree(np.c_[t.transform(s.lon, s.lat)]).query(xy)[0]

        d_rail, d_all = dist(near[~near.tram]), dist(near)
        pop = g["pop"].to_numpy()
        dense = pop >= 250  # 1 km2 あたり 4,000 人
        r = {"city": c, "pop": int(pop.sum())}
        for km, lab in ((500, "500m"), (800, "800m"), (1000, "1000m")):
            r[f"rail_{lab}"] = pop[d_rail <= km].sum() / pop.sum()
            r[f"all_{lab}"] = pop[d_all <= km].sum() / pop.sum()
        r["dense_rail_800m"] = pop[dense & (d_rail <= 800)].sum() / pop[dense].sum()
        r["dense_all_800m"] = pop[dense & (d_all <= 800)].sum() / pop[dense].sum()
        r["dense_share"] = pop[dense].sum() / pop.sum()
        res.append(r)
        mine = plans[plans.city == c]
        sets = list(mine.groupby("plan"))
        if len(sets) > 1:
            sets.append(("全部", mine.drop_duplicates("station")))
        for name, q in sets:
            dp = dist(q)
            for km in (500, 800, 1000):
                whatif.append({"city": c, "plan": name, "m": km, "stations": len(q),
                               "within_plan": int(pop[dp <= km].sum()),
                               "new_vs_rail": int(pop[(dp <= km) & (d_rail > km)].sum()),
                               "new_vs_rail_and_tram": int(pop[(dp <= km) & (d_all > km)].sum())})
    r = pd.DataFrame(res)
    kind = {**{c: "1 地下鉄がある" for c in SUBWAY}, **{c: "2 答申に載り地下鉄がない" for c in PLANNED},
            **{c: "3 答申に見つからず地下鉄がない" for c in OTHER}, **{c: "4 隣の街の地下鉄が入る" for c in BORROWED}}
    r.insert(1, "kind", r.city.map(kind))
    r = r.sort_values(["kind", "rail_800m"], ascending=[True, False])
    r.round(4).to_csv(OUT / "walk_share.csv", index=False)
    w = pd.DataFrame(whatif)
    w.to_csv(OUT / "whatif.csv", index=False)
    print(r.round(3).to_string(index=False))
    print(r.groupby("kind")[["rail_800m", "all_800m", "dense_rail_800m", "dense_all_800m"]].agg(["median", "min", "max"]).round(3).to_string())
    print(w.to_string(index=False))


if __name__ == "__main__":
    main()
