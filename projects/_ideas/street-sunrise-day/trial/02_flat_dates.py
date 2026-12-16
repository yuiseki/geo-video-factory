"""01 で拾った道ごとに、2027 年に朝日か夕日が道の真正面に来る日を、平らな地平線 (見かけの高度 0 度) で求める。

方法:
  太陽の中心が見かけの高度 0 度 (幾何学の高度 h_t = -大気差 34.5 分) にあり、方位が道の方位 A のとき、
  太陽の赤緯 δ は  sin δ = sin φ sin h_t + cos φ cos h_t cos A  (φ は道の中点の緯度)。
  2027 年の毎日の赤緯を skyfield (DE421) で、朝 (UTC 21 時、日本の 6 時) と夕方 (UTC 9 時、日本の 18 時) に求め、
  δ がこの値を横切る日を線形補間する。1 日の赤緯の変化は 1 時間に最大 0.016 度なので、時刻を固定した誤差は
  日付にして 0.1 日未満 (推定)。本命の道は 03 で、本物の地平線と skyfield の出入りの計算で求め直す。
  朝日は道の東向きの方位 (0〜180 度)、夕日は西向きの方位 (180〜360 度) で 2 回ずつ。
使い方:
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --python-preference only-managed --with skyfield --with pandas --with pyarrow python -I 02_flat_dates.py
出力: REPO/tmp/.cache/street-sunrise-day/streets_dates.parquet、trial/out/janmar_events.csv
"""
import datetime as dt
import math
import pathlib

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sun import EARTH, SUN, ts, refraction_deg

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
C = REPO / "tmp/.cache/street-sunrise-day"
st = pd.read_parquet(C / "streets.parquet")
st = st[st.pop500_mean >= 1000].copy()

days = pd.date_range("2027-01-01", "2027-12-31", freq="D")
dec = {}
for kind, hh in (("rise", 21), ("set", 9)):
    off = -1 if kind == "rise" else 0  # 日本の朝 6 時 = 前日の UTC 21 時
    t = ts.utc(2027, 1, np.arange(1, 366) + off, hh)
    _, d, _ = EARTH.at(t).observe(SUN).apparent().radec(epoch="date")
    dec[kind] = d.degrees
h_t = -refraction_deg(0.0)


def dates_for(lat, az, kind):
    phi = math.radians(lat)
    sd = math.sin(phi) * math.sin(math.radians(h_t)) + math.cos(phi) * math.cos(math.radians(h_t)) * math.cos(math.radians(az))
    need = math.degrees(math.asin(max(-1, min(1, sd))))
    y = dec[kind] - need
    out = []
    for i in range(len(y) - 1):
        if y[i] == 0 or y[i] * y[i + 1] < 0:
            fr = y[i] / (y[i] - y[i + 1])
            out.append(days[i] + pd.Timedelta(days=fr))
    return out


rows = []
for r in st.itertuples():
    east = r.axis_deg  # 0..180 は東向きの方位
    for kind, az in (("rise", east), ("set", east + 180)):
        for d in dates_for(r.mid_lat, az, kind):
            rows.append(dict(comp=r.comp, kind=kind, az=az, date=d.strftime("%Y-%m-%d"), date_frac=d, month=d.month))
ev = pd.DataFrame(rows).merge(st, on="comp")
ev.to_parquet(C / "streets_dates.parquet")
print("streets", len(st), "events", len(ev), "streets with any event", ev.comp.nunique())
jm = ev[(ev.month <= 3) & (ev.pop500_mean >= 2000)].sort_values("length_km", ascending=False)
jm.to_csv(HERE / "out/janmar_events.csv", index=False, float_format="%.4f",
          columns=["kind", "date", "az", "length_km", "pop500_mean", "mid_lat", "mid_lon", "start_lat", "start_lon", "end_lat", "end_lon", "highway", "names"])
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 36)
print(jm.head(60)[["kind", "date", "az", "length_km", "pop500_mean", "mid_lat", "mid_lon", "names"]].to_string())
