"""Where in Japan does the first sunrise of 2027 come first?

Sunrise on 2027-01-01 (JST) from the NOAA solar position formulas, for
- every inhabited 1 km square of the 2020 census, taken at sea level (people's homes; the dip from a few tens of
  metres is under a minute),
- every OSM peak with an ele tag (natural=peak), at its height.
The sun is up when its centre is 0.833 degrees (refraction 34' + semi-diameter 16') plus the dip of the horizon
below the geometric horizon; dip = 0.0293 * sqrt(height in m) degrees (with the usual refraction allowance).
Hills to the east that hide the sea horizon are not modelled.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python first_sunrise.py <T001100.parquet> <osm parquet dir> <municipalities.parquet> [out.json]
"""
import json
import sys
from datetime import datetime, timedelta, timezone

import duckdb
import numpy as np

JST = timezone(timedelta(hours=9))


def sun(jd):
    """Declination (deg) and equation of time (minutes) at Julian day jd (NOAA)."""
    t = (jd - 2451545.0) / 36525
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = np.radians(m)
    c = np.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + np.sin(2 * mr) * (0.019993 - 0.000101 * t) + np.sin(3 * mr) * 0.000289
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    lam = true_long - 0.00569 - 0.00478 * np.sin(np.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * np.cos(np.radians(omega))
    decl = np.degrees(np.arcsin(np.sin(np.radians(eps)) * np.sin(np.radians(lam))))
    y = np.tan(np.radians(eps / 2)) ** 2
    l0r = np.radians(l0)
    eqt = 4 * np.degrees(y * np.sin(2 * l0r) - 2 * e * np.sin(mr) + 4 * e * y * np.sin(mr) * np.cos(2 * l0r)
                         - 0.5 * y * y * np.sin(4 * l0r) - 1.25 * e * e * np.sin(2 * mr))
    return decl, eqt


def sunrise_utc_minutes(lat, lon, h, date=(2027, 1, 1)):
    """Minutes after 00:00 UTC of date, iterated twice for the sun's motion."""
    jd0 = (datetime(*date, tzinfo=timezone.utc) - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400 + 2451545.0
    zen = 90.833 + 0.0293 * np.sqrt(np.maximum(h, 0))
    t = np.full(np.shape(lat), 21 * 60.0)  # first guess: 06:00 JST of the date is 21:00 UTC the day before
    t = t - 24 * 60
    for _ in range(3):
        decl, eqt = sun(jd0 + t / 1440)
        la, de = np.radians(lat), np.radians(decl)
        ha = np.degrees(np.arccos((np.cos(np.radians(zen)) - np.sin(la) * np.sin(de)) / (np.cos(la) * np.cos(de))))
        t = 720 - 4 * (lon + ha) - eqt
    return t


def jst(minutes):
    return (datetime(2027, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=float(minutes))).astimezone(JST).strftime('%H:%M:%S')


def main(census, osm, munis, out=None):
    con = duckdb.connect(); con.execute('INSTALL spatial; LOAD spatial;')
    rows = con.execute(f"SELECT CAST(KEY_CODE AS BIGINT), CAST(T001100001 AS BIGINT) FROM read_parquet('{census}')").fetchall()
    code = np.array([r[0] for r in rows]); pop = np.array([r[1] for r in rows], dtype=float)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    t = sunrise_utc_minutes(lat, lon, np.zeros_like(lat))
    peaks = con.execute(f"""
      SELECT name, TRY_CAST(ele AS DOUBLE) AS h,
             ST_Y(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)),
             ST_X(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true))
      FROM read_parquet('{osm}/planet_osm_point.parquet') WHERE "natural" = 'peak' AND TRY_CAST(ele AS DOUBLE) > 0""").fetchall()
    pn = [p[0] for p in peaks]; ph = np.array([p[1] for p in peaks]); plat = np.array([p[2] for p in peaks]); plon = np.array([p[3] for p in peaks])
    tp = sunrise_utc_minutes(plat, plon, ph)

    def place(a, b):
        h = con.execute(f"SELECT pref || city || coalesce(ward, '') FROM read_parquet('{munis}') WHERE ST_Contains(geometry, ST_Point(?, ?))", [b, a]).fetchall()
        return h[0][0] if h else '(市町村の外)'

    res = {'checks': {}, 'homes_earliest': [], 'homes_earliest_main_islands': [], 'peaks_earliest': [], 'population_by_minute': {}}
    for name, (a, b, h) in {'東京 (国立天文台の暦では 6:51)': (35.6895, 139.6917, 0), '犬吠埼': (35.7076, 140.8689, 0),
                             '富士山頂 (剣ヶ峰)': (35.3606, 138.7274, 3776), '南鳥島': (24.2867, 153.9806, 0),
                             '納沙布岬': (43.3853, 145.8167, 0), '那覇': (26.2124, 127.6809, 0)}.items():
        res['checks'][name] = jst(sunrise_utc_minutes(np.array([a]), np.array([b]), np.array([h]))[0])
    for i in np.argsort(t)[:10]:
        res['homes_earliest'].append({'place': place(lat[i], lon[i]), 'people': int(pop[i]), 'sunrise': jst(t[i])})
    def main_islands(a, b):  # leave out Ogasawara, Daito, Minamitorishima, the Nansei islands and the Izu islands
        return (b < 146) & (a > 30.9) & ~((a < 34.8) & (b > 139.0))
    main_isl = main_islands(lat, lon)
    sel = np.where(main_isl)[0]
    for i in sel[np.argsort(t[sel])][:10]:
        res['homes_earliest_main_islands'].append({'place': place(lat[i], lon[i]), 'lat': round(lat[i], 3), 'lon': round(lon[i], 3), 'people': int(pop[i]), 'sunrise': jst(t[i])})
    psel = np.where(main_islands(plat, plon))[0]
    res['peaks_earliest_main_islands'] = []
    for i in psel[np.argsort(tp[psel])][:12]:
        res['peaks_earliest_main_islands'].append({'name': pn[i], 'ele_m': ph[i], 'lat': round(plat[i], 4), 'lon': round(plon[i], 4), 'sunrise': jst(tp[i])})
    res['latest_home'] = [{'place': place(lat[i], lon[i]), 'people': int(pop[i]), 'sunrise': jst(t[i])} for i in np.argsort(-t)[:3]]
    for i in np.argsort(tp)[:12]:
        res['peaks_earliest'].append({'name': pn[i], 'ele_m': ph[i], 'lat': round(plat[i], 4), 'lon': round(plon[i], 4), 'sunrise': jst(tp[i])})
    order = np.argsort(t)
    cum = np.cumsum(pop[order]) / pop.sum()
    for q in (0.01, 0.1, 0.5, 0.9, 0.99):
        res['population_by_minute'][str(q)] = jst(t[order][np.searchsorted(cum, q)])
    text = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(text + '\n')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:5])
