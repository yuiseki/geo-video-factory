"""都道府県庁から、市の名前の駅と、市で 1 番の駅までの、歩ける道のりを測る。

再現: 02 のあとに、
  OSM_PARQUET=<osm-japan-src-2026-08 の data/parquet> python3 このファイル   (01 と同じ囲みで)
道は OpenStreetMap (ODbL) の highway のうち、高速道路と工事中、立ち入り禁止を除いた線。庁舎は OSM の名前で探し、
見つからなければ 01 の CAP の概略の座標を使う。駅の点は国土数値情報の駅の線の真ん中。端は、いちばん近い道の点へ寄せる。
"""
import csv
import math
import os
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/capital-station-not-busiest"
OUT = ROOT / "projects/_ideas/capital-station-not-busiest/trial/out"
METRE = True  # way と bbox は Web メルカトルの m
SKIP = {"motorway", "motorway_link", "construction", "proposed", "raceway", "platform", "corridor", "elevator", "bus_guideway"}
import importlib.util
spec = importlib.util.spec_from_file_location("r", Path(__file__).with_name("01_rank.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def km(a, b):
    x = math.radians(b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2))
    return 6371 * math.hypot(x, math.radians(b[0] - a[0]))


def main():
    d = pd.read_parquet(CACHE / "stations.parquet")
    d["pi"] = d.pref_code.astype(int)
    c = pd.read_csv(OUT / "capital_city_stations.csv")
    pref = d.drop_duplicates("pi").set_index("pi").pref.to_dict()
    jobs = []
    for i, ((cap, la, lo), q) in enumerate(zip(r.CAP, c.itertuples()), 1):
        names = [q.first] if False else list(dict.fromkeys([q[2]] + ([q.namesake] if isinstance(q.namesake, str) else []) + {11: ["浦和"], 27: [], 40: ["天神"], 47: ["県庁前"]}.get(i, [])))
        pts = {}
        for n in names:
            x = d[(d.pi == i) & (d.name_x == n)]
            top = x.loc[x.n2024.idxmax()]
            x = x[x.grp == top.grp]
            pts[n] = (x.lat.mean(), x.lon.mean())
        jobs.append((i, cap, (float(la), float(lo)), pts))
    con = duckdb.connect()
    con.execute("set threads=2; set memory_limit='2500MB'")
    D = os.environ["OSM_PARQUET"]
    rows = []
    for i, cap, o, pts in jobs:
        al = [o] + list(pts.values())
        la, lo = [p[0] for p in al], [p[1] for p in al]
        box = [min(lo) - .025, min(la) - .02, max(lo) + .025, max(la) + .02]
        T = Transformer.from_crs(4326, 3857, always_xy=True)
        x0, y0 = T.transform(box[0], box[1])
        x1, y1 = T.transform(box[2], box[3])
        bb = f"bbox.xmin < {x1} and bbox.xmax > {x0} and bbox.ymin < {y1} and bbox.ymax > {y0}" if METRE else f"bbox.xmin < {box[2]} and bbox.xmax > {box[0]} and bbox.ymin < {box[3]} and bbox.ymax > {box[1]}"
        back = Transformer.from_crs(3857, 4326, always_xy=True).transform if METRE else (lambda x, y: (x, y))
        # 庁舎
        nm = pref[i] + "庁"
        cand = []
        for f in ("polygon", "point"):
            q = con.execute(f"select name, (bbox.xmin+bbox.xmax)/2, (bbox.ymin+bbox.ymax)/2 from read_parquet('{D}/planet_osm_{f}.parquet') where {bb} and (name = '{nm}' or name = '{nm}舎' or name like '{nm}%本庁舎' or name like '{nm}%行政庁舎' or name like '{nm}%本館' or name like '{nm}%行政棟')").fetchall()
            for n, x, y in q:
                lon, lat = back(x, y)
                cand.append((km((lat, lon), o), (lat, lon), n))
        src, off = ("概略", 0)
        if cand and min(cand)[0] < 1:
            off, o2, src = min(cand)
        else:
            o2 = o
        # 道。同じ座標の点を同じ交差点とみなす
        q = con.execute(f"select way from read_parquet('{D}/planet_osm_line.parquet') where {bb} and highway is not null and highway not in ({','.join(repr(x) for x in sorted(SKIP))}) and not (coalesce(access,'') in ('no','private') and foot is null) and coalesce(foot,'') <> 'no'").fetchall()
        ix, A = {}, []
        for (w,) in q:
            co = shapely.get_coordinates(shapely.from_wkb(bytes(w)))
            ids = [ix.setdefault((round(x, 7), round(y, 7)), len(ix)) for x, y in co]
            A += list(zip(ids, ids[1:]))
        X = np.array(list(ix))
        lon, lat = back(X[:, 0], X[:, 1])
        P, A = np.c_[lat, lon], np.array(A)
        k = math.cos(math.radians(o[0]))
        w = 6371 * np.radians(np.hypot(P[A[:, 0], 0] - P[A[:, 1], 0], (P[A[:, 0], 1] - P[A[:, 1], 1]) * k)) + 1e-9
        G = coo_matrix((w, (A[:, 0], A[:, 1])), shape=(len(P),) * 2).tocsr()
        lab = connected_components(G, directed=False)[1]
        big = lab == np.bincount(lab).argmax()
        def snap(p):
            q = np.hypot(P[:, 0] - p[0], (P[:, 1] - p[1]) * k) + np.where(big, 0, 9)
            return int(q.argmin()), 6371 * math.radians(q.min())
        s, s0 = snap(o2)
        dist = dijkstra(G, directed=False, indices=s)
        for n, p in pts.items():
            t, t0 = snap(p)
            rows.append(dict(pref=pref[i], cap=cap, station=n, road_km=round(dist[t] + s0 + t0, 2), line_km=round(km(o2, p), 2), office=src, office_shift=round(off, 2), office_lat=round(o2[0], 5), office_lon=round(o2[1], 5)))
        print(rows[-1], flush=True)
    t = pd.DataFrame(rows).sort_values("road_km")
    t.to_csv(OUT / "office_distance.csv", index=False)
    print(t.to_string())


if __name__ == "__main__":
    main()
