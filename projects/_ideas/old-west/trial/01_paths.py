"""広島、佐賀、塩田のショートの線と水面を取り出し、曲がり角と高さを測る。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/old-west/trial/01_paths.py <osm-japan-src-2026-08 の parquet のフォルダ>
入力:
  長崎街道 (R900) と西国街道 (R700): 江戸主要街道データセット edo-road-v4.gpkg (CODH、CC BY 4.0、doi:10.20676/00000452)
  宿場: 江戸宿場データセット post.geojson (CODH、CC BY 4.0、doi:10.20676/00000477)
  川、濠、駅の位置: OpenStreetMap の日本の抽出 2026-08-31 (ODbL)。公開サーバーへは問い合わせない
  標高: 地理院の標高タイル (手元に無い分だけ取る)
古代の山陽道と、塩田を通るもとの長崎街道は、線のデータが無い。資料の地名を結んだ模式の線で、この下の ANCIENT と OLD に点を置く。
出力: projects/2026/12/24/shorts-ideas/out/data/old-west-paths.json (公開リポジトリには入れない)
"""

import json
import sys
from pathlib import Path

import cv2
import duckdb
import geopandas as gpd
import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[4]
CODH = ROOT / "tmp/.cache/tokaido-post-town-stations/codh"
WORK = ROOT / "projects/2026/12/24/shorts-ideas"
sys.path.insert(0, str(WORK))
GO, BACK = (Transformer.from_crs(a, b, always_xy=True) for a, b in ((4326, 3857), (3857, 4326)))

# 広島城の資料の道すじ: 府中、中山、戸坂、(太田川)、大町、伴、大塚、石内、(利松)、平良。点は、駅、停留所、町の位置から置いた目安
ANCIENT = [(132.545, 34.392), (132.5045, 34.3926), (132.4952, 34.4076), (132.4913, 34.4382), (132.4705, 34.4614), (132.4191, 34.4699), (132.395, 34.452), (132.380, 34.420), (132.362, 34.385), (132.325, 34.358)]
AREAS = {"hiroshima": (132.30, 34.33, 132.58, 34.50, 6e4), "saga": (130.25, 33.225, 130.34, 33.275, 4e3), "shiota": (129.93, 33.05, 130.22, 33.26, 6e4)}


def flat(p):
    p = np.asarray(p, float)
    return np.stack([p[:, 0] * 111320 * np.cos(np.radians(p[:, 1].mean())), p[:, 1] * 110950], 1)


def metres(p):
    return float(np.hypot(*np.diff(flat(p), axis=0).T).sum())


def turns(p, least=60):
    """線の折れる角度が least 度以上の点の番号。"""
    d = np.diff(flat(p), axis=0)
    h = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    t = abs((np.diff(h) + 180) % 360 - 180)
    return [i + 1 for i in np.where(t >= least)[0]]


def between(p, a, b):
    i, j = (int(np.argmin(np.hypot(*(p - q).T))) for q in (a, b))
    return p[i : j + 1] if i <= j else p[j : i + 1][::-1]


def heights(p, dem, step=50):
    """線にそって step m ごとの標高。"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(flat(p), axis=0).T))]
    t = np.arange(0, d[-1], step)
    q = np.stack([np.interp(t, d, p[:, i]) for i in (0, 1)], 1)
    g, lon, lat = dem.grid(q[:, 0].min() - 0.005, q[:, 1].min() - 0.005, q[:, 0].max() + 0.005, q[:, 1].max() + 0.005)
    return t, np.array([g[np.argmin(abs(lat - y)), np.argmin(abs(lon - x))] for x, y in q])


def water(src):
    con = duckdb.connect()
    con.sql("load spatial; set memory_limit='3GB'; set threads=2")
    out = {}
    for name, (w, s, e, n, big) in AREAS.items():
        (x0, y0), (x1, y1) = GO.transform(w, s), GO.transform(e, n)
        near = f"bbox.xmax > {x0} and bbox.xmin < {x1} and bbox.ymax > {y0} and bbox.ymin < {y1}"
        back = lambda g: shapely.transform(g, lambda v: np.stack(BACK.transform(v[:, 0], v[:, 1]), 1))  # noqa: E731
        rows = con.execute(f"""select st_aswkb(way) from '{src}/planet_osm_polygon.parquet' where {near} and way_area > {big} and "natural" = 'water'""").fetchall()
        u = shapely.unary_union([shapely.make_valid(shapely.from_wkb(bytes(r[0]))) for r in rows]).simplify(2 if name == "saga" else 5)
        u = back(u)
        geoms = [g for g in getattr(u, "geoms", [u]) if g.geom_type == "Polygon"]
        ring = lambda q: [[round(a, 6), round(b, 6)] for a, b in q.coords]  # noqa: E731
        out[name] = dict(rings=[ring(q.exterior) for q in geoms], holes=[ring(h) for q in geoms for h in q.interiors])
        print(name, len(geoms), "個の水面")
        if name == "shiota":
            for river in ("塩田川", "六角川"):
                rows = con.execute(f"select st_aswkb(way) from '{src}/planet_osm_line.parquet' where {near} and waterway = 'river' and name = '{river}'").fetchall()
                g = back(shapely.line_merge(shapely.unary_union([shapely.from_wkb(bytes(r[0])) for r in rows])))
                g = max(getattr(g, "geoms", [g]), key=lambda q: q.length).simplify(0.0002)
                out[river] = [[round(a, 6), round(b, 6)] for a, b in g.coords]
                print(river, len(out[river]), "点", out[river][0], out[river][-1])
    return out


if __name__ == "__main__":
    r = gpd.read_file(CODH / "gpkg/geopackage/edo-road-v4.gpkg").set_index("numbering")
    posts = {f["properties"]["name"]: f["geometry"]["coordinates"][:2] for f in json.loads((CODH / "post.geojson").read_text())["features"] if f["properties"]["road_id"] in ("R700", "R900")}
    posts = {n: posts[n] for n in ("海田市", "広島", "廿日市", "佐賀", "牛津", "小田", "北方", "塚崎", "嬉野")}

    def clip(road, *b):
        c = r.loc[road].geometry.intersection(box(*b))
        return np.array(max(getattr(c, "geoms", [c]), key=lambda q: q.length).coords)[:, :2]

    got = dict(posts=posts, ancient=ANCIENT)
    got["saigoku"] = clip("R700", 132.25, 34.28, 132.62, 34.50).tolist()
    saga = clip("R900", 130.262, 33.22, 130.335, 33.29)
    k = turns(saga)
    first, last = k[0], k[-1]
    print("佐賀: 60 度以上の曲がり", len(k), "か所、最初から最後まで", round(metres(saga[first : last + 1])), "m")
    tight = [i for i in k if 130.2835 < saga[i][0] < 130.3145]
    print("  うち東経 130.2835〜130.3145 度", len(tight), "か所、その間の道のり", round(metres(saga[tight[0] : tight[-1] + 1])), "m")
    got["saga"] = saga.tolist()
    new = between(clip("R900", 129.95, 33.05, 130.20, 33.25), posts["小田"], posts["嬉野"])
    got["new"] = new.tolist()
    print("武雄を回る道 (小田から嬉野)", round(metres(new) / 1000, 1), "km")
    import kit  # 標高タイルを読む部品

    dem = kit.Dem(14)
    t, h = heights(new, dem)
    i = int(np.nanargmax(h))
    print("  いちばん高い所", round(float(h[i]), 1), "m、小田から", round(t[i] / 1000, 1), "km、塚崎の標高", round(float(heights(between(new, posts["塚崎"], posts["嬉野"]), dem)[1][0]), 1))
    g, lon, lat = dem.grid(132.36, 34.345, 132.53, 34.47)
    for n, (x, y) in dict(広島の宿場=posts["広島"], 戸坂=ANCIENT[3], 大町=ANCIENT[4], 伴=ANCIENT[5]).items():
        print("  標高", n, round(float(np.nanmedian(g[np.abs(lat - y) < 0.001][:, np.abs(lon - x) < 0.001])), 1), "m")
    low = cv2.morphologyEx(np.uint8(np.nan_to_num(g, nan=99) < 4) * 255, cv2.MORPH_CLOSE, np.ones((9, 9)))
    low = cv2.morphologyEx(low, cv2.MORPH_OPEN, np.ones((9, 9)))
    c = [q[:, 0] for q in cv2.findContours(low, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]]
    c = sorted(c, key=lambda q: -cv2.contourArea(q))[:12]
    c = [cv2.approxPolyDP(q, 1.5, True)[:, 0] for q in c]
    got["low"] = [[[round(float(lon[a]), 6), round(float(lat[b]), 6)] for a, b in q] for q in c if len(q) > 3]
    got["water"] = water(sys.argv[1])
    (WORK / "out/data/old-west-paths.json").write_text(json.dumps(got, ensure_ascii=False))
