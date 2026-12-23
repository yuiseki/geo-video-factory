"""県内 1 位の市が県の人口に占める割合を、47 都道府県で比べる (2025 年国勢調査の確定値)。

再現の手順
1. e-Stat の「令和7年国勢調査 人口等基本集計 第1-1表」(xlsx) を tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
2. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 -I projects/_ideas/yamaguchi-no-big-city/trial/01_top_city_share.py

市区町村は 5 桁の番号と名前で拾う (階層の列は使わない)。政令指定都市の区と、東京の特別区部の合計は除く。
東京都は区を 1 つの市のように並べず、特別区部を 1 つの街として扱う。
市町村の人口の合計が県の人口と一致することを、全部の県で確かめる。
「2000年」は、2000 年の市区町村の境界に分けた 2025 年の人口。合併で市が広がった効き目を除くために使う。
「見込み」は、47 都道府県の、県の人口と 1 位の市の人口の関係 (両対数の直線) から出した値。
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl

ROOT = Path.cwd()
SRC = ROOT / "tmp/.cache/lost-rail-cities/census2025_1-1.xlsx"
OUT = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"


def load():
    ws = openpyxl.load_workbook(SRC, read_only=True).worksheets[0]
    num = lambda v: v if isinstance(v, (int, float)) else 0
    pref, now, old = {}, defaultdict(dict), defaultdict(dict)
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 16:
            continue
        code, name, pop, pop20 = r[5], r[6].split("_", 1)[1], num(r[7]), num(r[10])
        p = code[:2]
        if code[2:] == "000":
            pref[p] = (name, pop, pop20)
            continue
        m = re.search(r"旧：(.+?)）", name)
        if m:
            if not (r[2][2] == "1" and p == "13"):
                old[p][r[2] + m.group(1)] = pop
            continue
        if name.endswith("区") and not (p == "13"):
            continue
        if p == "13" and name.endswith("区"):
            name = "特別区部"
            q = now[p].get(name, (0, 0))
            now[p][name] = (q[0] + pop, q[1] + pop20)
            continue
        if p == "13" and "特別区" in name:
            continue
        now[p][name] = (pop, pop20)
        if r[1] == r[4] and r[3] == "2000":
            old[p][r[2] + name] = pop
    return pref, now, old


def main():
    pref, now, old = load()
    assert len(pref) == 47
    for p, (name, pop, pop20) in pref.items():
        for k, t in ((0, pop), (1, pop20)):
            s = sum(v[k] for v in now[p].values())
            if s != t:
                print("合計が合わない", name, k, s, t)
    rows = []
    for p, (name, pop, _) in pref.items():
        rank = sorted(((v[0], n) for n, v in now[p].items()), reverse=True)
        o = sorted(((v, n[5:]) for n, v in old[p].items()), reverse=True)
        rows.append(dict(pref=name, pop=pop, first=rank[0][1], first_pop=rank[0][0], share=rank[0][0] / pop * 100,
                         second=rank[1][1], second_pop=rank[1][0], ratio12=rank[0][0] / rank[1][0],
                         third=rank[2][1], third_pop=rank[2][0],
                         over100k=sum(v >= 100000 for v, _ in rank), hhi=sum((v / pop) ** 2 for v, _ in rank),
                         old_first=o[0][1], old_first_pop=o[0][0], old_share=o[0][0] / pop * 100))
    x, y = (np.log([r[k] for r in rows]) for k in ("pop", "first_pop"))
    use = np.array([r["pref"] != "東京都" for r in rows])
    b, a = np.polyfit(x[use], y[use], 1)
    for r, xi, yi in zip(rows, x, y):
        r["expected"] = int(np.exp(a + b * xi))
        r["actual_over_expected"] = float(np.exp(yi - a - b * xi))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "top_city_share.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    popr = sorted(rows, key=lambda r: -r["pop"])
    print("山口県の人口の順位", [r["pref"] for r in popr].index("山口県") + 1)
    for key, label in (("share", "1 位の市の割合 (小さい順)"), ("actual_over_expected", "見込みとの比 (小さい順)"),
                       ("ratio12", "1 位と 2 位の比 (小さい順)"), ("hhi", "集中の度合い (小さい順)"), ("old_share", "2000 年の境界での割合 (小さい順)")):
        s = sorted(rows, key=lambda r: r[key])
        print("\n" + label, "山口県", [r["pref"] for r in s].index("山口県") + 1)
        for i, r in enumerate(s[:14], 1):
            print(i, r["pref"], r["old_first"] if key == "old_share" else r["first"], round(r[key], 4), r["first_pop"], r["expected"])
    k = [r["pref"] for r in popr].index("山口県")
    print("\n人口が近い県")
    for r in popr[k - 7:k + 8]:
        print(r["pref"], r["pop"], r["first"], r["first_pop"], f"{r['share']:.1f}%", r["second"], r["second_pop"], "10万人以上", r["over100k"])
    print("\n1 位の市の人口の小さい順")
    for r in sorted(rows, key=lambda r: r["first_pop"])[:16]:
        print(r["pref"], r["pop"], r["first"], r["first_pop"])


if __name__ == "__main__":
    main()
