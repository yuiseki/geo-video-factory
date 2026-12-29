"""山陽新幹線のショート 3 本 (広島の手前、関門、筑豊) の線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-sanyo/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-ss-*.json
"""

import importlib.util
import json
import math
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, WEST = J.P, J.WEST
KYUSHU = "九州旅客鉄道"

JOBS = {
    "ss-hiroshima": ("山陽新幹線", WEST, ["三原", "東広島", "広島"]),
    "ss-hiroshima-old": ("山陽線", WEST, ["三原", "西条", "八本松", "瀬野", "広島"]),
    "ss-kanmon": ("山陽新幹線", WEST, ["新下関", "小倉"]),
    "ss-kanmon-old": ("山陽線", KYUSHU, ["下関", "門司"]),
    "ss-kanmon-north": ("山陽線", WEST, ["新下関", "下関"]),
    "ss-kanmon-south": ("鹿児島線", KYUSHU, ["門司", "小倉"]),
    "ss-chikuho": ("山陽新幹線", WEST, ["小倉", "博多"]),
    "ss-chikuho-old": ("鹿児島線", KYUSHU, ["小倉", "折尾", "博多"]),
}


def mid(c):
    return c[len(c) // 2]


def off(p, a, b):
    """線が、両端を結ぶ直線からいちばん離れる所 (km、左右の符号つき)。"""
    ky = 111.0
    kx = ky * math.cos(math.radians(a[1]))
    ux, uy = (b[0] - a[0]) * kx, (b[1] - a[1]) * ky
    n = (ux * ux + uy * uy) ** 0.5
    return max((((q[0] - a[0]) * kx * uy - (q[1] - a[1]) * ky * ux) / n for q in p), key=abs)


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for name in ("新下関", "下関", "門司", "小倉", "三原", "東広島", "西条", "広島", "博多"):
        print(name, sorted({(f["properties"]["N02_003"], f["properties"]["N02_004"]) for f in stations if f["properties"]["N02_005"] == name}))
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q = f["properties"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = mid(f["geometry"]["coordinates"])
        missing = [n for n in names if n not in at]
        assert not missing, (name, missing)
        p = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km、直線からの離れ {off(p, p[0], p[-1]):.1f} km", at)
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), off=off(p, p[0], p[-1]), stations=at))
