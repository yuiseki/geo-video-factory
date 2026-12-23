"""組み替えた人口を公的な値と突き合わせ、人口と世帯の増減を比べる。

再現の手順
1. e-Stat「社会・人口統計体系 市区町村データ 基礎データ (廃置分合処理済)」(統計表 0000020201) の A1101 総人口と A7101 世帯数を
   CSV で落とし、tmp/.cache/shinkansen-towns-growth/web/pop.dl と tmp/.cache/cities-past-their-peak/web/hh.dl に置く (Shift_JIS)。
2. 2025 年国勢調査 人口等基本集計 1-1 表を tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
3. 01_peaks.py と同じ囲みで実行する。
"""
import importlib
import sys

import openpyxl
import pandas as pd

sys.path.insert(0, "projects/_ideas/cities-past-their-peak/trial")
m = importlib.import_module("01_peaks")
u, t, bad, ys = m.cities()
o = m.peaks(t, ys)


def ssds(path):
    a = pd.read_csv(path, encoding="cp932", dtype=str)
    a["y"] = a.time_code.str[:4].astype(int)
    a["v"] = pd.to_numeric(a.value, errors="coerce")
    a = a.pivot_table(index="area_code", columns="y", values="v")
    ku = a[(a.index >= "13101") & (a.index <= "13123")].sum()
    a.loc["13100"] = ku
    return a


pop, hh = ssds("tmp/.cache/shinkansen-towns-growth/web/pop.dl"), ssds("tmp/.cache/cities-past-their-peak/web/hh.dl")
c25 = {}
for r in openpyxl.load_workbook("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0].iter_rows(min_row=14, values_only=True):
    if r[5] and r[7] and str(r[0]) in ("a", "1", "2", "3", "0", "b") and str(r[5]) not in c25:
        c25[str(r[5])] = (r[7], r[16], r[19], str(r[6]))
print("東京 23 区の行", [(k, v) for k, v in c25.items() if "特別区部" in v[3] or k == "13100"])
print("人口の突き合わせ (市だけ)")
for y in range(1980, 2021, 5):
    k = t.index.intersection(pop.index); d = (t.loc[k, y].astype(float) / pop.loc[k, y] - 1).abs()
    print(y, "同じ", int((d == 0).sum()), "/", len(d), "0.5% より違う", [(t.at[c, "name"], round(d[c] * 100, 2)) for c in d.index[d > .005]])
k = [c for c in t.index if c in c25]
print("2025 同じ", sum(t.at[c, 2025] == c25[c][0] for c in k), "/", len(k), [t.at[c, "name"] for c in k if t.at[c, 2025] != c25[c][0]][:9], "無い", [t.at[c, "name"] for c in t.index if c not in c25])
hh[2025] = pd.Series({c: c25[c][1] for c in hh.index if c in c25})
hh.index.name = "code"
big = o[o.peak >= 1e5].index
z = pd.DataFrame({"name": o.name, "peak_year": o.peak_year, "p80": t[1980], "p25": t[2025], "h80": hh[1980], "h25": hh[2025], "hmax": hh.idxmax(axis=1)}).loc[big].dropna()
z["dp"], z["dh"] = z.p25 / z.p80 - 1, z.h25 / z.h80 - 1
z["per80"], z["per25"] = z.p80 / z.h80, z.p25 / z.h25
z.to_csv(m.P / "trial/out/households.csv", float_format="%.4g")
fall = z[z.dp < 0]
print(f"\n1980 年より人口が減った 10 万人以上の市 {len(fall)}、そのうち世帯は増えた市 {int((fall.dh > 0).sum())}、世帯も減った市", fall[fall.dh <= 0].name.tolist())
print("世帯数の頂点が 2025 年の市", int((z.hmax == 2025).sum()), "/", len(z), " 人口の頂点が 2025 年", int((z.peak_year == 2025).sum()))
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 100)
print(fall.sort_values("dp").head(30).round(3).to_string())
print(z[z.name.isin(["大阪市", "尼崎市", "東大阪市", "長崎市", "北九州市", "京都市", "堺市", "函館市", "下関市", "呉市", "佐世保市", "大牟田市", "室蘭市"])].round(3).to_string())
print(hh.loc[["27100", "34202", "28202", "42201", "40202"]].to_string())
