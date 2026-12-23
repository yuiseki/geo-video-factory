"""川の本流で市区町村 (都道府県) を切り、本体と反対側に残る土地を全国で出す。

再現の手順 (リポジトリの根で実行する。DATA は公開データの置き場):
  export DATA=<jp-admin-2026-09 と osm-japan-src-2026-08 を置いたフォルダ>
  1. osmium tags-filter $DATA/osm-japan-src-2026-08/data/japan-260831.osm.pbf \
       w/waterway=river,canal -o rivers.osm.pbf
     osmium tags-filter (同じ pbf) a/natural=water a/waterway=riverbank -o water.osm.pbf
     osmium export --geometry-types=linestring|polygon -f geojsonseq で書き出し、
     tmp/.cache/across-river-leftovers/osm/{rivers,water}.geojsonseq に置く
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 -I 01_find_pieces.py $DATA <キャッシュのフォルダ> [muni|pref] [jp-admin|n03_1920]
データ: 境界は jp-admin-2026-09 (国勢調査 2020 の小地域、CC BY 4.0)、
        川の中心線と水面は OpenStreetMap (ODbL)。
方法:
  - 同じ名前で、1.5 km 以内につながる川の線を 1 本の川とみなす。
  - 市区町村の面を、川 1 本ずつで切る。いちばん広い片を本体とし、残りを片として記録する。
  - 川幅は、線の 100 m ごとの点から水面の縁までの距離の 2 倍。片が川に面する区間の中央値を使う。
  - 市町村の境界に触れない片 (中州) は除く。
ここでは狭く絞らず、0.5 ha 以上の片を全部残す。取り残しの判定は 03 で行う。
"""
import json
import sys
import collections

import numpy as np
import pyarrow.parquet as pq
import shapely
from shapely.ops import polygonize, linemerge

DATA, CACHE, LEVEL = sys.argv[1], sys.argv[2], sys.argv[3]
SRC = sys.argv[4] if len(sys.argv) > 4 else "jp-admin"
OUT = f"{CACHE}/pieces_{LEVEL}_{SRC}.jsonl"
MIN_HA = 0.5


def units():
    if SRC == "jp-admin":
        f = "municipalities" if LEVEL == "muni" else "prefectures"
        cols = ["pref", "geometry"] + (["code5", "city", "ward", "county"] if LEVEL == "muni" else ["pref_code"])
        for r in pq.read_table(f"{DATA}/jp-admin-2026-09/data/{f}.parquet", columns=cols).to_pylist():
            if r["geometry"] is None or r.get("ward"):
                continue
            yield (r.get("code5") or r["pref_code"], r["pref"], r.get("city") or r["pref"],
                   shapely.from_wkb(r["geometry"]))
    else:
        for r in pq.read_table(f"{CACHE}/{SRC}.parquet").to_pylist():
            yield r["code"], r["pref"], r["name"], shapely.from_wkb(r["wkb"])


def load_rivers():
    by = collections.defaultdict(list)
    for l in open(f"{CACHE}/osm/rivers.geojsonseq", encoding="utf8"):
        d = json.loads(l.lstrip("\x1e"))
        p = d["properties"]
        n = p.get("name")
        if not n or p.get("tunnel") in ("yes", "culvert"):
            continue
        by[n].append(shapely.LineString(d["geometry"]["coordinates"]))
    out = []
    for n, ls in by.items():
        ls = np.array(ls)
        t = shapely.STRtree(ls)
        a, b = t.query(ls, predicate="dwithin", distance=0.015)
        par = list(range(len(ls)))

        def f(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for i, j in zip(a, b):
            par[f(i)] = f(j)
        g = collections.defaultdict(list)
        for i in range(len(ls)):
            g[f(i)].append(ls[i])
        for v in g.values():
            m = shapely.union_all(v)
            if shapely.length(m) * 100 > 3:
                out.append((n, m))
    return out


def load_water():
    gs = []
    for l in open(f"{CACHE}/osm/water.geojsonseq", encoding="utf8"):
        d = json.loads(l.lstrip("\x1e"))
        p = d["properties"]
        if p.get("water") in ("pond", "basin", "reservoir", "lake", "oxbow", "lagoon", "moat", "wastewater") and "川" not in p.get("name", ""):
            continue
        g = shapely.from_geojson(json.dumps(d["geometry"]))
        if shapely.area(g) > 2e-7:
            gs.append(g)
    return np.array(gs)


def loc(lat, lon):
    k = np.array([111320 * np.cos(np.radians(lat)), 110980.0])
    o = np.array([lon, lat])
    return lambda g: shapely.transform(g, lambda xy: (xy - o) * k)


def main():
    rivers = load_rivers()
    print("rivers", len(rivers), flush=True)
    # 川を 200 点ごとの短い線にして索引を作る
    seg, own = [], []
    for i, (_, m) in enumerate(rivers):
        for ln in shapely.get_parts(m):
            xy = shapely.get_coordinates(ln)
            for s in range(0, len(xy) - 1, 60):
                seg.append(shapely.LineString(xy[s:s + 61]))
                own.append(i)
    seg, own = np.array(seg), np.array(own)
    st = shapely.STRtree(seg)
    water = load_water()
    wt = shapely.STRtree(water)
    print("water", len(water), flush=True)
    fo = open(OUT, "w", encoding="utf8")
    npc = 0
    for code, pref, name, g in units():
        g = shapely.make_valid(g)
        for part in shapely.get_parts(g):
            if shapely.get_type_id(part) != 3 or part.area < 5e-6:
                continue
            c = part.centroid
            f = loc(c.y, c.x)
            hit = st.query(part, predicate="intersects")
            P = f(part)
            # 面を分けるには、川が境界を 2 回以上横切らないといけない。先に数えて減らす
            chunks = [shapely.LineString(q) for r in shapely.get_rings(part)
                      for q in (lambda c: [c[s:s + 101] for s in range(0, len(c) - 1, 100)])(shapely.get_coordinates(r))]
            a, b = st.query(np.array(chunks), predicate="intersects")
            pts_n = collections.Counter()
            for ai, bi in zip(a, b):
                pts_n[own[bi]] += shapely.get_num_geometries(shapely.intersection(chunks[ai], seg[bi]))
            pb = P.boundary
            for i in np.unique(own[hit]):
                if pts_n[i] < 2:
                    continue
                rn = rivers[i][0]
                lines = f(shapely.union_all(seg[hit[own[hit] == i]]))
                inside = lines.intersection(P)
                if inside.is_empty or inside.length < 100:
                    continue
                net = shapely.union_all([pb, lines])
                faces = [x for x in polygonize(net) if P.contains(x.representative_point())]
                if len(faces) < 2:
                    continue
                faces.sort(key=lambda x: -x.area)
                main_a = faces[0].area
                near = lines.buffer(0.5)
                for x in faces[1:]:
                    if x.area < MIN_HA * 1e4:
                        continue
                    b = x.boundary
                    front = b.intersection(near)
                    fl = front.length
                    if b.length - fl < 50 or fl < 50:
                        continue
                    # 水面の幅
                    pts = []
                    for ln in shapely.get_parts(front):
                        if shapely.get_type_id(ln) == 1 and ln.length > 1:
                            pts += [ln.interpolate(s) for s in np.arange(0, ln.length, 100)]
                    pp = np.array(pts)
                    if len(pp) > 400:
                        pp = pp[:: len(pp) // 400 + 1]
                    inv = shapely.transform(pp, lambda xy: xy / np.array([111320 * np.cos(np.radians(c.y)), 110980.0]) + [c.x, c.y])
                    w = np.zeros(len(pp))
                    a, bb = wt.query(inv, predicate="intersects")
                    for q, wi in zip(a, bb):
                        d = 2 * shapely.distance(pp[q], f(water[wi]).boundary)
                        w[q] = max(w[q], d)
                    depth = shapely.distance(shapely.points(shapely.get_coordinates(b)), lines).max()
                    rp = shapely.transform(x, lambda xy: xy / np.array([111320 * np.cos(np.radians(c.y)), 110980.0]) + [c.x, c.y])
                    q = rp.representative_point()
                    npc += 1
                    fo.write(json.dumps(dict(
                        code=code, pref=pref, name=name, river=rn, rid=int(i), ha=round(x.area / 1e4, 2),
                        main_ha=round(main_a / 1e4, 1), unit_ha=round(P.area / 1e4, 1), front=round(fl), rest=round(b.length - fl),
                        width=round(float(np.median(w)), 1), depth=round(float(depth)), lon=round(q.x, 5), lat=round(q.y, 5),
                        wkt=shapely.to_wkt(rp, rounding_precision=6)), ensure_ascii=False) + "\n")
        fo.flush()
    print("pieces", npc)


main()
