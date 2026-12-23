"""全国の道 (OSM) を粗い標高で調べ、車が入れる道の網につながるかどうかを判定する。

再現の手順 (リポジトリの根で。PBF から作った osm2pgsql 形式の parquet と、都道府県界の parquet の場所を環境変数で渡す):
  export OSM_PARQUET=<osm-japan-src-2026-08/data/parquet>  PREF_PARQUET=<jp-admin-2026-09/data/prefectures.parquet>
  RUN="systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- uv run --no-project --managed-python -p 3.12 \
       --with duckdb --with numpy --with pillow --with shapely --with scipy --with pyarrow --with rasterio --with matplotlib python -I"
  $RUN 01_scan.py scan   全国の道を z10 の標高 (約 125 m) で調べる
  $RUN 01_scan.py net    道の網のつながりを調べる (メモリを空けるため別の処理にする)
  $RUN 02_refine.py    候補だけを z15 の DEM5A (無ければ z14 の DEM10B) で測り直す
  $RUN 03_rank.py      順位、県ごとの差、気圧と気温を出す
  $RUN 04_maps.py      地図と図
先に ../../watershed-japan/trial/fetch_dem.py 10 で z10 の標高タイルをそろえる。

判定:
- 車が通れるか: motorcar > motor_vehicle > vehicle > access の順に、書いてある値を採る。
  public (自家用車可)、bus (自家用車は不可で、バスやタクシーは可)、restricted (そのほか)
- 自家用車可の道だけの網で、国道か主要地方道 (trunk、primary) とつながる道を connected=True とする。
  通行禁止と書かれた門 (barrier のある点) では網を切る。
出力: tmp/.cache/highest-drivable-road/ways_z10.parquet
"""
import gc
import json
import math
import os
import sys
from pathlib import Path

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / 'tmp/.cache/highest-drivable-road'
R = 6378137.0
Z = 10
TS = 2 * math.pi * R / 2 ** Z
PX = TS / 256
CLASSES = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'motorway_link', 'trunk_link', 'primary_link',
           'secondary_link', 'tertiary_link', 'unclassified', 'residential', 'living_street', 'service', 'road',
           'track', 'busway']
PAVED = {'asphalt', 'paved', 'concrete', 'paving_stones', 'concrete:plates', 'concrete:lanes', 'chipseal', 'sett'}
OK = {'yes', 'permissive', 'designated', 'destination', 'public', 'customers', 'toll', 'official'}


def access_kind(access, motorcar, tags):
    t = json.loads(tags) if tags else {}
    for k, v in (('motorcar', motorcar), ('motor_vehicle', t.get('motor_vehicle')), ('vehicle', t.get('vehicle')),
                 ('access', access)):
        if v:
            if v in OK:
                return 'public'
            if any(t.get(b) in ('yes', 'designated', 'permissive') for b in ('psv', 'bus', 'tourist_bus', 'taxi')):
                return 'bus'
            return 'restricted'
    return 'public'


def surface_kind(surface, highway):
    if surface:
        return 'paved' if surface in PAVED else 'unpaved'
    if highway in ('track',):
        return 'unknown_track'
    if highway in ('unclassified', 'residential', 'living_street', 'service', 'road'):
        return 'unknown_minor'
    return 'assumed_paved'


def dem_grid():
    d = REPO / f'tmp/.cache/gsi/dem_png/{Z}'
    tiles = [(int(p.parent.name), int(p.stem)) for p in d.glob('*/*.png') if p.stat().st_size > 0]
    x0, y0 = min(t[0] for t in tiles), min(t[1] for t in tiles)
    x1, y1 = max(t[0] for t in tiles), max(t[1] for t in tiles)
    g = np.memmap(OUT / 'dem_z10.dat', 'float32', 'w+', shape=((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256))
    g[:] = -9999
    for x, y in tiles:
        a = np.asarray(Image.open(d / f'{x}/{y}.png').convert('RGB')).astype('int64')
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        h = np.where(v == 2 ** 23, -9999, np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01)
        g[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
    return g, x0 * TS - math.pi * R, math.pi * R - y0 * TS


def scan():
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("set memory_limit='1200MB'; set threads=2; set preserve_insertion_order=true")
    g, ox, oy = dem_grid()
    H, W = g.shape
    prefs = con.execute(f"select pref_code, geometry from '{os.environ['PREF_PARQUET']}' order by 1").fetchall()
    shapes = []
    for code, wkb in prefs:
        geo = shapely.transform(shapely.from_wkb(bytes(wkb)), lambda c: np.column_stack(
            [R * np.radians(c[:, 0]), R * np.arctanh(np.sin(np.radians(c[:, 1])))]))
        shapes.append((geo, int(str(code)[:2])))
    pr = np.memmap(OUT / 'pref_z10.dat', 'uint8', 'w+', shape=(H, W))
    peak = {c: -9999.0 for _, c in shapes}
    for a in range(0, H, 2048):  # 帯ごとに塗る
        h = min(2048, H - a)
        pr[a:a + h] = rasterize(shapes, out_shape=(h, W), transform=from_origin(ox, oy - a * PX, PX, PX), fill=0,
                                dtype='uint8', all_touched=True)
        band, ga = np.asarray(pr[a:a + h]), np.asarray(g[a:a + h])
        inside = band > 0
        for c in np.unique(band[inside]):
            peak[int(c)] = max(peak[int(c)], float(ga[band == c].max()))
    (OUT / 'peak_z10.json').write_text(json.dumps(peak))
    print('prefs', len(peak), flush=True)

    src = f"{os.environ['OSM_PARQUET']}/planet_osm_line.parquet"
    cl = ','.join(f"'{c}'" for c in CLASSES)
    cur = con.execute(f"""select osm_id, highway, access, motorcar, surface, name, ref, bridge, tunnel, toll, tags, way
                          from '{src}' where highway in ({cl})""")
    cols = {k: [] for k in ('osm_id', 'highway', 'akind', 'skind', 'name', 'ref', 'bridge', 'tunnel', 'toll', 'zmax', 'zmin',
                            'x', 'y', 'pref')}
    fk, fw = open(OUT / 'keys.i64', 'wb'), open(OUT / 'wid.i32', 'wb')
    n = 0
    while True:
        b = cur.fetchmany(100000)
        if not b:
            break
        geo = shapely.from_wkb([bytes(r[11]) for r in b])
        c, idx = shapely.get_coordinates(geo, return_index=True)
        ix = np.clip(((c[:, 0] - ox) / PX).astype(int), 0, W - 1)
        iy = np.clip(((oy - c[:, 1]) / PX).astype(int), 0, H - 1)
        h = g[iy, ix]
        starts = np.flatnonzero(np.r_[True, idx[1:] != idx[:-1]])
        zmax = np.maximum.reduceat(h, starts)
        zmin = np.minimum.reduceat(h, starts)
        order = np.lexsort((-h, idx))
        top = order[starts]
        ak = [access_kind(r[2], r[3], r[10]) for r in b]
        for k, v in (('osm_id', [int(r[0]) for r in b]), ('highway', [r[1] for r in b]), ('akind', ak),
                     ('skind', [surface_kind(r[4], r[1]) for r in b]), ('name', [r[5] for r in b]), ('ref', [r[6] for r in b]),
                     ('bridge', [r[7] for r in b]), ('tunnel', [r[8] for r in b]), ('toll', [r[9] for r in b])):
            cols[k].append(pa.array(v))
        for k, v in (('zmax', zmax), ('zmin', zmin), ('x', c[top, 0]), ('y', c[top, 1]), ('pref', pr[iy[top], ix[top]])):
            cols[k].append(pa.array(v))
        use = np.array([a == 'public' for a in ak])[idx]
        q = np.round(c[use] * 10).astype('int64')
        ((q[:, 0] << 32) | (q[:, 1] & 0xffffffff)).tofile(fk)
        (idx[use] + n).astype('int32').tofile(fw)
        n += len(b)
    fk.close()
    fw.close()
    pq.write_table(pa.table({k: pa.chunked_array([x.cast(pa.string()) for x in v]) if isinstance(v[0][0].as_py(), str) or
                             len({x.type for x in v}) > 1 or v[0].type == pa.null() else pa.chunked_array(v)
                             for k, v in cols.items()}), OUT / 'ways_raw.parquet')
    print('ways', n, flush=True)


def net():
    con = duckdb.connect()
    con.execute("set memory_limit='1200MB'; set threads=2")
    rows = con.execute(f"""select way, access, tags from '{os.environ['OSM_PARQUET']}/planet_osm_point.parquet'
        where barrier is not null""").fetchall()
    con.close()
    bad = []
    for way, acc, tags in rows:
        if access_kind(acc, None, tags) != 'public':
            p = shapely.from_wkb(bytes(way))
            bad.append((int(round(p.x * 10)) << 32) | (int(round(p.y * 10)) & 0xffffffff))
    bad = np.unique(np.array(bad, 'int64'))
    print('barrier points', len(rows), 'closed', len(bad), flush=True)
    del rows
    # 2 回以上出てくる頂点 (道と道のつなぎ目) だけを残して、網を小さくする。閉じた門の点は除く
    k = np.fromfile(OUT / 'keys.i64', 'int64')
    k.sort()
    shared = np.unique(k[1:][k[1:] == k[:-1]])
    del k
    shared = shared[~np.isin(shared, bad)]
    nv = len(shared)
    keys = np.memmap(OUT / 'keys.i64', 'int64', 'r')
    wids = np.memmap(OUT / 'wid.i32', 'int32', 'r')
    V, E = [], []
    for a in range(0, len(keys), 5_000_000):
        kk = np.asarray(keys[a:a + 5_000_000])
        pos = np.minimum(np.searchsorted(shared, kk), nv - 1)
        hit = shared[pos] == kk
        V.append(pos[hit].astype('int32'))
        E.append(np.asarray(wids[a:a + 5_000_000])[hit])
    del shared
    vid, wid = np.concatenate(V), np.concatenate(E)
    del V, E
    t = pq.read_table(OUT / 'ways_raw.parquet', columns=['highway', 'akind'])
    n = len(t)
    public = np.array([a == 'public' for a in t['akind'].to_pylist()])
    root = np.array([h in ('trunk', 'primary') for h in t['highway'].to_pylist()]) & public
    del t
    gc.collect()
    print('shared vertices', nv, 'links', len(vid), flush=True)
    m = coo_matrix((np.ones(len(vid), 'int8'), (wid, vid + n)), shape=(n + nv, n + nv)).tocsr()
    del wid, vid
    gc.collect()
    lab = connected_components(m, directed=False)[1][:n]
    del m
    cnt = np.bincount(lab[root], minlength=lab.max() + 1)
    # 主要な道が 1 本だけの切れ端は根としない。離島の小さな網を残すため、3 本以上とする
    conn = (cnt[lab] >= 3) & public
    pq.write_table(pq.read_table(OUT / 'ways_raw.parquet').append_column('connected', pa.array(conn)), OUT / 'ways_z10.parquet')
    print('connected', int(conn.sum()), 'public', int(public.sum()))
    print('== done ==')


if __name__ == '__main__':
    {'scan': scan, 'net': net}[sys.argv[1]]()
