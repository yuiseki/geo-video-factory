"""私鉄の有る無しを、人口、街の大きさ、沿線の人の数、県庁との近さで比べる。

再現の手順: 01_now.py を先に実行する。JP_MUNI = jp-admin-2026-09 の data/municipalities.parquet、
MESH = estat-census-mesh-500m-2020 の data/parquet (国勢調査 2020 年、500 m メッシュ、政府標準利用規約) を指して、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env JP_MUNI=... MESH=... python3 projects/_ideas/prefectures-without-private-railways/trial/04_people.py
沿線の人の数: 会社の駅 (同じ駅は 1 つ) から直線 1 km 以内に中心があるメッシュの人口。長さで割る。
県庁の場所は capital-station-not-busiest と同じ概略の座標 (約 100 m の丸め)。駅は形の真ん中の点。
"""
import os
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/prefectures-without-private-railways"
OUT = ROOT / "projects/_ideas/prefectures-without-private-railways/research"
MAJOR = "東武鉄道 西武鉄道 京成電鉄 京王電鉄 小田急電鉄 東急電鉄 京浜急行電鉄 東京地下鉄 相模鉄道 名古屋鉄道 近畿日本鉄道 南海電気鉄道 京阪電気鉄道 阪急電鉄 阪神電気鉄道 西日本鉄道".split()


def xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371.0


def mesh():
    f = Path(os.environ["MESH"]) / "T001101.parquet"
    # T001101001 が総人口。合計が 2020 年国勢調査の総人口と合わなければ止める (初めに別の表を読んで 5,008 万人になった)
    d = pd.read_parquet(f, columns=["KEY_CODE", "T001101001"])
    k = d.KEY_CODE.astype(str)
    d = d[k.str.len() == 9]
    k = d.KEY_CODE.astype(str)
    la = k.str[:2].astype(int) / 1.5 + k.str[4].astype(int) / 12 + k.str[6].astype(int) / 120
    lo = k.str[2:4].astype(int) + 100 + k.str[5].astype(int) / 8 + k.str[7].astype(int) / 80
    q = k.str[8].astype(int)
    la += np.where(q >= 3, 1 / 240, 0) + 1 / 480
    lo += np.where(q % 2 == 0, 1 / 160, 0) + 1 / 320
    p = pd.to_numeric(d.T001101001, errors="coerce").fillna(0)
    assert int(p.sum()) == 126146099, p.sum()
    print("メッシュの人口の合計", int(p.sum()))
    return lo.values, la.values, p.values


def main():
    now = pd.read_csv(OUT / "now.csv", dtype={"pc": str})
    m = pd.read_parquet(os.environ["JP_MUNI"], columns=["pref_code", "city", "ward", "name", "population", "county"])
    m = m[m.ward.isna()]
    tokyo23 = m[(m.pref_code == "13") & m.name.str.endswith("区")].population.sum()
    now["pop"] = now.pc.map(m.groupby("pref_code").population.sum())
    mm = m[~((m.pref_code == "13") & m.name.str.endswith("区"))].sort_values("population", ascending=False).drop_duplicates("pref_code").set_index("pref_code")
    now["big"], now["big_pop"] = now.pc.map(mm.name), now.pc.map(mm.population)
    now.loc[now.pc == "13", ["big", "big_pop"]] = ["特別区部", tokyo23]
    z = now.A_km < .05
    print("人口の合計", now["pop"].sum())
    print("無い県の人口", sorted((now[z]["pop"] / 1e4).round(0)), "真ん中", now[z]["pop"].median())
    print("有る県の人口の真ん中", now[~z]["pop"].median(), " いちばん大きい市の真ん中 無い", now[z].big_pop.median(), "有る", now[~z].big_pop.median())
    small = now.sort_values("pop")
    print(small[["pref", "pop", "big", "big_pop", "A_km", "jr"]].to_string(index=False))

    lo, la, p = mesh()
    tm = cKDTree(xyz(lo, la))
    st = gpd.read_parquet(CACHE / "stations.parquet")
    s = st[(st.kind == "private") & ~st.cable].copy()
    s["lon"], s["lat"] = s.geometry.x, s.geometry.y
    g = s.groupby(["op", "grp"]).agg(lon=("lon", "mean"), lat=("lat", "mean")).reset_index()
    cut = pd.read_parquet(CACHE / "cut.parquet", columns=["op", "kind", "cable", "km"])
    km = cut[(cut.kind == "private") & ~cut.cable].groupby("op").km.sum()
    rows = []
    for op, d in g.groupby("op"):
        hit = set().union(*tm.query_ball_point(xyz(d.lon.values, d.lat.values), 1.0))
        rows.append((op, op in MAJOR, len(d), km[op], p[list(hit)].sum()))
    r = pd.DataFrame(rows, columns=["op", "major", "stations", "km", "people_1km"])
    r["people_per_km"] = r.people_1km / r.km
    r = r.sort_values("people_per_km", ascending=False).round(0)
    r.to_csv(OUT / "people-along-lines.csv", index=False)
    print(r.to_string(index=False))
    for j, d in r.groupby("major"):
        print("大手" if j else "ほか", len(d), "真ん中", d.people_per_km.median(), "最小", d.people_per_km.min(), "全体", round(d.people_1km.sum() / d.km.sum()))

    src = (ROOT / "projects/_ideas/capital-station-not-busiest/trial/01_rank.py").read_text()
    cap = re.search(r'CAP = """(.*?)"""', src, re.S)[1]
    cap = [c.split() for ln in cap.splitlines() for c in ln.split("|")]
    st["lon"], st["lat"] = st.geometry.x, st.geometry.y
    out = []
    for i, (city, y, x) in enumerate(cap):
        rec = dict(pref=now.pref[i])
        for lab, d in (("jr", st[st.kind == "jr"]), ("private", st[(st.kind == "private") & ~st.cable]), ("other", st[st.kind.isin(["public", "third"])])):
            dist, ix = cKDTree(xyz(d.lon.values, d.lat.values)).query(xyz(float(x), float(y)))
            rec[lab], rec[lab + "_st"], rec[lab + "_op"] = round(float(dist[0]), 2), d.iloc[ix[0]]["sta"], d.iloc[ix[0]]["op"]
        out.append(rec)
    c = pd.DataFrame(out)
    c.to_csv(OUT / "capital-nearest.csv", index=False)
    w = c[c.private < c.jr]
    print("私鉄の駅のほうが県庁に近い", len(w)); print(w.to_string(index=False))


if __name__ == "__main__":
    main()
