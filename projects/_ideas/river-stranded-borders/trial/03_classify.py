"""01 の片から「取り残された土地」を選び、昔の川の跡、1920 年の村の境、人口を付けて数える。

再現の手順 (01、02 の後):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I 03_classify.py $DATA <キャッシュ> <出力のフォルダ (research)> [--tiles]
  --tiles を付けると、02 で取るタイルの一覧だけを作って終わる。

選び方 (基準の組。感度は 04_summary.py が出す):
  幅   片が川に面する区間の、水面の幅の中央値が 50 m 以上
  奥行 片の縁が、川の中心線から「幅の半分 + 100 m」より遠くまで延びる (川の中の線のずれを除く)
  広さ 5 ha 以上、1,500 ha 未満、かつ市区町村の面積の 15 % 未満 (初めから両岸にある市を除く)
  奥行 4 km 未満
昔の川の跡: 片の縁のうち、いまの川に面していない部分を 25 m ごとに点にし、国土地理院の地形分類の
  旧河道 (3040201、3040202)、旧水部 (5010301)、落堀 (3040301)、または三日月湖などの水部で、
  今ある川の線から 40 m より遠いものが、50 m 以内にある点の割合 (trace)。
1920 年: 国土数値情報 1920 年の市町村を同じ川で切ったとき、同じ場所が、その村の本体の反対側にあったか。
人口: 2020 年国勢調査の 250 m メッシュ (T001102、JGD2000) を 5 x 5 の点に等分し、片に入る点の分を足した概数 (pop)。
  小地域 (町丁・字) の人口のうち、面積の 90 % 以上が片に入るものの合計も出す (pop_cho)。
"""
import collections
import gzip
import json
import math
import pathlib
import sys

import numpy as np
import pyarrow.parquet as pq
import shapely

DATA, C, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
W, A, SHARE, AMAX, DMAX = 50, 5, .15, 1500, 4000


def ok(r, w=W, a=A, share=SHARE):
    return (r["width"] >= w and a <= r["ha"] < AMAX and r["width"] / 2 + 100 <= r["depth"] < DMAX
            and r["ha"] / r["unit_ha"] < share)


def load(name):
    out = [json.loads(l) for l in open(C / f"pieces_{name}.jsonl", encoding="utf8")]
    for r in out:
        g = shapely.make_valid(shapely.from_wkt(r.pop("wkt")))
        # make_valid は面と線の混ざった物を返すことがある。面だけを残さないと縁が取れない
        r["g"] = shapely.union_all([q for q in shapely.get_parts(shapely.get_parts(g)) if q.area > 0])
    return out


def dedupe(rs):
    """同じ市区町村で、2 本の川に数えられた同じ土地を 1 つにする (広い方を残す)。"""
    keep = []
    by = collections.defaultdict(list)
    for r in sorted(rs, key=lambda r: -r["ha"]):
        if any(shapely.intersection(q["g"], r["g"]).area > .5 * r["g"].area for q in by[r["code"]]):
            continue
        by[r["code"]].append(r)
        keep.append(r)
    return keep


def tile(lon, lat, z=14):
    n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)


def local(lat, lon):
    k = np.array([111320 * math.cos(math.radians(lat)), 110980.0])
    return lambda g: shapely.transform(g, lambda xy: (xy - [lon, lat]) * k)


def rivers():
    ls = []
    for l in open(C / "osm/rivers.geojsonseq", encoding="utf8"):
        d = json.loads(l.lstrip("\x1e"))
        ls.append(shapely.LineString(d["geometry"]["coordinates"]))
    return np.array(ls)


def main():
    P = load("muni_jp-admin")
    cand = [r for r in P if ok(r, 30, 1)]
    if "--tiles" in sys.argv:
        T = set()
        for r in cand:
            T |= {tile(*c) for c in shapely.get_coordinates(shapely.segmentize(r["g"].boundary, .003))}
        (C / "lf").mkdir(exist_ok=True)
        json.dump(sorted(T), open(C / "lf/tiles.json", "w"))
        return
    cand = dedupe(cand)
    riv = rivers()
    rt = shapely.STRtree(riv)
    old = collections.defaultdict(list)
    f1920 = C / "pieces_muni_n03_1920.jsonl"
    for r in load("muni_n03_1920"):
        old[r["rid"]].append(r)
    cells = pq.read_table(f"{DATA}/estat-census-mesh-250m-2020/data/parquet/T001102.parquet",
                          columns=["KEY_CODE", "T001102001"])
    key = cells["KEY_CODE"].to_pylist()
    val = cells["T001102001"].to_pylist()
    grid = {k: int(v) for k, v in zip(key, val) if v not in ("*", "", None) and v.isdigit()}

    def mesh(lon, lat):
        """10 桁の 250 m メッシュ"""
        p = int(lat * 1.5); u = int(lon - 100)
        la = lat * 1.5 - p; lo = lon - 100 - u
        q = int(la * 8); v = int(lo * 8)
        la = la * 8 - q; lo = lo * 8 - v
        r = int(la * 10); w = int(lo * 10)
        la = la * 10 - r; lo = lo * 10 - w
        s = f"{p:02d}{u:02d}{q}{v}{r}{w}"
        for _ in range(2):
            a = int(la * 2); b = int(lo * 2)
            s += str(1 + b + 2 * a)
            la = la * 2 - a; lo = lo * 2 - b
        return s

    dla, dlo = 1 / 1.5 / 8 / 10 / 4 / 5, 1 / 8 / 10 / 4 / 5

    def pop(g):
        x0, y0, x1, y1 = g.bounds
        ys = (np.arange(int(y0 / dla) - 1, int(y1 / dla) + 2) + .5) * dla
        xs = (np.arange(int(x0 / dlo) - 1, int(x1 / dlo) + 2) + .5) * dlo
        X, Y = np.meshgrid(xs, ys)
        X, Y = X.ravel(), Y.ravel()
        m = shapely.contains_xy(g, X, Y)
        return sum(grid.get(mesh(x, y), 0) for x, y in zip(X[m], Y[m])) / 25

    cho = {}

    def chos(r):
        p = r["code"][:2]
        if p not in cho:
            t = pq.read_table(f"{DATA}/estat-boundary-2020/data/parquet/r2ka{p}.parquet",
                              columns=["S_NAME", "JINKO", "HCODE", "geometry"])
            g = shapely.make_valid(shapely.from_wkb(t["geometry"].to_pylist()))
            cho.clear()
            cho[p] = (t["S_NAME"].to_pylist(), t["JINKO"].to_pylist(), g, shapely.STRtree(g))
        n, j, g, tr = cho[p]
        got, names = 0, []
        for i in tr.query(r["g"], predicate="intersects"):
            f = shapely.intersection(g[i], r["g"]).area / g[i].area if g[i].area else 0
            if f >= .9:
                got += int(j[i] or 0)
            if f >= .3 or shapely.intersection(g[i], r["g"]).area > .3 * r["g"].area:
                names.append((int(j[i] or 0), n[i] or "", round(f, 2)))
        return got, sorted(names, reverse=True)[:6]

    feats = {}

    def feat(t):
        if t not in feats:
            f = C / "lf/t" / f"{t[0]}_{t[1]}.json.gz"
            b = gzip.decompress(f.read_bytes()) if f.exists() else b""
            fs = json.loads(b)["features"] if b else []
            feats[t] = [(str(x["properties"].get("code")), shapely.make_valid(shapely.from_geojson(json.dumps(x["geometry"]))))
                        for x in fs if str(x["properties"].get("code")) in ("3040201", "3040202", "3040301", "5010301", "5010201")] if fs else None
        return feats[t]

    pt = pq.read_table(f"{DATA}/jp-admin-2026-09/data/prefectures.parquet", columns=["pref", "geometry"]).to_pylist()
    pb, own = [], []
    for q in pt:
        for ring in shapely.get_rings(shapely.get_parts(shapely.from_wkb(q["geometry"]))):
            xy = shapely.get_coordinates(ring)
            pb += [shapely.LineString(xy[i:i + 21]) for i in range(0, len(xy) - 1, 20)]
            own += [q["pref"]] * (len(pb) - len(own))
    # 海岸も県の面の縁なので、ほかの県の縁に重なる所だけを県境とする
    pb, own = np.array(pb), np.array(own)
    a, b = shapely.STRtree(pb).query(pb, predicate="dwithin", distance=1e-6)
    pb = pb[np.unique(a[own[a] != own[b]])]
    pbt = shapely.STRtree(pb)

    cand.sort(key=lambda r: r["code"])
    for r in cand:
        L = local(r["lat"], r["lon"])
        g = L(r["g"])
        near = riv[rt.query(r["g"], predicate="dwithin", distance=.01)]
        nl = L(shapely.union_all(near))
        b = shapely.segmentize(g.boundary, 25)
        pts = shapely.points(shapely.get_coordinates(b))
        # いまの川の線 (全部の川) から 40 m より遠い縁だけを見る
        away = shapely.distance(pts, nl) > 40
        r["away_m"] = int(away.sum() * 25)
        inv = np.array([111320 * math.cos(math.radians(r["lat"])), 110980.0])
        ll = shapely.get_coordinates(pts[away]) / inv + [r["lon"], r["lat"]]
        hit_o = hit_w = cov = 0
        by = collections.defaultdict(list)
        for i, c in enumerate(ll):
            by[tile(*c)].append(i)
        for t, ii in by.items():
            fs = feat(t)
            if fs is None:
                continue
            cov += len(ii)
            p2 = pts[away][ii]
            o = [L(x) for c, x in fs if c in ("3040201", "3040202", "3040301", "5010301")]
            wtr = [L(x) for c, x in fs if c == "5010201"]
            do = shapely.distance(p2, shapely.union_all(o)) <= 50 if o else np.zeros(len(ii), bool)
            dw = np.zeros(len(ii), bool)
            if wtr:
                u = shapely.union_all(wtr)
                dw = (shapely.distance(p2, u) <= 50)
            hit_o += int(do.sum())
            hit_w += int((dw & ~do).sum())
        r["cov"] = round(cov / max(1, len(ll)), 2)
        r["trace"] = round(hit_o / cov, 2) if cov else None
        r["trace_w"] = round((hit_o + hit_w) / cov, 2) if cov else None
        o = [q for q in old[r["rid"]] if q["g"].intersects(r["g"])]
        r["in1920"] = round(sum(shapely.intersection(q["g"], r["g"]).area for q in o) / r["g"].area, 2)
        r["name1920"] = max(o, key=lambda q: shapely.intersection(q["g"], r["g"]).area)["name"] if o else ""
        r["pop"] = round(pop(r["g"]))
        r["pop_cho"], r["cho"] = chos(r)
        # 縁のうち、県の境である割合 (いまの川から離れた縁で見る)
        pn = [pb[i] for i in pbt.query(r["g"], predicate="dwithin", distance=.0005)]
        if pn and len(ll):
            r["prefb"] = round(float((shapely.distance(pts[away], L(shapely.union_all(pn))) < 15).mean()), 2)
        else:
            r["prefb"] = 0.0
    cand.sort(key=lambda r: -r["ha"])
    with open(C / "classified.jsonl", "w", encoding="utf8") as f:
        for r in cand:
            q = dict(r)
            q["wkt"] = shapely.to_wkt(q.pop("g"), rounding_precision=6)
            f.write(json.dumps(q, ensure_ascii=False) + "\n")
    print("classified", len(cand))


main()
