"""頂点から戻った街、街全体の増減、面積と密度との関係、頂点から大きく減った街。決まりは 00_rules.md。

再現の手順: 01_peaks.py と同じ入力に、市区町村の代表点 tmp/.cache/lost-rail-cities/muni.parquet (jp-admin-2026-09) と
2025 年国勢調査 1-1 表 tmp/.cache/lost-rail-cities/census2025_1-1.xlsx (面積) を足し、同じ囲みで実行する。
"""
import importlib
import sys

import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
from scipy import stats

sys.path.insert(0, "projects/_ideas/cities-past-their-peak/trial")
m = importlib.import_module("01_peaks")
u, t, bad, ys = m.cities()
o = m.peaks(t, ys)

print("頂点から 10% 以上減って、その後に超えた市 (1920 年からの全部の山と谷)")
rows = []
for c, r in t.iterrows():
    v = r[ys].astype(float).values
    for i in range(len(ys)):
        if v[i] < max(v[:i + 1]):
            continue
        after = np.where(v[i + 1:] > v[i])[0]
        if len(after) == 0 or after[0] == 0:
            continue
        j = i + 1 + after[0]
        low = i + 1 + int(np.argmin(v[i + 1:j]))
        if v[low] <= .9 * v[i]:
            rows.append((r["name"], r.pref, ys[i], v[i], ys[low], v[low], v[low] / v[i] - 1, ys[j], o.peak_year[c], v[-1]))
b = pd.DataFrame(rows, columns="name pref first first_pop low low_pop drop back peak_year now".split())
b["war"] = (b["first"] <= 1940) & (b.low.isin([1947, 1950]))
b.to_csv(m.P / "trial/out/came_back.csv", index=False, float_format="%.6g")
print("戦争をはさむ物", int(b.war.sum()), "はさまない物", int((~b.war).sum()))
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200); pd.set_option("display.unicode.east_asian_width", True)
print(b[~b.war].sort_values("now", ascending=False).to_string())
print(b[b.war & (b["first_pop"] >= 100_000)].sort_values("drop").to_string())

g = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet").set_index("code5")[["rep_lon", "rep_lat"]].astype(float)
g.index = g.index.astype(str)
g.loc["13100"] = [139.768, 35.681]
allm = u.join(g).dropna(subset=["rep_lon"])
tot = allm[ys].fillna(0)


def dist(c):
    a, x = np.radians(allm[["rep_lat", "rep_lon"]].values.astype(float)), np.radians(g.loc[c, ["rep_lat", "rep_lon"]].values.astype(float))
    h = np.sin((a[:, 0] - x[0]) / 2) ** 2 + np.cos(a[:, 0]) * np.cos(x[0]) * np.sin((a[:, 1] - x[1]) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(h))


print("\n街全体。市とまわり (円に代表点が入る市区町村)。頂点が 2000 年までの、頂点 20 万人以上の市")
rows = []
for c in o.index[(o.peak >= 200_000) & (o.peak_year <= 2000)]:
    d, y = dist(c), int(o.peak_year[c])
    rec = [o.at[c, "name"], y, o.change[c] * 100]
    for km in (10, 20, 30):
        s = tot[(d <= km) | (allm.index == c)].sum()
        y20 = min(y + 20, 2020) if min(y + 20, 2020) in ys else y + 20 + (1 if y == 1940 else 0)
        y20 = min(ys, key=lambda q: abs(q - y20))
        rec += [int(((d <= km) | (allm.index == c)).sum()), (s[y20] / s[y] - 1) * 100, (s[2025] / s[y] - 1) * 100, int(s.idxmax())]
    rows.append(rec)
a = pd.DataFrame(rows, columns=["市", "頂点", "市の増減%"] + [f"{k}{km}" for km in (10, 20, 30) for k in ("数", "20年後%", "いま%", "全体の頂点")]).sort_values(["頂点", "市"])
a.to_csv(m.P / "trial/out/around.csv", index=False, float_format="%.1f")
print(a.round(1).to_string())

print("\n面積、1920 年の密度と頂点の年 (頂点 10 万人以上)")
area = {}
for r in openpyxl.load_workbook("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0].iter_rows(min_row=14, values_only=True):
    if r[5] and r[7]:
        area.setdefault(str(r[5]), (str(r[6]), r[14]))  # 2025 年の市の行が先に来る
o["area"] = [area.get(c, (0, np.nan))[1] for c in o.index]
o.loc["13100", "area"] = 627.5
q = o[(o.peak >= 100_000) & o.area.notna()].copy()
q["d1920"] = t.loc[q.index, 1920].astype(float) / q.area
for k in ("area", "d1920"):
    for name, s in {"10 万以上": q, "20 万以上": q[q.peak >= 200_000], "10 万以上、1970 年から後が頂点": q[q.peak_year >= 1970]}.items():
        r = stats.spearmanr(s[k], s.peak_year)
        print(k, name, len(s), f"rho {r.statistic:+.2f} p {r.pvalue:.2g}")
print("10 万以上で面積の欠けた市", o[(o.peak >= 1e5) & o.area.isna()].name.tolist())

print("\n頂点からの減りが大きい、頂点 10 万人以上")
print(o[o.peak >= 1e5].sort_values("change").head(20)[["name", "pref", "peak_year", "peak", "now", "change"]].to_string())
print("頂点 20 万人以上")
print(o[o.peak >= 2e5].sort_values("change").head(15)[["name", "pref", "peak_year", "peak", "now", "change"]].to_string())
print("\n2020 年に市だった街で、1920 年に中心の市だけで 10 万以上だった所の倍率"); 
x = t[t[1920] >= 1e5].copy(); x["倍"] = x[2025] / x[1920]; print(x.sort_values("倍")[["name", 1920, 2025, "倍"]].head(12).to_string())
print("\n面積の確かめ", o.loc[[c for c in o.index if o.at[c, "name"] in ("呉市", "静岡市", "浜松市", "大阪市", "尼崎市")], ["name", "area"]].to_string())
