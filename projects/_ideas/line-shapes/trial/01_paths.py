"""道すじのショートの線を、国土数値情報の鉄道 (N02-25、CC BY 4.0) から取り出す。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/line-shapes/trial/01_paths.py
入力: tmp/.cache/lost-rail-cities/n02 (取り方は ../../longest-rail-detours/trial/01_measure.py)
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-*.json
"""

import json
import math
from pathlib import Path
import networkx as nx
from pyproj import Geod

N02 = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")
OUT = Path("projects/2026/12/24/shorts-ideas/out/data")
G = Geod(ellps="GRS80")


def km(a, b):
    return G.inv(*a, *b)[2] / 1000


def graph(features, lines, owner=None):
    g = nx.Graph()
    for f in features:
        p = f["properties"]
        if p["N02_003"] in lines and (owner is None or p["N02_004"] == owner):
            c = [(round(x, 6), round(y, 6)) for x, y in f["geometry"]["coordinates"]]
            for a, b in zip(c, c[1:]):
                if a != b:
                    g.add_edge(a, b, w=km(a, b))
    # 線の継ぎ目の、60 m 未満のすき間をつなぐ
    ends = [v for v in g if g.degree(v) == 1]
    for i, a in enumerate(ends):
        for b in ends[i + 1 :]:
            if km(a, b) < 0.06:
                g.add_edge(a, b, w=km(a, b))
    return g


def route(g, stops):
    """駅の座標を順に通る、いちばん短い線。"""
    near = [min(g, key=lambda v: math.hypot(v[0] - s[0], v[1] - s[1])) for s in stops]
    out = []
    for a, b in zip(near, near[1:]):
        out += nx.shortest_path(g, a, b, weight="w")[bool(out) :]
    return out


def main():
    rail = json.loads((N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((N02 / "N02-25_Station.geojson").read_text())["features"]

    def at(line, name, owner=None):
        for f in stations:
            p = f["properties"]
            if p["N02_003"] == line and p["N02_005"] == name and (owner is None or p["N02_004"] == owner):
                c = f["geometry"]["coordinates"]
                return c[len(c) // 2]
        raise KeyError((line, name))

    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {
        "ofunato": (["大船渡線"], None, ["陸中門崎", "岩ノ下", "陸中松川", "猊鼻渓", "柴宿", "摺沢", "千厩"]),
        "ofunato-all": (["大船渡線"], None, ["一ノ関", "陸中門崎", "摺沢", "千厩", "気仙沼"]),
        "marunouchi": (["4号線丸ノ内線"], None, ["池袋", "新大塚", "後楽園", "御茶ノ水", "大手町", "東京", "銀座", "霞ケ関", "赤坂見附", "四ツ谷", "新宿"]),
    }  # fmt: skip
    for name, (lines, owner, names) in jobs.items():
        names = [n if n != "霞ケ関" else "霞ヶ関" for n in names]
        s = {n: at(lines[0], n) for n in names}
        p = route(graph(rail, lines, owner), list(s.values()))
        whole, straight = sum(km(a, b) for a, b in zip(p, p[1:])), km(p[0], p[-1])
        print(name, len(p), f"線路 {whole:.1f} km、直線 {straight:.1f} km、{whole / straight:.2f} 倍")
        (OUT / f"line-shapes-{name}.json").write_text(json.dumps(dict(path=p, stations=s, km=whole, straight=straight), ensure_ascii=False))
    # 新幹線の夜行の回 (night-train-network/night-shinkansen) の、最初の場面の地図
    g = graph(rail, ["東海道新幹線", "山陽新幹線"])
    p = route(g, [at("東海道新幹線", "東京"), at("東海道新幹線", "名古屋"), at("東海道新幹線", "新大阪"), at("山陽新幹線", "岡山"), at("山陽新幹線", "博多")])
    whole = sum(km(a, b) for a, b in zip(p, p[1:]))
    print("tokaido-sanyo", len(p), f"{whole:.1f} km")
    (OUT / "line-shapes-tokaido-sanyo.json").write_text(json.dumps(dict(path=p[::4] + [p[-1]], km=whole)))
    jr = "東日本旅客鉄道"
    g = graph(rail, ["山手線", "東北線", "東海道線"], jr)
    ring = [("山手線", "品川"), ("山手線", "渋谷"), ("山手線", "新宿"), ("山手線", "池袋"), ("山手線", "田端"), ("東北線", "上野"), ("東北線", "東京"), ("東海道線", "品川")]
    p = route(g, [at(a, b, jr) for a, b in ring])
    whole = sum(km(a, b) for a, b in zip(p, p[1:]))
    print("yamanote", len(p), f"{whole:.1f} km")
    (OUT / "line-shapes-yamanote.json").write_text(json.dumps(dict(path=p, km=whole)))


if __name__ == "__main__":
    main()
