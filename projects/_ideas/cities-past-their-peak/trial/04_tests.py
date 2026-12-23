"""追加の確かめ。結果を見た後に足したもの。2000 年の境での並び、軍港と炭鉱の街、工場の制限の対象の街、戦争からの戻り方。

再現の手順: 01_peaks.py と同じ入力に、https://uub.jp/ncs/data/ncs_k2000.js (2000 年の区域に組み替えた人口) を
tmp/.cache/cities-past-their-peak/docs/k2000.js に置き、2025 年国勢調査 1-1 表 (面積) を足して、同じ囲みで実行する。
"""
import importlib
import json
import re
import sys

import openpyxl
import pandas as pd

sys.path.insert(0, "projects/_ideas/cities-past-their-peak/trial")
m = importlib.import_module("01_peaks")
u, t, bad, ys = m.cities()
o = m.peaks(t, ys)
d = json.loads(re.search(r'NCS_DATA\["2000"\]=(\{.*\});', open("tmp/.cache/cities-past-their-peak/docs/k2000.js").read(), re.S)[1])
yy = d["years"]
w = pd.DataFrame([[r[0], r[1], r[2], r[5]] + r[7:7 + len(yy)] for r in d["rows"]], columns=["code", "kind", "sub", "name"] + yy)
w = w[~w.kind.isin(["a", "b"]) & (w["sub"] != "8")].copy()
yy = sorted(yy)
w[yy] = w[yy].apply(pd.to_numeric, errors="coerce")
w["pref"] = w.code.str[:2].astype(int).map(lambda i: m.PREF[i - 1])
ku = w.code.between("13101", "13123")
x = w[w.name.str.endswith("市") & ~ku].dropna(subset=yy)
print("2000 年の市", int((w.name.str.endswith("市") & ~ku).sum()), "使える", len(x), "無い年", sorted(set(ys) - set(yy)))
o0 = m.peaks(x, yy)
for lo in (100_000, 200_000):
    q = o0[o0.peak >= lo]; print(f"\n2000 年の境、頂点 {lo:,} 以上 {len(q)} 市 (23 区を除く)"); m.show(q, 25)
print(o0[o0.peak >= 1e5].peak_year.value_counts().sort_index().to_string())
print("\n佐世保、呉、上越の内訳 (万人)")
for names in (["佐世保市", "吉井町", "世知原町", "宇久町", "小佐々町", "江迎町", "鹿町町"], ["呉市", "川尻町", "音戸町", "倉橋町", "蒲刈町", "安浦町", "豊浜町", "豊町", "下蒲刈町"], ["上越市"]):
    pf = {"佐世保市": "長崎", "呉市": "広島", "上越市": "新潟"}[names[0]]
    for n in names:
        for _, r in w[(w.name == n) & (w.pref == pf)].iterrows():
            print(f"  {n}", " ".join(f"{y}:{r[y] / 1e4:.2f}" for y in yy))

show = lambda ns: print("  " + "、".join(f"{r['name']} {r.peak_year} ({r.change:+.0%})" for n in ns for _, r in o[o.name == n].iterrows()))
print("\n4 つの旧軍港市"); show(["横須賀市", "呉市", "佐世保市", "舞鶴市"])
print("工場などの制限の対象。近畿"); show(["京都市", "大阪市", "堺市", "東大阪市", "守口市", "神戸市", "尼崎市", "西宮市"])
print("首都圏"); show(["東京 23 区", "武蔵野市", "三鷹市", "川口市", "横浜市", "川崎市"])
print("炭鉱"); show(["夕張市", "大牟田市", "飯塚市", "田川市", "嘉麻市", "直方市", "荒尾市", "いわき市", "宇部市", "釧路市", "美唄市", "芦別市", "三笠市", "赤平市", "歌志内市"])
print("鉄の街"); show(["室蘭市", "釜石市", "北九州市", "尼崎市", "姫路市", "東海市", "君津市", "福山市", "倉敷市"])

area = {}
for r in openpyxl.load_workbook("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0].iter_rows(min_row=14, values_only=True):
    if r[5] and r[7]:
        area.setdefault(str(r[5]), r[14])  # 2025 年の市の行が先に来る。後の旧市町村の行で上書きしない
area["13100"] = 627.5
print("\n1940 年に 30 万人以上だった市。戦争の前の人口と、いつ超えたか")
r40 = t[t[1940] >= 300_000].sort_values(1940, ascending=False)
for c, r in r40.iterrows():
    back = next((y for y in ys if y > 1940 and r[y] > r[1940]), None)
    print(f"  {r['name']} 1940 年 {r[1940]:,.0f} 密度 {r[1940] / area[c]:,.0f} 人/km2 (面積 {area[c]:.0f}) 1947 年 {r[1947] / r[1940]:.0%} 超えた年 {back} いま {r[2025] / r[1940]:.2f} 倍 {r[2025] / area[c]:,.0f}")
print("\n大阪市の順位 (市、23 区を含む)", {y: int(t[y].rank(ascending=False)[t.index[t.name == '大阪市'][0]]) for y in ys})
print("東京 23 区の戻り", t.loc["13100", [1965, 1995, 2005, 2010, 2025]].to_dict())
osa = t.loc[t.index[t.name == "大阪市"][0]]
print("大阪市 2000→2025", osa[2025] - osa[2000], osa[2025] / osa[1940], osa[2025] / osa[1965])
print("\n頂点からいままでの間がいちばん短い、減りが 5% 未満の街を除いた 20 万人以上の並び"); q = o[(o.peak >= 2e5) & (o.change <= -.05)]; m.show(q, 14)
t[t.index.isin(o.index[o.peak >= 2e5])][["name", "pref"] + ys].to_csv("tmp/.cache/cities-past-their-peak/series_200k.csv")  # 元の表の写しに近いので、リポジトリには置かない
