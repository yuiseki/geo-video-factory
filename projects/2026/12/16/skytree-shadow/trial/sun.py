"""太陽の方位と高度 (NOAA Solar Calculator の式) と、塔の影の先の位置。

データ: なし (式だけ)。東京スカイツリーの位置は 35.710063 N, 139.810700 E (公式の所在地 墨田区押上一丁目1-2 付近の塔の中心)。
方法: NOAA の General Solar Position Calculations (Spencer ではなく NOAA の Excel 版と同じ Meeus 簡略式) で
  1 分ごとに太陽の方位 (北から時計回り) と真高度を出し、見かけの高度には NOAA の大気差の近似を足す。
  日の出と日の入りは「真高度 = -0.833 度」(半径 16' と大気差 34') で判定する (国立天文台と同じ定義)。
使い方: python -I sun.py  (標準出力に冬至・夏至・春分の日の出、南中、日の入り、南中高度を出す)
  ほかのスクリプトからは import して sun_series(date, lat, lon) を使う。
"""
from __future__ import annotations

import math
import datetime as dt
import numpy as np

SKYTREE = (35.710063, 139.810700)
JST = dt.timezone(dt.timedelta(hours=9))


def sun_series(date: dt.date, lat: float, lon: float, step_min: float = 1.0):
    """JST のその日 0:00 から 24:00 まで step_min 分ごとに (時刻[分], 方位[度], 真高度[度], 見かけ高度[度])。"""
    mins = np.arange(0, 24 * 60 + 1e-9, step_min)
    t0 = dt.datetime(date.year, date.month, date.day, tzinfo=JST)
    jd0 = (t0 - dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds() / 86400 + 2451545.0
    jd = jd0 + mins / 1440
    T = (jd - 2451545.0) / 36525
    L0 = (280.46646 + T * (36000.76983 + T * 0.0003032)) % 360
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    Mr = np.radians(M)
    C = np.sin(Mr) * (1.914602 - T * (0.004817 + 0.000014 * T)) + np.sin(2 * Mr) * (0.019993 - 0.000101 * T) + np.sin(3 * Mr) * 0.000289
    true_long = L0 + C
    omega = 125.04 - 1934.136 * T
    app_long = true_long - 0.00569 - 0.00478 * np.sin(np.radians(omega))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * np.cos(np.radians(omega))
    decl = np.degrees(np.arcsin(np.sin(np.radians(eps)) * np.sin(np.radians(app_long))))
    y = np.tan(np.radians(eps / 2)) ** 2
    L0r = np.radians(L0)
    eqt = 4 * np.degrees(y * np.sin(2 * L0r) - 2 * e * np.sin(Mr) + 4 * e * y * np.sin(Mr) * np.cos(2 * L0r)
                         - 0.5 * y * y * np.sin(4 * L0r) - 1.25 * e * e * np.sin(2 * Mr))
    tst = (mins + eqt + 4 * lon - 60 * 9) % 1440
    ha = tst / 4 - 180
    latr, dr, har = math.radians(lat), np.radians(decl), np.radians(ha)
    cosz = np.sin(latr) * np.sin(dr) + np.cos(latr) * np.cos(dr) * np.cos(har)
    zen = np.degrees(np.arccos(np.clip(cosz, -1, 1)))
    alt = 90 - zen
    az = (np.degrees(np.arctan2(np.sin(har), np.cos(har) * math.sin(latr) - np.tan(dr) * math.cos(latr))) + 180) % 360
    # NOAA の大気差の近似 (度)
    te = np.tan(np.radians(np.maximum(alt, -0.575)))
    refr = np.where(alt > 85, 0,
           np.where(alt > 5, 58.1 / te - 0.07 / te**3 + 0.000086 / te**5,
           np.where(alt > -0.575, 1735 + alt * (-518.2 + alt * (103.4 + alt * (-12.79 + alt * 0.711))), -20.774 / te))) / 3600
    return mins, az, alt, alt + refr


def events(date, lat=SKYTREE[0], lon=SKYTREE[1]):
    m, az, alt, app = sun_series(date, lat, lon, step_min=1 / 60)
    up = alt > -0.833  # 真高度で判定 (-0.833 に大気差 34' が含まれる)
    rise = m[np.argmax(up)]
    sett = m[len(up) - 1 - np.argmax(up[::-1])]
    k = np.argmax(alt)
    return dict(rise=rise, transit=m[k], set=sett, max_alt=alt[k], max_app=app[k], rise_az=az[np.argmax(up)], set_az=az[len(up) - 1 - np.argmax(up[::-1])])


def hm(x):
    s = int(round(x * 60))
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


if __name__ == '__main__':
    for name, d in [('冬至', dt.date(2026, 12, 22)), ('夏至', dt.date(2026, 6, 21)), ('春分', dt.date(2026, 3, 20)), ('公開日', dt.date(2026, 12, 21))]:
        ev = events(d)
        print(name, d, '日の出', hm(ev['rise']), f"方位{ev['rise_az']:.1f}", '南中', hm(ev['transit']),
              f"真高度{ev['max_alt']:.2f} 見かけ{ev['max_app']:.2f}", '日の入り', hm(ev['set']), f"方位{ev['set_az']:.1f}")
