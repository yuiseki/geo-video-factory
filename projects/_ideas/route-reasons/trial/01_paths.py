"""「なぜ、その道すじになった？」のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/route-reasons/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-rr-*.json
"""

import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST, CENTRAL = J.P, J.EAST, J.CENTRAL
KYUSHU = "九州旅客鉄道"

JOBS = {
    "rr-nakayama": ("上越新幹線", EAST, ["高崎", "上毛高原"]),
    "rr-nishi": ("西九州新幹線", KYUSHU, ["武雄温泉", "嬉野温泉", "新大村", "諫早", "長崎"]),
    "rr-nishi-sasebo": ("佐世保線", KYUSHU, ["武雄温泉", "早岐"]),
    "rr-nishi-omura": ("大村線", KYUSHU, ["早岐", "新大村"]),
    "rr-nishi-main": ("長崎線", KYUSHU, ["江北", "肥前鹿島", "諫早"]),
    "rr-yoko-shin": ("東海道新幹線", CENTRAL, ["東京", "品川", "新横浜", "小田原"]),
    "rr-yoko-old": ("東海道線", EAST, ["東京", "横浜", "小田原"]),
}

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
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
