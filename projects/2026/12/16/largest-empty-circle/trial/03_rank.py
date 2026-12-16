"""Rank the largest empty circles: Japan, main islands, prefectures; uninhabited share; farthest point.

Data: land_muni.npy, sea.npy, muni_table.parquet (01), radius_1km.npz and radius_250m.npz (02).
Method:
  "land circle" r = min(r_empty, r_sea): touches no inhabited cell and does not reach the sea.
  "sea allowed" r = r_empty: centre on land, the circle may cover sea (= distance to people).
  Distinct circles: take the best pixel, then drop every pixel whose centre lies within the chosen
  circle (plus 2 km), repeat. Islands = 8-connected components of the land raster
  (Honshu and Kyushu touch at the Kanmon strait in the raster, so they are split by prefecture).
  Uninhabited share = land pixels (cos-lat weighted) whose census cell has no row / all land.
Output: trial/out/rank.json and a printed summary.
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy python -I trial/03_rank.py
"""
import json
from pathlib import Path

import duckdb
import numpy as np
from scipy import ndimage

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/16/largest-empty-circle/trial'
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NR, NC = 26 * 480, 32 * 320


def pix_ll(idx):
    i, j = np.divmod(idx, NC)
    return LAT0 - (i + 0.5) * DLAT, LON0 + (j + 0.5) * DLON


def ll_pix(lat, lon):
    return int((LAT0 - lat) / DLAT) * NC + int((lon - LON0) / DLON)


def top_distinct(sel, r, n, plat, plon):
    """sel: boolean mask over land pixels. Return indices (into land arrays) of n distinct circles."""
    cand = np.flatnonzero(sel)
    order = cand[np.argsort(-r[cand])]
    alive = np.ones(len(order), bool)
    out = []
    la, lo = plat[order], plon[order]
    for _ in range(n):
        w = np.flatnonzero(alive)
        if len(w) == 0:
            break
        k = order[w[0]]
        out.append(k)
        dy = (la - plat[k]) * 110.95
        dx = (lo - plon[k]) * 111.32 * np.cos(np.radians(plat[k]))
        alive &= np.hypot(dx, dy) > r[k] + 2
    return out


def main():
    land = np.load(CACHE / 'land_muni.npy')
    a = np.load(CACHE / 'radius_1km.npz')
    b = np.load(CACHE / 'radius_250m.npz')
    idx = a['idx']
    assert (idx == b['idx']).all()
    muni = land.ravel()[idx]
    plat, plon = pix_ll(idx)
    wt = np.cos(np.radians(plat))
    names = {r[0]: r[1:] for r in duckdb.connect().execute(
        f"select idx, pref_code, pref, city, ward from '{CACHE / 'muni_table.parquet'}'").fetchall()}
    mpref = np.zeros(len(names) + 1, np.int16)
    for k, v in names.items():
        mpref[k] = int(v[0])
    pref = mpref[muni]
    lab, n = ndimage.label(land > 0, structure=np.ones((3, 3), bool))
    comp = lab.ravel()[idx]
    del lab, land
    islands = {nm: comp[np.searchsorted(idx, ll_pix(*ll))] for nm, ll in {
        '本州': (35.68, 139.76), '北海道': (43.06, 141.35), '九州': (33.59, 130.40), '四国': (33.56, 133.53)}.items()}
    rl1 = np.minimum(a['r_empty'], a['r_sea'])
    rl2 = np.minimum(b['r_empty'], b['r_sea'])
    rs1, rs2 = a['r_empty'], b['r_empty']

    def desc(k, extra=None):
        nm = names[int(muni[k])]
        d = dict(lat=round(float(plat[k]), 4), lon=round(float(plon[k]), 4), pref=nm[1], city=nm[2] + nm[3],
                 r_land_1km=round(float(rl1[k]), 2), r_land_250m=round(float(rl2[k]), 2),
                 r_sea_allowed_1km=round(float(rs1[k]), 2), r_sea_allowed_250m=round(float(rs2[k]), 2),
                 dist_sea=round(float(a['r_sea'][k]), 2))
        if extra:
            d.update(extra)
        return d

    res = {}
    allsel = np.ones(len(idx), bool)
    res['japan_land_1km'] = [desc(k) for k in top_distinct(allsel, rl1, 15, plat, plon)]
    res['japan_land_250m'] = [desc(k) for k in top_distinct(allsel, rl2, 15, plat, plon)]
    res['farthest_from_people_1km'] = [desc(k) for k in top_distinct(allsel, rs1, 10, plat, plon)]
    # Honshu and Kyushu touch in the raster at the Kanmon strait: split them by prefecture
    kyushu_pref = (pref >= 40) & (pref <= 46)
    island_sel = {nm: (comp == c) & (~kyushu_pref if nm == '本州' else kyushu_pref if nm == '九州' else True)
                  for nm, c in islands.items()}
    for nm, sel in island_sel.items():
        res[f'island_{nm}_land'] = [desc(k) for k in top_distinct(sel, rl1, 5, plat, plon)]
        res[f'island_{nm}_farthest'] = [desc(k) for k in top_distinct(sel, rs1, 3, plat, plon)]
    res['prefectures_land'] = {}
    for p in range(1, 48):
        sel = pref == p
        res['prefectures_land'][p] = [desc(k) for k in top_distinct(sel, rl1, 3, plat, plon)]
    # uninhabited share
    sh = {}
    for nm, r_ in (('1km', rs1), ('250m', rs2)):
        unin = r_ > 0
        sh[nm] = float((wt * unin).sum() / wt.sum())
        sh[nm + '_by_pref'] = {int(p): round(float((wt * unin)[pref == p].sum() / wt[pref == p].sum()), 4) for p in range(1, 48)}
    main4 = np.isin(comp, list(islands.values()))
    sh['main4_1km'] = float((wt * (rs1 > 0))[main4].sum() / wt[main4].sum())
    pix_km2 = (DLAT * 110.95) * (DLON * 111.32) * wt
    sh['land_km2'] = float(pix_km2.sum())
    sh['inhabited_km2_1km'] = float(pix_km2[rs1 == 0].sum())
    sh['inhabited_km2_250m'] = float(pix_km2[rs2 == 0].sum())
    res['share_uninhabited'] = sh
    (HERE / 'out').mkdir(exist_ok=True)
    (HERE / 'out/rank.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for key in ('japan_land_1km', 'japan_land_250m', 'farthest_from_people_1km'):
        print('==', key)
        for d in res[key]:
            print(d)
    for nm in islands:
        print('==', nm, res[f'island_{nm}_land'][0])
        print('   far', res[f'island_{nm}_farthest'][0])
    print('== prefs')
    for p, v in res['prefectures_land'].items():
        print(p, v[0])
    print({k: v for k, v in sh.items() if 'by_pref' not in k})


if __name__ == '__main__':
    main()
