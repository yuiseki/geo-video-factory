"""上野と東京、横浜駅、横須賀線のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/rail-yamanote/trial/01_paths.py
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-ry-*.json
"""

import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, EAST = J.P, J.EAST

# 駅の名前が同じでも、線路ごとに点が違う。(線, 駅) で指す
JOBS = {
    "ry-north": (["東北線"], [("東北線", "上野"), ("東北線", "赤羽")]),
    "ry-west": (["赤羽線", "山手線"], [("赤羽線", "赤羽"), ("赤羽線", "池袋"), ("山手線", "新宿"), ("山手線", "品川")]),
    "ry-toshima": (["山手線"], [("山手線", "池袋"), ("山手線", "田端")]),
    "ry-south": (["東海道線"], [("東海道線", "品川"), ("東海道線", "新橋"), ("東海道線", "東京")]),
    "ry-gap": (["東北線"], [("東北線", "東京"), ("東北線", "神田"), ("東北線", "上野")]),
    "ry-yoko": (["東海道線"], [("東海道線", "新子安"), ("東海道線", "保土ケ谷")]),
    "ry-negishi": (["根岸線"], [("根岸線", "横浜"), ("根岸線", "桜木町"), ("根岸線", "関内")]),
    "ry-tokaido": (["東海道線"], [("東海道線", "品川"), ("東海道線", "川崎"), ("東海道線", "鶴見"), ("東海道線", "横浜")]),
    "ry-hinkaku": (["東海道線"], [("東海道線", "品川"), ("東海道線", "西大井"), ("東海道線", "武蔵小杉"), ("東海道線", "新川崎"), ("東海道線", "鶴見"), ("東海道線", "横浜")]),
}

if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    at = {}
    for f in stations:
        q, c = f["properties"], f["geometry"]["coordinates"]
        name = q["N02_005"].replace("ヶ", "ケ")
        if q["N02_004"] == EAST:
            at.setdefault((q["N02_003"], name), c[len(c) // 2])
        elif name == "高島町":
            print("高島町 (市営地下鉄の駅。2 代目の横浜駅の場所の目安)", c[len(c) // 2])
    for name, (lines, stops) in JOBS.items():
        p = P.route(P.graph(rail, lines, EAST), [at[s] for s in stops])
        end = next(i for i in range(len(p)) if P.km(p[i], at[stops[-1]]) < 0.1)
        p = p[: end + 1]  # 終わりの駅を行き過ぎて戻る分を切る
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={s: at[l, s] for l, s in stops}))
    print(f"横浜駅から桜木町駅まで、直線 {P.km(at['根岸線', '横浜'], at['根岸線', '桜木町']):.1f} km")
