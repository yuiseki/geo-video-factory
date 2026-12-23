"""確かめと街の比べ。新潟県の順位、毎年の値、1872 年の旧国での照らし合わせ、人口重心、街の順位、米の割合。

再現の手順: 01 から 03 を先に実行する。農林水産省「作物統計 令和7年産 水稲 (全国農業地域別・都道府県別)」(e-Stat) の xls を
tmp/.cache/japan-sea-side-share/stat/rice_r7.xls に置く。250 m のマスをつないだ街は projects/_ideas/top-city-dominance の 02_urban_area.py
が作る clusters_main.parquet を使う。systemd-run の上限を付けて実行する。
出力: out/city_rank.csv、out/cluster_side.csv、標準出力
"""
import csv
import importlib
import re

import duckdb
import numpy as np
import xlrd
from scipy.spatial import cKDTree

from common import CACHE, CORE, CORE_KUNI, HONSHU, OUT, PREFS, ROOT

h = importlib.import_module("01_history")


def main():
    pop = {int(r["year"]): {p: int(r[p]) if r[p] else 0 for p in PREFS} for r in csv.DictReader(open(OUT / "pref_pop.csv"))}
    for y in (1884, 1888, 1893, 1898, 1920, 1950, 2025):
        o = sorted(PREFS, key=lambda p: -pop[y][p])
        print(y, [(p, pop[y][p]) for p in o[:5]], "新潟", o.index("新潟") + 1)
    # 毎年の比べでは、値の無い年がある沖縄を外す
    sh = {y: sum(d[p] for p in CORE) / (sum(d.values()) - d["沖縄"]) for y, d in pop.items()}
    c8 = {y: sum(d[p] for p in CORE) for y, d in pop.items()}
    ys = [y for y in sorted(pop) if 1951 <= y <= 2005]
    drop = sorted((sh[y] - sh[y - 1], y) for y in ys)
    print("割合がいちばん縮んだ年 (前の年との差、ポイント)", [(y, round(d * 100, 3)) for d, y in drop[:10]])
    print("8 県の人口がいちばん多かった年", sorted(((v, y) for y, v in c8.items()), reverse=True)[:6])
    print("戦争の前後", [(y, c8[y], round(sh[y] * 100, 2)) for y in range(1940, 1951)])
    print("県ごとの最も多かった年", {p: max((d[p], y) for y, d in pop.items())[::-1] for p in CORE})
    print("県ごとの 1884 と 2025", {p: (pop[1884][p], pop[2025][p], round(pop[2025][p] / pop[1884][p], 2)) for p in CORE + ["長野", "福岡", "北海道"]})

    years, total, k = h.edo()
    i = years.index(1872)
    full = CORE_KUNI + ["丹後", "但馬", "飛騨", "壱岐", "対馬", "筑前"]
    part = {"信濃": 0.73, "長門": 0.5, "陸奥": 0.4, "丹波": 0.3, "肥前": 0.5}
    a = sum(k[x][i] for x in full)
    print("1872 年 旧国での照らし合わせ", {x: k[x][i] for x in full + list(part)})
    print("全部が日本海へ出る国だけ", a, round(a / total[i], 4), "一部の国をおおよその割合で足す",
          round((a + sum(k[x][i] * v for x, v in part.items() if x != "陸奥")) / total[i], 4))

    t = importlib.import_module("02_today")
    reg = t.load_all()
    clon = np.concatenate([r.coast_lon[r.coast_sea == 2] for r in reg.values()])
    clat = np.concatenate([r.coast_lat[r.coast_sea == 2] for r in reg.values()])
    tree = cKDTree(t.xyz(clon, clat))
    dms = lambda d, mi, s: d + mi / 60 + s / 3600
    cen = {1965: (dms(136, 45, 46), dms(35, 39, 46)), 1970: (dms(136, 51, 11), dms(35, 39, 3)), 2000: (dms(136, 59, 16.83), dms(35, 36, 54.5)),
           2020: (dms(137, 3, 20.44), dms(35, 34, 3.64))}
    print("統計局の人口重心から日本海の海岸まで km", {y: round(float(tree.query(t.xyz(np.array([a]), np.array([b])))[0][0]), 1) for y, (a, b) in cen.items()})

    rows = [r for r in csv.DictReader(open(OUT / "city_side.csv")) if r["pop2025"]]
    for r in rows:
        r["n"] = int(float(r["pop2025"]))
    rows.sort(key=lambda r: -r["n"])
    pref = lambda r: re.sub("[都府県]$", "", r["pref"])
    others = [r for r in rows if r["main_sea"] != "日本海"]
    pac = [r for r in rows if r["main_sea"] == "太平洋"]
    out = []
    for r in [r for r in rows if r["main_sea"] == "日本海"][:40]:
        out.append([r["name"], r["pref"], r["n"], 1 + sum(o["n"] > r["n"] for o in others), 1 + sum(o["n"] > r["n"] for o in pac),
                    1 + sum(o["n"] > r["n"] for o in others if pref(o) in HONSHU)])
    with open(OUT / "city_rank.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("name,pref,pop2025,rank_among_all_other_seas,rank_among_pacific_only,rank_among_honshu_other_seas".split(","))
        w.writerows(out)
    for r in out[:16]:
        print(r)
    for lim in (1_000_000, 500_000, 300_000, 200_000, 100_000):
        print(lim, "以上の街 日本海", sum(r["n"] >= lim for r in rows if r["main_sea"] == "日本海"), "うち本州", sum(r["n"] >= lim for r in rows if r["main_sea"] == "日本海" and pref(r) in HONSHU),
              "ほかの海", sum(r["n"] >= lim for r in others), "うち本州", sum(r["n"] >= lim for r in others if pref(r) in HONSHU))

    con = duckdb.connect()
    cl = con.execute(f"select k, n, lon, lat, city, lab from '{ROOT}/tmp/.cache/top-city-dominance/clusters_main.parquet'").fetchnumpy()
    sea = t.lookup(reg, cl["lon"], cl["lat"])[0]
    agg = {}
    for s, n, c, l in zip(sea, cl["n"], np.ma.filled(cl["city"], ""), cl["lab"]):
        a = agg.setdefault(int(l), [0, 0, {}])
        a[0] += int(n)
        a[1] += int(n) * (s == 2)
        a[2][c] = a[2].get(c, 0) + int(n)
    L = sorted(((a[0], a[1] / a[0], max(a[2], key=a[2].get)) for a in agg.values()), reverse=True)
    oth = [x for x in L if x[1] <= 0.5]
    with open(OUT / "cluster_side.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "pop2020", "japan_sea_part", "rank_among_other_seas"])
        for n, s, c in L[:120]:
            w.writerow([c, n, round(s, 3), 1 + sum(o[0] > n for o in oth)])
            if s > 0.5 and n > 100000:
                print("つながった街", c, n, round(s, 2), "ほかの海に置くと", 1 + sum(o[0] > n for o in oth))

    s = xlrd.open_workbook(CACHE / "stat/rice_r7.xls").sheet_by_index(0)
    for r in range(4, 9):
        print([str(x).replace("\n", "")[:20] for x in s.row_values(r)][11:31])
    for r in range(9, s.nrows):
        if re.sub(r"[\s　]", "", str(s.cell_value(r, 0))) in ["全国"] + CORE + ["北海道"]:
            print([s.cell_value(r, c) for c in range(0, s.ncols)])


if __name__ == "__main__":
    main()
