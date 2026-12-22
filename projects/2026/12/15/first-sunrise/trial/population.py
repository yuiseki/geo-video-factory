"""Sunrise of 2027-01-01 for every inhabited 1 km square of the 2020 census, with the constants of the National Astronomical Observatory
(check_nao.py), and what share of the people has seen it by when. Also writes the small files the video reads.

Usage: python3 population.py   (needs numpy and pyarrow)
Writes tmp/.cache/first-sunrise/mesh.npz (lat, lon, people, sunrise in minutes after midnight), coast.npz (outline rings), and
population_2027.json next to this file.
"""
import json
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from check_nao import sunrise, hms

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache'
OUT = CACHE / 'first-sunrise'
OUT.mkdir(parents=True, exist_ok=True)
t = pq.read_table(CACHE / 'estat-census-mesh-2020/T001100.parquet', columns=['KEY_CODE', 'T001100001']).to_pydict()
code = np.array([int(c) for c in t['KEY_CODE']])
pop = np.array([float(v) if v not in (None, '', '*') else 0.0 for v in t['T001100001']])
lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
rise = sunrise(lat, lon)
np.savez_compressed(OUT / 'mesh.npz', lat=lat.astype('f4'), lon=lon.astype('f4'), pop=pop.astype('f4'), rise=rise.astype('f4'))
o = np.argsort(rise)
cum = np.cumsum(pop[o]) / pop.sum()
res = {'people': int(pop.sum()), 'squares': len(pop), 'first': [hms(rise[o[0]]), int(pop[o[0]])], 'last': [hms(rise[o[-1]]), int(pop[o[-1]])],
       'time_of_share': {str(q): hms(rise[o][np.searchsorted(cum, q)]) for q in (0.001, 0.01, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99)},
       'share_by_time_pct': {f'{m // 60}:{m % 60:02d}': round(float(pop[rise <= m].sum() / pop.sum() * 100), 2) for m in (380, 400, 405, 406, 407, 410, 415, 420, 425, 430, 435, 440, 445, 450, 452)}}
minute = np.floor(rise)
b = np.bincount(minute.astype(int), weights=pop)
top = np.argsort(-b)[:5]
res['busiest_minutes'] = {f'{m // 60}:{m % 60:02d}': int(b[m]) for m in top}
(Path(__file__).with_name('population_2027.json')).write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print(json.dumps(res, ensure_ascii=False, indent=1))
d = json.load(open(CACHE / 'roads-to-the-moon/pref_rings_n03_2021.json'))
rings = [np.array(r, 'f4') for p in d['prefectures'].values() for r in p['rings'] if len(r) > 3]
np.savez_compressed(OUT / 'coast.npz', pts=np.concatenate(rings), n=np.array([len(r) for r in rings]))
print(len(rings), 'rings')
