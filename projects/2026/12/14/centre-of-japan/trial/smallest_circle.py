"""The smallest circle on the map of Japan that holds a given share of its people.

Reads the 2020 census by 1 km grid square (e-Stat, table T001100, JGD2000; column T001100001 is the
total population, which is never hidden, and the column adds up to the national 126,146,099).
Each square is put at its centre. For a share p, the circle around a centre c that holds p of the
people has the radius at which the population sorted by distance from c first reaches p; the answer
is the centre with the smallest such radius. Centres are searched on a 0.1 degree grid, then on finer
grids around the best few. Distances are great-circle (spherical Earth, R = 6371 km).

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python smallest_circle.py <T001100.parquet> [out.json]
"""
import json
import sys

import duckdb
import numpy as np

R_KM = 6371.0
SHARES = [0.1, 0.25, 0.5, 0.75, 0.9]


def load(path):
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{path}')").fetchall()
    code = np.array([int(c) for c, _ in rows])
    pop = np.array([p for _, p in rows], dtype=np.float64)
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r = code // 1000 % 10, code // 100 % 10
    s, t = code // 10 % 10, code % 10
    lat = p / 1.5 + q / 12 + s / 120 + 1 / 240
    lon = u + 100 + r / 8 + t / 80 + 1 / 160
    return lat, lon, pop


def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


class Pop:
    def __init__(self, lat, lon, pop):
        self.xyz, self.pop, self.total = unit(lat, lon), pop, pop.sum()

    def radii(self, clat, clon, shares):
        """Radius (km) needed around each centre for each share: array (len(centres), len(shares))."""
        out = np.empty((len(clat), len(shares)))
        cxyz = unit(np.asarray(clat), np.asarray(clon))
        for i in range(0, len(cxyz), 64):
            dot = np.clip(cxyz[i:i + 64] @ self.xyz.T, -1, 1)
            ang = np.arccos(dot)
            order = np.argsort(ang, axis=1)
            cum = np.cumsum(self.pop[order], axis=1)
            for j, sh in enumerate(shares):
                k = (cum < sh * self.total).sum(axis=1)
                out[i:i + 64, j] = ang[np.arange(len(order)), order[np.arange(len(order)), k]] * R_KM
        return out


def best_centre(P, share, lat, lon, pop):
    # coarse: 0.1 degree grid over squares with people
    glat = np.unique(np.round(lat, 1))
    glon = np.unique(np.round(lon, 1))
    have = set(zip(np.round(lat, 1), np.round(lon, 1)))
    cand = np.array(sorted(have))
    rad = P.radii(cand[:, 0], cand[:, 1], [share])[:, 0]
    tops = cand[np.argsort(rad)[:5]]
    step = 0.1
    for _ in range(4):
        step /= 4
        offs = np.arange(-6, 7) * step
        pts = np.array([(a + da, b + db) for a, b in tops for da in offs for db in offs])
        rad = P.radii(pts[:, 0], pts[:, 1], [share])[:, 0]
        tops = pts[np.argsort(rad)[:3]]
        best = (float(pts[np.argmin(rad)][0]), float(pts[np.argmin(rad)][1]), float(rad.min()))
    return best


def main(path, out=None):
    lat, lon, pop = load(path)
    P = Pop(lat, lon, pop)
    res = {'total_population': int(P.total), 'squares': int(len(pop)), 'circles': []}
    for sh in SHARES:
        clat, clon, r = best_centre(P, sh, lat, lon, pop)
        res['circles'].append({'share': sh, 'centre_lat': round(clat, 4), 'centre_lon': round(clon, 4), 'radius_km': round(r, 1)})
        print(res['circles'][-1], flush=True)
    # circles of the same shares centred on fixed places, for comparison
    fixed = {'東京駅': (35.6812, 139.7671), '名古屋駅': (35.1709, 136.8815), '大阪駅': (34.7025, 135.4959)}
    res['fixed'] = {}
    for name, (a, b) in fixed.items():
        res['fixed'][name] = dict(zip([str(s) for s in SHARES], [round(x, 1) for x in P.radii([a], [b], SHARES)[0]]))
    print(res['fixed'])
    text = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(text + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
