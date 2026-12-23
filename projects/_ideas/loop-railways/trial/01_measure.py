"""乗り換えずに 1 周できる 10 の輪 (と大江戸線の輪の部分) の長さ、面積、輪の中の人口、内と外の密度を測る。

再現の手順 (リポジトリの根で実行。geopandas、networkx、shapely、pyproj、pandas が要る)
  1. 国土数値情報 鉄道 N02-25 を tmp/.cache/lost-rail-cities/n02/ に展開する (CC BY 4.0)
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       env CENSUS_DIR=<estat-census-mesh-250m-2020 の data/parquet> python3 <このファイル>
出力: tmp/.cache/loop-railways/{loops.geojson,loops.json}
決め方は 00_method.md。輪は、使う線と通る駅の順を LOOPS に書き、線路の網の上の最短の道でつないだ物。
"""
import json, os
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np, pandas as pd, shapely
from pyproj import Geod, Transformer
from shapely.geometry import LineString, Polygon, box, mapping
from shapely.ops import transform, unary_union

ROOT = Path(__file__).resolve().parents[4]
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
C = ROOT / "tmp/.cache/loop-railways"
G = Geod(ellps="GRS80")
JR, JW = "東日本旅客鉄道", "西日本旅客鉄道"
LOOPS = {
    "山手線": ([(JR, "山手線"), (JR, "東北線"), (JR, "東海道線")], ["東京", "品川", "渋谷", "新宿", "池袋", "田端", "上野"], 34.5),
    "大阪環状線": ([(JW, "大阪環状線"), (JW, "関西線")], ["大阪", "京橋", "天王寺", "新今宮", "今宮", "弁天町", "西九条"], 21.7),
    "名城線": ([("名古屋市", "2号線名城線"), ("名古屋市", "4号線名城線")], ["金山", "栄", "大曽根", "本山", "八事", "新瑞橋"], 26.4),
    "札幌市電": ([("一般社団法人札幌市交通事業振興公社", x) for x in ("1条線", "山鼻線", "山鼻西線", "都心線")], ["西4丁目", "西15丁目", "中央図書館前", "すすきの"], 8.9),
    "ディズニーリゾートライン": ([("舞浜リゾートライン", "ディズニーリゾートライン")], None, 5.0),
    "広島電鉄 循環線": ([("広島電鉄", x) for x in ("宇品線", "本線", "皆実線")], ["広電本社前", "紙屋町東", "八丁堀", "的場町", "比治山下", "皆実町六丁目"], None),
    "ユーカリが丘線": ([("山万", "ユーカリが丘線")], None, None),
    "ポートライナー": ([("神戸新交通", "ポートアイランド線")], None, None),
    "富山 環状線": ([("富山地方鉄道", x) for x in ("本線", "支線", "富山都心線")], ["電鉄富山駅・エスタ前", "丸の内", "西町", "桜橋"], None),
    "松山 環状線": ([("伊予鉄道", x) for x in ("城北線", "城南線", "大手町線", "連絡線", "本町線")], ["西堀端", "JR松山駅前", "古町", "木屋町", "平和通一丁目", "上一万", "大街道", "市役所前"], None),
    "大江戸線の輪": ([("東京都", "12号線大江戸線")], None, None),
}

# 輪の線路から 60 m 以内にあるが、輪の電車は通らない停留場 (交差点の別の線の乗り場)
NOT_ON = {"広島電鉄 循環線": {"紙屋町西"}, "松山 環状線": {"本町一丁目"}}


def gd(a, b):
    return G.inv(a[0], a[1], b[0], b[1])[2]


def graph(geoms, tol=80):
    g = nx.Graph()
    for l in geoms:
        c = [(round(x, 5), round(y, 5)) for x, y in l.coords]
        for a, b in zip(c, c[1:]):
            if a != b:
                g.add_edge(a, b, w=gd(a, b))
    comps = lambda: [list(c) for c in nx.connected_components(g)]
    cs = comps()
    while len(cs) > 1:  # 線の名前の変わり目の小さなすき間をつなぐ
        a = cs[0]; best = min(((gd(p, q), p, q) for p in a for o in cs[1:] for q in o if abs(p[0]-q[0]) + abs(p[1]-q[1]) < 0.003), default=None)
        if best is None or best[0] > tol:
            g.remove_nodes_from(a) if len(a) < 5 else None
            break
        g.add_edge(best[1], best[2], w=best[0]); cs = comps()
    return g


def ring_from_stations(g, st, names):
    pts = []
    for n in names:
        q = st[st.N02_005 == n]
        assert len(q), n
        c = [q.geometry.iloc[0].coords[len(q.geometry.iloc[0].coords) // 2]] if n else []
        pts.append(min(g.nodes, key=lambda v: gd(v, c[0])))
    ring, L, h = [], 0, g.copy()
    for a, b in zip(pts, pts[1:] + pts[:1]):
        p = nx.shortest_path(h, a, b, weight="w")
        L += sum(g[u][v]["w"] for u, v in zip(p, p[1:]))
        ring += p[:-1]
        h.remove_nodes_from(p[1:-1])  # 同じ線路を引き返さない
    return ring, L


def largest_cycle(g):
    h = nx.k_core(g, 2)
    c = max(nx.minimum_cycle_basis(h), key=lambda c: abs(G.polygon_area_perimeter(*zip(*nx.cycle_basis(h.subgraph(c))[0]))[0]))
    r = nx.cycle_basis(h.subgraph(c))[0]
    return r, sum(g[a][b]["w"] for a, b in zip(r, r[1:] + r[:1]))


def census():
    m = pd.read_parquet(Path(os.environ["CENSUS_DIR"]) / "T001142.parquet", columns=["KEY_CODE", "T001142001"])
    c = m.KEY_CODE.astype(str)
    d = lambda a, b: c.str.slice(a, b).astype(int).to_numpy()
    lat, lon = d(0, 2) / 1.5 + d(4, 5) / 12 + d(6, 7) / 120, d(2, 4) + 100 + d(5, 6) / 8 + d(7, 8) / 80
    h, q = d(8, 9) - 1, d(9, 10) - 1
    return pd.DataFrame({"y": lat + (h // 2) / 240 + (q // 2) / 480, "x": lon + (h % 2) / 160 + (q % 2) / 320, "pop": pd.to_numeric(m.T001142001, errors="coerce").fillna(0)})


def people(m, poly):
    """多角形の中の人口 (面積の割合で按分)、面積 km2、人が住むメッシュだけの面積 km2"""
    x0, y0, x1, y1 = poly.bounds
    q = m[m.x.between(x0 - .004, x1) & m.y.between(y0 - .003, y1)]
    b = shapely.box(q.x, q.y, q.x + 1 / 320, q.y + 1 / 480)
    f = shapely.area(shapely.intersection(b, poly)) / shapely.area(b)
    cell = np.array([abs(G.polygon_area_perimeter([x, x + 1/320, x + 1/320, x], [y, y, y + 1/480, y + 1/480])[0]) for x, y in zip(q.x, q.y)]) / 1e6 if len(q) else np.array([])
    return float((q["pop"] * f).sum()), float((cell * f * (q["pop"] > 0)).sum())


def main():
    s = gpd.read_file(N02 / "N02-25_RailroadSection.geojson"); t = gpd.read_file(N02 / "N02-25_Station.geojson"); m = census()
    out, feats = [], []
    for name, (lines, names, official) in LOOPS.items():
        pick = lambda d: d[[(a, b) in set(lines) for a, b in zip(d.N02_004, d.N02_003)]]
        g, st = graph(pick(s).geometry), pick(t)
        ring, L = ring_from_stations(g, st, names) if names else largest_cycle(g)
        poly = Polygon(ring); poly = poly if poly.is_valid else poly.buffer(0)
        geod_area = lambda p: sum(abs(G.geometry_area_perimeter(q)[0]) for q in (p.geoms if p.geom_type == "MultiPolygon" else [p])) / 1e6
        area = geod_area(poly); cx, cy = poly.centroid.coords[0]
        P = Transformer.from_crs("EPSG:6668", f"+proj=laea +lat_0={cy} +lon_0={cx} +ellps=GRS80", always_xy=True); Q = lambda p: transform(lambda x, y: P.transform(x, y, direction="INVERSE"), p)
        pm = transform(P.transform, poly); line = LineString(list(pm.exterior.coords))
        on = sorted({n for n, ge in zip(st.N02_005, st.geometry) if line.distance(transform(P.transform, ge)) < 60} - NOT_ON.get(name, set()))
        pop, inh = people(m, poly)
        r = dict(name=name, official_km=official, measured_km=round(L / 1000, 2), area_km2=round(area, 2), pop=round(pop), density=round(pop / area), stations=len(on), station_names=on, center=[cx, cy], bands={})
        # 輪の外側と内側の帯
        for km in (1, 2, 3):
            for side, z in (("out", pm.buffer(km * 1000).difference(pm)), ("in", pm.difference(pm.buffer(-km * 1000)))):
                z = Q(z); a = z.area and sum(abs(G.geometry_area_perimeter(q)[0]) for q in (z.geoms if z.geom_type == "MultiPolygon" else [z])) / 1e6
                p, i = people(m, z); r["bands"][f"{side}{km}"] = dict(pop=round(p), area=round(a, 1), density=round(p / a), density_inhabited=round(p / i) if i else None)
        r["density_inhabited"] = round(pop / inh) if inh else None
        out.append(r); feats.append({"type": "Feature", "properties": {k: r[k] for k in ("name", "measured_km", "area_km2", "pop")}, "geometry": mapping(Polygon(ring))})
        print(name, r["measured_km"], "km", r["area_km2"], "km2", r["pop"], "人", r["density"], "/", r["density_inhabited"], "駅", len(on))
        if name in ("山手線", "大阪環状線", "名城線", "大江戸線の輪"): print("   ", {k: (v["density"], v["density_inhabited"]) for k, v in r["bands"].items()})
        else: print("   ", " ".join(on))
    (C / "loops.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (C / "loops.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False))


if __name__ == "__main__":
    main()
