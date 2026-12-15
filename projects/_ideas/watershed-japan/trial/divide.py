"""The central divide (中央分水界) from the drainage rasters: its lowest passes, highest point, stations on it,
and places whose rain makes a long trip although the other sea is only a few km away.

Data:   watershed.py の出力。駅は駅データ.jp (station.2026-07-31.parquet、e_status は見ない)。
Method: 側 A = 日本海 + 東シナ海、側 B = 太平洋 + 瀬戸内海 + オホーツク海。上下左右に隣り合う陸の画素の
        側が違う所を分水界の辺とし、辺の高さ = 2 画素の標高の大きい方 (= 峠の高さ)。
        近くの重複を除くため、低い順に 20 km 以内の既出を飛ばして並べる。
        「海が近いのに遠くへ」は、各陸画素から反対側の海岸までの距離 (ユークリッド距離変換) と、
        自分の出口 (海岸の画素) までの直線距離を比べる。
Output: trial/out/divide.json と標準出力
Usage:  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with scipy --with matplotlib python -I divide.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lookup import load_all, region_of  # noqa: E402
from basins import hav  # noqa: E402

STATIONS = '/sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet'
SIDE_LUT = np.array([0, 2, 1, 2, 1, 2], np.uint8)  # sea code -> 1 = A (日本海側), 2 = B (太平洋側)


def distinct(rows, key, sep_km=20, n=15):
    rows = sorted(rows, key=key)
    out = []
    for r in rows:
        if all(hav(r['lon'], r['lat'], o['lon'], o['lat']) > sep_km for o in out):
            out.append(r)
        if len(out) >= n:
            break
    return out


def main():
    regions = load_all()
    edges = []
    far = []
    station_rows = []
    import duckdb
    st = duckdb.connect().execute(f"select station_name, line_cd, pref_cd, lon, lat from '{STATIONS}'").fetchall()
    st_lon = np.array([s[3] for s in st])
    st_lat = np.array([s[4] for s in st])
    st_reg = region_of(st_lon, st_lat)
    for name, reg in regions.items():
        side = SIDE_LUT[reg.sea]
        dem = reg.dem
        h, w = side.shape
        lon_c, _ = reg.lonlat(np.zeros(w, int), np.arange(w))
        rr_all = np.arange(h)
        _, lat_r = reg.lonlat(rr_all, np.zeros(h, int))
        for axis in (0, 1):
            a = side[:-1, :] if axis == 0 else side[:, :-1]
            b = side[1:, :] if axis == 0 else side[:, 1:]
            m = (a > 0) & (b > 0) & (a != b)
            r, c = np.nonzero(m)
            da = dem[r, c]
            db = dem[r + 1, c] if axis == 0 else dem[r, c + 1]
            sa = reg.sea[r, c]
            sb = reg.sea[r + 1, c] if axis == 0 else reg.sea[r, c + 1]
            lon, lat = lon_c[c], lat_r[r]
            own = region_of(lon, lat) == name
            for i in np.nonzero(own)[0]:
                edges.append({'lon': float(lon[i]), 'lat': float(lat[i]), 'z': float(max(da[i], db[i])),
                              'seas': tuple(sorted((int(sa[i]), int(sb[i])))), 'region': name})
        # distance to the other side's coast, in km (pixel size at the row's latitude)
        px_km = 40075.016686 / (2 ** 10 * 256) * np.cos(np.radians(lat_r))
        coast_side = SIDE_LUT[reg.coast_sea]
        for s_self, s_other in ((1, 2), (2, 1)):
            seed = np.ones((h, w), bool)
            cs = coast_side == s_other
            seed[reg_coast_r(reg)[cs], reg_coast_c(reg)[cs]] = False
            dist = ndi.distance_transform_edt(seed).astype(np.float32) * px_km[:, None].astype(np.float32)
            del seed
            cand = (side == s_self) & (dist < 8.0)
            r, c = np.nonzero(cand)
            if not len(r):
                continue
            o = reg.outlet[r, c] - 1
            lon, lat = lon_c[c], lat_r[r]
            d_out = hav(lon, lat, reg.coast_lon[o], reg.coast_lat[o])
            keep = (d_out > 40) & (region_of(lon, lat) == name)
            for i in np.nonzero(keep)[0]:
                far.append({'lon': float(lon[i]), 'lat': float(lat[i]), 'to_other_coast_km': round(float(dist[r[i], c[i]]), 2),
                            'to_own_outlet_km': round(float(d_out[i]), 1), 'own_sea': int(reg.sea[r[i], c[i]]),
                            'outlet': [round(float(reg.coast_lon[o[i]]), 3), round(float(reg.coast_lat[o[i]]), 3)],
                            'z': float(dem[r[i], c[i]]), 'region': name})
            del dist
        # stations within 2 px (~250 m) of the divide
        idx = np.nonzero(st_reg == name)[0]
        r, c = reg.rc(st_lon[idx], st_lat[idx])
        ok = (r >= 2) & (r < h - 2) & (c >= 2) & (c < w - 2)
        for k, rr, cc in zip(idx[ok], r[ok], c[ok]):
            win = side[rr - 2:rr + 3, cc - 2:cc + 3]
            if (win == 1).any() and (win == 2).any():
                s = st[k]
                station_rows.append({'name': s[0], 'line_cd': s[1], 'pref_cd': s[2], 'lon': s[3], 'lat': s[4],
                                     'z': float(dem[rr, cc]), 'sea_here': int(reg.sea[rr, cc])})

    def pair_ok(e, pairs):
        return e['seas'] in pairs
    jp_pac = {(1, 2)}
    js_seto = {(2, 3)}
    res = {
        'divide_edge_count': len(edges),
        'lowest_overall': distinct(edges, key=lambda e: e['z']),
        'lowest_honshu': distinct([e for e in edges if e['region'] in ('main_w', 'main_e') and e['lat'] > 33.95], key=lambda e: e['z']),
        'lowest_hokkaido': distinct([e for e in edges if e['region'] == 'hokkaido'], key=lambda e: e['z']),
        'lowest_kyushu': distinct([e for e in edges if e['region'] == 'main_w' and e['lat'] < 33.95 and e['lon'] < 132], key=lambda e: e['z']),
        'lowest_japan_sea_vs_pacific': distinct([e for e in edges if pair_ok(e, jp_pac)], key=lambda e: e['z']),
        'lowest_japan_sea_vs_seto': distinct([e for e in edges if pair_ok(e, js_seto)], key=lambda e: e['z']),
        'highest': distinct(edges, key=lambda e: -e['z'], n=5),
        'near_other_coast_far_outlet': distinct(far, key=lambda e: -e['to_own_outlet_km'] / max(e['to_other_coast_km'], 0.5), sep_km=15, n=25),
        'stations_on_divide': station_rows,
    }
    for e in edges:
        e['seas'] = list(e['seas'])
    (HERE / 'out/divide.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=list))
    for k, v in res.items():
        if isinstance(v, list):
            print('==', k, len(v))
            for x in v[:25]:
                print('  ', x)
        else:
            print('==', k, v)


def reg_coast_r(reg):
    return np.load(Path(reg_path(reg)))['coast_r']


def reg_coast_c(reg):
    return np.load(Path(reg_path(reg)))['coast_c']


def reg_path(reg):
    from lookup import CACHE
    return CACHE / f'{reg.name}_z10.npz'


if __name__ == '__main__':
    main()
