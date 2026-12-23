"""How far does the Shinkansen stray from the straight line? Every pair of stations on every line.

データ: OSM 日本の抽出 2026-08-31 (planet_osm_line.parquet の標準軌の線路、planet_osm_point.parquet の駅)
方法:
  1. railway=rail で軌間 1435 mm の線をすべて読み、1 つの網にする。新幹線の線には名前の無い区間やトンネルの名前だけの
     区間があるので、名前では絞らない。標準軌の私鉄も入るが、新幹線の線路とはつながっていないので経路には出ない。
  2. 新幹線の駅は、路線ごとの駅名の表 (下の LINES) で決める。OSM の railway=station の点のうち同じ名前のものから
     800 m 以内にあり、その路線の線路からたどれる標準軌の頂点のうち、いちばん近いものを駅の位置とする。
  3. 路線ごとに、最初の駅から線路の距離を出し (ダイクストラ法)、同じ路線の駅のすべての組について、
     線路の長さと直線 (大圏) の長さを比べる。
注意: OSM の線の長さなので、公表の実キロと数百 m ずれうる。名古屋〜京都は 134.3 km で公表値と合う (02_profile.py)。
      山形、秋田の新幹線 (在来線を広げた線) と、開業していない区間は入れていない。
出力: 標準出力と REPO/tmp/.cache/route-terrain/shinkansen_detours.json、
      shinkansen_tracks.json (路線ごとの駅の位置と、端から端までの線の形。地図を描くための物)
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
LINES = {
    "東海道": "東京 品川 新横浜 小田原 熱海 三島 新富士 静岡 掛川 浜松 豊橋 三河安城 名古屋 岐阜羽島 米原 京都 新大阪",
    "山陽": "新大阪 新神戸 西明石 姫路 相生 岡山 新倉敷 福山 新尾道 三原 東広島 広島 新岩国 徳山 新山口 厚狭 新下関 小倉 博多",
    "九州": "博多 新鳥栖 久留米 筑後船小屋 新大牟田 新玉名 熊本 新八代 新水俣 出水 川内 鹿児島中央",
    "西九州": "武雄温泉 長崎",  # 途中の駅は OSM の点の位置を取り違えるので、端から端までだけを測る
    "東北": "東京 上野 大宮 小山 宇都宮 那須塩原 新白河 郡山 福島 白石蔵王 仙台 古川 くりこま高原 一ノ関 水沢江刺 北上 新花巻 盛岡 いわて沼宮内 二戸 八戸 七戸十和田 新青森",
    "北海道": "新青森 奥津軽いまべつ 木古内 新函館北斗",
    "上越": "大宮 熊谷 本庄早稲田 高崎 上毛高原 越後湯沢 浦佐 長岡 燕三条 新潟",
    "北陸": "高崎 安中榛名 軽井沢 佐久平 上田 長野 飯山 上越妙高 糸魚川 黒部宇奈月温泉 富山 新高岡 金沢 小松 加賀温泉 芦原温泉 福井 越前たけふ 敦賀",
}
c = duckdb.connect()
c.execute("install spatial; load spatial; set memory_limit='4GB'; set threads=2; set geometry_always_xy=true")
rows = c.execute(f"""select ST_AsText(ST_Transform(way, 'EPSG:3857', 'EPSG:4326')) from '{D}planet_osm_line.parquet'
  where railway = 'rail' and tags like '%"gauge": "%1435%'""").fetchall()
graph = {}
for (wkt,) in rows:
    pts = [tuple(round(float(v), 7) for v in p.split()) for p in wkt[wkt.index("(") + 1:-1].split(",")]
    for a, b in zip(pts, pts[1:]):
        d = dist(a, b)
        graph.setdefault(a, []).append((b, d))
        graph.setdefault(b, []).append((a, d))
cell = 0.01
index = {}
for n in graph:
    index.setdefault((int(n[0] / cell), int(n[1] / cell)), []).append(n)
print(f"標準軌の線の頂点 {len(graph)}")

names = sorted({n for v in LINES.values() for n in v.split()})
quoted = ", ".join(f"'{n}'" for n in names) + ", " + ", ".join(f"'{n}駅'" for n in names)
points = c.execute(f"""select name, ST_X(p), ST_Y(p) from (select name, ST_Transform(way, 'EPSG:3857', 'EPSG:4326') p
  from '{D}planet_osm_point.parquet' where railway in ('station', 'stop', 'halt') and name in ({quoted}))""").fetchall()
near = {}  # station name -> [(metres, node)] of every standard-gauge vertex within 800 m
for name, x, y in points:
    name = name.removesuffix("駅")
    gx, gy = int(x / cell), int(y / cell)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for node in index.get((gx + i, gy + j), []):
                d = dist(node, (x, y))
                if d < 800:
                    near.setdefault(name, []).append((d, node))
missing = [n for n in names if n not in near]
print("近くに標準軌の線が無い駅:", missing or "なし")


def from_node(src, prev=None):
    best, heap = {src: 0.0}, [(0.0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > best[u]:
            continue
        for v, w in graph[u]:
            if d + w < best.get(v, math.inf):
                best[v] = d + w
                if prev is not None:
                    prev[v] = u
                heapq.heappush(heap, (d + w, v))
    return best


def snap(order, reach):
    """Each station's nearest vertex that the line's own track reaches."""
    out = {}
    for n in order:
        cands = [(d, node) for d, node in near.get(n, []) if node in reach]
        if cands:
            out[n] = min(cands)[1]
    return out


pairs, lines, tracks = [], {}, {}
for line, text in LINES.items():
    order = text.split()
    # 東京駅では東海道と東北の線路がつながっていない。品川には京急の標準軌もある。路線のまん中の駅から
    # たどれる線だけを、その路線の線路とみなす。いちばん多くの駅に届く出発点を選ぶ。
    station, anchors = {}, [order[len(order) // 2], order[len(order) // 2 - 1], order[-2]]
    for anchor in anchors:
        for _, node in sorted(near.get(anchor, []))[:40:8]:
            got = snap(order, from_node(node))
            if len(got) > len(station):
                station = got
        if len(station) == len(order):
            break
    broken = [n for n in order if n not in station]
    order = [n for n in order if n in station]
    prev = {}
    best = from_node(station[order[0]], prev)
    km = {n: best[station[n]] / 1000 for n in order}
    node, path = station[order[-1]], []
    while node != station[order[0]]:
        path.append(node)
        node = prev[node]
    path.append(node)
    path.reverse()
    track, last = [], -1.0
    for q in path:  # one vertex every 200 m or more is enough for a map
        if best[q] - last >= 200 or q == path[-1]:
            track.append([round(q[0], 5), round(q[1], 5), round(best[q] / 1000, 2)])
            last = best[q]
    tracks[line] = {"stations": {n: [round(station[n][0], 5), round(station[n][1], 5), round(km[n], 2)] for n in order}, "track": track}
    total, direct = km[order[-1]], dist(station[order[0]], station[order[-1]]) / 1000
    lines[line] = {"stations": order, "km": km, "broken": broken}
    print(f"{line}新幹線 {order[0]}〜{order[-1]}: 線路 {total:.1f} km、直線 {direct:.1f} km ({total / direct:.2f} 倍)" + (f"、つながらない駅 {broken}" if broken else ""))
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            track, straight = km[b] - km[a], dist(station[a], station[b]) / 1000
            pairs.append({"line": line, "from": a, "to": b, "track_km": track, "straight_km": straight,
                          "extra_km": track - straight, "ratio": track / straight, "hops": order.index(b) - i})


def show(title, rows):
    print(title)
    for r in rows:
        print(f"  {r['line']} {r['from']}〜{r['to']}: 線路 {r['track_km']:.1f} km、直線 {r['straight_km']:.1f} km、+{r['extra_km']:.1f} km ({r['ratio']:.2f} 倍)")


adjacent = [r for r in pairs if r["hops"] == 1]
show("隣り合う駅の間、倍率の大きい順", sorted(adjacent, key=lambda r: -r["ratio"])[:12])
show("隣り合う駅の間、直線より長い分の大きい順", sorted(adjacent, key=lambda r: -r["extra_km"])[:8])
ratios = sorted(r["ratio"] for r in adjacent)
print(f"隣り合う駅の間 {len(adjacent)} 組: 倍率の中央値 {ratios[len(ratios) // 2]:.3f}、1.05 倍未満 {sum(r < 1.05 for r in ratios)} 組、1.2 倍以上 {sum(r >= 1.2 for r in ratios)} 組")
print("路線の端から端まで、直線より長い分の合計:", f"{sum(v['km'][v['stations'][-1]] for v in lines.values()):.0f} km の線路、",
      "+" + f"{sum(r['extra_km'] for r in pairs if r['from'] == lines[r['line']]['stations'][0] and r['to'] == lines[r['line']]['stations'][-1]):.0f} km")
far = [r for r in pairs if r["straight_km"] >= 50]
show("直線 50 km 以上の駅の組、倍率の大きい順", sorted(far, key=lambda r: -r["ratio"])[:15])
show("直線 50 km 以上の駅の組、直線より長い分の大きい順", sorted(far, key=lambda r: -r["extra_km"])[:10])
for a, b in (("名古屋", "京都"), ("東京", "新大阪"), ("東京", "名古屋"), ("高崎", "長野"), ("長野", "富山"), ("長野", "金沢"), ("東京", "新青森"), ("大宮", "新潟"), ("博多", "鹿児島中央")):
    show(f"{a}〜{b}", [r for r in pairs if r["from"] == a and r["to"] == b])
(REPO / "tmp/.cache/route-terrain/shinkansen_detours.json").write_text(json.dumps({"pairs": pairs, "lines": lines}, ensure_ascii=False))
(REPO / "tmp/.cache/route-terrain/shinkansen_tracks.json").write_text(json.dumps(tracks, ensure_ascii=False))
