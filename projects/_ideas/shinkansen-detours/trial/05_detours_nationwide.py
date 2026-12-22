"""How far does each Shinkansen stretch stray from the straight line? Every pair of neighbouring stations.

データ: OSM 日本の抽出 2026-08-31 (planet_osm_line.parquet の新幹線の線、planet_osm_point.parquet の駅)
方法:
  1. 名前に「新幹線」を含む railway=rail の線 (山形、秋田のミニ新幹線と車両基地、実験線を除く) をつなぎ、
     東京駅からの線路の距離を、線の上の全部の頂点について出す (ダイクストラ法)。
  2. railway=station か stop の点のうち、新幹線の線から 250 m 以内のものを駅とする。同じ名前は 1 つにまとめる。
  3. 路線ごとに、東京からの距離の順に駅を並べ、隣り合う駅の間の線路の長さと直線の長さを比べる。
     東京、名古屋、京都、新大阪など主な駅どうしの組も比べる。
未完成 (2026-12-22): 東京からつながる頂点が全体の 1 割しか無く、北陸新幹線の一部しか測れていない。線のつなぎ方 (路線ごとの
      かたまり) と、新幹線の駅だけを拾う方法を直す必要がある。途中の値: 高崎〜長野 1.44 倍、長野〜富山 1.94 倍 (名古屋〜京都は 1.29 倍)。
注意: OSM の線の長さなので、公表の実キロと数百 m ずれうる。直線は大圏の距離。
出力: 標準出力と REPO/tmp/.cache/route-terrain/shinkansen_detours.json
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 05_detours_nationwide.py
"""
import heapq
import json
import math
import pathlib
import sys

import duckdb

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, dist  # noqa: E402

D = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/"
LINES = ["東海道新幹線", "山陽新幹線", "九州新幹線", "西九州新幹線", "東北新幹線", "北海道新幹線", "上越新幹線", "北陸新幹線"]
c = duckdb.connect()
c.execute("install spatial; load spatial; set memory_limit='4GB'; set threads=2; set geometry_always_xy=true")
like = " or ".join(f"name like '%{n}%'" for n in LINES)
rows = c.execute(f"""select name, ST_AsText(ST_Transform(way, 'EPSG:3857', 'EPSG:4326')) from '{D}planet_osm_line.parquet'
  where railway = 'rail' and ({like}) and (service is null) and name not like '%車両%'""").fetchall()
graph, line_of = {}, {}
for name, wkt in rows:
    pts = [tuple(round(float(v), 7) for v in p.split()) for p in wkt[wkt.index("(") + 1:-1].split(",")]
    label = next(n for n in LINES if n in name)
    for a, b in zip(pts, pts[1:]):
        d = dist(a, b)
        graph.setdefault(a, []).append((b, d))
        graph.setdefault(b, []).append((a, d))
        line_of[a] = line_of[b] = label
nodes = list(graph)
TOKYO = (139.7671, 35.6812)
src = min(nodes, key=lambda n: dist(n, TOKYO))
best, heap = {src: 0.0}, [(0.0, src)]
while heap:
    d, u = heapq.heappop(heap)
    if d > best[u]:
        continue
    for v, w in graph[u]:
        if d + w < best.get(v, math.inf):
            best[v] = d + w
            heapq.heappush(heap, (d + w, v))
print(f"線の頂点 {len(nodes)}、東京からつながる頂点 {len(best)}")

# stations near the reachable track: coarse grid index of track nodes
cell = 0.003
index = {}
for n in best:
    index.setdefault((int(n[0] / cell), int(n[1] / cell)), []).append(n)
w, s, e, n_ = 128.5, 30.5, 142.5, 44.0
st = c.execute(f"""select name, ST_X(p), ST_Y(p) from (select name, ST_Transform(way, 'EPSG:3857', 'EPSG:4326') p
  from '{D}planet_osm_point.parquet' where railway in ('station', 'stop', 'halt') and name is not null)""").fetchall()
stations = {}
for name, x, y in st:
    near, gx, gy = None, int(x / cell), int(y / cell)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for node in index.get((gx + i, gy + j), []):
                d = dist(node, (x, y))
                if d < 250 and (near is None or d < near[0]):
                    near = (d, node)
    if near and (name not in stations or near[0] < stations[name][0]):
        stations[name] = (near[0], near[1], (x, y))
by_line = {}
for name, (_, node, xy) in stations.items():
    by_line.setdefault(line_of[node], []).append((best[node], name, xy))
out = []
for line, items in by_line.items():
    items.sort()
    for (d1, n1, p1), (d2, n2, p2) in zip(items, items[1:]):
        track, straight = (d2 - d1) / 1000, dist(p1, p2) / 1000
        if straight > 5:
            out.append({"line": line, "from": n1, "to": n2, "track_km": track, "straight_km": straight,
                        "extra_km": track - straight, "ratio": track / straight})
out.sort(key=lambda r: -r["extra_km"])
print("隣り合う駅の間で、直線より長い分が大きい順")
for r in out[:15]:
    print(f"  {r['line']} {r['from']}〜{r['to']}: 線路 {r['track_km']:.1f} km、直線 {r['straight_km']:.1f} km、+{r['extra_km']:.1f} km ({r['ratio']:.2f} 倍)")
print("倍率が大きい順")
for r in sorted(out, key=lambda r: -r["ratio"])[:10]:
    print(f"  {r['line']} {r['from']}〜{r['to']}: {r['ratio']:.2f} 倍 (+{r['extra_km']:.1f} km)")
print(f"駅の間 {len(out)} 組、倍率の中央値 {sorted(r['ratio'] for r in out)[len(out) // 2]:.3f}")
pos = {name: (best[node], xy) for name, (_, node, xy) in stations.items()}
pairs = [("名古屋", "京都"), ("東京", "名古屋"), ("京都", "新大阪"), ("新大阪", "岡山"), ("岡山", "広島"), ("広島", "博多"), ("博多", "鹿児島中央"),
         ("東京", "仙台"), ("仙台", "盛岡"), ("盛岡", "新青森"), ("大宮", "新潟"), ("高崎", "長野"), ("長野", "富山"), ("富山", "金沢"), ("金沢", "敦賀")]
major = []
for a, b in pairs:
    if a in pos and b in pos:
        track, straight = abs(pos[b][0] - pos[a][0]) / 1000, dist(pos[a][1], pos[b][1]) / 1000
        major.append({"from": a, "to": b, "track_km": track, "straight_km": straight})
        print(f"  {a}〜{b}: 線路 {track:.1f} km、直線 {straight:.1f} km、+{track - straight:.1f} km ({track / straight:.2f} 倍)")
(REPO / "tmp/.cache/route-terrain/shinkansen_detours.json").write_text(json.dumps({"neighbours": out, "major": major}, ensure_ascii=False))
