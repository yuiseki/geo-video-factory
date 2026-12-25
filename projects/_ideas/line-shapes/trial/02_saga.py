"""九州新幹線の博多から久留米までを、福岡県と佐賀県に分けて測る。福岡県の中だけを通る、いちばん短い線も出す。

01_paths.py の後に、リポジトリの直下で流す。県の形は shorts-ideas/shapes.py が置いた物 (国勢調査の境界データを軽くした物)。
"""

import json
from pathlib import Path
import pickle
import networkx as nx
import numpy as np
from pyproj import Transformer
from shapely import LineString, Point, Polygon, unary_union

OUT = Path("projects/2026/12/24/shorts-ideas/out/data")
to = Transformer.from_crs(4326, 6670, always_xy=True).transform
back = Transformer.from_crs(6670, 4326, always_xy=True).transform
prefs = pickle.loads(Path("tmp/.cache/shorts-kit/prefs-fine.pkl").read_bytes())


def shape(name):
    return unary_union([Polygon(np.stack(to(g[:, 0].astype(float), g[:, 1].astype(float)), 1)).buffer(0) for g in prefs[name]])


d = json.loads((OUT / "line-shapes-kyushu.json").read_text())
fukuoka, saga = shape("福岡県"), shape("佐賀県")
line = LineString([to(*p) for p in d["path"]])
a, b = Point(line.coords[0]), Point(line.coords[-1])
direct = LineString([a, b])
for name, x in (("線路", line), ("直線", direct)):
    print(f"{name} {x.length / 1000:.1f} km、うち佐賀県 {x.intersection(saga).length / 1000:.1f} km")
# 佐賀県を避ける最短: 県の形の角を点にして、見通せる点どうしを結ぶ
wall = saga.simplify(150).buffer(100, join_style=2)
box = direct.buffer(9000)
pts = [a, b] + [Point(c) for g in getattr(wall, "geoms", [wall]) for c in g.exterior.coords if box.contains(Point(c))]
inner = wall.buffer(-5).intersection(box.buffer(3000))
print(len(pts), "点")
g = nx.Graph()
for i, p in enumerate(pts):
    for j in range(i):
        s = LineString([pts[j], p])
        if not s.intersects(inner):
            g.add_edge(i, j, w=s.length)
around = LineString([pts[i] for i in nx.shortest_path(g, 0, 1, weight="w")])
print(f"福岡県の中だけの最短 {around.length / 1000:.1f} km、うち福岡県 {around.intersection(fukuoka).length / 1000:.1f} km")
(OUT / "line-shapes-kyushu-around.json").write_text(json.dumps([back(*c) for c in around.coords]))
