"""会場になった 3 つの街の人口を、同じ県の似た街と比べる。決まりは 00_rules.txt の 5。

再現の手順 (リポジトリの根で):
1. uub.jp の「国勢調査人口」(2020 年の区域に組み替えた数、元は国勢調査の報告書) を
   tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js に置く (別の企画で取った物を読むだけに使う)。
2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I <このファイル>
出る物: research/population.csv
"""
import csv, json, re, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parents[1] / "research/population.csv"
d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (ROOT / "tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
Y = [str(y) for y in d["years"]]
P = [(str(r[0]).zfill(5), r[1], r[2], r[5], dict(zip(Y, r[7:7 + len(Y)]))) for r in d["rows"]]
if __name__ == "__main__":
    print(Y, P[60][:4], sorted({(p[1], p[2]) for p in P}, key=str))
    # 大きな博覧会 (一覧の表) の主会場になった市町村は外す
    HOST = {"つくば市", "三田市", "伊勢市", "神戸市", "丹波篠山市", "淡路市", "姫路市", "水戸市"}
    out = []
    for name, pref, base in (("つくば市", "08", "1980"), ("三田市", "28", "1985"), ("伊勢市", "24", "1990")):
        me = next(p for p in P if p[3] == name)
        c = [p for p in P if p[0][:2] == pref and p[0][2:] != "000" and p[3] not in HOST and p[3][-1] in "市町村" and p[4].get(base)]
        c.sort(key=lambda p: abs(p[4][base] - me[4][base]))
        for k, p in enumerate([me] + c[:5]):
            v = p[4]
            r = [name, "会場" if k == 0 else "比べる街", p[3], base, v[base]] + [v.get(y) for y in ("1970", "1975", "1980", "1985", "1990", "1995", "2000", "2010", "2020")] + [round(v["2000"] / v[base] * 100), round(v["2020"] / v[base] * 100)]
            out.append(r); print(r)
        print("  比べる街の真ん中: 2000年", statistics.median(x[-2] for x in out[-5:]), "2020年", statistics.median(x[-1] for x in out[-5:]))
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f); w.writerow("group role name base_year pop_base p1970 p1975 p1980 p1985 p1990 p1995 p2000 p2010 p2020 idx2000 idx2020".split()); w.writerows(out)
