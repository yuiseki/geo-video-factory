"""仮定を変えたときの、全国の割合と都道府県の順位。

- 人口密度の区切りを 0.5 倍、1 倍、2 倍にする。
- 地面と建物の余分な減衰を、田舎と郊外だけ 3、5 dB に戻す (bell_model.EXCESS_OPEN)。
どちらも、鐘の音が 5 m で 85、90、95 dB の 3 通り、屋外と家の中で計算する。

データ: tmp/.cache/joya-no-kane/gsi_mesh.parquet (03 の出力)
出力: trial/out/gsi_sensitivity.csv
使い方: ホストの資源制限の下で python3 trial/08_sensitivity.py
"""
import csv
from pathlib import Path

import duckdb
import numpy as np

import bell_model as bm

REPO = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
OUT = Path(__file__).resolve().parent / "out" / "gsi_sensitivity.csv"
SHOW = {"13": "tokyo", "46": "kagoshima", "47": "okinawa", "27": "osaka", "14": "kanagawa"}
d = duckdb.connect().execute(f"SELECT pref, pop, dist FROM '{REPO}/tmp/.cache/joya-no-kane/gsi_mesh.parquet'").fetchnumpy()
pref, pop, dist = np.asarray(d["pref"]).astype(str), np.asarray(d["pop"]).astype(float), np.asarray(d["dist"])
dens = pop / 0.0625
prefs, idx = np.unique(pref, return_inverse=True)
total = np.bincount(idx, pop)
rows = []
for excess_name, excess in (("base", bm.EXCESS), ("open_3_5", bm.EXCESS_OPEN)):
    table = bm.reach_table(excess)
    for mult in ((0.5, 1, 2) if excess_name == "base" else (1,)):
        for tag, reach in table.items():
            ok = dist <= bm.reach_of(dens, reach, mult)
            share = dict(zip(prefs, np.bincount(idx, pop * ok) / total))
            rank = {p: i for i, p in enumerate(sorted(prefs, key=lambda p: -share[p]), 1)}
            rows.append([excess_name, mult, tag, round(pop[ok].sum() / pop.sum(), 4)]
                        + [v for p in SHOW for v in (round(float(share[p]), 4), rank[p])])
            print(*rows[-1])
OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["excess", "density_cut_mult", "scenario", "japan_share"] + [c for n in SHOW.values() for c in (n, n + "_rank")])
    w.writerows(rows)
