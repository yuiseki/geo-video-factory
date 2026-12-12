"""When does the setting sun sit on Fuji's summit, seen from a point in Tokyo (diamond Fuji)?

Sun position: the NOAA solar calculator's equations (Meeus, accurate to about 0.01 deg for these years), plus
atmospheric refraction (Bennett) to get the apparent altitude. The summit's direction and apparent elevation come
from the sightline computation (work/sightline/summary.json: ellipsoidal azimuth, refraction k = 0.13).

For each day, find the moment the sun's centre descends through the summit's elevation, and report how far its
azimuth is from the summit's. The sun's radius is about 0.27 deg: within that, the summit is inside the disc.

  python3 analysis/diamond_fuji.py [--year 2026] [--az 246.819] [--el 1.681] [--lon 139.767368] [--lat 35.729886]
"""
from __future__ import annotations

import argparse
import datetime as dt
import math


def sun_position(when: dt.datetime, lat: float, lon: float) -> tuple[float, float]:
    """True (geometric) azimuth (deg from north, clockwise) and altitude (deg) of the sun's centre, `when` in UTC."""
    jd = when.timestamp() / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = (math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * mr) * (0.019993 - 0.000101 * t)
         + math.sin(3 * mr) * 0.000289)
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    app_long = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(app_long)))
    y = math.tan(math.radians(eps / 2)) ** 2
    l0r = math.radians(l0)
    eqt = 4 * math.degrees(y * math.sin(2 * l0r) - 2 * e * math.sin(mr) + 4 * e * y * math.sin(mr) * math.cos(2 * l0r)
                           - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * mr))   # minutes
    minutes = when.hour * 60 + when.minute + when.second / 60
    tst = (minutes + eqt + 4 * lon) % 1440
    ha = math.radians(tst / 4 - 180)
    latr = math.radians(lat)
    cz = math.sin(latr) * math.sin(decl) + math.cos(latr) * math.cos(decl) * math.cos(ha)
    zen = math.acos(max(-1.0, min(1.0, cz)))
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(latr) - math.tan(decl) * math.cos(latr))) + 180
    return az % 360, 90 - math.degrees(zen)


def refraction(apparent_alt: float) -> float:
    """Bennett's refraction (deg) for an apparent altitude (deg), standard air."""
    return (1 / math.tan(math.radians(apparent_alt + 7.31 / (apparent_alt + 4.4)))) / 60


def crossing(day: dt.date, lat: float, lon: float, el: float) -> tuple[dt.datetime, float] | None:
    """UTC time and azimuth when the sun's apparent centre sinks through elevation `el` in the afternoon (JST)."""
    true_el = el - refraction(el)
    start = dt.datetime(day.year, day.month, day.day, 5, 0, tzinfo=dt.timezone.utc)    # 14:00 JST
    lo, hi = start, start + dt.timedelta(hours=6)                                         # to 20:00 JST
    if sun_position(lo, lat, lon)[1] < true_el or sun_position(hi, lat, lon)[1] > true_el:
        return None
    for _ in range(40):
        mid = lo + (hi - lo) / 2
        if sun_position(mid, lat, lon)[1] > true_el:
            lo = mid
        else:
            hi = mid
    return lo, sun_position(lo, lat, lon)[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--year', type=int, default=2026)
    ap.add_argument('--az', type=float, default=246.819)
    ap.add_argument('--el', type=float, default=1.681)
    ap.add_argument('--lon', type=float, default=139.767368)
    ap.add_argument('--lat', type=float, default=35.729886)
    a = ap.parse_args()
    jst = dt.timezone(dt.timedelta(hours=9))
    d = dt.date(a.year, 1, 1)
    while d.year == a.year:
        c = crossing(d, a.lat, a.lon, a.el)
        if c and abs(c[1] - a.az) < 0.6:
            mark = 'summit inside the disc' if abs(c[1] - a.az) < 0.27 else ''
            print(f'{d} {c[0].astimezone(jst):%H:%M:%S} JST  sun az {c[1]:.3f}  off {c[1] - a.az:+.3f} deg  {mark}')
        d += dt.timedelta(days=1)


if __name__ == '__main__':
    main()
