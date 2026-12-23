"""雨が日本海へ出る土地に、いま何人が住んでいるか (2020 年の国勢調査、250 m のマス)。

再現の手順:
1. projects/_ideas/watershed-japan/trial/watershed.py で、地理院の標高タイルから作った流れの出口 (tmp/.cache/watershed-japan/*_z10.npz) を用意する。
2. 環境変数 HF_DATA に、estat-census-mesh-250m-2020 と jp-admin-2026-09 のあるフォルダを入れる。
3. systemd-run の上限を付けて、duckdb、numpy、scipy、matplotlib のある Python で実行する。
決め方は research/findings.md の 1。マスの中心の雨が出る海で分ける。秘匿のマスの人は、合算先のマスに入っている。
出力: out/today.json、out/pref_by_sea.csv、out/city_side.csv、tmp/.cache/japan-sea-side-share/mesh.npz
"""
import csv
import json
import os
import re
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy.spatial import cKDTree

from common import CACHE, CORE, HONSHU, OUT, PREFS, ROOT, WIDE

sys.path.insert(0, str(ROOT / "projects/_ideas/watershed-japan/trial"))
from lookup import load_all, lookup  # noqa: E402

HF = Path(os.environ["HF_DATA"])
NAMES = {1: "太平洋", 2: "日本海", 3: "瀬戸内海", 4: "東シナ海", 5: "オホーツク海"}


def mesh_center(code):
    c = np.array([list(map(int, k)) for k in code], dtype=np.int64)
    lat = (c[:, 0] * 10 + c[:, 1]) / 1.5 + c[:, 4] / 12 + c[:, 6] / 120
    lon = (c[:, 2] * 10 + c[:, 3]) + 100 + c[:, 5] / 8 + c[:, 7] / 80
    for j, n in ((8, 2), (9, 4)):
        q = c[:, j] - 1
        lat = lat + (q // 2) / 120 / n
        lon = lon + (q % 2) / 80 / n
    return lon + 1 / 640, lat + 1 / 960


def xyz(lon, lat):
    a, b = np.radians(lon), np.radians(lat)
    return 6371.0 * np.column_stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)])


def main():
    con = duckdb.connect()
    con.execute("load spatial")
    rows = con.execute(f"""select prefecture, KEY_CODE, cast(T001102001 as bigint) from
        '{HF}/estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
        where regexp_full_match(T001102001, '[0-9]+') and cast(T001102001 as bigint) > 0""").fetchall()
    pref = np.array([int(r[0]) for r in rows])
    pop = np.array([r[2] for r in rows], dtype=np.int64)
    lon, lat = mesh_center([r[1] for r in rows])
    reg = load_all()
    sea = lookup(reg, lon, lat)[0]
    print("マス", len(pop), "人", pop.sum(), "範囲の外", int((sea == 0).sum()), int(pop[sea == 0].sum()))
    sea = np.where(sea == 0, 1, sea)
    # 日本海の海岸の画素までの直線距離
    clon = np.concatenate([r.coast_lon[r.coast_sea == 2] for r in reg.values()])
    clat = np.concatenate([r.coast_lat[r.coast_sea == 2] for r in reg.values()])
    print("日本海の海岸の画素", len(clon))
    dist = cKDTree(xyz(clon, clat)).query(xyz(lon, lat))[0]
    np.savez_compressed(CACHE / "mesh.npz", pref=pref, pop=pop, lon=lon, lat=lat, sea=sea, dist=dist)

    P = {p: i + 1 for i, p in enumerate(PREFS)}
    hon = np.isin(pref, [P[p] for p in HONSHU])
    js = sea == 2
    tot = pop.sum()
    # 津軽海峡を日本海に入れる別の決め方: 海峡に出る出口 (恵山岬と尻屋崎を結ぶ線の西)
    olon, olat = np.zeros(len(pop)), np.zeros(len(pop))
    s2, outlet, names, _, _ = lookup(reg, lon, lat)
    for n, r in reg.items():
        m = (names == n) & (outlet > 0)
        olon[m], olat[m] = r.coast_lon[outlet[m] - 1], r.coast_lat[outlet[m] - 1]
    x = 141.183 + (olat - 41.815) * (141.467 - 141.183) / (41.430 - 41.815)
    tsugaru = (sea == 1) & (olat > 40.75) & (olat < 41.95) & (olon < x) & (olon > 140.1)
    res = {"全国": int(tot), "本州": int(pop[hon].sum()),
           "海ごと": {NAMES[k]: [int(pop[sea == k].sum()), round(pop[sea == k].sum() / tot, 4)] for k in NAMES},
           "本州の海ごと": {NAMES[k]: [int(pop[(sea == k) & hon].sum()), round(pop[(sea == k) & hon].sum() / pop[hon].sum(), 4)] for k in NAMES},
           "津軽海峡を入れた日本海": [int(pop[js | tsugaru].sum()), round(pop[js | tsugaru].sum() / tot, 4)],
           "津軽海峡を入れた本州": [int(pop[(js | tsugaru) & hon].sum()), round(pop[(js | tsugaru) & hon].sum() / pop[hon].sum(), 4)]}
    core, wide = np.isin(pref, [P[p] for p in CORE]), np.isin(pref, [P[p] for p in WIDE])
    for nm, m in (("8県", core), ("12道県", wide)):
        res[nm] = [int(pop[m].sum()), round(pop[m].sum() / tot, 4)]
        res[nm + "の中で日本海へ出ない"] = int(pop[m & ~js].sum())
        res[nm + "の外で日本海へ出る"] = int(pop[~m & js].sum())
    kyu, hok = np.isin(pref, [P[p] for p in "福岡 佐賀 長崎 熊本 大分".split()]), pref == 1
    res["日本海へ出る人の内訳"] = {"本州": int(pop[js & hon].sum()), "九州": int(pop[js & kyu].sum()), "北海道": int(pop[js & hok].sum())}
    for km in (10, 20, 30, 50, 100):
        res[f"日本海の海岸から{km}km以内"] = [int(pop[dist <= km].sum()), round(pop[dist <= km].sum() / tot, 4)]
    with open(OUT / "pref_by_sea.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pref"] + list(NAMES.values()) + ["japan_sea_share"])
        for p, i in P.items():
            m = pref == i
            v = [int(pop[m & (sea == k)].sum()) for k in NAMES]
            w.writerow([p] + v + [round(v[1] / sum(v), 4)])
    # 市区町村ごと。政令指定都市は市の全体で 1 つ、東京 23 区は 1 つの街と見る
    idx = np.arange(len(pop))
    con.register("pts", con.from_arrow(__import__("pyarrow").table({"i": idx, "lon": lon, "lat": lat})))
    con.execute(f"""create table mu as select code5, pref, city, name, geometry g, bbox b
                    from '{HF}/jp-admin-2026-09/data/municipalities.parquet' where ward is null or ward = ''""")
    hit = con.execute("""select p.i, any_value(m.code5) from pts p join mu m on p.lon between m.b.xmin and m.b.xmax
                         and p.lat between m.b.ymin and m.b.ymax and ST_Contains(m.g, ST_Point(p.lon, p.lat)) group by 1""").fetchnumpy()
    code = np.full(len(pop), "", dtype=object)
    code[hit["i"]] = hit[list(hit)[1]]
    print("市区町村に入らなかった人", int(pop[code == ""].sum()))
    meta = {r[0]: r[1:] for r in con.execute("select code5, pref, name from mu").fetchall()}
    agg = {}
    for c, s, n in zip(code, sea, pop):
        if c:
            k = "13100" if c.startswith("131") else c
            agg.setdefault(k, [0] * 6)[s] += int(n)
    pop25 = {}
    import openpyxl
    ws = openpyxl.load_workbook(ROOT / "tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0]
    for r in ws.iter_rows(values_only=True):
        if re.fullmatch(r"\d{5}", str(r[5])) and r[7] not in (None, "-"):
            pop25.setdefault(str(r[5]), r[7])
    with open(OUT / "city_side.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code5", "pref", "name", "pop2025", "pop2020_mesh"] + list(NAMES.values()) + ["main_sea"])
        for k, v in sorted(agg.items(), key=lambda t: -float(pop25.get(t[0]) or 0)):
            pr, nm = ("東京都", "東京23区") if k == "13100" else meta[k]
            w.writerow([k, pr, nm, pop25.get(k, ""), sum(v)] + v[1:] + [NAMES[int(np.argmax(v[1:])) + 1]])
    (OUT / "today.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
