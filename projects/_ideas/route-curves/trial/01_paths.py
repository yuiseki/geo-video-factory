"""新幹線の曲がり方と向きのショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/route-curves/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rc-*.json
"""

import importlib.util
import json
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST, WEST = J.P, J.EAST, J.WEST

JOBS = {
    "rc-tokuyama": ("山陽新幹線", WEST, ["新岩国", "徳山", "新山口"]),
    "rc-omagari-in": ("田沢湖線", EAST, ["盛岡", "田沢湖", "角館", "大曲"]),
    "rc-omagari-out": ("奥羽線", EAST, ["大曲", "神宮寺", "秋田"]),
    "rc-omagari-south": ("奥羽線", EAST, ["横手", "大曲"]),
    "rc-omiya": ("東北新幹線", EAST, ["東京", "上野", "大宮"]),
    "rc-omiya-north": ("東北新幹線", EAST, ["大宮", "小山"]),
}


def even(p, step):
    """線を step km ごとの点に置き直し、平らな km の座標にする。"""
    q = np.array(p, float)
    d = np.r_[0, np.cumsum([P.km(a, b) for a, b in zip(p, p[1:])])]
    t = np.arange(0, d[-1], step)
    lon, lat = np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])
    return t, lon, lat, np.stack([lon * 111.32 * np.cos(np.radians(lat.mean())), lat * 111.0], 1)


def turning(p, step=0.4):
    """step km ごとの向きの変わり方 (度) の合計と、その場の半径 (m)。線の点が粗いので目安。"""
    t, lon, lat, m = even(p, step)
    v = np.diff(m, axis=0)
    a = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))
    d = np.abs(np.diff(a))
    return t[1:-1], lon[1:-1], lat[1:-1], d, 1000 * step / np.radians(np.maximum(d, 1e-6))


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    paths = {}
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = paths[name] = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))

    print("徳山駅の前後 8 km の半径の目安")
    c = JOBS["rc-tokuyama"][2][1]
    s = next(f["geometry"]["coordinates"] for f in stations if f["properties"]["N02_003"] == "山陽新幹線" and f["properties"]["N02_005"] == c)[0]
    for t, x, y, d, rad in zip(*turning(paths["rc-tokuyama"])):
        if P.km((x, y), s) < 8 and rad < 6000:
            print(f"  {t:.1f} km ({x:.4f}, {y:.4f}) 半径 {rad:.0f} m")
    print("大曲駅から 1 km と 3 km 先の方位 (度、北が 0)")
    for name in ("rc-omagari-in", "rc-omagari-out", "rc-omagari-south"):
        p = paths[name] if name == "rc-omagari-out" else paths[name][::-1]
        t, lon, lat, _ = even(p, 0.1)
        print(" ", name, [round(P.G.inv(lon[0], lat[0], lon[i], lat[i])[0] % 360) for i in (3, 10, 30)])
    for name in ("rc-omiya", "rc-omiya-north"):
        t, *_, d, rad = turning(paths[name])
        print(name, f"向きの変わり方の合計 {d.sum():.0f} 度、1 km あたり {d.sum() / t[-1]:.1f} 度、いちばん急な半径の目安 {rad.min():.0f} m")
    p = paths["rc-omiya"]
    for i, (x, y) in enumerate(p):
        if 35.785 < y < 35.815:
            print(f"  ({x:.4f}, {y:.4f}) 大宮まで {J.length(p[i:]):.1f} km")
