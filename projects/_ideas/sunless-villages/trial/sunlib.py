"""冬至の日照を地形の地平線から計算する道具 (s03 以降が使う)。

- solar_position: NOAA の太陽位置の式 (NOAA Global Monitoring Laboratory, Solar Calculation Details) で、
  時刻 (UTC の Julian day) と緯度経度から太陽の方位 (北から時計回り、度) と真高度 (度) を出す。精度は 1 分程度。
- refraction: 大気差 (Saemundsson の式、真高度から見かけの高度への足し分、度)。
- load_mosaic: 共有キャッシュの地理院 dem_png (ズーム 12 既定) を bbox で貼り合わせる。キャッシュに無いタイルや海は 0 m。
- horizon_profile: 点ごとに、方位 AZ0..AZ1 (1 度刻み) の地平線の仰角 (度) を、DEM を光線に沿って読んで出す。
  観測点の高さは地面 + EYE m、地球の丸みと大気差は drop = d^2 / (2R) * (1 - 0.13)。
- sunshine_minutes: 1 日の 1 分ごとの太陽の見かけの高度と、その方位の地平線を比べ、太陽の中心が地平線より上にある分数を数える。
"""
import math
from pathlib import Path
import numpy as np
from numba import njit, prange

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
GSI = REPO / 'tmp/.cache/gsi'
AZ0, AZ1 = 90, 270
EYE = 1.5
MAXD = 25000.0
DISTS = np.concatenate([np.arange(20, 500, 20.0), 500 * 1.03 ** np.arange(0, 200)])
DISTS = DISTS[DISTS <= MAXD].astype(np.float64)


def julian_day(year, month, day, hour_utc=0.0):
    if month <= 2:
        year -= 1; month += 12
    a = year // 100; b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5 + hour_utc / 24.0


@njit(cache=True)
def solar_position(jd, lat, lon):
    """jd: Julian day (UTC), lat/lon in degrees -> (azimuth deg from north clockwise, true altitude deg)."""
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * mr) * (0.019993 - 0.000101 * t) + math.sin(3 * mr) * 0.000289
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    app_long = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(app_long)))
    y = math.tan(math.radians(eps) / 2) ** 2
    l0r = math.radians(l0)
    eqt = 4 * math.degrees(y * math.sin(2 * l0r) - 2 * e * math.sin(mr) + 4 * e * y * math.sin(mr) * math.cos(2 * l0r)
                           - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * mr))
    frac = (jd + 0.5) % 1.0  # fraction of UTC day
    tst = (frac * 1440.0 + eqt + 4 * lon) % 1440.0
    ha = tst / 4.0 - 180.0
    if ha < -180: ha += 360.0
    latr = math.radians(lat); har = math.radians(ha)
    cz = math.sin(latr) * math.sin(decl) + math.cos(latr) * math.cos(decl) * math.cos(har)
    cz = min(1.0, max(-1.0, cz))
    zen = math.acos(cz)
    alt = 90.0 - math.degrees(zen)
    az = math.degrees(math.atan2(math.sin(har), math.cos(har) * math.sin(latr) - math.tan(decl) * math.cos(latr))) + 180.0
    return az % 360.0, alt


@njit(cache=True)
def refraction(h):
    """Saemundsson: refraction (deg) to add to the true altitude h (deg)."""
    if h < -2.0:
        return 0.0
    return 1.02 / math.tan(math.radians(h + 10.3 / (h + 5.11))) / 60.0


def load_mosaic(bbox, zoom=12, layer='dem_png'):
    """bbox = (w, s, e, n). Returns (grid float32, x0, y0, zoom), grid in metres, 0 where no tile."""
    from PIL import Image
    import io
    n = 2 ** zoom
    def tx(lon): return int((lon + 180) / 360 * n)
    def ty(lat): return int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    x0, x1 = tx(bbox[0]), tx(bbox[2]); y0, y1 = ty(bbox[3]), ty(bbox[1])
    grid = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), dtype=np.float32)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = GSI / layer / str(zoom) / str(x) / f'{y}.png'
            if not p.exists() or p.stat().st_size == 0:
                continue
            rgb = np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert('RGB'), dtype=np.int64)
            raw = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
            raw = (raw + 2 ** 23) % 2 ** 24 - 2 ** 23
            h = raw.astype(np.float32) * 0.01
            h[raw == -(2 ** 23)] = 0.0
            grid[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
    return grid, x0, y0, zoom


@njit(cache=True)
def _sample(grid, x0, y0, n, lon, lat):
    fx = (lon + 180.0) / 360.0 * n
    fy = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    px = (fx - x0) * 256.0 - 0.5
    py = (fy - y0) * 256.0 - 0.5
    ix = int(math.floor(px)); iy = int(math.floor(py))
    if ix < 0 or iy < 0 or ix >= grid.shape[1] - 1 or iy >= grid.shape[0] - 1:
        return 0.0
    tx = px - ix; ty = py - iy
    top = grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx
    bot = grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx
    return top * (1 - ty) + bot * ty


@njit(parallel=True, cache=True)
def horizon_profile(grid, x0, y0, zoom, lats, lons, dists, az0, az1, eye):
    """Returns (ground heights [N], horizon angles [N, az1-az0+1] in degrees)."""
    n = 2.0 ** zoom
    naz = az1 - az0 + 1
    out = np.empty((lats.shape[0], naz), dtype=np.float32)
    ground = np.empty(lats.shape[0], dtype=np.float32)
    k = 0.87 / (2 * 6371000.0)
    for i in prange(lats.shape[0]):
        lat = lats[i]; lon = lons[i]
        h0 = _sample(grid, x0, y0, n, lon, lat)
        ground[i] = h0
        h0 += eye
        mlat = 111320.0; mlon = 111320.0 * math.cos(math.radians(lat))
        for a in range(naz):
            az = math.radians(az0 + a)
            sa = math.sin(az); ca = math.cos(az)
            best = -0.2  # tan of about -11 degrees as the floor
            for j in range(dists.shape[0]):
                d = dists[j]
                h = _sample(grid, x0, y0, n, lon + d * sa / mlon, lat + d * ca / mlat)
                tn = (h - h0 - d * d * k) / d
                if tn > best:
                    best = tn
            out[i, a] = math.degrees(math.atan(best))
    return ground, out


@njit(parallel=True, cache=True)
def sunshine_minutes(lats, lons, hor, az0, jd0, minutes):
    """jd0: Julian day of the first minute (UTC). Counts minutes with the sun centre's apparent altitude above
    the terrain horizon and above the mathematical horizon. Also returns minutes above alt>-0.833 ignoring terrain."""
    m = lats.shape[0]
    sun = np.zeros(m, dtype=np.int32)
    day = np.zeros(m, dtype=np.int32)
    naz = hor.shape[1]
    for i in prange(m):
        s = 0; dd = 0
        for t in range(minutes):
            az, alt = solar_position(jd0 + t / 1440.0, lats[i], lons[i])
            if alt < -1.5:
                continue
            app = alt + refraction(alt)
            if alt > -0.8333:
                dd += 1
            fa = az - az0
            if fa < 0 or fa > naz - 1:
                continue
            ia = int(fa); ta = fa - ia
            if ia >= naz - 1:
                ia = naz - 2; ta = 1.0
            hz = hor[i, ia] * (1 - ta) + hor[i, ia + 1] * ta
            if app > hz:
                s += 1
        sun[i] = s; day[i] = dd
    return sun, day
