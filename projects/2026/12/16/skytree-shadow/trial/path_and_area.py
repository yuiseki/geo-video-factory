"""冬至のスカイツリーの影の先の道筋、通る市区町村と駅、影が通る範囲の建物と人口、1 か所が影に入る時間。

データ:
  - 太陽は sun.py、地形と光線は shadow.py (dem_png z12、地球の丸み、屈折係数 0.13)。
  - 駅: 駅データ.jp station.2026-07-31.parquet (e_status=0 の現役駅)。
  - 市区町村: jp-admin-2026-09 municipalities.parquet。
  - 建物: REPO/tmp/.cache/tokyo-flat-or-tall/floor/*.csv (PLATEAU 23 区の建物の代表点と高さ。23 区の外は含まない)。
  - 人口: 国勢調査 2020 の 250 m メッシュ T001142 (JGD2011)。秘匿 '*' は 0 とする。
方法:
  - 影の先の道筋: 2 秒ごとに、塔の先 (634 m) の影の先を求める (3 km より遠い時は地形と丸みの光線で、近い時は平らな地面)。
  - 駅: 道筋から 150 m 以内の駅 (同じ駅グループは 1 つ)。通る時刻も出す。
  - 影が 1 回でも通る範囲: 方位 b ごとに、その方位へ影が伸びた時刻の影の長さ r(b) で囲まれる領域 (極座標の面積 = 1/2 ∫ r^2 db)。
    幾何学の影 (先端 634 m) と、太陽の円盤を 50% 以上隠す「暗く見える影」(塔の幅の仮定つき) の 2 通り。
  - 1 か所が影に入る時間: 塔を高さごとに幅 w(h) の帯とみなし、20 秒ごとに太陽の円盤を隠す割合を格子 (10 m) で計算。
  - 比べる物: 正午の墨田区の PLATEAU の建物の影の面積の合計 (長さ h / tan(alt)、幅 sqrt(屋根面積)、重なりは数えたまま)。
使い方: uv run --no-project --with numpy,pillow,duckdb,shapely python -I path_and_area.py
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shadow import LAT0, LON0, OUT, REPO, SUN_HALF, dem, dest, trace, width_at, width_seen, blocked_fraction  # noqa: E402
from sun import sun_series  # noqa: E402

KX = 111320 * math.cos(math.radians(LAT0))
KY = 110950.0


def xy(lat, lon):
    return (np.asarray(lon) - LON0) * KX, (np.asarray(lat) - LAT0) * KY


def tip_path(day, H=634, step_s=2):
    base_z = float(dem(np.array([LAT0]), np.array([LON0]))[0])
    m, az, alt, app = sun_series(day, LAT0, LON0, step_min=step_s / 60)
    sel = app > 0.2
    m, az, app = m[sel], az[sel], app[sel]
    out = []
    for mm, a, ap in zip(m, az, app):
        b = (a + 180) % 360
        L = H / math.tan(math.radians(ap))
        if L > 3000:
            d, pt = trace(H, base_z, ap, b)
            if math.isnan(d):
                continue
            L = d
        la, lo = dest(LAT0, LON0, b, L)
        out.append((mm, b, ap, L, float(la), float(lo)))
    return np.array(out)


def frac_strip(c, a, r):
    """半径 r の円盤のうち、中心から c 離れた幅 2a の帯 [c-a, c+a] が隠す割合。"""
    def seg(u):  # 円の -r..u の部分の面積 / 円の面積
        u = np.clip(u / r, -1, 1)
        return (np.arcsin(u) + u * np.sqrt(1 - u * u)) / math.pi + 0.5
    return seg(c + a) - seg(c - a)


def main():
    import duckdb
    from shapely.geometry import Polygon, Point, LineString
    con = duckdb.connect()
    con.execute('install spatial; load spatial;')
    res = {}
    day = dt.date(2026, 12, 22)
    P = tip_path(day)
    np.save(OUT / 'tip_path_winter.npy', P)
    mm, bb, ap, L, la, lo = P.T
    # 速さ
    x, y = xy(la, lo)
    sp = np.hypot(np.diff(x), np.diff(y)) / 2.0  # m/s (2 秒刻み)
    res['tip_speed_noon_kmh'] = float(sp[np.argmin(L[:-1])] * 3.6)
    for a in (10, 5, 2, 1):
        i = np.argmin(np.abs(ap[:len(ap) // 2] - a))
        res[f'tip_speed_morning_{a}deg_kmh'] = float(sp[i] * 3.6)
        res[f'tip_len_morning_{a}deg_m'] = float(L[i])
        res[f'tip_time_morning_{a}deg'] = float(mm[i])
    res['tip_first'] = P[0].tolist()
    res['tip_last'] = P[-1].tolist()
    # 市区町村
    muni = con.execute("""select pref, city, coalesce(ward,''), ST_AsWKB(geometry) from read_parquet('/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet')
        where bbox.xmin < 141.2 and bbox.xmax > 138.2 and bbox.ymin < 36.6 and bbox.ymax > 35.4 and (ward is not null or city is not null)""").fetchall()
    from shapely import wkb
    polys = [(p, c, w, wkb.loads(bytes(g))) for p, c, w, g in muni]
    seq = []
    for row in P[::5]:
        pt = Point(row[5], row[4])
        name = next((f'{p}{c}{w}' for p, c, w, g in polys if g.contains(pt)), '(海・湖など)')
        if not seq or seq[-1][0] != name:
            seq.append([name, float(row[0]), float(row[3])])
    res['municipalities_sequence'] = seq
    # 駅
    st = con.execute("""select station_g_cd, any_value(station_name), avg(lon), avg(lat) from read_parquet('/sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet')
        where e_status = 0 and lon between 138.2 and 141.2 and lat between 35.4 and 36.6 group by station_g_cd""").fetchall()
    sx, sy = xy(np.array([s[3] for s in st]), np.array([s[2] for s in st]))
    hits = []
    for k in range(len(P) - 1):
        x0, y0, x1, y1 = x[k], y[k], x[k + 1], y[k + 1]
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((sx - x0) * dx + (sy - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
        dd = np.hypot(sx - (x0 + t * dx), sy - (y0 + t * dy))
        for j in np.nonzero(dd < 150)[0]:
            hits.append((st[j][1], float(mm[k]), float(dd[j]), float(L[k])))
    best = {}
    for n, t, d, l in hits:
        if n not in best or d < best[n][1]:
            best[n] = (t, d, l)
    res['stations'] = sorted([[n, t, d, l] for n, (t, d, l) in best.items()], key=lambda r: r[1])
    # 影が 1 回でも通る範囲 (幾何学、634 m の先)
    poly_geo = Polygon([(LON0, LAT0)] + list(zip(lo, la)) + [(LON0, LAT0)]).buffer(0)
    # 暗く見える影 (50%) の先
    vis = []
    for row in P[::5]:
        a = math.radians(row[2])
        hs = np.arange(1, 635, 1.0)
        D = hs / math.tan(a)
        f = blocked_fraction(width_seen(hs, hs / math.sin(a), row[2]), hs / math.sin(a))
        ok = np.nonzero(f >= 0.5)[0]
        Dv = float(D[ok.max()]) if len(ok) else 0.0
        Dv = min(Dv, row[3])
        vla, vlo = dest(LAT0, LON0, row[1], Dv)
        vis.append((float(vlo), float(vla)))
    poly_vis = Polygon([(LON0, LAT0)] + vis + [(LON0, LAT0)]).buffer(0)

    def area_km2(poly):
        xx, yy = xy(np.array(poly.exterior.coords)[:, 1], np.array(poly.exterior.coords)[:, 0])
        return float(Polygon(zip(xx, yy)).area / 1e6)
    res['swept_area_geo_km2'] = area_km2(poly_geo)
    res['swept_area_vis50_km2'] = area_km2(poly_vis)
    (OUT / 'swept_geo.wkt').write_text(poly_geo.wkt)
    (OUT / 'swept_vis50.wkt').write_text(poly_vis.wkt)
    # 建物 (23 区)
    files = sorted(glob.glob(str(REPO / 'tmp/.cache/tokyo-flat-or-tall/floor/131*.csv')))
    con.execute(f"create table b as select city_code::int city_code, try_cast(height_m as double) height_m, try_cast(roof_area_m2 as double) roof_area_m2, lon::double lon, lat::double lat from read_csv({files!r}, header=true, all_varchar=true, union_by_name=true)")
    for nm, poly in (('geo', poly_geo), ('vis50', poly_vis)):
        r = con.execute(f"select count(*), count(distinct city_code) from b where ST_Contains(ST_GeomFromText('{poly.wkt}'), ST_Point(lon, lat))").fetchall()[0]
        res[f'buildings_23ku_{nm}'] = r[0]
        res[f'buildings_23ku_{nm}_by_ward'] = con.execute(f"select city_code, count(*) from b where ST_Contains(ST_GeomFromText('{poly.wkt}'), ST_Point(lon, lat)) group by 1 order by 2 desc").fetchall()
    # 人口 (250 m メッシュ)
    mesh = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001142.parquet'
    rows = con.execute(f"select KEY_CODE, T001142001 from read_parquet('{mesh}') where prefecture in ('08','11','12','13')").fetchall()
    cl, clat, clon, pop = [], [], [], []
    for kc, v in rows:
        c = int(kc[:8]); a1 = int(kc[8]); a2 = int(kc[9])
        p, u, q, r_, s, t = c // 1000000, c // 10000 % 100, c // 1000 % 10, c // 100 % 10, c // 10 % 10, c % 10
        lat = p / 1.5 + q / 12 + s / 120
        lon = u + 100 + r_ / 8 + t / 80
        lat += (1 / 240 if a1 in (3, 4) else 0) + (1 / 480 if a2 in (3, 4) else 0) + 1 / 960
        lon += (1 / 160 if a1 in (2, 4) else 0) + (1 / 320 if a2 in (2, 4) else 0) + 1 / 640
        clat.append(lat); clon.append(lon); pop.append(int(v) if v and v != '*' else 0)
    clat, clon, pop = np.array(clat), np.array(clon), np.array(pop)
    from shapely import contains_xy
    for nm, poly in (('geo', poly_geo), ('vis50', poly_vis)):
        inside = contains_xy(poly, clon, clat)
        res[f'pop_{nm}'] = int(pop[inside].sum())
    # 1 か所が影に入る時間 (8 時から 16 時、日影規制の測り方に寄せて真太陽時ではなく JST で近似)
    g = np.arange(-1500, 1500.1, 10.0)
    GX, GY = np.meshgrid(g, g)
    m2, az2, alt2, app2 = sun_series(day, LAT0, LON0, step_min=1 / 3)
    sel = (app2 > 0.2)
    shade50 = np.zeros_like(GX)
    shade_any = np.zeros_like(GX)
    for mm2, a, ap in zip(m2[sel], az2[sel], app2[sel]):
        b = math.radians((a + 180) % 360)
        ux, uy = math.sin(b), math.cos(b)
        along = GX * ux + GY * uy
        cross = np.abs(GX * uy - GY * ux)
        h = along * math.tan(math.radians(ap))
        ok = (along > 0) & (h <= 634)
        s = np.where(ok, along / math.cos(math.radians(ap)), 1.0)
        r = s * math.tan(SUN_HALF)
        f = np.where(ok, frac_strip(cross, width_seen(np.clip(h, 0, 634), s, ap) / 2, r), 0)
        day_ok = 480 <= mm2 <= 960
        if day_ok:
            shade50 += (f >= 0.5) * 20 / 60
            shade_any += (f >= 0.05) * 20 / 60
    dist = np.hypot(GX, GY)
    np.save(OUT / 'shade50_minutes_grid.npy', shade50)
    res['shade_grid'] = {}
    for R0 in (100, 300, 500, 1000, 1500):
        ring = (dist > R0 - 10) & (dist <= R0 + 10)
        res['shade_grid'][R0] = {'max_min_50pct': float(shade50[ring].max()), 'max_min_5pct': float(shade_any[ring].max())}
    for thr in (10, 30, 60, 120):
        res[f'area_shaded50_over_{thr}min_km2_8to16'] = float(((shade50 >= thr) & (dist > 40)).sum() * 100 / 1e6)
    # 墨田区の建物の正午の影 (概算)
    noon_alt = float(app2.max())
    r = con.execute(f"select count(*), sum(height_m * sqrt(roof_area_m2)) from b where city_code = 13107 and height_m > 0").fetchall()[0]
    res['sumida_buildings'] = r[0]
    res['sumida_noon_shadow_km2_sum'] = float(r[1] / math.tan(math.radians(noon_alt)) / 1e6)
    hs = np.arange(0, 634, 1.0)
    res['skytree_noon_shadow_km2'] = float(width_at(hs).sum() / math.tan(math.radians(noon_alt)) / 1e6)
    (OUT / 'path_and_area.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


if __name__ == '__main__':
    main()
