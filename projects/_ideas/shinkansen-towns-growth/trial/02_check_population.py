"""組み替えた人口を、公的な値と突き合わせる。

再現の手順
1. e-Stat「社会・人口統計体系 市区町村データ 基礎データ (廃置分合処理済)」の A1101 総人口 (列指向の CSV、Shift_JIS) を web/pop.dl に置く。
2. e-Stat の昭和 35 年、45 年、55 年の国勢調査報告「市区町村別人口」の PDF を 300 dpi の画像にして、tesseract (eng) で読んだ文字を web/ocr/ に置く。
   文字の読み取りには誤りがあるので、見つかった割合は下限と見る。
3. 01_compare.py と同じ包み方で実行する。
"""
import importlib
import re
import sys

import openpyxl
import pandas as pd

sys.path.insert(0, "projects/_ideas/shinkansen-towns-growth/trial")
m = importlib.import_module("01_compare")
p, meta = m.prepare()
o = pd.read_csv(m.C / "web/pop.dl", encoding="cp932", dtype=str)
o["year"] = o.time_code.str[:4].astype(int)
o = o.assign(v=pd.to_numeric(o.value, errors="coerce")).pivot_table(index="area_code", columns="year", values="v")
print("公的な組み替えの値と比べる (社会・人口統計体系)")
both = p.index.intersection(o.index)
for y in [1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020]:
    d = (p.loc[both, y] / o.loc[both, y] - 1).abs().dropna()
    far = d[d > .01].sort_values(ascending=False)
    print(y, len(d), "同じ", int((d == 0).sum()), "1% より違う", len(far), [(meta.at[c, "name"], round(float(d[c]) * 100, 1)) for c in far.index[:8]])
rows = list(openpyxl.load_workbook("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0].iter_rows(min_row=14, values_only=True))
c25 = {}
for r in rows:
    if r[0] in ("1", "2", "3") and r[6]:
        c25[r[5]] = r[7]
d = {c: (p.at[c, 2025], c25[c]) for c in p.index if c in c25 and p.at[c, 2025] != c25[c]}
print("2025 年の確定値と比べた", len(set(p.index) & set(c25)), "違う", {meta.at[c, "name"]: v for c, v in d.items()})
use = pd.read_csv(m.P / "research/matches.csv", dtype=str)
for y in (1960, 1970, 1980):
    text = " ".join(f.read_text() for f in sorted((m.C / "web/ocr").glob(f"{y}_*.txt")))
    codes = [c for c in meta.index if meta.has[c] and meta.y0[c] == y] + use[use.y0 == str(y)].similar_code.tolist()
    codes = list(dict.fromkeys(codes))
    # 報告書は 3 桁ごとに空けて印刷してある
    ok = [c for c in codes if re.search(r"\b" + "[ .,]{0,2}".join(f"{int(p.at[c, y]):,}".split(",")) + r"\b", text)]
    print(f"{y} 年の報告書の表に同じ数がある: 使った {len(codes)} 市町村のうち {len(ok)}。無い例 (多くは合併した市):", meta.loc[[c for c in codes if c not in ok], "name"].tolist())
