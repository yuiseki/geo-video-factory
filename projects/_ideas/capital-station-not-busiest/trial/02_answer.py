"""01_rank.py の駅の表から、県ごとの 1 番と 2 番、物差しごとの答え、年ごとの答えを出す。

再現: 01 のあとに、同じ囲みで python3 このファイル。出力は trial/out/ranks_2024.csv、answers_by_year.csv、capital_city_stations.csv。
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage

spec = importlib.util.spec_from_file_location("r", Path(__file__).with_name("01_rank.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
YEARS, CAP, CACHE, OUT = r.YEARS, r.CAP, r.CACHE, r.OUT
VAL = [f"n{y}" for y in YEARS]


def stations(d, key):
    """key ごとに駅をまとめる。市は、値のいちばん大きい行の市とする。"""
    d = d.assign(v=d.n2024 + d.n2019)
    first = d.sort_values("v", ascending=False).drop_duplicates(key).set_index(key)
    s = d.groupby(key)[VAL].sum()
    s = s.join(first[["name_x", "pref", "muni", "lat", "lon"]])
    s["ops"] = d[d.n2024 > 0].groupby(key).op.agg(lambda x: "+".join(sorted(set(x))))
    s["names"] = d[d.n2024 > 0].sort_values("n2024", ascending=False).groupby(key).name_x.agg(lambda x: "/".join(dict.fromkeys(x)))
    return s


def km(lat1, lon1, lat2, lon2):
    x = np.radians(np.asarray(lon2) - lon1) * np.cos(np.radians(lat1))
    y = np.radians(np.asarray(lat2) - lat1)
    return 6371 * np.hypot(x, y)


def answer(s, y="n2024"):
    rows = []
    for i, (pref, x) in enumerate(s.groupby("pref_i")):
        x = x.sort_values(y, ascending=False)
        cap = CAP[pref - 1][0]
        inn, out = x[x.muni == cap], x[x.muni != cap]
        rows.append(dict(pref_i=pref, pref=x.pref.iloc[0], cap=cap, top=x["names"].iloc[0], top_muni=x.muni.iloc[0], top_n=x[y].iloc[0],
                         second=x["names"].iloc[1], second_n=x[y].iloc[1], cap_top=inn["names"].iloc[0], cap_n=inn[y].iloc[0],
                         out_top=out["names"].iloc[0] if len(out) else "", out_n=out[y].iloc[0] if len(out) else 0,
                         ops=x.ops.iloc[0], cap_ops=inn.ops.iloc[0]))
    t = pd.DataFrame(rows)
    t["ratio"] = t.cap_n / t.out_n.replace(0, np.nan)
    t["outside"] = t.top_muni != t.cap
    return t


def main():
    d = pd.read_parquet(CACHE / "stations.parquet")
    d["muni"] = d.city.fillna(d.name_y)
    tokyo = (d.pref_code.astype(int) == 13) & (d.muni.str.endswith("区") | d.ward.fillna("").str.endswith("区"))
    d.loc[tokyo, "muni"] = "特別区部"
    d["pref_i"] = d.pref_code.astype(int)
    add = lambda s, k: s.assign(pref_i=d.groupby(k).pref_i.first().reindex(s.index)) if False else s.assign(pref_i=s.pref.map(dict(zip(d.pref, d.pref_i))))
    main_s = add(stations(d, "grp"), "grp")
    t = answer(main_s)
    pd.set_option("display.width", 250, "display.max_rows", 200, "display.max_columns", 30)
    t.to_csv(OUT / "ranks_2024.csv", index=False)
    print(t[["pref", "top", "top_muni", "top_n", "second", "second_n", "cap_top", "cap_n", "out_top", "out_n", "ratio", "outside"]].to_string())
    print("主な物差し C 2024:", t.outside.sum(), t[t.outside].pref.tolist())
    # 物差しを変える
    xy = np.c_[d.lon * 91.0, d.lat * 111.0]
    link = {}
    for m in (0.3, 0.5):
        near = pd.Series(index=d.index, dtype=object)
        for q, x in d.groupby("pref_i"):
            u = main_s[main_s.pref_i == q]
            u = u[u.n2024 > 0]
            la = np.radians(u.lat.mean())
            c = fcluster(linkage(np.c_[u.lon * 111.3 * np.cos(la), u.lat * 111.0], "complete"), m, "distance") if len(u) > 1 else [1]
            mp = {k: f"{q}-{v}" for k, v in zip(u.index, c)}
            near.loc[x.index] = x.grp.map(mp)
        dd = d.assign(k=near).dropna(subset=["k"])
        s = add(stations(dd, "k"), "k")
        tt = answer(s)
        link[m] = tt
        print(f"{m} km 以内を足す:", tt.outside.sum(), tt[tt.outside].pref.tolist())
        print(tt[tt.outside | t.outside][["pref", "top", "top_n", "cap_top", "cap_n", "out_top", "out_n", "ratio"]].to_string())
        tt.to_csv(OUT / f"ranks_2024_within_{int(m*1000)}m.csv", index=False)
    d["go"] = d.grp + d.op
    s = add(stations(d, "go"), "go")
    s["names"] = s["names"] + "(" + s.ops + ")"
    tt = answer(s)
    print("会社ごと:", tt.outside.sum(), tt[tt.outside].pref.tolist())
    print(tt[tt.outside | t.outside][["pref", "top", "top_n", "cap_top", "cap_n", "out_top", "out_n", "ratio"]].to_string())
    tt.to_csv(OUT / "ranks_2024_by_company.csv", index=False)
    # 年ごと
    rows = []
    for y in YEARS:
        for lab, ss in (("sum", main_s), ("company", s)):
            a = answer(ss, f"n{y}")
            rows += [dict(year=y, how=lab, **q) for q in a.drop(columns=["ops", "cap_ops"]).to_dict("records")]
            print(y, lab, a.outside.sum(), a[a.outside].pref.tolist())
    pd.DataFrame(rows).to_csv(OUT / "answers_by_year.csv", index=False)
    # 県庁の市の中の駅と、県庁に近い駅
    rows = []
    for i, (cap, la, lo) in enumerate(CAP, 1):
        x = main_s[(main_s.pref_i == i)].copy()
        x["km"] = km(float(la), float(lo), x.lat, x.lon)
        inn = x[x.muni == cap].sort_values("n2024", ascending=False)
        base = cap.removesuffix("市") if i != 13 else "東京"
        nm = inn[inn.name_x == base]
        near = x.sort_values("km").iloc[0]
        rows.append(dict(cap=cap, first=inn.name_x.iloc[0], first_n=inn.n2024.iloc[0], first_km=round(inn.km.iloc[0], 2),
                         namesake=nm.name_x.iloc[0] if len(nm) else "", namesake_n=nm.n2024.iloc[0] if len(nm) else np.nan,
                         namesake_rank=(inn.n2024 > nm.n2024.iloc[0]).sum() + 1 if len(nm) else np.nan, namesake_km=round(nm.km.iloc[0], 2) if len(nm) else np.nan,
                         nearest=near.name_x, nearest_n=near.n2024, nearest_km=round(near.km, 2),
                         top5=" ".join(f"{a}{int(b)}" for a, b in zip(inn.name_x[:5], inn.n2024[:5]))))
    c = pd.DataFrame(rows)
    c.to_csv(OUT / "capital_city_stations.csv", index=False)
    print(c.to_string())
    notes = d[(d.grp.isin(main_s.sort_values("n2024").groupby("pref_i").tail(3).index)) & d.note.notna()][["pref", "name_x", "op", "note", "n2024"]]
    notes.to_csv(CACHE / "notes.csv", index=False)
    print(notes.to_string())


if __name__ == "__main__":
    main()
