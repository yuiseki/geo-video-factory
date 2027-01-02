"""19 本の絵に使う線路と駅を、場所ごとに切り出す。国土数値情報 N02-25 (CC BY 4.0)。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/01_maps.py

出力は projects/2026/12/24/shorts-ideas/out/data/line-shapes-ss-<場所>.json:
  {"lines": {"会社/路線": [[[経度, 緯度], ...], ...]}, "stations": {"駅": [{"line": "会社/路線", "path": [[経度, 緯度], ...]}]}}
線は切れ切れの部分の集まりで、順番は決まっていない。1 本につなぐのは、場所 shinkansen の "routes" (駅の順に 1 本) だけ。
"""
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("paths", Path(__file__).resolve().parents[2] / "line-shapes/trial/01_paths.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

PLACES = {  # 西、南、東、北
    "mihara": (133.03, 34.37, 133.13, 34.43),
    "shin-fuji": (138.60, 35.10, 138.74, 35.20),
    "shin-onomichi": (133.10, 34.38, 133.30, 34.48),
    "higashi-hiroshima": (132.65, 34.33, 132.85, 34.47),
    "mikawa-anjo": (137.00, 34.90, 137.12, 35.00),
    "shin-yamaguchi": (131.33, 34.02, 131.55, 34.22),
    "tokyo-shinagawa": (139.68, 35.58, 139.82, 35.72),
    "tokyo-station": (139.755, 35.670, 139.780, 35.692),
    "kakegawa": (137.60, 34.60, 138.50, 35.05),
    "tsubame-sanjo": (138.88, 37.60, 139.00, 37.70),
    "fukui": (136.19, 36.03, 136.26, 36.10),
    "hakodate": (140.55, 41.70, 140.85, 41.95),
    "yuzawa": (138.74, 36.90, 138.86, 36.98),
    "honjo": (139.13, 36.19, 139.24, 36.26),
    "shinjuku": (139.685, 35.675, 139.715, 35.705),
    "hakata": (130.38, 33.46, 130.48, 33.62),
    "takeo": (129.85, 32.70, 130.55, 33.40),
    "kanagawa": (139.20, 35.50, 139.75, 35.68),
    "seikan": (140.10, 40.75, 140.85, 41.95),
}
ROUTES = {  # 1 本につないだ新幹線
    "tokaido": (["東海道新幹線"], ["東京", "新大阪"]),
    "sanyo": (["山陽新幹線"], ["新大阪", "博多"]),
    "tohoku": (["東北新幹線"], ["東京", "新青森"]),
    "joetsu": (["上越新幹線"], ["大宮", "新潟"]),
    "hokuriku": (["北陸新幹線"], ["高崎", "金沢", "敦賀"]),
    "hokkaido": (["北海道新幹線"], ["新青森", "新函館北斗"]),
    "kyushu": (["九州新幹線"], ["博多", "鹿児島中央"]),
    "nishi-kyushu": (["西九州新幹線"], ["武雄温泉", "長崎"]),
}


def name(q):
    return f"{q['N02_004']}/{q['N02_003']}"


def inside(path, box):
    w, s, e, n = box
    return any(w <= x <= e and s <= y <= n for x, y in path)


def main():
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    for place, box in PLACES.items():
        got = {"lines": {}, "stations": {}}
        for f in rail:
            if inside(f["geometry"]["coordinates"], box):
                got["lines"].setdefault(name(f["properties"]), []).append(f["geometry"]["coordinates"])
        for f in stations:
            if inside(f["geometry"]["coordinates"], box):
                got["stations"].setdefault(f["properties"]["N02_005"], []).append({"line": name(f["properties"]), "path": f["geometry"]["coordinates"]})
        assert got["lines"] and got["stations"], place
        (P.OUT / f"line-shapes-ss-{place}.json").write_text(json.dumps(got, ensure_ascii=False))
        print(place, sorted(got["stations"])[:30])
    out = {"routes": {}, "stations": {}}
    for key, (lines, stops) in ROUTES.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] in lines:
                at[q["N02_005"]] = c[len(c) // 2]
        try:
            out["routes"][key] = P.route(P.graph(rail, lines), [at[s] for s in stops])
        except Exception as e:  # noqa: BLE001
            print("つながらない", key, type(e).__name__, e)
            continue
        out["stations"][key] = at
        print(key, len(out["routes"][key]), "点", sorted(at))
    (P.OUT / "line-shapes-ss-shinkansen.json").write_text(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
