"""太陽の出入りの時刻と方位、道の向きに太陽が並ぶ日 (skyfield と JPL の暦 DE421)。

方法:
  - 太陽の位置は skyfield 1.55 と DE421 (地球の章動と歳差、光行差を含む視位置)。
  - 「見かけの高度 h_app に太陽の中心が来る時刻」を、幾何学の高度 h_true = h_app - R(h_app) で探す。
    R は大気差 (Bennett 1982 の式、気温 10 度、気圧 1010 hPa)。地平線 0 度で約 34.5 分。
  - 国立天文台と同じ定義の日の出 (上の縁が見かけの 0 度、大気差 35'08") は horizon_true = -(35'08" + 視半径)。
  - 道に太陽が並ぶ日: 毎日の出入りの方位 A(d) を求め、道の方位との差の符号が変わる日を線形補間する。
    地平線 h_app はその方位の地平線の高さ (道の先の山とビル) を与える。
使い方: import して使う。python -I sun.py で国立天文台の値との照合を出す。
"""
from __future__ import annotations

import datetime as dt
import math
import pathlib

import numpy as np
from skyfield import almanac
from skyfield.api import Loader, wgs84

REPO = pathlib.Path(__file__).resolve().parents[4]
load = Loader(str(REPO / "tmp/.cache/street-sunrise-day/skyfield"))
ts = load.timescale()
eph = load("de421.bsp")
SUN, EARTH = eph["sun"], eph["earth"]
JST = dt.timezone(dt.timedelta(hours=9))


def refraction_deg(h_app: float, temp_c: float = 10.0, press_hpa: float = 1010.0) -> float:
    """Bennett (1982): 見かけの高度 h_app (度) での大気差 (度)。"""
    r_arcmin = 1.0 / math.tan(math.radians(h_app + 7.31 / (h_app + 4.4)))
    return r_arcmin / 60.0 * (press_hpa / 1010.0) * (283.0 / (273.0 + temp_c))


def crossings(lat, lon, d0: dt.date, d1: dt.date, h_true: float, rising: bool, elev_m: float = 0.0):
    """d0..d1 の毎日、太陽の中心が幾何学の高度 h_true を上向き (rising) か下向きに横切る時刻と方位。"""
    topo = wgs84.latlon(lat, lon, elevation_m=elev_m)
    obs = EARTH + topo
    t0 = ts.from_datetime(dt.datetime(d0.year, d0.month, d0.day, tzinfo=JST))
    t1 = ts.from_datetime(dt.datetime(d1.year, d1.month, d1.day, tzinfo=JST))
    f = almanac.find_risings if rising else almanac.find_settings
    t, y = f(obs, SUN, t0, t1, horizon_degrees=h_true)
    alt, az, _ = obs.at(t).observe(SUN).apparent().altaz()
    out = []
    for ti, ok, a in zip(t, y, az.degrees):
        if ok:
            out.append((ti.astimezone(JST), float(a)))
    return out


def align_dates(lat, lon, street_az: float, h_app: float, rising: bool, year: int = 2027, limb: str = "center"):
    """太陽が道の方位 street_az に、見かけの地平線 h_app で出る (沈む) 日。2 回ある。
    limb: center (中心が地平線、半分の太陽) / lower (下の縁が地平線、まるい太陽が地平線に乗る)。"""
    sd = 16.1 / 60
    hc = h_app + (sd if limb == "lower" else 0.0)
    h_true = hc - refraction_deg(hc)
    ev = crossings(lat, lon, dt.date(year, 1, 1), dt.date(year + 1, 1, 1), h_true, rising)
    res = []
    for (ta, aa), (tb, ab) in zip(ev[:-1], ev[1:]):
        da, db = aa - street_az, ab - street_az
        if da == 0 or da * db < 0:
            fr = da / (da - db) if da != db else 0.0
            tt = ta + (tb - ta) * fr  # 日付の小数 (時刻の部分に意味は無い)
            best_t, best_off = (ta, aa - street_az) if fr < 0.5 else (tb, ab - street_az)
            res.append(dict(time=tt, base=ta.date(), day=best_t.date(), event=best_t, off_deg=best_off, day_rate=ab - aa, frac=fr))
    return res


if __name__ == "__main__":
    # 国立天文台の暦計算室 (riseset.cgi、標高 0 m、上の縁、大気差 35'08") の値と照合する
    naoj = [
        ("広島 34.39N 132.46E", 34.39, 132.46, dt.date(2027, 2, 13), "日の出 6:58 105°52′ (105.8686) / 日の入り 17:51 254°19′ (254.3177)"),
        ("札幌 43.06N 141.35E", 43.06, 141.35, dt.date(2027, 3, 2), "日の出 6:10 99°22′ (99.3749) / 日の入り 17:24 260°52′ (260.8706)"),
    ]
    for name, la, lo, d, ref in naoj:
        sd = 16.15 / 60
        h = -(35 + 8 / 60) / 60 - sd
        r = crossings(la, lo, d, d + dt.timedelta(days=1), h, True)[0]
        s = crossings(la, lo, d, d + dt.timedelta(days=1), h, False)[0]
        print(name, d, f"計算 日の出 {r[0]:%H:%M:%S} {r[1]:.4f} / 日の入り {s[0]:%H:%M:%S} {s[1]:.4f}")
        print("   国立天文台", ref)
