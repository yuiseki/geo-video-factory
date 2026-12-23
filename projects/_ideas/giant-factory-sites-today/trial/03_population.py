"""大きな工場が止まった街の人口と、その街で働く人と学ぶ人の数を、似た街と比べる。

再現手順 (リポジトリの根で、メモリに上限を付けて動かす)
1. 国勢調査の人口 (2020 年の区域に組み替えた数) を tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js に置く
2. 総務省統計局 国勢調査 時系列データ 従業地・通学地 第1表 を tmp/.cache/company-towns/census/daynight_ts.xlsx に置く
3. python3 projects/_ideas/giant-factory-sites-today/trial/03_population.py
出力 trial/out/population.csv、population.txt

似た街: 全国の市区町村から、止まる前の国勢調査の人口が 25 % 以内で、その前の 10 年の増え方が 3 ポイント以内の街。
人口が近い順に 10 か所。昔の数が無い街と、一覧に跡地がある街は外す。
働く人と学ぶ人 = 昼間人口から「従業も通学もしていない」人を引いた数 (1990 年から)。
"""
import csv
import json
import re
from pathlib import Path
from statistics import median

import openpyxl

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "out"
d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (ROOT / "tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
Y = [int(y) for y in d["years"]]
P = {}
for r in d["rows"]:
    c = str(r[0]).zfill(5)
    if c[2:] != "000" and r[5][-1] in "市区町村":
        P[c] = (r[5], dict(zip(Y, r[7:7 + len(Y)])))
J = {}
wb = openpyxl.load_workbook(ROOT / "tmp/.cache/company-towns/census/daynight_ts.xlsx", read_only=True)
for s, y in (("平成2年", 1990), ("平成7年", 1995), ("平成12年", 2000), ("平成17年", 2005), ("平成22年", 2010), ("平成27年_不詳補完値", 2015), ("令和2年_不詳補完値", 2020)):
    col = None  # 昼間人口の列は年で違うので、見出しから探す
    for r in wb[s].iter_rows(values_only=True):
        if "総数(昼間人口)" in r:
            col = r.index("総数(昼間人口)")
        elif col and r[3] and isinstance(r[4], (int, float)) and isinstance(r[col], (int, float)):
            J.setdefault(str(r[3])[:5], {})[y] = r[col] - (r[5] or 0)
CASE = [("武蔵村山市", "13223", 2000), ("座間市", "14216", 1990), ("酒田市", "06204", 1980), ("苫小牧市", "01213", 1985),
        ("大牟田市", "40202", 1985), ("西条市", "38206", 1980), ("坂出市", "37203", 2010), ("周南市", "35215", 2010), ("江東区", "13108", 2000)]
HOST = {c for _, c, _ in CASE} | {"01206", "34202", "30204", "35216", "35206", "23224", "27140", "14130", "14131", "12100", "12104", "28110"}
rows, L = [], []
for n, c, b in CASE:
    assert P[c][0] == n, (P[c][0], n)
    v = P[c][1]
    g = v[b] / v[b - 10] - 1
    near = []
    for k, (m, w) in P.items():
        if k in HOST or not w.get(b) or not w.get(b - 10) or not w.get(2020):
            continue
        if abs(w[b] / v[b] - 1) <= .25 and abs(w[b] / w[b - 10] - 1 - g) <= .03:
            near.append((abs(w[b] / v[b] - 1), k))
    near = [k for _, k in sorted(near)[:10]]
    for y in sorted({b + 10, b + 20, 2020}):
        if y > 2020:
            continue
        me = v[y] / v[b] - 1
        ot = [P[k][1][y] / P[k][1][b] - 1 for k in near]
        w1 = w2 = ""
        if b >= 1990 and c in J and b in J[c] and y in J[c]:
            w1 = J[c][y] / J[c][b] - 1
            o = [J[k][y] / J[k][b] - 1 for k in near if b in J.get(k, {}) and y in J.get(k, {})]
            w2 = median(o) if o else ""
        rows.append(dict(town=n, base=b, year=y, pop_base=v[b], pop=v[y], change=round(me, 3), similar=round(median(ot), 3), lower=round(min(ot), 3),
                         upper=round(max(ot), 3), work_change=w1 and round(w1, 3), work_similar=w2 and round(w2, 3), near="、".join(P[k][0] for k in near)))
        L.append(f"{n} {b}→{y} 人口 {v[b]:,}→{v[y]:,} {me:+.1%} 似た街 {len(near)} の真ん中 {median(ot):+.1%} ({min(ot):+.1%}〜{max(ot):+.1%})"
                 + (f" 働く人と学ぶ人 {J[c][b]:,}→{J[c][y]:,} {w1:+.1%} 似た街 {w2:+.1%}" if w1 != "" else ""))
    L.append("   似た街: " + "、".join(P[k][0] for k in near))
with open(OUT / "population.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
(OUT / "population.txt").write_text("\n".join(L) + "\n")
print("\n".join(L))
