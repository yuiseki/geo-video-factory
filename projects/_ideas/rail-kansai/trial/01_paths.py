"""大阪、京都、神戸の線のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-kansai/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rk-*.json
"""

import importlib.util
import json
import math
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, WEST = J.P, J.WEST
KEIHAN, HANKYU, HANSHIN, KINTETSU, NANKAI = "京阪電気鉄道", "阪急電鉄", "阪神電気鉄道", "近畿日本鉄道", "南海電気鉄道"

JOBS = {
    "rk-keihan": ("京阪本線", KEIHAN, ["天満橋", "京橋", "守口市", "香里園", "枚方市", "樟葉", "石清水八幡宮", "淀"]),
    "rk-keihan-all": ("京阪本線", KEIHAN, ["天満橋", "守口市", "枚方市", "淀", "中書島", "清水五条"]),
    "rk-jr": ("東海道線", WEST, ["新大阪", "吹田", "茨木", "高槻", "山崎", "長岡京", "京都"]),
    "rk-keihan-in": ("京阪本線", KEIHAN, ["天満橋", "北浜", "淀屋橋"]),
    "rk-hankyu-umeda": ("神戸線", HANKYU, ["十三", "大阪梅田"]),
    "rk-hanshin-umeda": ("本線", HANSHIN, ["姫島", "福島", "大阪梅田"]),
    "rk-kintetsu": ("大阪線", KINTETSU, ["布施", "鶴橋", "大阪上本町"]),
    "rk-nankai": ("南海本線", NANKAI, ["住吉大社", "天下茶屋", "難波"]),
    "rk-ashiya-jr": ("東海道線", WEST, ["西宮", "さくら夙川", "芦屋", "甲南山手", "住吉", "六甲道", "灘"]),
    "rk-ashiya-hankyu": ("神戸線", HANKYU, ["夙川", "芦屋川", "岡本"]),
    "rk-ashiya-hanshin": ("本線", HANSHIN, ["西宮", "打出", "芦屋", "深江", "青木"]),
}


def turned(path, step=50, win=4):
    """線の向きの変わりを全部足した角度 (度)。step m ごとに点を置き直し、step x win m ごとの向きの差を足す。"""
    p = np.array(path)
    q = np.stack([p[:, 0] * 111320 * math.cos(math.radians(34.8)), p[:, 1] * 110940], 1)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(0, s[-1], step)
    q = np.stack([np.interp(t, s, q[:, i]) for i in (0, 1)], 1)
    d = q[win:] - q[:-win]
    return float(np.degrees(np.abs(np.diff(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))[::win])).sum()))


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        if name in ("rk-keihan", "rk-jr"):
            print("  曲がる角度の合計", *(f"{50 * w} m ごと {turned(p, win=w):.0f} 度 ({turned(p, win=w) / 360:.1f} 周)" for w in (2, 4, 6)))
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
