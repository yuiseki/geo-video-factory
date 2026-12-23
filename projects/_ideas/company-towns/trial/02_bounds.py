"""いちばん大きな工場の割合を、下限と上限の幅で出す (01_rank.py の後に実行)。

いちばん上の区分 (常用雇用者 300 人以上) に n か所あり、合計が T 人のとき、最大の工場は T/n 以上、T-300*(n-1) 以下。
"""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[4]
r = pd.read_pickle(ROOT / "tmp/.cache/company-towns/big.pkl")
low = {"10_300人以上": 300, "09_200～299人": 200, "08_100～199人": 100}
T = r.big_avg * r.big_n
r["lo"] = r.big_avg / r.workers
r["hi"] = (T - r.big_size.map(low).fillna(0) * (r.big_n - 1)) / r.workers
r["T_share"] = T / r.workers
# 注意: 平均で選ぶと、大きな区分の合計が大きい中分類を取り逃すことがあるので、上限は中分類 1 位でも見る
d = pd.read_csv(ROOT / "tmp/.cache/company-towns/t14_mfg.csv")
d["code"] = d.area.str[:5].astype(int)
x = d[(d.major == "E") & (d.mid != "E_製造業") & d["size"].str.startswith("10")& (d.n > 0)].copy()
x["hi_t"] = x.emp - 300 * (x.n - 1)
h = x.sort_values("hi_t").groupby("code").tail(1).set_index("code")
r["hi2"] = h.hi_t / r.workers; r["hi2_mid"] = h.mid; r["hi2_n"] = h.n
r["r_lo"], r["r_hi"] = r.lo.rank(ascending=False), r.hi2.rank(ascending=False)
pd.set_option("display.width", 250, "display.unicode.east_asian_width", True, "display.max_columns", 30)
q = r[(r.r_lo <= 20) | (r.r_hi <= 20)].sort_values("hi2", ascending=False)
c = ["name", "pop2020", "workers", "hi2_mid", "hi2_n", "lo", "hi2", "m2", "mfg_share", "corp_share", "daynight", "no_lat", "r_lo", "r_hi", "r_m2", "r_corp_share"]
print(q[c].round(3).to_string())
q[c].to_csv(ROOT / "projects/_ideas/company-towns/trial/out/bounds.csv", float_format="%.4g")
f = r[(r.r_hi <= 10) & (r.r_m2 <= 20) & (r.r_corp_share <= len(r) * .1) & (r.daynight > 100)]
print("上限で見て 4 つを満たす:", f[["name", "lo", "hi2", "r_hi", "r_m2", "r_corp_share"]].to_string())
print("製造業の割合の上位"); print(r.sort_values("mfg_share", ascending=False)[["name", "pop2020", "mfg_share", "m2", "hi2"]].head(10).round(3).to_string())
print("昔の企業城下町"); n = "日立市|延岡市|室蘭市|釜石市|君津市|豊田市|苫小牧市|新居浜市|亀山市|水俣市|長崎市|相生市|玉野市|大牟田市|東海市|門真市|富士市|久留米市|岩国市|宇部市|因島|尾道市|呉市|小千谷市|太田市|防府市"
z = r[r.name.str.fullmatch(n)] if False else r[r["name"].str.fullmatch(n)]
print(z.sort_values("hi2", ascending=False)[["name", "pop2020", "mfg_share", "m2", "lo", "hi2", "corp_share", "r_hi", "r_m2"]].round(3).to_string())
# 残った街どうしの比べ: 4 つの物差しの順位の和 (物差し 1 は上限と下限の両方で)
r["r_dn"] = r.daynight.rank(ascending=False)
for lab, k in (("上限", "r_hi"), ("下限", "r_lo")):
    r["sum_" + k] = r[k] + r.r_m2 + r.r_corp_share + r.r_dn
    print("順位の和 (物差し 1 は", lab, ")"); print(r.sort_values("sum_" + k)[["name", k, "r_m2", "r_corp_share", "r_dn", "sum_" + k, "T_share", "hi2", "lo"]].head(10).round(3).to_string())
