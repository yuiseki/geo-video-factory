"""Compare our own sunrise times with the National Astronomical Observatory of Japan (NAO), 2027-01-01 and a few other days.

NAO values: Ephemeris Computation Office "koyomix" (https://eco.mtk.nao.ac.jp/cgi-bin/koyomi/koyomix.cgi), asked on 2026-12-22 by
latitude, longitude and height. NAO prints whole minutes; ours agrees when it rounds to the same minute.

Two models:
  old: refraction 34' + semi-diameter 16', dip 0.0293 deg * sqrt(h)   (first_sunrise.py of the Exploration)
  nao: refraction 35'8" + semi-diameter 16.27' (early January), dip 2.12' * sqrt(h)
The dip 2.12' * sqrt(h) is the coefficient that reproduces NAO's times at 100, 377, 1000, 2000 and 3776 m.
Usage: python3 check_nao.py
"""
from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path
import sys
import types
import numpy as np

sys.modules.setdefault('duckdb', types.ModuleType('duckdb'))
spec = importlib.util.spec_from_file_location('fs', Path(__file__).with_name('first_sunrise.py'))
fs = importlib.util.module_from_spec(spec); spec.loader.exec_module(fs)

NAO = [  # place, lat, lon, height m, date, UTC offset h, NAO sunrise
    ('犬吠埼', 35.7076, 140.8689, 0, (2027, 1, 1), 9, '6:46'), ('富士山頂', 35.3606, 138.7274, 3776, (2027, 1, 1), 9, '6:42'),
    ('富士山 0 m', 35.3606, 138.7274, 0, (2027, 1, 1), 9, '6:54'), ('富士山 100 m', 35.3606, 138.7274, 100, (2027, 1, 1), 9, '6:52'),
    ('富士山 1000 m', 35.3606, 138.7274, 1000, (2027, 1, 1), 9, '6:48'), ('富士山 2000 m', 35.3606, 138.7274, 2000, (2027, 1, 1), 9, '6:45'),
    ('南鳥島', 24.2867, 153.9806, 0, (2027, 1, 1), 9, '5:27'), ('納沙布岬', 43.3853, 145.8167, 0, (2027, 1, 1), 9, '6:49'),
    ('新宿', 35.6895, 139.6917, 0, (2027, 1, 1), 9, '6:51'), ('東京 (NAO の地点)', 35.6581, 139.7414, 0, (2027, 1, 1), 9, '6:50'),
    ('那覇', 26.2124, 127.6809, 0, (2027, 1, 1), 9, '7:17'), ('与那国島', 24.4494, 122.9340, 0, (2027, 1, 1), 9, '7:32'),
    ('父島', 27.0946, 142.1918, 0, (2027, 1, 1), 9, '6:20'), ('青ヶ島', 32.4666, 139.7639, 0, (2027, 1, 1), 9, '6:42'),
    ('八丈島', 33.1097, 139.7886, 0, (2027, 1, 1), 9, '6:44'), ('清澄山 377 m', 35.1625, 140.1522, 377, (2027, 1, 1), 9, '6:44'),
    ('札幌', 43.0642, 141.3469, 0, (2027, 1, 1), 9, '7:06'), ('京都', 35.0214, 135.7556, 0, (2027, 1, 1), 9, '7:05'),
    ('東京 冬至', 35.6581, 139.7414, 0, (2026, 12, 22), 9, '6:47'), ('納沙布岬 夏至', 43.3853, 145.8167, 0, (2027, 6, 21), 9, '3:36'),
    ('犬吠埼 夏至', 35.7076, 140.8689, 0, (2027, 6, 21), 9, '4:21'),
]


def sunrise(lat, lon, h=0, date=(2027, 1, 1), off=9, model='nao', alt=None):
    """Seconds-resolved local sunrise in minutes after midnight. alt: override the centre altitude in degrees."""
    if alt is None:
        doy = datetime(*date).timetuple().tm_yday
        sd = 16.0 + 0.27 * np.cos(np.radians(360 / 365.25 * (doy - 3)))
        alt = -(34 + 16) / 60 - 0.0293 * np.sqrt(h) if model == 'old' else -(35 + 8 / 60 + sd + 2.12 * np.sqrt(h)) / 60
    jd0 = (datetime(*date, tzinfo=timezone.utc) - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400 + 2451545.0
    t = np.full(np.shape(lat), 360.0 - off * 60)
    for _ in range(4):
        decl, eqt = fs.sun(jd0 + t / 1440)
        la, de = np.radians(lat), np.radians(decl)
        ha = np.degrees(np.arccos((np.sin(np.radians(alt)) - np.sin(la) * np.sin(de)) / (np.cos(la) * np.cos(de))))
        t = 720 - 4 * (lon + ha) - eqt
        t = t + 1440 * np.round((360.0 - off * 60 - t) / 1440)
    return t + off * 60


def hms(m):
    s = int(round(float(m) * 60)); return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'


if __name__ == '__main__':
    n = {'old': 0, 'nao': 0}
    for name, la, lo, h, date, off, want in NAO:
        out = []
        for m in ('old', 'nao'):
            v = sunrise(la, lo, h, date, off, m); r = int(np.floor(float(v) + 0.5)); ok = f'{r // 60}:{r % 60:02d}' == want
            n[m] += ok; out.append(f'{m} {hms(v)} {"ok" if ok else "NG"}')
        print(f'{name}  NAO {want}  ' + '  '.join(out))
    print('agree (rounded to the minute): old %d, nao %d of %d' % (n['old'], n['nao'], len(NAO)))
    T = (35.6581, 139.7414)
    print('東京: 中心・屈折なし', hms(sunrise(*T, alt=0.0)), ' 上辺・屈折なし', hms(sunrise(*T, alt=-16.27 / 60)), ' 上辺・屈折あり', hms(sunrise(*T)))
    print('スカイツリー 0/350/450 m', [hms(sunrise(35.7101, 139.8107, h)) for h in (0, 350, 450)])
    print('富士山の緯度経度で犬吠埼と並ぶ高さ', min(h for h in range(0, 3776, 10) if sunrise(35.3606, 138.7274, h) <= sunrise(35.7076, 140.8689)))
    print('ピット島 (UTC+13:45)', hms(sunrise(-44.267, -176.15, 0, off=13.75)), ' キャロライン島 (UTC+14)', hms(sunrise(-10.0, -150.2, 0, off=14)),
          ' クリスマス島 (UTC+14)', hms(sunrise(1.7, -157.2, 0, off=14)))
