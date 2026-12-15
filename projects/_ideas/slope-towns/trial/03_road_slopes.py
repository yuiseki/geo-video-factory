"""Grade of every road piece in the sampled cells, from GSI DEM5A (5 m, airborne laser).

Data
- roads_N<N>.parquet from 02_extract_roads.py (OSM ways clipped to each 500 m cell, EPSG:3857)
- 国土地理院 標高タイル dem5a_png z15 (5 m); where a pixel has no DEM5A, dem_png z14 (DEM10B).
  Tiles are cached in REPO/tmp/.cache/gsi/<layer>/<z>/<x>/<y>.png (shared cache, empty file = no tile).

Method
- Each way piece is cut into consecutive pieces of STEP metres (true length, Mercator scale removed);
  a tail shorter than STEP/2 is merged into the previous piece. Grade = |z(end) - z(start)| / length.
- Pieces on bridge / tunnel / covered ways, or with layer other than 0, are dropped (the DEM is the ground).
- Per cell, lengths are summed for car roads (CAR) and for steps, by grade threshold.

Use
  # list and download the tiles (THREADS threads, each pausing PAUSE s after a download)
  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 03_road_slopes.py fetch [N]
  # compute (no network)
  systemd-run ... uv run ... python -I 03_road_slopes.py slopes [N] [STEP]
Output: REPO/tmp/.cache/slope-towns/cellstats_N<N>_s<STEP>.parquet, incline_check_N<N>_s<STEP>.parquet
"""
import math
import sys
import time
from pathlib import Path

import duckdb
import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_dem_grid import GSI_DEM_URL, _decode_dem_png_nan  # noqa: E402
from plateau_pp.gsi_footprints import _cached, default_fetch  # noqa: E402

MODE = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
STEP = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
CACHE = REPO / 'tmp/.cache/slope-towns'
GSI = REPO / 'tmp/.cache/gsi'
PAUSE = 0.05
THREADS = 6  # like one browser; each thread pauses PAUSE s after a download
R = 6378137.0
CAR = {'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified',
       'residential', 'living_street', 'service'}
THRESH = [3, 5, 8, 10, 12, 15, 20]

con = duckdb.connect()
cells = con.execute(f"select distinct code, lat, lon from '{CACHE}/draws_N{N}.parquet' order by code").fetchall()


def tile_xy(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def cell_tiles(lat, lon, z):
    x0, y1 = tile_xy(lon - 1 / 320 - 0.0005, lat - 1 / 480 - 0.0005, z)
    x1, y0 = tile_xy(lon + 1 / 320 + 0.0005, lat + 1 / 480 + 0.0005, z)
    return [(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)]


def get(layer, z, x, y):
    path = GSI / f'{layer}/{z}/{x}/{y}.png'
    if path.exists():
        return _cached(GSI, f'{layer}/{z}/{x}/{y}.png', '', default_fetch)
    data = _cached(GSI, f'{layer}/{z}/{x}/{y}.png', GSI_DEM_URL.format(layer=layer, z=z, x=x, y=y), default_fetch)
    time.sleep(PAUSE)
    return data


if MODE == 'fetch':
    want = sorted({t for _, lat, lon in cells for t in cell_tiles(lat, lon, 15)})
    print('z15 tiles', len(want), 'cached', sum((GSI / f'dem5a_png/15/{x}/{y}.png').exists() for x, y in want), flush=True)
    from concurrent.futures import ThreadPoolExecutor

    def one(t):
        x, y = t
        h = _decode_dem_png_nan(get('dem5a_png', 15, x, y))
        if np.isnan(h).mean() > 0.001:  # DEM5A missing somewhere: also take DEM10B z14 parent
            get('dem_png', 14, x // 2, y // 2)

    t0 = time.time()
    with ThreadPoolExecutor(THREADS) as ex:
        for i, _ in enumerate(ex.map(one, want)):
            if i % 500 == 0:
                print(i, len(want), round(time.time() - t0), flush=True)
    print('== done ==', flush=True)
    sys.exit()

# ---------------- slopes ----------------
from shapely import wkb as swkb  # noqa: E402


class Mosaic:
    def __init__(self, lat, lon):
        self.layers = []
        for layer, z in (('dem5a_png', 15), ('dem_png', 14)):
            tiles = cell_tiles(lat, lon, z)
            x0 = min(t[0] for t in tiles); y0 = min(t[1] for t in tiles)
            w = (max(t[0] for t in tiles) - x0 + 1) * 256; h = (max(t[1] for t in tiles) - y0 + 1) * 256
            grid = np.full((h, w), np.nan, dtype=np.float32)
            for x, y in tiles:
                p = GSI / f'{layer}/{z}/{x}/{y}.png'
                if not p.exists():
                    continue  # only fetched when DEM5A had gaps
                grid[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = _decode_dem_png_nan(p.read_bytes() or None)
            self.layers.append((z, x0, y0, grid))

    def __call__(self, lon, lat):
        out = np.full(lon.shape, np.nan)
        src = np.zeros(lon.shape, dtype=np.int8)
        for li, (z, x0, y0, grid) in enumerate(self.layers):
            n = 2 ** z
            px = ((lon + 180) / 360 * n - x0) * 256 - 0.5
            py = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - y0) * 256 - 0.5
            ix = np.clip(np.floor(px).astype(np.int64), 0, grid.shape[1] - 2)
            iy = np.clip(np.floor(py).astype(np.int64), 0, grid.shape[0] - 2)
            tx = np.clip(px - ix, 0, 1); ty = np.clip(py - iy, 0, 1)
            v = (grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty) + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty
            fill = np.isnan(out) & ~np.isnan(v)
            out[fill] = v[fill]; src[fill] = li + 1
        return out, src


def pieces(coords):
    """coords (k,2) in 3857 -> start/end lon,lat arrays and true lengths of STEP-metre pieces."""
    xy = np.asarray(coords, dtype=float)[:, :2]
    lat = np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - np.pi / 2)
    scale = np.cos(np.radians(lat.mean()))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))] * scale
    total = d[-1]
    if total < STEP / 2:
        return None
    k = max(1, int(round(total / STEP)))
    s = np.linspace(0, total, k + 1)
    x = np.interp(s, d, xy[:, 0]); y = np.interp(s, d, xy[:, 1])
    lon = np.degrees(x / R); la = np.degrees(2 * np.arctan(np.exp(y / R)) - np.pi / 2)
    return lon, la, np.diff(s)


def lines_of(g):
    if g.is_empty:
        return []
    if g.geom_type == 'LineString':
        return [g]
    if hasattr(g, 'geoms'):
        return [h for gg in g.geoms for h in lines_of(gg)]
    return []


roads = con.execute(f"""
select code, osm_id, highway, coalesce(bridge,'') b, coalesce(tunnel,'') t, coalesce(covered,'') c, coalesce(layer,'0') l,
  coalesce(service,'') sv, coalesce(name,'') nm, coalesce(incline,'') inc, wkb
from '{CACHE}/roads_N{N}.parquet' order by code
""").fetchall()
by = {}
for r in roads:
    by.setdefault(r[0], []).append(r)

stats = []
checks = []
t0 = time.time()
for ci, (code, lat, lon) in enumerate(cells):
    m = Mosaic(lat, lon)
    acc = {'car': np.zeros(len(THRESH) + 1), 'steps': 0.0, 'foot': np.zeros(len(THRESH) + 1), 'dropped': 0.0, 'dem5': 0.0, 'nodem': 0.0}
    for _, osm_id, hw, b, t, c, l, sv, nm, inc, w in by.get(code, []):
        offground = (b not in ('', 'no')) or (t not in ('', 'no')) or (c not in ('', 'no')) or (l not in ('0', ''))
        for line in lines_of(swkb.loads(bytes(w))):
            p = pieces(line.coords)
            if p is None:
                continue
            plon, plat, ln = p
            if offground:
                acc['dropped'] += ln.sum(); continue
            if hw == 'steps':
                acc['steps'] += ln.sum(); continue
            if hw == 'service' and sv in ('parking_aisle', 'driveway', 'drive-through'):
                continue
            z, src = m(plon, plat)
            g = np.abs(np.diff(z)) / ln * 100
            ok = ~np.isnan(g)
            acc['nodem'] += ln[~ok].sum()
            acc['dem5'] += ln[ok & (src[1:] == 1) & (src[:-1] == 1)].sum()
            key = 'car' if hw in CAR else ('foot' if hw in ('footway', 'path', 'pedestrian', 'track') else None)
            if key:
                acc[key][0] += ln[ok].sum()
                for ti, th in enumerate(THRESH):
                    acc[key][ti + 1] += ln[ok & (g >= th)].sum()
            if inc or (nm and ('坂' in nm or '峠' in nm)):
                for gi, li in zip(g, ln):
                    checks.append((code, osm_id, hw, nm, inc, float(li), float(gi) if not np.isnan(gi) else None))
    row = [code, acc['car'][0]] + list(acc['car'][1:]) + [acc['foot'][0]] + list(acc['foot'][1:]) + [acc['steps'], acc['dropped'], acc['dem5'], acc['nodem']]
    stats.append(row)
    if ci % 500 == 0:
        print(ci, len(cells), round(time.time() - t0), flush=True)

cols = ['code', 'car_len'] + [f'car_ge{t}' for t in THRESH] + ['foot_len'] + [f'foot_ge{t}' for t in THRESH] + ['steps_len', 'dropped_len', 'dem5_len', 'nodem_len']
con.execute('create table s (' + ', '.join(f'{c} {"varchar" if c == "code" else "double"}' for c in cols) + ')')
con.executemany(f'insert into s values ({",".join("?" * len(cols))})', stats)
tag = f'N{N}_s{int(STEP)}'
con.execute(f"copy s to '{CACHE}/cellstats_{tag}.parquet'")
con.execute('create table ck (code varchar, osm_id bigint, highway varchar, name varchar, incline varchar, len double, grade double)')
con.executemany('insert into ck values (?,?,?,?,?,?,?)', checks)
con.execute(f"copy ck to '{CACHE}/incline_check_{tag}.parquet'")
print('== done ==', len(stats), len(checks))
