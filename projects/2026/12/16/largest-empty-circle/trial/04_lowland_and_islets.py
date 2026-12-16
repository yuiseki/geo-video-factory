"""Empty circles in lowland (plains), and the farthest point from people including tiny islets.

Data:
  - land raster and radii from 01/02 (250 m census mesh pixels)
  - 国土地理院 標高タイル dem_png zoom 8 (about 0.5 km pixels), cached in REPO/tmp/.cache/gsi/dem_png/8
    (fetched 1 s apart, only tiles that touch Japan's land)
  - estat-boundary-2020 small areas (representative point of every polygon, so islets smaller than a
    250 m pixel, such as 沖ノ鳥島, are not lost) and census 1 km mesh T001100.
Method:
  Lowland circle: a land circle (no inhabited 1 km cell, no sea) whose land pixels all lie below
  ELEV_MAX m. Candidates are taken in decreasing radius; the first that passes is kept, then its
  neighbourhood is suppressed (distinct circles). Kanto = prefectures 08-14.
  Farthest point: distance from each small-area point on the surface to the nearest inhabited 1 km cell.
Output: trial/out/lowland.json, trial/out/farthest_islets.json
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with pillow python -I trial/04_lowland_and_islets.py
"""
import io
import json
import math
import time
import urllib.request
from pathlib import Path

import duckdb
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/16/largest-empty-circle/trial'
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
GSI = REPO / 'tmp/.cache/gsi/dem_png'
P = '/sata_hdd_24tb/hf_data/__published/'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NR, NC = 26 * 480, 32 * 320
Z = 8
ELEV_MAX = 100.0


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def get_tile(x, y):
    f = GSI / str(Z) / str(x) / f'{y}.png'
    if f.exists():
        return f.read_bytes() or None
    f.parent.mkdir(parents=True, exist_ok=True)
    url = f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png'
    time.sleep(1.0)
    try:
        data = urllib.request.urlopen(url, timeout=30).read()
    except Exception:
        data = b''
    f.write_bytes(data)
    return data or None


def decode(data):
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), dtype=np.int64)
    v = rgb[..., 0] * 65536 + rgb[..., 1] * 256 + rgb[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01
    return np.where(v == 2 ** 23, np.nan, h).astype(np.float32)


def elevation(plat, plon):
    n = 2 ** Z
    x = (plon + 180) / 360 * n
    y = (1 - np.arcsinh(np.tan(np.radians(plat))) / np.pi) / 2 * n
    tx, ty = x.astype(int), y.astype(int)
    out = np.full(len(plat), np.nan, np.float32)
    keys = np.unique(tx * 10000 + ty)
    for k in keys:
        a, b = int(k // 10000), int(k % 10000)
        m = (tx == a) & (ty == b)
        d = get_tile(a, b)
        if d is None:
            continue
        h = decode(d)
        px = np.clip(((x[m] - a) * 256).astype(int), 0, 255)
        py = np.clip(((y[m] - b) * 256).astype(int), 0, 255)
        out[m] = h[py, px]
    return out


def main():
    land = np.load(CACHE / 'land_muni.npy')
    a = np.load(CACHE / 'radius_1km.npz')
    b = np.load(CACHE / 'radius_250m.npz')
    idx = a['idx']
    muni = land.ravel()[idx]
    del land
    i, j = np.divmod(idx, NC)
    plat, plon = LAT0 - (i + 0.5) * DLAT, LON0 + (j + 0.5) * DLON
    names = {r[0]: r[1:] for r in duckdb.connect().execute(
        f"select idx, pref_code, pref, city, ward from '{CACHE / 'muni_table.parquet'}'").fetchall()}
    mpref = np.zeros(len(names) + 1, np.int16)
    for k, v in names.items():
        mpref[k] = int(v[0])
    pref = mpref[muni]
    ef = CACHE / 'elev_z8.npy'
    if ef.exists():
        elev = np.load(ef)
    else:
        elev = elevation(plat, plon)
        np.save(ef, elev)
    rl = np.minimum(a['r_empty'], a['r_sea'])
    rl2 = np.minimum(b['r_empty'], b['r_sea'])
    cos = np.cos(np.radians(plat))
    E2 = np.full((NR, NC), np.nan, np.float32)
    E2.ravel()[idx] = elev

    def lowland(sel, n):
        cand = np.flatnonzero(sel & (rl > 0.5) & (elev <= ELEV_MAX))
        order = cand[np.argsort(-rl[cand])]
        alive = np.ones(len(order), bool)
        out = []
        for pos, k in enumerate(order):
            if not alive[pos]:
                continue
            r = rl[k]
            ri, rj = int(r / 110.95 / DLAT) + 1, int(r / (111.32 * cos[k]) / DLON) + 1
            win = E2[max(i[k] - ri, 0):i[k] + ri + 1, max(j[k] - rj, 0):j[k] + rj + 1]
            yy = (np.arange(win.shape[0]) + max(i[k] - ri, 0) - i[k]) * DLAT * 110.95
            xx = (np.arange(win.shape[1]) + max(j[k] - rj, 0) - j[k]) * DLON * 111.32 * cos[k]
            inside = win[(yy[:, None] ** 2 + xx[None, :] ** 2) <= r * r]
            emax = np.nanmax(inside) if np.isfinite(inside).any() else np.nan
            if not emax <= ELEV_MAX:
                continue
            nm = names[int(muni[k])]
            out.append(dict(lat=round(float(plat[k]), 4), lon=round(float(plon[k]), 4), pref=nm[1], city=nm[2] + nm[3],
                            r_land_1km=round(float(rl[k]), 2), r_land_250m=round(float(rl2[k]), 2),
                            elev_centre=round(float(elev[k]), 1), elev_max_in_circle=round(float(emax), 1)))
            d_all = np.hypot((plat[order] - plat[k]) * 110.95, (plon[order] - plon[k]) * 111.32 * cos[k])
            alive &= d_all > r + 2
            if len(out) >= n:
                break
        return out

    res = {'elev_max_m': ELEV_MAX,
           'japan': lowland(np.ones(len(idx), bool), 15),
           'kanto': lowland((pref >= 8) & (pref <= 14), 10),
           'tokyo': lowland(pref == 13, 3), 'osaka': lowland(pref == 27, 3), 'aichi': lowland(pref == 23, 3)}
    (HERE / 'out/lowland.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, v in res.items():
        if k == 'elev_max_m':
            continue
        print('==', k)
        for d in v[:8]:
            print(d)

    # farthest point from people over every small-area polygon (islets included)
    con = duckdb.connect()
    con.execute('load spatial')
    pts = con.execute(f"""select PREF_NAME, CITY_NAME, coalesce(S_NAME,''), JINKO,
        ST_Y(ST_PointOnSurface(ST_GeomFromWKB(geometry))), ST_X(ST_PointOnSurface(ST_GeomFromWKB(geometry)))
        from '{P}estat-boundary-2020/data/parquet/r2ka*.parquet' where HCODE='8101'""").fetchall()
    codes = np.array([int(r[0]) for r in con.execute(
        f"select KEY_CODE from '{P}estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()])
    c = codes
    mlat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120 + 1 / 240
    mlon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80 + 1 / 160

    def xyz(la, lo):
        la, lo = np.radians(la), np.radians(lo)
        return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=1)
    tree = cKDTree(xyz(mlat, mlon))
    qa = np.array([r[4] for r in pts])
    qo = np.array([r[5] for r in pts])
    d, nn = tree.query(xyz(qa, qo), k=1)
    km = 2 * 6371 * np.arcsin(d / 2) - 0.5  # minus about half a cell
    order = np.argsort(-km)
    far = []
    seen = set()
    for k in order[:60]:
        key = (pts[k][1], pts[k][2], round(qa[k], 1), round(qo[k], 1))
        if key in seen:
            continue
        seen.add(key)
        far.append(dict(pref=pts[k][0], city=pts[k][1], area=pts[k][2], lat=round(float(qa[k]), 4),
                        lon=round(float(qo[k]), 4), km_to_people=round(float(km[k]), 1),
                        nearest_mesh=int(codes[nn[k]])))
    (HERE / 'out/farthest_islets.json').write_text(json.dumps(far, ensure_ascii=False, indent=1))
    print('== farthest (islets included)')
    for f in far[:20]:
        print(f)


if __name__ == '__main__':
    main()
