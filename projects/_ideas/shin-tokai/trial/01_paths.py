"""東海道新幹線の「なぜ、その道すじになった？」のショートの線を取り出し、長さと離れ方を測る。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-tokai/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-st-*.json
"""

import importlib.util
import json
import math
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST, CENTRAL = J.P, J.EAST, J.CENTRAL

# 品川から多摩川までの貨物線だった線路 (品鶴線) は、国土数値情報では東海道線の名前で、西大井、武蔵小杉、新川崎の駅がある
JOBS = {
    "st-numazu-new": ("東海道新幹線", CENTRAL, ["三島", "新富士"]),
    "st-numazu-old": ("東海道線", CENTRAL, ["三島", "沼津", "片浜", "原", "東田子の浦", "吉原", "富士"]),
    "st-hamana-new": ("東海道新幹線", CENTRAL, ["浜松", "豊橋"]),
    "st-hamana-old": ("東海道線", CENTRAL, ["浜松", "高塚", "舞阪", "弁天島", "新居町", "鷲津", "新所原", "二川", "豊橋"]),
    "st-shina-new": ("東海道新幹線", CENTRAL, ["品川", "新横浜"]),
    "st-shina-old": ("東海道線", EAST, ["品川", "西大井", "武蔵小杉", "新川崎"]),
}


def flat(p, lat):
    """経度と緯度を、その緯度のあたりで km の平面にする。"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0] * 111.32 * math.cos(math.radians(lat)), p[..., 1] * 110.95], -1)


def dense(p, step=0.02):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.arange(0, s[-1], step)
    return np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)


def apart(p, q):
    """線 p の 20 m ごとの点から、線 q までのいちばん近い距離 (km)。"""
    lat = float(np.mean(np.asarray(p)[:, 1]))
    a, b = dense(flat(p, lat)), dense(flat(q, lat), 0.01)
    return np.array([np.hypot(*(b - v).T).min() for v in a])


def main():
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    got = {}
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        got[name] = p, at
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations=at))

    new, old = got["st-numazu-new"][0], got["st-numazu-old"][0]
    d = apart(new, old)
    print(f"三島〜新富士: 新幹線から東海道線まで、いちばん離れる所で {d.max():.2f} km (三島から {d.argmax() * 0.02:.1f} km)")

    new, old = got["st-hamana-new"][0], got["st-hamana-old"][0]
    lake = [v for v in new if 137.565 < v[0] < 137.625]  # 新居町から舞阪までの、湖を渡る所
    d = apart(lake, old)
    print(f"舞阪〜新居町: 新幹線から東海道線まで {d.min() * 1000:.0f}〜{d.max() * 1000:.0f} m、中央値 {np.median(d) * 1000:.0f} m、50 m 以内の割合 {100 * (d <= 0.05).mean():.0f}%")

    # 品川から多摩川の岸 (東京都と神奈川県の境のあたり) まで
    new, old = got["st-shina-new"][0], got["st-shina-old"][0]
    river = min(range(len(new)), key=lambda i: abs(new[i][0] - 139.6700) + (new[i][1] < 35.57))
    part = new[: river + 1]
    d = apart(part, old)
    print(f"品川〜多摩川: 端 {part[-1]}、線路 {J.length(part):.1f} km、直線 {P.km(part[0], part[-1]):.1f} km")
    for m in (20, 50, 100):
        print(f"  貨物線だった線路から {m} m 以内の割合 {100 * (d <= m / 1000).mean():.0f}%")
    far = np.where(d > 0.05)[0] * 0.02
    print("  50 m より離れるのは、品川から", (far.min(), far.max()) if len(far) else "無い", f"km、最大 {d.max() * 1000:.0f} m")


if __name__ == "__main__":
    main()
