"""市町村の税のうち法人の市町村民税が、年度ごとにどれだけ動いたか (平成 16 から令和 6 年度。24 年度は総務省のページに表が無く欠ける。仮説 4 の計算は 25 年度から)。

総務省 市町村別決算状況調の歳入内訳を tmp/.cache/company-towns/soumu/ に置く (urls.txt が年度とファイルの対応)。
"""
from pathlib import Path
import re, sys, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/company-towns/soumu"
ERA = {"h": 1988, "r": 2018}
NAMES = {"宮若市": 40226, "田原市": 23231, "豊田市": 23211, "いなべ市": 24214, "有田市": 30204, "呉市": 34202, "武蔵村山市": 13223, "亀山市": 24210, "釜石市": 3211, "出水市": 46208, "羽村市": 13227, "相生市": 28208}
def load_old(f):
    """平成 16 から 22 年度の都市別の表。団体コードが無いので、調べる市だけを名前で拾う"""
    d = pd.read_excel(f, header=None); h = {}
    for i in range(12):
        for j, c in enumerate(d.iloc[i, :30]):
            c = re.sub(r"\s", "", str(c))
            for k, ok in dict(name=c == "団体名", tax=c in ("地方税", "一地方税"), corp=c.endswith("市町村民税法人分"), prop=c.endswith("固定資産税")).items():
                if ok: h.setdefault(k, j)
    n = d[h["name"]].astype(str).str.replace(r"\s", "", regex=True)
    o = d[n.isin(NAMES)]; o = pd.DataFrame({k: pd.to_numeric(o[h[k]].astype(str).str.replace(",", ""), errors="coerce") for k in ("tax", "corp", "prop")})
    o["code"] = n[n.isin(NAMES)].map(NAMES); return o, h
def load(f):
    d = pd.read_excel(f, header=None)
    head = {}
    for i in range(5, 15):
        for j, c in enumerate(d.iloc[i, :60]):
            c = re.sub(r"\s", "", str(c))
            for k, ok in dict(code=c == "団体コード", tax=c == "地方税", corp=c.endswith("市町村民税法人分"), prop=c.endswith("固定資産税"), lat=c == "普通交付税", total=c.endswith("歳入合計")).items():
                if ok: head.setdefault(k, j)
    r = d.iloc[12:].copy(); code = r[head["code"]].astype(str).str.replace(r"\D", "", regex=True).str.zfill(6)
    o = pd.DataFrame({k: pd.to_numeric(r[j], errors="coerce") for k, j in head.items() if k != "code"})
    o["code"] = code.str[:5].astype(int); return o[(o.code > 1000) & o.tax.notna()].drop_duplicates("code"), head
L = []
for ln in open(C / "urls.txt"):
    y, u = ln.split(); 
    if u.startswith("xls"): continue
    b = Path(u).name; f = C / f"{y}_{b}"; f = f if f.exists() else C / b
    if f.stat().st_size < 50000: print("skip", y, b); continue
    if int(y[1:]) in range(16, 23) and y[0] == "h":
        if not re.search(r"_0[23]\.xls", b): continue
        o, h = load_old(f)
    else: o, h = load(f)
    o["fy"] = ERA[y[0]] + int(y[1:]); L.append(o); print(y, b, len(o), h)
a = pd.concat(L); a.to_parquet(ROOT / "tmp/.cache/company-towns/tax_series.parquet")

b = pd.read_pickle(ROOT / "tmp/.cache/company-towns/big.pkl")
a = a[a.fy >= 2004]
p = a.pivot(index="code", columns="fy", values="corp") / 1e5      # 億円
q = (a.assign(s=a.corp / a.tax).pivot(index="code", columns="fy", values="s") * 100)
t = a.pivot(index="code", columns="fy", values="tax") / 1e5
pd.set_option("display.width", 250, "display.unicode.east_asian_width", True)
W = {40226: "宮若", 34302: "府中町", 23231: "田原", 25384: "竜王", 24214: "いなべ", 23211: "豊田", 9345: "芳賀", 30204: "有田", 34202: "呉", 13223: "武蔵村山", 24210: "亀山", 1578: "白老", 3211: "釜石", 46208: "出水", 13227: "羽村", 28208: "相生"}
for n, z in (("法人市町村民税 億円", p), ("地方税に占める %", q), ("地方税 億円", t)):
    print(n); y = z.loc[[k for k in W if k in z.index]].round(1); y.index = [W[k] for k in y.index]; print(y.to_string())
# 仮説 4: 動きの大きさ = 年度の法人分の 最大と最小の差 ÷ 地方税の平均
p, t = p[[c for c in p if c >= 2013]], t[[c for c in t if c >= 2013]]
sw = ((p.max(axis=1) - p.min(axis=1)) / t.mean(axis=1)).reindex(b.index)
b["swing"] = sw; b["m2q"] = pd.qcut(b.m2, 10, labels=False) + 1
print("1 つの産業への頼り方 (10 段) ごとの税の動きの中央値"); print(b.groupby("m2q").swing.median().round(3).to_string())
print("順位相関", b[["m2", "m1", "mfg_share", "swing"]].corr("spearman").swing.round(3).to_dict())
print(b.sort_values("swing", ascending=False)[["name", "swing", "m2", "big_mid"]].head(12).round(2).to_string())
