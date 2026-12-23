"""都道府県ごとに高い所を通る道の候補を選び、細かい標高で測り直す (手順は 01_scan.py の冒頭)。

- 候補: 都道府県と区分 (自家用車可の舗装、自家用車可の未舗装や林道、バスだけ、そのほか) ごとに、粗い高さの上位から選ぶ。
- 測り方: 道を 10 m おきに点にして、国土地理院の標高タイル DEM5A (z15、無ければ z14 の DEM10B) を双一次補間で読む。
  崖ぎわの道は、標高の画素と道の線が少しずれるだけで高さが跳ねるので、前後 50 m (11 点) の中央値にしてから最大を取る。
- トンネルと橋: 標高タイルは地面の高さなので、トンネルは山の上、橋は谷の底の高さになる。どちらの区間も最大の計算から外す。
出力: tmp/.cache/highest-drivable-road/refined.parquet
"""
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / 'tmp/.cache/highest-drivable-road'
GSI = REPO / 'tmp/.cache/gsi'
R = 6378137.0
W = 2 * np.pi * R
fetched = 0
mem = {}


def tile(layer, z, x, y):
    global fetched
    key = (layer, x, y)
    if key in mem:
        return mem[key]
    p = GSI / layer / str(z) / str(x) / f'{y}.png'
    if not p.exists():
        for a in range(4):
            try:
                req = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png',
                                             headers={'User-Agent': 'geo-video-factory/1.0'})
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    data = b''
                    break
                time.sleep(2 * (a + 1))
            except Exception:
                time.sleep(2 * (a + 1))
        else:
            raise RuntimeError(f'failed {layer}/{z}/{x}/{y}')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        fetched += 1
        time.sleep(0.05)
    if p.stat().st_size == 0:
        g = None
    else:
        a = np.asarray(Image.open(p).convert('RGB')).astype('int64')
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        g = np.where(v == 2 ** 23, np.nan, np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01).astype('float32')
    if len(mem) > 1500:
        mem.clear()
    mem[key] = g
    return g


def sample(xy, layer, z):
    n = 2 ** z * 256
    px = (xy[:, 0] / W + 0.5) * n - 0.5
    py = (0.5 - xy[:, 1] / W) * n - 0.5
    x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = px - x0, py - y0
    out = np.zeros(len(xy))
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        X, Y = x0 + dx, y0 + dy
        v = np.full(len(xy), np.nan)
        T = np.column_stack([X // 256, Y // 256])
        for t in np.unique(T, axis=0):
            m = (T == t).all(1)
            g = tile(layer, z, int(t[0]), int(t[1]))
            if g is not None:
                v[m] = g[Y[m] % 256, X[m] % 256]
        out += w * v
    return out


def heights(geom):
    """10 m おきの点と、前後 50 m の中央値にした高さ、DEM5A が使えた割合。"""
    lat = 2 * np.arctan(np.exp(geom.centroid.y / R)) - np.pi / 2
    step = 10 / np.cos(lat)
    d = np.r_[np.arange(0, geom.length, step), geom.length]
    xy = shapely.get_coordinates(shapely.line_interpolate_point(geom, d))
    h = sample(xy, 'dem5a_png', 15)
    share = float(np.isfinite(h).mean())
    miss = ~np.isfinite(h)
    if miss.any():
        h[miss] = sample(xy[miss], 'dem_png', 14)
    pad = np.pad(h, 5, mode='edge')
    med = np.nanmedian(np.lib.stride_tricks.sliding_window_view(pad, 11), axis=1)
    return xy, med, h, share


def main():
    con = duckdb.connect()
    con.execute("set memory_limit='1500MB'; set threads=2")
    con.execute(f"""create table c as
      with a as (select *, case
          when akind='public' and connected and skind in ('paved','assumed_paved') then 'car_paved'
          when akind='public' and connected and skind='unknown_minor' then 'car_unknown'
          when akind='public' and connected then 'car_rough'
          when akind='bus' then 'bus' when akind='restricted' then 'restricted' else 'cut_off' end grp
        from '{OUT}/ways_z10.parquet' where pref>0 and coalesce(tunnel,'no') in ('no','') ),
      b as (select *, row_number() over (partition by pref, grp order by zmax desc) rk from a),
      t as (select pref, grp, min(zmax) z20 from b where rk<=20 group by all)
      select b.* from b join t using (pref, grp) where b.zmax >= t.z20 - 90 and rk <= 250 or b.zmax > 1950""")
    print(con.execute('select grp, count(*) from c group by 1').fetchall(), flush=True)
    rows = con.execute(f"""select c.osm_id, c.highway, c.akind, c.skind, c.grp, c.name, c.ref, c.bridge, c.toll, c.connected,
          c.zmax, p.surface, p.access, p.tags, p.way
        from c join '{os.environ['OSM_PARQUET']}/planet_osm_line.parquet' p
          on p.osm_id=c.osm_id and p.highway=c.highway
        where coalesce(p.tunnel,'no')='no'""").fetchall()
    print('ways', len(rows), flush=True)
    prefs = con.execute(f"select pref_code, pref, geometry from '{os.environ['PREF_PARQUET']}'").fetchall()
    names = [p[1] for p in prefs]
    tree = shapely.STRtree([shapely.from_wkb(bytes(p[2])) for p in prefs])
    rec = []
    for i, r in enumerate(rows):
        geom = shapely.from_wkb(bytes(r[14]))
        if geom.length == 0:
            continue
        xy, med, raw, share = heights(geom)
        lon = np.degrees(xy[:, 0] / R)
        lat = np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - np.pi / 2)
        # 県境の道は、県ごとに最大を取る
        pi, qi = tree.query(shapely.points(lon, lat), predicate='within')
        pid = np.full(len(lon), -1)
        pid[pi] = qi
        for q in np.unique(pid):
            m = np.flatnonzero(pid == q)
            if q < 0 or not np.isfinite(med[m]).any():
                continue
            k = m[np.nanargmax(med[m])]
            rec.append((int(r[0]), r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], bool(r[9]), float(r[10]), r[11], r[12],
                        r[13], names[q], float(med[k]), float(np.nanmax(raw[m])), share, float(lon[k]), float(lat[k]),
                        float(geom.length * np.cos(np.radians(lat[k])))))
        if i % 3000 == 0:
            print(i, 'fetched', fetched, flush=True)
    cols = ['osm_id', 'highway', 'akind', 'skind', 'grp', 'name', 'ref', 'bridge', 'toll', 'connected', 'z10', 'surface',
            'access', 'tags', 'pref', 'h', 'h_raw', 'dem5a', 'lon', 'lat', 'len_m']
    pq.write_table(pa.table({c: [x[j] for x in rec] for j, c in enumerate(cols)}), OUT / 'refined.parquet')
    print('fetched', fetched)
    print('== done ==')


if __name__ == '__main__':
    main()
