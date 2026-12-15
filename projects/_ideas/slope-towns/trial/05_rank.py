"""Rank the cities by how steep the roads around an average resident's home are.

Data
- draws_N<N>.parquet (01) and cellstats_N<N>_s<STEP>.parquet (03)

Method
- For each draw (a 500 m cell drawn with probability proportional to population), the share of car-road length
  whose grade is >= T %. The city value is the plain mean over the draws, which estimates the
  population-weighted mean share ("of the roads within the 500 m cell around a resident's home, what share is
  steeper than T %"). Draws with less than 100 m of car road are dropped.
- 95 % interval: bootstrap over the draws (2000 resamples).
- Also: steps (階段) metres per cell, and the share of draws where >= 25 % of the roads are >= 10 %.

Use
  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I 05_rank.py [N] [STEP] [T]
Output: REPO/tmp/.cache/slope-towns/rank_N<N>_s<STEP>_t<T>.csv and printed top / known slope towns
"""
import sys
from pathlib import Path

import duckdb
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 20
T = int(sys.argv[3]) if len(sys.argv) > 3 else 10
REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/slope-towns'
KNOWN = ['長崎市', '尾道市', '神戸市', '横浜市', '函館市', '小樽市', '熱海市', '別府市', '横須賀市', '呉市', '佐世保市', '室蘭市']

con = duckdb.connect()
rows = con.execute(f"""
select d.pref, d.city, d.city_pop, d.draw, s.car_len, s.car_ge{T}, s.car_ge5, s.steps_len, s.dem5_len, s.nodem_len, s.foot_len
from '{CACHE}/draws_N{N}.parquet' d join '{CACHE}/cellstats_N{N}_s{STEP}.parquet' s using (code)
""").fetchall()
by = {}
for r in rows:
    by.setdefault((r[0], r[1], r[2]), []).append(r)
rng = np.random.default_rng(0)
out = []
for (pref, city, pop), rs in by.items():
    ok = [r for r in rs if r[4] >= 100]
    if len(ok) < N * 0.6:
        continue
    sh = np.array([r[5] / r[4] for r in ok]) * 100
    sh5 = np.array([r[6] / r[4] for r in ok]) * 100
    steps = np.array([r[7] for r in rs])
    boot = rng.choice(sh, (2000, len(sh))).mean(1)
    dem5 = sum(r[8] for r in ok) / max(1, sum(r[4] + r[10] for r in ok))  # share of graded length on DEM5A
    out.append((pref, city, pop, len(ok), sh.mean(), np.percentile(boot, 2.5), np.percentile(boot, 97.5), sh5.mean(),
                (sh >= 25).mean() * 100, steps.mean(), dem5 * 100))
out.sort(key=lambda o: -o[4])
tag = f'N{N}_s{STEP}_t{T}'
with open(CACHE / f'rank_{tag}.csv', 'w') as fh:
    fh.write(f'rank,pref,city,pop,draws,share_ge{T},lo95,hi95,share_ge5,pct_draws_ge25,steps_m_per_cell,dem5_pct\n')
    for i, o in enumerate(out, 1):
        fh.write(f'{i},{o[0]},{o[1]},{o[2]},{o[3]},{o[4]:.1f},{o[5]:.1f},{o[6]:.1f},{o[7]:.1f},{o[8]:.0f},{o[9]:.0f},{o[10]:.0f}\n')
print(f'{len(out)} cities; share of car road >= {T}% around an average resident (STEP {STEP} m)')
for i, o in enumerate(out, 1):
    if i <= 30 or o[1] in KNOWN:
        print(f'{i:3d} {o[0]}{o[1]} pop {o[2]:,} n {o[3]}: {o[4]:.1f}% [{o[5]:.1f}-{o[6]:.1f}] ge5 {o[7]:.1f}% steps {o[9]:.0f} m dem5 {o[10]:.0f}%')
print('bottom 5:', [(o[1], round(o[4], 1)) for o in out[-5:]])
