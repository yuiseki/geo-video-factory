"""ベクトルタイルの中で、都府県界が建物の中を通る所を探し、またぐ深さを測る。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I 02_count.py <C> gsi
    python3 -I 02_count.py <C> osm <planet_osm_polygon.parquet>   (境の線は同じベクトルタイルの線、建物だけ OSM)
出力: C/cand_{gsi,osm}.pkl (候補)、C/border.pkl (境の線、EPSG:3857)、C/near_gsi.npz (境から 150 m 以内の建物の中心と、境までの距離)

方法:
  - vt_code 1211 が都府県界、1212 は市区町村界。初めに取り違え、N03 の線との距離 (03_check_line.py) で確かめて直した。
  - タイル (ズーム 16、4096 分割、1 目盛り 約 0.12 m) の座標を EPSG:3857 に直す。長さは緯度の余弦で実際の m に直す。
  - 建物はタイルの縁で切れているので、触れ合う切れ端のうち、縁に接する物どうしだけをつなぐ。
  - 建物を境の線で切り、切れ端が線のどちら側かを、N03 から作った県の番号ではなく、線の左右で分ける。
    切れ端ごとに「線からいちばん遠い点までの距離」を測り、左右それぞれの最大の、小さい方を「またぐ深さ」とする。
"""
import collections
import gzip
import math
import pathlib
import pickle
import sys

import mapbox_vector_tile as M
import numpy as np
import shapely
from shapely.geometry import shape
from shapely.ops import split

C = pathlib.Path(sys.argv[1])
MODE = sys.argv[2]
R = 20037508.342789244
W = 2 * R / 2 ** 16


def coslat(y):
    return 1 / math.cosh(y / 6378137.0)


def read():
    lines, blds, wrv, road = [], [], [], []
    for f in sorted((C / "bv16").glob("*.pbf")):
        b = f.read_bytes()
        if not b:
            continue
        if b[:2] == b"\x1f\x8b":
            b = gzip.decompress(b)
        x, y = map(int, f.stem.split("_"))
        ox, oy = -R + x * W, R - (y + 1) * W
        d = M.decode(b)
        cell = shapely.box(ox, oy, ox + W, oy + W)
        to = lambda g, e: shapely.transform(shape(g), lambda c: c * (W / e) + [ox, oy])
        for nm, out in (("AdmBdry", lines), ("BldA", blds), ("RvrCL", wrv), ("WL", wrv), ("RdCL", road)):
            if nm not in d:
                continue
            for ft in d[nm]["features"]:
                p = ft["properties"]
                if nm == "AdmBdry" and p.get("vt_code") != 1211:
                    continue
                g = shapely.make_valid(to(ft["geometry"], d[nm]["extent"]))
                g = shapely.intersection(g, cell)
                if g.is_empty:
                    continue
                for q in shapely.get_parts(g):
                    if nm == "BldA":
                        if q.geom_type == "Polygon" and q.area > 0:
                            edge = q.distance(cell.exterior) < .05
                            blds.append((q, p.get("vt_code"), edge))
                    elif "Line" in q.geom_type:
                        out.append(q)
    return lines, blds, wrv, road


def stitch(blds):
    """縁に接する切れ端を、触れ合う物どうしでつなぐ。"""
    e = [i for i, b in enumerate(blds) if b[2]]
    g = np.array([blds[i][0] for i in e], object)
    t = shapely.STRtree(g)
    par = list(range(len(e)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    a, b = t.query(shapely.buffer(g, .06), predicate="intersects")
    # 縁に沿って 0.3 m 以上触れ合う時だけつなぐ
    for i, j in zip(a, b):
        if i < j and blds[e[i]][1] == blds[e[j]][1]:
            s = shapely.intersection(shapely.buffer(g[i], .1), g[j])
            if s.area > .03:
                par[find(i)] = find(j)
    grp = collections.defaultdict(list)
    for i in range(len(e)):
        grp[find(i)].append(i)
    out = [(b[0], b[1]) for b in blds if not b[2]]
    for v in grp.values():
        u = shapely.union_all(shapely.buffer(g[v], .1, join_style="mitre")).buffer(-.1, join_style="mitre") if len(v) > 1 else g[v[0]]
        for q in shapely.get_parts(u):
            if q.geom_type == "Polygon" and not q.is_empty:
                out.append((q, blds[e[v[0]]][1]))
    return out


def depth(poly, line):
    """(またぐ深さ m, 小さい側の面積の割合, 面積 m2)。線が建物を切らなければ深さ 0。"""
    k = coslat(poly.centroid.y)
    L = shapely.line_merge(shapely.union_all(line)) if len(line) > 1 else line[0]
    parts = [p for p in shapely.get_parts(shapely.polygonize([shapely.node(shapely.union_all([poly.boundary, L]))]))
             if poly.covers(p.representative_point())]
    if len(parts) < 2:
        return 0., 0., poly.area * k * k
    side = collections.defaultdict(lambda: [0., 0.])
    # 隣り合う切れ端 (境の線を共有する) に違う色を塗る。0 と 1 の 2 色で足りる
    col = {0: 0}
    st = [0]
    while st:
        i = st.pop()
        for j in range(len(parts)):
            if j not in col and shapely.intersection(parts[i].boundary, parts[j].boundary).length > .01:
                col[j] = 1 - col[i]
                st.append(j)
    for i, p in enumerate(parts):
        s = side[col.get(i, 0)]
        s[0] = max(s[0], max(shapely.distance(shapely.points(shapely.get_coordinates(shapely.segmentize(p, 1.))), L)))
        s[1] += p.area
    if len(side) < 2:
        return 0., 0., poly.area * k * k
    return min(s[0] for s in side.values()) * k, min(s[1] for s in side.values()) / poly.area, poly.area * k * k


def candidates(B, lines, attrs):
    t = shapely.STRtree(lines)
    bi, li = t.query(B, predicate="intersects")
    grp = collections.defaultdict(list)
    for a, b in zip(bi, li):
        grp[a].append(b)
    out = []
    for a, ls in grp.items():
        near = t.query(B[a].buffer(80), predicate="intersects")
        d, sh, ar = depth(B[a], [lines[i] for i in near])
        out.append(dict(geom=B[a], depth=d, share=sh, area=ar, attr=attrs[a]))
    return sorted(out, key=lambda r: -r["depth"])


def report(c):
    print("線に触れる建物", len(c))
    for amin in (0, 20):
        print("面積", amin, "以上:", {d: sum(r["depth"] >= d and r["area"] >= amin and r["depth"] > 0 for r in c) for d in (0, 2, 5, 10, 20)})


def main():
    if MODE == "gsi":
        lines, blds, wrv, road = read()
        print("線", len(lines), "建物の切れ端", len(blds), flush=True)
        B = stitch(blds)
        print("建物", len(B), flush=True)
        pickle.dump(dict(lines=lines, water=wrv, road=road), open(C / "border.pkl", "wb"))
        g = np.array([b[0] for b in B], object)
        c = candidates(g, lines, [b[1] for b in B])
        ctr = shapely.centroid(g)
        t = shapely.STRtree(lines)
        i, d = t.query_nearest(g, max_distance=250, return_distance=True, all_matches=False)
        xy = shapely.get_coordinates(ctr[i[0]])
        near = i[0][d / np.cosh(shapely.get_coordinates(ctr[i[0]])[:, 1] / 6378137.0) <= 80]
        pickle.dump(g[near], open(C / "bld_near.pkl", "wb"))
        np.savez(C / "near_gsi.npz", xy=xy, d=d / np.cosh(xy[:, 1] / 6378137.0), area=shapely.area(g[i[0]]))
    else:
        import duckdb
        lines = pickle.load(open(C / "border.pkl", "rb"))["lines"]
        t = shapely.STRtree(lines)
        con = duckdb.connect()
        con.execute("set memory_limit='2GB'")
        cols = [r[0] for r in con.execute(f"describe select * from '{sys.argv[3]}'").fetchall()]
        want = [x for x in ("osm_id", "building", "name", "amenity", "shop", "tourism", "office", "railway", "leisure", "operator") if x in cols]
        q = con.execute(f"select way, {','.join(want)} from '{sys.argv[3]}' where building is not null and building<>'no'")
        gs, at, nx, nd = [], [], [], []
        n = 0
        while True:
            r = q.fetchmany(200000)
            if not r:
                break
            n += len(r)
            g = shapely.from_wkb([bytes(x[0]) for x in r])
            i, d = t.query_nearest(g, max_distance=250, return_distance=True, all_matches=False)
            for a in np.unique(i[0][d == 0]):
                gs.append(shapely.make_valid(g[a]))
                at.append(dict(zip(want, r[a][1:])))
            nx.append(shapely.get_coordinates(shapely.centroid(g[i[0]])))
            nd.append(d)
        xy, d = np.concatenate(nx), np.concatenate(nd)
        np.savez(C / "near_osm.npz", xy=xy, d=d / np.cosh(xy[:, 1] / 6378137.0))
        print("OSM の建物", n, "境から 250 m 以内", len(d), flush=True)
        G, A = [], []
        for g, a in zip(gs, at):
            for q_ in shapely.get_parts(g):
                if q_.geom_type == "Polygon":
                    G.append(q_)
                    A.append(a)
        c = candidates(np.array(G, object), lines, A)
    report(c)
    pickle.dump(c, open(C / f"cand_{MODE}.pkl", "wb"))


main()
