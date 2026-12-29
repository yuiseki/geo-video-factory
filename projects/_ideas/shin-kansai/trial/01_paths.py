"""浜松、山崎、敦賀のショートの線を取り出す。鉄道は国土数値情報 N02-25 (CC BY 4.0)、川と湖と湿地は OpenStreetMap の日本の抽出 2026-08-31 (ODbL)。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-kansai/trial/01_paths.py <planet_osm_polygon.parquet>
出力: projects/2026/12/24/shorts-ideas/out/data/line-shapes-sk-*.json
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("january", Path(__file__).resolve().parents[2] / "line-shapes/trial/04_january.py")
J = importlib.util.module_from_spec(spec)
spec.loader.exec_module(J)
P, CENTRAL, WEST = J.P, J.CENTRAL, J.WEST

JOBS = {
    "sk-hamamatsu": ("東海道新幹線", CENTRAL, ["掛川", "浜松", "豊橋"]),
    "sk-hamamatsu-old": ("東海道線", CENTRAL, ["磐田", "天竜川", "浜松", "高塚", "舞阪", "弁天島", "新居町"]),
    "sk-yamazaki": ("東海道新幹線", CENTRAL, ["京都", "新大阪"]),
    "sk-yamazaki-hankyu": ("京都線", "阪急電鉄", ["長岡天神", "西山天王山", "大山崎", "水無瀬", "上牧", "高槻市"]),
    "sk-yamazaki-old": ("東海道線", WEST, ["京都", "長岡京", "山崎", "島本", "高槻", "新大阪"]),
    "sk-nakaikemi": ("北陸新幹線", WEST, ["越前たけふ", "敦賀"]),
    "sk-nakaikemi-old": ("ハピラインふくい線", "ハピラインふくい", ["敦賀", "今庄"]),
}


def flat(p, o):
    """o を原点にした km の平面。"""
    p = np.array(p, float)
    return np.stack([(p[:, 0] - o[0]) * 111.32 * np.cos(np.radians(o[1])), (p[:, 1] - o[1]) * 110.95], 1)


def even(p, step=0.05):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.arange(0, d[-1], step)
    return np.stack([np.interp(t, d, p[:, i]) for i in (0, 1)], 1)


def measure(got):
    # 浜松: 天竜川の手前 (東経 137.84) と浜名湖 (137.62) を直線で結び、駅がそこからどれだけ離れるか
    p = flat(got["sk-hamamatsu"][0], (137.735, 34.70))
    s = flat([got["sk-hamamatsu"][1]["浜松"]], (137.735, 34.70))[0]
    x = flat([(137.84, 34.7), (137.62, 34.7)], (137.735, 34.70))[:, 0]
    a, b = (p[np.argmin(abs(p[:, 0] - v))] for v in x)
    d = (b - a) / np.hypot(*(b - a))
    print("浜松駅と、前後を結ぶ直線の間", round(float(d[0] * (s - a)[1] - d[1] * (s - a)[0]), 2), "km")
    # 山崎: 新幹線と阪急の線の間が 60 m より狭い所
    o = (135.67, 34.88)
    q, h = even(flat(got["sk-yamazaki"][0], o)), even(flat(got["sk-yamazaki-hankyu"][0], o), 0.01)
    gap = np.array([np.hypot(*(h - v).T).min() for v in q])
    for w in (0.03, 0.04, 0.06, 0.1):
        k = np.where(gap < w)[0]
        print(f"阪急との間が {w * 1000:.0f} m より狭い所", round(len(k) * 0.05, 2), "km", q[k[0]].round(2), q[k[-1]].round(2))


AREAS = {  # 名前: (西, 南, 東, 北, 残す広さ m2)
    "sk-hamamatsu-water": (137.55, 34.64, 137.88, 34.80, 4e5),
    "sk-yamazaki-water": (135.58, 34.83, 135.75, 34.95, 1e5),
    "sk-nakaikemi-wetland": (136.07, 35.645, 136.11, 35.675, 1e4),
}


def water(src, got):
    import duckdb
    import shapely
    from pyproj import Transformer

    go, back = (Transformer.from_crs(a, b, always_xy=True) for a, b in ((4326, 3857), (3857, 4326)))
    con = duckdb.connect()
    con.sql("load spatial")
    for name, (w, s, e, n, big) in AREAS.items():
        (x0, y0), (x1, y1) = go.transform(w, s), go.transform(e, n)
        what = "name = '中池見湿地'" if "wetland" in name else "\"natural\" = 'water'"
        rows = con.execute(
            f"""select st_aswkb(way) from '{src}' where bbox.xmax > {x0} and bbox.xmin < {x1} and bbox.ymax > {y0} and bbox.ymin < {y1}
            and way_area > {big} and {what}"""
        ).fetchall()
        u = shapely.unary_union([shapely.from_wkb(bytes(r[0])) for r in rows]).simplify(3)
        u = shapely.transform(u, lambda v: np.stack(back.transform(v[:, 0], v[:, 1]), 1))
        geoms = list(getattr(u, "geoms", [u]))
        ring = lambda q: [[round(a, 6), round(b, 6)] for a, b in q.coords]  # noqa: E731
        J.save(name, rings=[ring(q.exterior) for q in geoms], holes=[ring(h) for q in geoms for h in q.interiors])
        print(name, len(rows), "個の面", tuple(round(v, 4) for v in u.bounds))
        if "wetland" in name:
            o = (136.09, 35.66)
            a = shapely.unary_union([shapely.Polygon(flat(q.exterior.coords, o)) for q in geoms])
            b = shapely.LineString(flat(got["sk-nakaikemi"][0], o))
            print("湿地の広さ", round(a.area, 3), "km2、線路までのいちばん短い距離", round(a.distance(b) * 1000), "m")


if __name__ == "__main__":
    rail = json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]
    stations = json.loads((P.N02 / "N02-25_Station.geojson").read_text())["features"]
    got = {}
    for name, (line, owner, names) in JOBS.items():
        at = {}
        for f in stations:
            q, c = f["properties"], f["geometry"]["coordinates"]
            if q["N02_003"] == line and q["N02_004"] == owner and q["N02_005"] in names:
                at[q["N02_005"]] = c[len(c) // 2]
        p = P.route(P.graph(rail, [line], owner), [at[n] for n in names])
        got[name] = p, at
        print(name, f"{len(p)} 点、線路 {J.length(p):.1f} km、直線 {P.km(p[0], p[-1]):.1f} km")
        J.save(name, line=dict(path=p, km=J.length(p), straight=P.km(p[0], p[-1]), stations={n: at[n] for n in names}))
    measure(got)
    water(sys.argv[1], got)
