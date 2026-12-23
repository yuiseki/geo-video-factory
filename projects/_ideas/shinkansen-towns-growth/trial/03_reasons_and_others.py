"""人口以外 (働く人、地価)、理由の仮説、1997 年の国の答弁の比べ方を確かめる。

再現の手順
1. e-Stat「社会・人口統計体系 市区町村データ 基礎データ (廃置分合処理済)」の C2201 と C2207 従業者数 (列指向の CSV、Shift_JIS) を web/emp.dl に置く。
2. 国土数値情報 地価公示 (L01、2019 年と 2026 年、PDL1.0) の parquet の場所を環境変数 L01 に入れる。1 地点ごとに 1983 年からの価格の列がある。
3. 01_compare.py のあとに、同じ包み方で実行する。
出力: research/jobs_and_land.csv
"""
import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, "projects/_ideas/shinkansen-towns-growth/trial")
m = importlib.import_module("01_compare")
p, meta = m.prepare()
t = pd.read_csv(m.P / "research/towns.csv", dtype={"code": str}).set_index("code")
pairs = pd.read_csv(m.P / "research/matches.csv", dtype={"code": str, "similar_code": str}).groupby("code").similar_code.agg(list)
by_name = {n: c for c, n in meta["name"].items()}

# 働く人
e = pd.read_csv(m.C / "web/emp.dl", encoding="cp932", dtype=str)
e["year"], e["v"] = e.time_code.str[:4].astype(int), pd.to_numeric(e.value, errors="coerce")
e["kind"] = e.cat01_code
emp = e.pivot_table(index="area_code", columns="year", values="v", aggfunc="first")
print("従業者数の年", {k: sorted(d.year.unique()) for k, d in e.groupby("kind")})
last = max(emp.columns)

# 地価: 続けて調べた地点の前の年からの倍率の中央値を、市町村ごとにかけ合わせる
L = Path(os.environ["L01"])
labels = json.loads((L / "columns.json").read_text())
ratio = {}
for y in (2019, 2026):
    d = pd.read_parquet(L / f"{y}.parquet")
    # 昭和 58 年 (1983 年) からその年までの価格が 1 列ずつ並ぶ
    first = next(int(c[4:]) for c, name in labels[str(y)]["labels"].items() if name.startswith("昭和58年"))
    v = d[[f"L01_{first + k:03d}" for k in range(y - 1982)]].apply(pd.to_numeric, errors="coerce").replace(0, np.nan)
    v.columns = range(1983, y + 1)
    assert (v[y] == d.price_yen).mean() > .999
    code = d.municipality_code.astype(str).str.zfill(5)
    # 政令指定都市の区は市へまとめる
    ward = {w: c for c in p.index if c.endswith("0") and c[2:] in ("100", "130", "140", "150") for w in code.unique() if w[:3] == c[:3] and 0 < int(w) - int(c) < (40 if c[2:] == "100" and c[:2] not in ("14", "27", "40") else 30 if c in ("14100", "27100") else 10)}
    code = code.replace(ward)
    for a, b in zip(v.columns[:-1], v.columns[1:]):
        if b - a == 1 and (y == 2019 or b > 2019):
            ratio[b] = np.log(v[b] / v[a]).groupby(code).agg(["median", "count"])
print("地価の年", min(ratio) - 1, max(ratio), "1984 年の倍率が出た市町村", int((ratio[1984]["count"] > 0).sum()), "2026 年", int((ratio[2026]["count"] > 0).sum()))


def land(code, y0, y1=2026):
    s = [ratio[y]["median"].get(code, np.nan) for y in range(y0 + 1, y1 + 1)]
    return (np.exp(sum(s)) - 1) * 100 if not np.isnan(s).any() else np.nan


rows = []
for c, r in t.iterrows():
    if c not in pairs.index:
        continue
    b = max([y for y in emp.columns if y < r.opened], default=None)
    q = {"code": c, "name": r["name"], "opened": r.opened, "line": r.line}
    if b:
        g = (emp[last] / emp[b] - 1) * 100
        q |= {"job_from": b, "job": g.get(c), "job_similar": g.reindex(pairs[c]).median()}
    if r.opened >= 1982:
        a = max(1983, r.opened - 1)
        x = [land(k, a) for k in pairs[c]]
        q |= {"land_from": a, "land": land(c, a), "land_similar": np.nanmedian(x) if np.isfinite(x).sum() >= 3 else np.nan}
    rows.append(q)
o = pd.DataFrame(rows).set_index("code")
o["d_job"], o["d_land"] = o.job - o.job_similar, o.land - o.land_similar
o.round(1).to_csv(m.P / "research/jobs_and_land.csv")
old = o[o.opened <= 2016]
print("\n働く人の数 (開業の前の調査から", last, "年)", m.line_text(old.d_job.dropna()), "| 1982〜2004 年の開業", m.line_text(old[old.opened.between(1982, 2004)].d_job.dropna()))
print("  同じ街で人口", m.line_text(t.d_now[old.d_job.dropna().index]))
print("地価 (1983 年か開業の前の年から 2026 年)", m.line_text(old.d_land.dropna()), "| 2011 年以後の開業", m.line_text(old[old.opened >= 2011].d_land.dropna()))
print("  同じ街で人口", m.line_text(t.d_now[old.d_land.dropna().index]))
print(old.sort_values("d_land")[["name", "opened", "land", "land_similar", "d_land"]].dropna().round(1).iloc[[0, 1, 2, 3, 4, -5, -4, -3, -2, -1]].to_string())
print(old.sort_values("d_job")[["name", "opened", "job", "job_similar", "d_job"]].dropna().round(1).iloc[[0, 1, 2, 3, 4, -5, -4, -3, -2, -1]].to_string())

print("\n理由の仮説")
main = t[(t.opened <= 2016) & t.d_now.notna()].join(meta[["km_tokyo"]])
off = pd.read_csv("projects/_ideas/shinkansen-station-offset/research/distances.csv").set_index("station")
main["hall"] = main.station.map(off[["hall1_km", "hall2_km"]].min(axis=1))


def rho(x, y, name, sign):
    k = x.notna() & y.notna()
    r, pv = stats.spearmanr(x[k], y[k])
    one = pv / 2 if np.sign(r) == sign else 1 - pv / 2
    print(f"{name}: 相関 {r:+.2f}、予想の向きの p {one:.3f}、{k.sum()} 街", "当たり" if one < .05 else "外れ")


rho(main.km_tokyo, main.d_now, "1 東京に近いほど差が大きい", -1)
rho(main.km_tokyo[main.y0 >= 1980], main.d_now[main.y0 >= 1980], "  1980 年代から後の開業だけ", -1)
rho(main.hall, main.d_now, "2 駅が市役所に近いほど差が大きい", -1)
rho(main.d_pre10, main.d_now, "5 前の 10 年の差が大きいほど後の差も大きい", 1)
rho(main.d_pre10, main.d_p20, "  後を 20 年にした時", 1)
print("  前の 10 年で似た街より伸びていた街", m.line_text(main.d_now[main.d_pre10 > 0]), "| そうでない街", m.line_text(main.d_now[main.d_pre10 <= 0]))
print("4 県庁の市の働く人", m.line_text(old[old["name"].isin(m.CAPITAL)].d_job.dropna()), "| ほかの街", m.line_text(old[~old["name"].isin(m.CAPITAL)].d_job.dropna()))
lost = {"小諸市": 1995, "千曲市": 1995, "三戸町": 2000, "一戸町": 2000, "阿久根市": 2000, "魚津市": 2010, "滑川市": 2010, "入善町": 2010, "朝日町": 2010}
res = {}
for n, y0 in lost.items():
    c = by_name[n] if n != "朝日町" else "16343"
    s, wide = m.similar(p, meta, c, y0)
    g = m.growth(p, y0, 2025)
    res[n] = g[c] - g[s].median()
    print("  3", n, y0, f"{g[c]:.1f} 似た街 {g[s].median():.1f} 差 {res[n]:+.1f}", meta.loc[s, "name"].tolist(), "全国" if wide else "")
print("3 並行する在来線の街で、新幹線の駅が無い所", m.line_text(pd.Series(res)))

print("\n1997 年の国の答弁の比べ方: 1975 年から 1995 年の倍率、そのあとは 1995 年から 2025 年")
for name, k in {"沿線": ["仙台市", "盛岡市"], "沿線でない": ["青森市", "八戸市"]}.items():
    c = [by_name[x] for x in k]
    print(name, k, "1975→1995", round(p.loc[c, 1995].sum() / p.loc[c, 1975].sum(), 3), "1955→1975", round(p.loc[c, 1975].sum() / p.loc[c, 1955].sum(), 3), "1995→2025", round(p.loc[c, 2025].sum() / p.loc[c, 1995].sum(), 3))
r82 = main[(main.line == "東北") & (main.opened <= 1985)]
for a, b in ((1975, 1995), (1980, 2000), (1980, 2025)):
    g = m.growth(p, a, b)
    d = pd.Series({c: g[c] - g[pairs[c]].median() for c in r82.index})
    print(f"東北新幹線の 1985 年までの {len(d)} 街 {a}→{b}: 合計の倍率 {p.loc[d.index, b].sum() / p.loc[d.index, a].sum():.3f}、仙台を除く {p.loc[d.index.drop('04100'), b].sum() / p.loc[d.index.drop('04100'), a].sum():.3f}、似た街との差", m.line_text(d))

print("\n西郷村と白河市", {n: p.loc[by_name[n], [1980, 2000, 2025]].astype(int).tolist() for n in ("西郷村", "白河市")}, "合わせた伸び", round((p.loc[["07461", "07205"], 2025].sum() / p.loc[["07461", "07205"], 1980].sum() - 1) * 100, 1))
for n in ("三条市", "燕市", "北杜市", "佐久市", "小諸市"):
    print(n, p.loc[by_name[n], [1980, 1995, 2025]].astype(int).tolist())
s = t[t.opened <= 2016]
print("\n駅のある街の合計 (東京 23 区を除く)", int(s.pop2025.drop("13100").sum()), "減った街のうち 2 割より減った", int((s.g_now < -20).sum()))
