"""同じ路線の名前で輪になる線 (B) と、乗り継ぎでできるいちばん大きい輪、小さい輪 (C) を探す。

再現の手順: 01_measure.py と同じ入力。リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- env CENSUS_DIR=<...> python3 <このファイル>
出力: tmp/.cache/loop-railways/{network.json,outer.geojson}
乗り換え: N02 の駅グループ (同じ名前で近い駅) が同じなら乗り換えられるとする。名前の違う駅の乗り換えは入れない。
いちばん大きい輪: 線路の網で囲まれた面の全体の外側の線。線路が駅でない所で交わっても面が分かれるので、近い値。
いちばん小さい輪: 3 つ以上の駅グループを通り、同じ線路を引き返さない輪のうち、線路の長さが最も短い物。
"""
import functools, heapq, importlib.util, json, warnings
from collections import defaultdict
from pathlib import Path
import geopandas as gpd, networkx as nx, shapely
from shapely.geometry import LineString, MultiLineString, Polygon, mapping
from shapely.ops import polygonize, unary_union, linemerge
sp = importlib.util.spec_from_file_location("m", Path(__file__).with_name("01_measure.py")); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)


warnings.filterwarnings("ignore"); print = functools.partial(print, flush=True)


def area(p):
    return sum(abs(M.G.geometry_area_perimeter(q)[0]) for q in (p.geoms if hasattr(p, "geoms") else [p])) / 1e6


def main():
    s = gpd.read_file(M.N02 / "N02-25_RailroadSection.geojson"); t = gpd.read_file(M.N02 / "N02-25_Station.geojson"); out = {}
    # B: 路線の名前ごとの輪。1 km2 を超える面
    out["same_name"] = []
    for (co, ln), d in s.groupby(["N02_004", "N02_003"]):
        ps = [p for p in polygonize(unary_union([shapely.set_precision(g, 1e-5) for g in d.geometry])) if area(p) > 0.3]
        for p in ps:
            L = M.G.geometry_length(p.exterior) / 1000
            if area(p) / L ** 2 > 0.003:
                near = t[(t.N02_004 == co) & (t.N02_003 == ln)]; near = near[near.distance(p.exterior) < 5e-4]
                out["same_name"].append([co, ln, round(L, 1), round(area(p), 1), " ".join(near.N02_005)])
    for r in sorted(out["same_name"], key=lambda r: -r[3]): print("B", r)
    # C 大: 新幹線を除く線と、含む線
    m = M.census(); feats = []; total = m["pop"].sum()
    for tag, sel in (("在来線だけ", s[(s.N02_002 != "1")]), ("新幹線も使う", s)):
        faces = unary_union(list(polygonize(unary_union([shapely.set_precision(g, 1e-5) for g in sel.geometry])))).buffer(1e-6)
        big = sorted(faces.geoms, key=area, reverse=True)[:6]
        for p in big:
            q = Polygon(p.exterior); L = M.G.geometry_length(q.exterior) / 1000; shapely.prepare(q); pop = m["pop"][shapely.contains_xy(q, m.x + 1/640, m.y + 1/960)].sum()  # 大きい輪はメッシュの中心で数える
            c = q.centroid; print("C大", tag, round(area(q)), "km2", round(L), "km", round(pop), "人", round(100 * pop / total, 1), "%", (round(c.x, 2), round(c.y, 2)))
            feats.append({"type": "Feature", "properties": dict(tag=tag, km2=round(area(q)), km=round(L), pop=round(pop), share=round(100 * pop / total, 1)), "geometry": mapping(q)})
    (M.C / "outer.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False))
    # C 小
    E = []; pos = {}; nm = {}
    for (co, ln), d in s[s.N02_002 != "1"].groupby(["N02_004", "N02_003"]):
        g = M.graph(d.geometry, 60); st = t[(t.N02_004 == co) & (t.N02_003 == ln)]
        if not len(g): continue
        at = {}
        for n, gid, ge in zip(st.N02_005, st.N02_005g, st.geometry):
            c = ge.coords[len(ge.coords) // 2]; v = min(g.nodes, key=lambda v: (v[0]-c[0])**2 + (v[1]-c[1])**2); at[v] = gid; pos[gid] = c; nm[gid] = n
        for v, gid in at.items():
            seen, todo = {v: 0}, [(0, v)]
            while todo:  # となりの駅に着いたら、その先へは進まない
                k0, u = heapq.heappop(todo)
                if k0 > seen[u] or (u != v and u in at): continue
                for w in g[u]:
                    k = k0 + g[u][w]["w"]
                    if k < seen.get(w, 9e9): seen[w] = k; heapq.heappush(todo, (k, w))
            for w, k in seen.items():
                if w in at and w != v and at[w] != gid and k > 30: E.append((gid, at[w], k, f"{co} {ln}"))
    tram_ops = "札幌市交通事業|函館市|富山地方鉄道|万葉線|豊橋|京福|阪堺|岡山電気|広島電鉄|とさでん|伊予鉄道|長崎電気|熊本市|鹿児島市|福井鉄道|宇都宮|世田谷|都 荒川|石山坂本|京津"
    import re
    for tag, use in (("路面電車も入れる", E), ("路面電車を除く", [e for e in E if not re.search(tram_ops, e[3])])):
        g = nx.Graph()
        for a, b, w, l in use:
            if not g.has_edge(a, b) or g[a][b]["w"] > w: g.add_edge(a, b, w=w, l=l)
        found = {}
        for a, b, x in list(g.edges(data=True)):
            g.remove_edge(a, b)
            try:
                k, p = nx.single_source_dijkstra(g, a, b, cutoff=6000, weight="w")
                L = k + x["w"]; ar = area(Polygon([pos[i] for i in p]).buffer(0))
                ls = [g[u][v]["l"] for u, v in zip(p, p[1:])] + [x["l"]]
                if ar > 0.005 and len(set(ls)) > 1: found[frozenset(p)] = (round(L), round(ar, 3), [nm[i] for i in p], sorted(set(ls)))
            except (nx.NetworkXNoPath, nx.NodeNotFound): pass
            g.add_edge(a, b, **x)
        out["small_" + tag] = sorted(found.values())[:12]
        for r in out["small_" + tag]: print("C小", tag, r)
    (M.C / "network.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


main()
