"""8 県の割合が減った理由の仮説を、時期で照らす。参考の線 (水で分けた昔の値)、増えた所、自然増減と社会増減、日本海までの距離。

再現の手順:
1. 01_history.py と 02_today.py を先に実行する。
2. 総務省統計局「日本の長期統計系列」表 2-6 (都道府県別人口の自然増減及び社会増減) と 2-37-b (都道府県の転入者数と転出者数、1954 年から) の
   xls を tmp/.cache/japan-sea-side-share/stat/ に chouki_02-06.xls、chouki_02-37-b.xls の名で置く。
3. systemd-run の上限を付けて、numpy、xlrd のある Python で実行する。
出力: out/water_reference.csv、out/gain_by_pref.csv、out/natural_social.csv、out/net_migration.csv、out/median_distance.csv
"""
import csv
import re

import numpy as np
import xlrd

from common import CACHE, CORE, HONSHU, OUT, PREFS


def write(name, head, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def sheet(f):
    return xlrd.open_workbook(CACHE / "stat" / f).sheet_by_index(0)


def main():
    pop = {int(r["year"]): {p: int(r[p]) if r[p] else 0 for p in PREFS} for r in csv.DictReader(open(OUT / "pref_pop.csv"))}
    js = {r["pref"]: float(r["japan_sea_share"]) for r in csv.DictReader(open(OUT / "pref_by_sea.csv"))}
    years = [1884, 1888, 1893, 1898, 1903, 1908, 1913, 1918] + [y for y in range(1920, 2026, 5) if y != 1945]

    print("参考の線: 府県の中の割合を 2020 年のまま固定した、日本海へ出る土地の人")
    rows = []
    for y in years:
        d = pop[y]
        t, h = sum(d.values()), sum(d[p] for p in HONSHU)
        a, b = sum(d[p] * js[p] for p in PREFS), sum(d[p] * js[p] for p in HONSHU)
        rows.append([y, round(a), round(a / t, 4), round(b), round(b / h, 4)])
        print(y, f"全国 {a:,.0f} {a / t:.1%} 本州 {b:,.0f} {b / h:.1%}")
    write("water_reference.csv", ["year", "japan_sea_pop", "share", "honshu_pop", "honshu_share"], rows)

    print("人口の割合が増えた所と減った所 (ポイント)")
    rows = []
    for a, b in ((1884, 1918), (1884, 1920), (1920, 1940), (1950, 1975), (1975, 2025), (1884, 2025)):
        ta, tb = sum(pop[a].values()), sum(pop[b].values())
        g = sorted(((pop[b][p] / tb - pop[a][p] / ta) * 100, p) for p in PREFS)
        c = sum(x for x, p in g if p in CORE)
        print(a, b, f"8県 {c:+.2f}", "増", [f"{p}{x:+.2f}" for x, p in g[::-1][:6]], "減", [f"{p}{x:+.2f}" for x, p in g[:8]])
        rows += [[a, b, p, round(x, 3)] for x, p in g]
    write("gain_by_pref.csv", ["from", "to", "pref", "points"], rows)

    s = sheet("chouki_02-06.xls")
    names = [re.sub(r"[\s　]", "", str(s.cell_value(3, c))) for c in range(s.ncols)]
    kind, rows = None, []
    for r in range(5, s.nrows):
        a, en = str(s.cell_value(r, 0)), str(s.cell_value(r, 1))
        k = re.sub(r"[\s　]", "", a)
        if k in ("自然増減", "社会増減") or "増減" in k:
            kind = k
            print("見出し", k)
        m = re.search(r"(\d{4})\s*(?:to|-)\s*(?:19|20)?(\d*)", en)
        if m and kind and "率" not in kind:
            v = {n: s.cell_value(r, c) for c, n in enumerate(names) if n in PREFS}
            v = {n: (x if isinstance(x, float) else 0) for n, x in v.items()}
            y = int(m.group(1))
            base = pop.get(y) or {}
            if base:
                c8, jp = sum(v[p] for p in CORE), sum(v.values())
                b8, bj = sum(base[p] for p in CORE), sum(base[p] for p in v)
                rows.append([kind, y, round(c8), round(c8 / b8 * 100, 2), round(jp), round(jp / bj * 100, 2)])
                print(kind, en.strip(), f"8県 {c8:,.0f} ({c8 / b8:+.1%}) 全国 {jp:,.0f} ({jp / bj:+.1%})")
    write("natural_social.csv", ["kind", "from", "core8", "core8_pct", "japan", "japan_pct"], rows)

    s = sheet("chouki_02-37-b.xls")
    cur, net = None, {}
    for r in range(7, s.nrows):
        n = re.sub(r"[\s　]", "", str(s.cell_value(r, 0)))
        n2 = next((p for p in PREFS if n in (p, p + "都", p + "府", p + "県")), None)
        if n2:
            cur = n2
        y, i, o = s.cell_value(r, 1), s.cell_value(r, 3), s.cell_value(r, 4)
        if cur in CORE and isinstance(y, float) and isinstance(i, float) and isinstance(o, float):
            net.setdefault(int(y), {})[cur] = i - o
    rows = [[y, round(sum(v.values())), len(v)] for y, v in sorted(net.items())]
    write("net_migration.csv", ["year", "core8_net", "prefs"], rows)
    print("8 県の転入から転出を引いた数", [(y, n) for y, n, k in rows if k == 8])
    print("1955 から 1970 年の合計", sum(n for y, n, k in rows if 1955 <= y <= 1970), "プラスの年", [y for y, n, k in rows if n > 0])

    z = np.load(CACHE / "mesh.npz")
    pref, w, dist, lon, lat = z["pref"], z["pop"].astype(float), z["dist"], z["lon"], z["lat"]
    order = np.argsort(dist)
    tot = np.bincount(pref, w, 48)
    rows = []
    print("日本海の海岸までの距離。県の中の住み方は 2020 年のまま固定")
    for y in years:
        k = np.array([0] + [pop[y][p] for p in PREFS], float) / np.maximum(tot, 1)
        ww = w * k[pref]
        c = np.cumsum(ww[order])
        med, q1 = (dist[order][np.searchsorted(c, c[-1] * q)] for q in (0.5, 0.25))
        in50 = ww[dist <= 50].sum() / c[-1]
        clat = (ww * lat).sum() / c[-1]
        clon = (ww * lon * np.cos(np.radians(lat))).sum() / (ww * np.cos(np.radians(lat))).sum()
        rows.append([y, round(med, 1), round(q1, 1), round(in50, 4), round(clon, 4), round(clat, 4)])
        print(rows[-1])
    write("median_distance.csv", ["year", "median_km", "quarter_km", "within50km", "centroid_lon", "centroid_lat"], rows)
    P = np.array([js[p] for p in PREFS])
    assert len(P) == 47


if __name__ == "__main__":
    main()
