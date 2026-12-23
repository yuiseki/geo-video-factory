"""市町村ごとの「1 つの工場への頼り方」を計算する。

再現の手順
1. e-Stat から、令和3年経済センサス‐活動調査 事業所に関する集計 産業横断的集計 第14表 (1)〜(6) の Excel を
   tmp/.cache/company-towns/estat/t14_896.xlsx 〜 t14_901.xlsx に置く (statInfId=000040067896〜901)。
2. 総務省 市町村別決算状況調の歳入内訳 (令和4、5、6年度、都市別と町村別) を tmp/.cache/company-towns/soumu/ に置く。
3. リポジトリの根から実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/company-towns/trial/01_rank.py
"""
from pathlib import Path
import csv, openpyxl
ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/company-towns"
num = lambda x: 0 if x in (None, "-", "", "…", "X") else float(str(x).replace(",", ""))

out = C / "t14_mfg.csv"
if not out.exists():
    with open(out, "w", newline="") as fo:
        w = csv.writer(fo); w.writerow("area,level,major,mid,size,n,emp".split(","))
        for i in range(896, 902):
            ws = openpyxl.load_workbook(C / f"estat/t14_{i}.xlsx", read_only=True).worksheets[0]
            for k, r in enumerate(ws.iter_rows(min_row=10, max_col=8, values_only=True)):
                if r[1] is None or r[1].startswith("00000"):
                    continue
                w.writerow([r[1], r[2], r[3], r[4], r[5], num(r[6]), num(r[7])])
            print(i, "ok", flush=True)

# ここから順位の計算 (1 回目に t14_mfg.csv を作れば、2 回目からはここだけ走る)
import re
import numpy as np, pandas as pd

d = pd.read_csv(out)
d["code"] = d.area.str[:5].astype(int); d["name"] = d.area.str[6:]
d = d[(d.code % 1000 != 0) & ~d.name.str.contains(r"市.+区$") & ~((d.code // 1000 == 13) & d.name.str.endswith("区"))]
tot = d[(d.mid == "AS_全産業") & d["size"].str.startswith("00")].set_index("code")
res = tot[["name", "emp"]].rename(columns={"emp": "workers"})
res["workers_private_nogov"] = d[(d.mid.str.startswith("AR_")) & d["size"].str.startswith("00")].set_index("code").emp
mfg = d[d.major == "E"]
res["mfg"] = mfg[(mfg.mid == "E_製造業") & mfg["size"].str.startswith("00")].set_index("code").emp
mid = mfg[mfg.mid != "E_製造業"]
t = mid[mid["size"].str.startswith("00")].sort_values("emp").groupby("code").tail(1).set_index("code")
res["top_mid"], res["top_mid_emp"] = t.mid, t.emp
s = mid[~mid["size"].str.startswith("00") & (mid.n > 0)].copy()
s["rank"] = s["size"].str[:2].astype(int)
s = s[s["rank"] == s.groupby(["code", "mid"])["rank"].transform("max")]
s["avg"] = s.emp / s.n
b = s.sort_values("avg").groupby("code").tail(1).set_index("code")
res["big_mid"], res["big_size"], res["big_n"], res["big_avg"] = b.mid, b["size"], b.n, b.avg

def tax(f):
    ws = openpyxl.load_workbook(f, read_only=True).worksheets[0]
    head = {}
    rows = list(ws.iter_rows(values_only=True))
    for r in rows[7:15]:
        for j, c in enumerate(r):
            c = str(c or "").replace("\n", "").replace(" ", "").replace("\u3000", "")
            if j < 60:
                if c == "地方税": head.setdefault("tax", j)
                if c.endswith("市町村民税法人分"): head.setdefault("corp", j)
                if c.endswith("固定資産税"): head.setdefault("prop", j)
                if c == "団体コード": head.setdefault("code", j)
                if c == "普通交付税": head.setdefault("lat", j)
    L = []
    for r in rows[12:]:
        c = re.sub(r"\D", "", str(r[head["code"]] or ""))
        if len(c) >= 5 and r[head["tax"]] not in (None, ""):
            L.append((int(c.zfill(6)[:5]), *[num(r[head[k]]) for k in ("tax", "corp", "prop", "lat")]))
    return pd.DataFrame(L, columns=["code", "tax", "corp", "prop", "lat"]).drop_duplicates("code").set_index("code")

Y = {"R4": ("000937288", "000937293"), "R5": ("000999901", "000999906"), "R6": ("001061670", "001061675")}
tx = {y: pd.concat([tax(C / f"soumu/{i}.xlsx") for i in v]) for y, v in Y.items()}
for y, v in tx.items(): print(y, len(v))
S = sum(v.reindex(res.index) for v in tx.values())
res["corp_share"] = S.corp / S.tax; res["prop_share"] = S.prop / S.tax; res["no_lat"] = S.lat == 0

dn = pd.read_excel(C / "census/daynight_ts.xlsx", sheet_name="令和2年_不詳補完値", header=None, skiprows=9)
dn["code"] = pd.to_numeric(dn[3].astype(str).str[:5], errors="coerce")
dn = dn.dropna(subset=["code"]).drop_duplicates("code").set_index("code")
hd = pd.read_excel(C / "census/daynight_ts.xlsx", sheet_name="令和2年_不詳補完値", header=None, nrows=10)
day = [j for j in hd.columns if any("昼間人口" in str(x) and "総数" in str(x) for x in hd[j])][0]
night = [j for j in hd.columns if any("夜間人口" in str(x) and "総数" in str(x) for x in hd[j])][0]
res["pop2020"] = pd.to_numeric(dn[night], errors="coerce"); res["daynight"] = 100 * pd.to_numeric(dn[day], errors="coerce") / res["pop2020"]

res["m1"] = res.big_avg / res.workers; res["m2"] = res.top_mid_emp / res.workers; res["mfg_share"] = res.mfg / res.workers
# 働く所の散らばり: 産業中分類の割合の 2 乗の和 (小さいほど散らばる)。大分類の合計の行を除く
allm = d[d["size"].str.startswith("00") & d.mid.str.match(r"\d\d_")]
g = allm.groupby("code").emp
res["hhi"] = allm.assign(q=(allm.emp / g.transform("sum")) ** 2).groupby("code").q.sum()
res["covered"] = g.sum() / res.workers
res.to_csv(ROOT / "projects/_ideas/company-towns/trial/out/municipalities.csv", float_format="%.5g")
big = res[res.pop2020 >= 10000].copy()
for k in ("m1", "m2", "corp_share"): big["r_" + k] = big[k].rank(ascending=False)
big.to_pickle(C / "big.pkl")
print("人口1万人以上", len(big), "全", len(res), res.isna().sum().to_dict())
pd.set_option("display.width", 250, "display.max_columns", 40, "display.unicode.east_asian_width", True)
cols = ["name", "pop2020", "workers", "big_mid", "big_n", "m1", "m2", "mfg_share", "corp_share", "daynight", "r_m1", "r_m2", "r_corp_share"]
print(big.sort_values("m1", ascending=False)[cols].head(30).round(3).to_string())
print(big.sort_values("m2", ascending=False)[cols].head(20).round(3).to_string())
ok = big[(big.r_m1 <= 10) & (big.r_m2 <= 20) & (big.r_corp_share <= len(big) * .1) & (big.daynight > 100)]
print("4つの物差しで残る街"); print(ok.sort_values("r_m1")[cols].round(3).to_string())
sm = res[res.pop2020 < 10000]
print("1万人未満"); print(sm.sort_values("m1", ascending=False)[["name", "pop2020", "workers", "big_mid", "big_n", "m1", "m2", "corp_share", "daynight"]].head(12).round(3).to_string())
print("10万人以上"); print(big[big.pop2020 >= 1e5].sort_values("m1", ascending=False)[cols].head(15).round(3).to_string())
print("散らばり"); print(big.sort_values("hhi")[["name", "pop2020", "hhi", "covered", "mfg_share"]].head(10).round(4).to_string())
