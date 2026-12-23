"""市町村ごとの有無と、年ごとの登録の数を、合併と高速道路の開通に並べる。
手順: リポジトリの根で (HF_DATA に手元のデータセットの置き場を入れる)
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
年ごとの数は国の沿革のページ (登録の回ごとの追加と取消) を読む。取り消された駅も登録の年に数える。
高速道路は国土数値情報 N06-25 (高速道路時系列)。平面の長さで、上下別の線は二重に入りうるので、年の間の比べだけに使う。
"""
import collections, glob, html, os, re
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
C = Path("tmp/.cache/roadside-stations"); HF = Path(os.environ["HF_DATA"])
t = html.unescape(re.sub(r"<[^>]+>", " ", (C / "web/history.html").read_bytes().decode("utf-8", "ignore"))); t = re.sub(r"\s+", " ", t)
ev = re.findall(r"([HR])(\d+)\.(\d+)\.(\d+) (登録・登録取消|登録取消|登録) ：全国([\d,]+)箇所(?:（(.*?)）)?", t)
add, cut, cum = collections.Counter(), collections.Counter(), {}
for e, y, m, d, k, tot, note in ev:
    Y = int(y) + (1988 if e == "H" else 2018); fy = Y - (int(m) < 4); cum[fy] = int(tot.replace(",", ""))
    a = re.search(r"(\d+)箇所追加", note or ""); c = re.search(r"(\d+)箇所取消", note or "")
    add[fy] += int(a[1]) if a else (103 if not note else 0); cut[fy] += int(c[1]) if c else 0
print("登録の合計", sum(add.values()), "取消", sum(cut.values()), "差", sum(add.values()) - sum(cut.values()))
f = gpd.read_file(glob.glob("tmp/.cache/farthest-from-expressway/n06/N06-25_GML/UTF-8/*Section*.shp")[0] if glob.glob("tmp/.cache/farthest-from-expressway/n06/N06-25_GML/UTF-8/*Section*.shp") else glob.glob("tmp/.cache/farthest-from-expressway/n06/N06-25_GML/UTF-8/*Section*")[0])
print(f.columns.tolist(), f.iloc[0].drop("geometry").to_dict())
f = f.drop_duplicates("geometry") if len(f) < 2e5 else f
f["km"] = f.to_crs(6933).length / 1000
yc = [c for c in f.columns if c in ("N06_001", "N06_002")][0]; hw = f.groupby(f[yc].astype(int)).km.sum()
# 市町村
m = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet", columns=["code5", "pref", "county", "city", "ward", "population", "geometry"])
m = m[m.population.fillna(0) > 0]  # 北方領土の 6 村を除く
m = m[~(m.ward.isna() | (m.ward == "")) | ~m.set_index(["pref", "city"]).index.isin(m[m.ward.fillna("") != ""].set_index(["pref", "city"]).index)]  # 政令市は区の行だけを足す
u = m.groupby(["pref", "city"], as_index=False).agg(pop=("population", "sum")); print("市町村と特別区", len(u))
s = pd.read_csv(C / "data/list.csv", dtype=str)
g = pd.read_csv(C / "data/stations2.csv")
key = set(zip(u.pref, u.city)); hit = collections.Counter(); miss = []
for r in s.itertuples():
    a = re.sub(r"^.+?郡(?=.)", "", r.addr) if (r.pref, r.addr) not in key else r.addr
    a = a.replace("梼原", "檮原") if (r.pref, a) not in key else a
    if (r.pref, a) in key: hit[(r.pref, a)] += 1
    else: miss.append((r.pref, r.addr, r.name))
print("市町村が読めない", miss)
for k in (("静岡県", "静岡市"), ("静岡県", "藤枝市"), ("奈良県", "奈良市")): hit[k] += 1  # 宇津ノ谷峠は 2 市、クロスウェイなかまちは奈良市
u["n"] = [hit[(p, c)] for p, c in zip(u.pref, u.city)]
h = u.n > 0; print("ある", int(h.sum()), "無い", int((~h).sum()), "無い割合", round(float((~h).mean()) * 100, 1), "% 2 つ以上", int((u.n > 1).sum()), "多い順", u.sort_values("n").tail(8)[["pref", "city", "n"]].values.tolist()[::-1])
nt = u[~((u.pref == "東京都") & u.city.str.endswith("区"))]; print("特別区を除く", len(nt), "無い", int((nt.n == 0).sum()), round(float((nt.n == 0).mean()) * 100, 1))
u["b"] = pd.cut(u["pop"], [0, 1e4, 3e4, 1e5, 3e5, 1e9], labels=["1万未満", "1-3万", "3-10万", "10-30万", "30万以上"]); print(u.groupby("b", observed=True).agg(n=("n", "size"), ある=("n", lambda x: round((x > 0).mean() * 100, 1))))
ph = u.groupby("pref").agg(all=("n", "size"), have=("n", lambda x: (x > 0).sum()), st=("n", "sum"), pop=("pop", "sum")); ph["r"] = ph.have / ph["all"]; ph["per100k"] = ph.st / ph["pop"] * 1e5
print(ph.sort_values("r").round(2).to_string())
print("人口の多い、道の駅の無い市\n", u[~h].sort_values("pop").tail(12)[["pref", "city", "pop"]].to_string())
# 合併: 総務省の市町村数 (年度末)。出典は findings.md
muni = {1998: 3232, 1999: 3229, 2000: 3227, 2001: 3223, 2002: 3212, 2003: 3132, 2004: 2521, 2005: 1821, 2006: 1804, 2007: 1793, 2008: 1777, 2009: 1727, 2010: 1727}
rows = []
for y in range(1993, 2027): rows.append((y, add[y], cut[y], cum.get(y), round(float(hw.get(y, 0))), muni.get(y - 1, 0) - muni.get(y, 0) if y in muni and y - 1 in muni else None))
d = pd.DataFrame(rows, columns="fy add cut total highway_km merged".split()); print(d.to_string()); d.to_csv(C / "data/growth.csv", index=False)
x = d[(d.fy <= 2024)]; print("登録と高速の開通の順位相関 0,1,2 年ずらし", [round(x["add"].corr(x.highway_km.shift(k), method="spearman"), 2) for k in (0, 1, 2)])
z = x[["add", "highway_km"]].diff().dropna(); print("前の年との差どうしの順位相関", round(z["add"].corr(z.highway_km, method="spearman"), 2))
print("時期ごと", {n: int(d[(d.fy >= a) & (d.fy <= b)]["add"].sum()) for n, a, b in (("1993-2000", 1993, 2000), ("2001-2010", 2001, 2010), ("2011-2020", 2011, 2020), ("2021-", 2021, 2026))})
print("島", s[s.addr.str.contains("小豆|佐渡|隠岐|壱岐|対馬|五島|奄美|大島郡|熊毛|屋久|宮古島|石垣|八重山|利尻|礼文|奥尻|大島町|八丈|西之表|江田島|淡路|今治|上天草|天草市")][["pref", "addr", "name"]].to_string())
