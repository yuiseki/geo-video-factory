"""いまの私鉄の長さと会社の数を、県ごとに数える。

再現の手順
1. 国土数値情報 鉄道 N02-25 (2025-12-31 時点、CC BY 4.0) の GeoJSON 2 つを N02 で指すフォルダに置く。
   既定は tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8
2. jp-admin-2026-09 の data/prefectures.parquet の場所を JP_PREF に入れる (CC BY 4.0)。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     env JP_PREF=<prefectures.parquet> python3 projects/_ideas/prefectures-without-private-railways/trial/01_now.py

数え方は 00_design.md。結果は research/now.csv (県ごと) と research/now_operators.csv (県と会社ごと)。
長さは線の形の長さ。営業キロとは少し違う。上下線が別の形で入る区間は長めに出る。
"""
import os
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path.cwd()
N02 = Path(os.environ.get("N02", ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"))
OUT = ROOT / "projects/_ideas/prefectures-without-private-railways/research"
CACHE = ROOT / "tmp/.cache/prefectures-without-private-railways"
KIND = {"1": "jr", "2": "jr", "3": "public", "4": "private", "5": "third"}
CABLE = {"13", "17"}
TRAM = {"21", "22", "23", "24", "25"}


def main():
    s = gpd.read_file(N02 / "N02-25_RailroadSection.geojson").to_crs(6668)
    t = gpd.read_file(N02 / "N02-25_Station.geojson").to_crs(6668)
    p = gpd.read_parquet(os.environ["JP_PREF"]).to_crs(6668)
    print(p.drop(columns="geometry").iloc[0].to_dict())
    code = next(c for c in ("pref_code", "code") if c in p.columns)
    name = next(c for c in ("pref_name", "pref", "name", "name_ja") if c in p.columns)
    p = p[[code, name, "geometry"]].rename(columns={code: "pc", name: "pref"})
    ren = {"N02_001": "cls", "N02_002": "own", "N02_003": "line", "N02_004": "op", "N02_005": "sta", "N02_005g": "grp"}
    s, t = s.rename(columns=ren), t.rename(columns=ren)
    # 県の面で切る。1 つの県にすっぽり入る線はそのまま、境や海にかかる線だけを切る
    geod = s.crs.get_geod()
    parts = p.explode(index_parts=False).reset_index(drop=True)
    parts.geometry = parts.geometry.simplify(0.00005)
    tree = parts.sindex
    rows = []
    s = s[["cls", "own", "line", "op", "geometry"]]
    qi, pi = tree.query(s.geometry, predicate="within")
    one = pd.Series(pi, index=qi).groupby(level=0).first()
    ins = s.iloc[one.index].copy()
    ins["pc"], ins["pref"] = parts.pc.values[one.values], parts.pref.values[one.values]
    rest = s.drop(index=ins.index)
    print("県の中に入る線", len(ins), "切る線", len(rest))
    q2, p2 = tree.query(rest.geometry, predicate="intersects")
    for i, j in zip(q2, p2):
        r = rest.iloc[i]
        g = r.geometry.intersection(parts.geometry.iloc[j])
        if g.length > 0:
            rows.append(dict(cls=r.cls, own=r.own, line=r.line, op=r.op, geometry=g, pc=parts.pc.iloc[j], pref=parts.pref.iloc[j]))
    cut = pd.concat([ins, gpd.GeoDataFrame(rows, crs=s.crs)], ignore_index=True)
    # 長さは楕円体の上で測る。海の上 (橋、海底トンネル) は県に入らない
    cut["km"] = [geod.geometry_length(g) / 1000 for g in cut.geometry]
    total = sum(geod.geometry_length(g) for g in s.geometry) / 1000
    print("全長", round(total, 1), "県に入った長さ", round(cut.km.sum(), 1))
    cut["kind"] = cut.own.map(KIND)
    cut["cable"] = cut.cls.isin(CABLE)
    cut["tram"] = cut.cls.isin(TRAM)
    cut.to_parquet(CACHE / "cut.parquet")

    t["geometry"] = t.geometry.interpolate(0.5, normalized=True)
    st = gpd.sjoin_nearest(t.to_crs(3857), p.to_crs(3857), max_distance=3000).to_crs(6668)
    st = st[~st.index.duplicated()]
    st["kind"] = st.own.map(KIND)
    st["cable"] = st.cls.isin(CABLE)
    st.to_parquet(CACHE / "stations.parquet")

    ops = cut.groupby(["pc", "pref", "kind", "cable", "tram", "op"]).km.sum().round(2).reset_index()
    n = st.groupby(["pc", "op"]).grp.nunique().rename("stations").reset_index()
    ops = ops.merge(n, on=["pc", "op"], how="left").fillna({"stations": 0})
    ops.to_csv(OUT / "now_operators.csv", index=False)

    rows = []
    for (pc, pref), g in cut.groupby(["pc", "pref"]):
        stn = set(st[st.pc == pc].op)
        a = g[(g.kind == "private") & ~g.cable]
        b = g[g.kind == "private"]
        d = a[~a.tram]
        k = lambda x: round(x.km.sum(), 1)
        c = lambda x: sum(o in stn for o in x.op.unique())
        rail = g[~g.cable]
        rows.append(dict(pc=pc, pref=pref, total=k(rail), jr=k(g[g.kind == "jr"]), jr_conv=k(g[g.own == "2"]),
                         public=k(rail[rail.kind == "public"]), third=k(rail[rail.kind == "third"]),
                         A_km=k(a), A_ops=c(a), B_km=k(b), B_ops=c(b), D_km=k(d), D_ops=c(d),
                         C_km=k(g[g.kind.isin(["private", "third"])]),
                         A_share=round(100 * a.km.sum() / max(rail.km.sum(), .01), 1),
                         A_share_noshink=round(100 * a.km.sum() / max(rail[rail.own != "1"].km.sum(), .01), 1)))
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "now.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 100, "display.max_columns", 30)
    print(r.to_string(index=False))
    for d in "ABCD":
        print(d, "0 km:", "、".join(r[r[f"{d}_km"] < 0.05].pref), "/ 1 km 未満:", "、".join(r[(r[f"{d}_km"] < 1) & (r[f"{d}_km"] >= .05)].pref))
    print("JR 0:", "、".join(r[r.jr < .05].pref))


if __name__ == "__main__":
    main()
