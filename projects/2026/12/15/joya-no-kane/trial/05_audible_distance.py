"""梵鐘の音が聞こえる距離の見積もり。式と条件は bell_model.py (データは読まない)。

出力: 標準出力と trial/out/audible_distance.csv
使い方: python3 trial/05_audible_distance.py
"""
import csv
from pathlib import Path

import bell_model as bm

out = Path(__file__).resolve().parent / "out" / "audible_distance.csv"
out.parent.mkdir(exist_ok=True)
t = bm.reach_table()
rows = []
for l5 in bm.LEVELS:
    for (env, _, excess, bg), o, i in zip(bm.ZONES, t[f"out{l5}"], t[f"in{l5}"]):
        rows.append([l5, env, excess, bg, round(o), round(i)])
        print(f"5 m で {l5} dB {env}: 屋外で聞こえる {o:,.0f} m / 家の中 {i:,.0f} m")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["level_at_5m_dB", "setting", "excess_atten_dB", "outdoor_background_dB", "outdoor_reach_m", "indoor_reach_m"])
    w.writerows(rows)
