"""12 月 26 日の回の地図の材料を、手元のデータから 1 度だけ切り出して out/history.json に置く。引数: ponds、roads、wards、tokaido、areas、akabane。"""

import json
import os
import sys
from pathlib import Path
import duckdb
import numpy as np

HF = Path(os.environ["HF_DATA"])
ROUTE = Path("../../../../../tmp/.cache/route-terrain")


def osm(kind):
    return next(p for p in (HF / f"osm-japan-src-2026-08/data/parquet/planet_osm_{kind}.parquet",
                            HF / f"__published/osm-japan-src-2026-08/data/parquet/planet_osm_{kind}.parquet") if p.exists())


def db():
    c = duckdb.connect()
    c.execute("load spatial; set memory_limit='5GB'; set threads=4")
    return c


def km_to_line(lon, lat, track):
    """点から折れ線までの距離 (km)。線の点は 200 m ごとなので、線分への距離で測る。"""
    from scipy.spatial import cKDTree

    k = np.array([111.32 * np.cos(np.radians(34.8)), 110.95])
    p, t = np.stack([lon, lat], 1) * k, track * k
    _, i = cKDTree(t).query(p, k=6)
    best = np.full(len(p), 9e9)
    for j in range(6):
        for d in (-1, 0):
            a = np.clip(i[:, j] + d, 0, len(t) - 2)
            v, w = t[a + 1] - t[a], p - t[a]
            f = np.clip((v * w).sum(1) / np.maximum((v * v).sum(1), 1e-12), 0, 1)[:, None]
            best = np.minimum(best, np.hypot(*(w - v * f).T))
    return best


def ponds():
    f = HF / "maff-tameike-list-jp-2026-03/data/parquet/maff_tameike_ichiran_20260331.parquet"
    r = db().execute(f"select lon, lat, coalesce(name, '') from '{f}' where lon is not null and lat is not null").fetchall()
    r = [x for x in r if "廃止" not in x[2] and "テスト" not in x[2]]
    lon, lat = np.array([x[0] for x in r], float), np.array([x[1] for x in r], float)
    d, out = json.loads((ROUTE / "shinkansen_tracks.json").read_text()), {}
    for n in ("東海道", "山陽"):
        near = km_to_line(lon, lat, np.array(d[n]["track"])[:, :2]) <= 1
        out[n] = [[round(a, 5), round(b, 5)] for a, b in zip(lon[near], lat[near])]
        print(n, near.sum(), "個 / 全体", len(r))
    return out


def lines(where, box):
    r = db().execute(f"""with t as (select name, highway, waterway, ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true) g
        from '{osm("line")}' where {where}) select name, coalesce(highway, waterway), ST_AsGeoJSON(g) from t
        where ST_Intersects(g, ST_MakeEnvelope({box}))""").fetchall()
    return [[n, h, np.round(json.loads(g)["coordinates"], 5).tolist()] for n, h, g in r]


def roads():
    out = lines("highway in ('primary','secondary','tertiary','residential','unclassified','trunk')", "141.325, 43.04, 141.385, 43.08")
    print("札幌の道", len(out))
    water = [x for x in lines("waterway in ('river','canal','stream') and name like '創成川%'", "141.3, 42.98, 141.42, 43.16")]
    print("創成川", len(water))
    return dict(roads=[p for _, _, p in out], canal=[p for _, _, p in water])


def wards():
    import pyarrow.parquet as pq
    import shapely

    f = next(p for p in (HF / "jp-admin-2026-09/data/municipalities.parquet", HF / "__published/jp-admin-2026-09/data/municipalities.parquet") if p.exists())
    t = pq.read_table(f).to_pandas()
    print(list(t.columns))
    t = t[t.city == "北九州市"]
    out = {}
    key = "ward" if "ward" in t else next(c for c in t.columns if t[c].astype(str).str.contains("戸畑").any())
    for n, g in zip(t[key], shapely.from_wkb(t.geometry.to_list())):
        g = shapely.simplify(g, 0.0002)
        out[n] = [np.round(np.asarray(p.exterior.coords)[:, :2], 5).tolist() for p in getattr(g, "geoms", [g]) if len(p.exterior.coords) > 12]
    print({k: len(v) for k, v in out.items()})
    return out


PLACES = {"sagami": "139.28, 35.29, 139.50, 35.40", "yoshiwara": "138.62, 35.12, 138.78, 35.20", "hamana": "137.52, 34.66, 137.68, 34.74"}


def tokaido():
    """OSM で名前に「東海道」と付く道と、国道1号。"""
    out = {}
    for k, b in PLACES.items():
        got = lines("highway is not null and (name like '%東海道%' or ref = '1' or ref like '1;%')", b)
        out[k] = [[n or "", p] for n, _, p in got]
        print(k, len(got), sorted({n or "" for n, _, _ in got})[:12])
    return out


def areas():
    """相模川の水面と、静岡空港の敷地と滑走路。"""
    q = lambda kind, where, box: [[n, json.loads(g)] for n, g in db().execute(f"""with t as (select name,
        ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true) g from '{osm(kind)}' where {where})
        select name, ST_AsGeoJSON(ST_SimplifyPreserveTopology(g, 0.00005)) from t where ST_Intersects(g, ST_MakeEnvelope({box}))""").fetchall()]
    out = dict(river=q("polygon", "\"natural\" = 'water' or waterway = 'riverbank'", "139.33, 35.30, 139.40, 35.40"),
               lake=q("polygon", "\"natural\" = 'water' and name = '浜名湖'", "137.52, 34.66, 137.68, 34.80"),
               airport=q("polygon", "aeroway = 'aerodrome'", "138.1, 34.7, 138.3, 34.9"),
               runway=q("line", "aeroway = 'runway'", "138.1, 34.7, 138.3, 34.9"))
    print({k: [(n, g["type"]) for n, g in v][:8] for k, v in out.items()})
    return out


def akabane():
    """赤羽〜池袋〜新宿〜品川と、赤羽〜王子〜上野の線。駅の点を順に通る、線路の網の最短の道。"""
    import heapq
    from shapely import from_wkb

    c = db()
    st = {n: from_wkb(bytes(g)) for n, g in c.execute(f"select name, geom from '{ROUTE}/yamanote_stations.parquet' where operator like '%東日本%' or operator like '%East%'").fetchall()}
    ways = [np.array(from_wkb(bytes(g)).coords) for (g,) in c.execute(
        f"select geom from '{ROUTE}/yamanote_lines.parquet' where railway = 'rail' and operator like '%東日本%'").fetchall()]
    net = {}
    for w in ways:
        w = [tuple(np.round(p[:2], 6)) for p in w]
        for a, b in zip(w, w[1:]):
            d = np.hypot((a[0] - b[0]) * 0.813, a[1] - b[1])
            net.setdefault(a, []).append((b, d))
            net.setdefault(b, []).append((a, d))
    keys = np.array(list(net))
    from scipy.spatial import cKDTree  # 並んだ線路どうしが点でつながっていない所を、30 m 以内なら渡れることにする

    for i, j in cKDTree(keys * [0.813, 1]).query_pairs(0.00027):
        a, b = tuple(keys[i]), tuple(keys[j])
        d = 4 * np.hypot((a[0] - b[0]) * 0.813, a[1] - b[1]) + 1e-5
        net[a].append((b, d))
        net[b].append((a, d))

    def near(n):
        x, y = st[n].centroid.x, st[n].centroid.y
        return tuple(keys[np.hypot((keys[:, 0] - x) * 0.813, keys[:, 1] - y).argmin()])

    def path(a, b):
        best, prev, q = {a: 0}, {}, [(0, a)]
        while q:
            d, n = heapq.heappop(q)
            if n == b:
                break
            for m, e in net[n]:
                if d + e < best.get(m, 9e9):
                    best[m], prev[m] = d + e, n
                    heapq.heappush(q, (d + e, m))
        out = [b]
        while out[-1] != a:
            out.append(prev[out[-1]])
        return out[::-1]

    out = {}
    for k, names in dict(upper="品川 渋谷 新宿 池袋 板橋 赤羽".split(), lower="上野 日暮里 田端 王子 赤羽".split()).items():
        p = [near(n) for n in names]
        out[k] = [[float(x), float(y)] for a, b in zip(p, p[1:]) for x, y in path(a, b)]
        q = np.array(out[k])
        print(k, round(float(np.hypot(np.diff(q[:, 0]) * 0.813, np.diff(q[:, 1])).sum() * 111), 2), "km")
    out["stations"] = {n: [st[n].centroid.x, st[n].centroid.y] for n in ("品川", "新宿", "赤羽", "上野")}
    return out


if __name__ == "__main__":
    for n in sys.argv[1:]:
        got = globals()[n]()
        if got:
            Path(f"out/history-{n}.json").write_text(json.dumps(got, ensure_ascii=False, separators=(",", ":")))
