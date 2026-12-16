"""How the empty land grew: censuses 2000, 2005, 2010, 2015, 2020 on the 1 km mesh.

Data: zips from 06_download_past.py (2000-2015) and the 2020 T001100 parquet; land raster and r_sea (01, 02).
  Inhabited = a row whose total population is not 0 (a '*' counts as inhabited).
  The older tables are not declared JGD2000 or JGD2011 in the download; a few meshes may move between
  neighbours, which does not change counts much.
Method: per year, the number of inhabited meshes, the uninhabited share of land (cos-lat weighted land pixels
  of the 250 m raster whose 1 km cell has no row), meshes that lost all residents since the previous census,
  and the largest land circle (same definition as 03) nationally and at fixed places.
Output: trial/out/past_years.json
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy python -I trial/09_past_years.py
"""
import io
import json
import zipfile
from pathlib import Path

import duckdb
import numpy as np
from scipy.spatial import cKDTree

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/16/largest-empty-circle/trial'
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
P = '/sata_hdd_24tb/hf_data/__published/'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NC = 32 * 320
PLACES = {'日高山脈(2020年1位)': (42.599, 142.7078), '双葉町(2020年の最良)': (37.4385, 140.9172),
          '朝日山地(本州1位)': (38.326, 139.7922), '渡良瀬遊水地': (36.2302, 139.6797)}


def read_year(year):
    if year == 2020:
        rows = duckdb.connect().execute(
            f"select KEY_CODE, T001100001 from '{P}estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()
        return {int(k) for k, v in rows if v != '0'}
    codes = set()
    for z in sorted((CACHE / 'past' / str(year)).glob('*.zip')):
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                text = zf.read(name).decode('cp932')
                lines = text.splitlines()
                head = lines[0].split(',')
                pcol = 4 if head[1] == 'HTKSYORI' else 1
                for ln in lines[2:]:
                    f = ln.split(',')
                    if len(f) > pcol and f[0].isdigit() and f[pcol] not in ('0', ''):
                        codes.add(int(f[0]))
    return codes


def centres(codes):
    c = np.array(sorted(codes))
    lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120 + 1 / 240
    lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80 + 1 / 160
    return c, lat, lon


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=1)


def main():
    a = np.load(CACHE / 'radius_1km.npz')
    idx, r_sea = a['idx'], a['r_sea']
    i, j = np.divmod(idx, NC)
    plat, plon = LAT0 - (i + 0.5) * DLAT, LON0 + (j + 0.5) * DLON
    wt = np.cos(np.radians(plat))
    out, prev = {}, None
    for year in (2000, 2005, 2010, 2015, 2020):
        codes = read_year(year)
        c, lat, lon = centres(codes)
        tree = cKDTree(xyz(lat, lon))
        r_empty = np.empty(len(idx), np.float32)
        for s in range(0, len(idx), 500000):
            e = min(s + 500000, len(idx))
            _, nn = tree.query(xyz(plat[s:e], plon[s:e]), k=12, workers=2)
            dy = np.maximum(np.abs(lat[nn] - plat[s:e, None]) - 1 / 240, 0) * 110.95
            dx = np.maximum(np.abs(lon[nn] - plon[s:e, None]) - 1 / 160, 0) * 111.32 * np.cos(np.radians(plat[s:e]))[:, None]
            r_empty[s:e] = np.sqrt(dx * dx + dy * dy).min(axis=1)
        rl = np.minimum(r_empty, r_sea)
        k = int(np.argmax(rl))
        rec = dict(inhabited_meshes=len(codes), uninhabited_share=round(float((wt * (r_empty > 0)).sum() / wt.sum()), 4),
                   best=dict(lat=round(float(plat[k]), 4), lon=round(float(plon[k]), 4), r=round(float(rl[k]), 2)))
        for nm, (la, lo) in PLACES.items():
            p = int(np.searchsorted(idx, int((LAT0 - la) / DLAT) * NC + int((lo - LON0) / DLON)))
            rec[nm] = round(float(rl[p]), 2)
        if prev is not None:
            rec['lost_all_residents_since_prev'] = len(prev - codes)
            rec['newly_inhabited_since_prev'] = len(codes - prev)
        prev = codes
        out[year] = rec
        print(year, rec, flush=True)
    (HERE / 'out/past_years.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
