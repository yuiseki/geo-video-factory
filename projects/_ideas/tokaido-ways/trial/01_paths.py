"""「東海道の道すじはなぜ？」のショートの線を取り出す。鉄道のデータは使わない。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/tokaido-ways/trial/01_paths.py
入力 (どちらも projects/_ideas/tokaido-post-town-stations/trial の 01 と 02 の手順で、手元に置いた物):
  東海道: 江戸主要街道データセット edo-road-v4.gpkg (CODH、CC BY 4.0、doi:10.20676/00000452)
  姫街道と宇津ノ谷峠の道: OpenStreetMap の手元の抽出 (2026-08-31、ODbL)。公開サーバーへは問い合わせない
姫街道は、名前か別名に「姫街道」「本坂通」と付いた道を優先して、見付宿から御油宿までつないだ線。名前の付いていない区間は近い道で補うので、目安。
出力: projects/2026/12/24/shorts-ideas/out/data/tw-paths.json (公開リポジトリには入れない)
"""

import csv
import json
import subprocess
import tempfile
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
from shapely.geometry import box, shape
from shapely.ops import linemerge

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/tokaido-post-town-stations"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data/tw-paths.json"
POSTS = ROOT / "projects/_ideas/tokaido-post-town-stations/research/posts.csv"


def km(p):
    p = np.asarray(p)
    d = np.diff(p, axis=0) * [111.32 * np.cos(np.radians(p[:, 1].mean())), 110.95]
    return float(np.hypot(*d.T).sum())


def roads(bbox):
    """範囲の中の道 (点の列, 属性)。"""
    with tempfile.TemporaryDirectory() as d:
        cut, hw, out = (f"{d}/{n}" for n in ("cut.osm.pbf", "hw.osm.pbf", "hw.geojsonl"))
        subprocess.run(["osmium", "extract", "-s", "simple", "-b", bbox, "-o", cut, CACHE / "osm/tokaido.osm.pbf"], check=True)
        subprocess.run(["osmium", "tags-filter", "-o", hw, cut, "w/highway"], check=True)
        subprocess.run(["osmium", "export", hw, "-f", "geojsonseq", "-x", "print_record_separator=false", "--geometry-types=linestring", "-o", out], check=True)
        return [(f["geometry"]["coordinates"], f["properties"]) for f in map(json.loads, open(out))]


def hime(start, end):
    g = nx.Graph()
    skip = {"motorway", "motorway_link", "steps", "construction", "proposed", "corridor", "platform", "cycleway"}
    named = 0.0
    for c, p in roads("137.28,34.65,137.90,34.90"):
        if p.get("highway") in skip:
            continue
        hit = any(w in p.get(k, "") for k in ("name", "alt_name", "old_name", "historic") for w in ("姫街道", "本坂通"))
        for a, b in zip(c[:-1], c[1:]):
            d = km([a, b])
            w = d * (0.15 if hit else 1.0 if p["highway"] != "track" else 1.5)
            if not g.has_edge(tuple(a), tuple(b)) or g[tuple(a)][tuple(b)]["w"] > w:
                g.add_edge(tuple(a), tuple(b), w=w, d=d, hit=hit)
    g = g.subgraph(max(nx.connected_components(g), key=len))
    n = np.array(g.nodes)
    ends = [tuple(n[np.hypot(*(n - q).T).argmin()]) for q in (start, (137.4933, 34.7989), end)]  # 本坂峠を通す
    path = nx.shortest_path(g, ends[0], ends[1], "w") + nx.shortest_path(g, ends[1], ends[2], "w")[1:]
    named = sum(g[a][b]["d"] for a, b in zip(path[:-1], path[1:]) if g[a][b]["hit"])
    print(f"姫街道 {km(path):.1f} km、名前の付いた区間 {named:.1f} km")
    return path


def merged(rows):
    g = linemerge([shape(dict(type="LineString", coordinates=c)) for c in rows])
    return [list(map(list, q.coords)) for q in getattr(g, "geoms", [g])]


if __name__ == "__main__":
    posts = {x["name"]: (float(x["lon"]), float(x["lat"])) for x in csv.DictReader(open(POSTS)) if x["lon"]}
    r = gpd.read_file(CACHE / "codh/gpkg/geopackage/edo-road-v4.gpkg")
    line = r[r.numbering == "R001"].geometry.iloc[0]
    clip = lambda *b: max(getattr((c := line.intersection(box(*b))), "geoms", [c]), key=lambda q: q.length)  # noqa: E731
    got = {k: [list(q[:2]) for q in clip(*b).coords] for k, b in dict(
        ukishima=(138.62, 35.05, 138.93, 35.20), hamana=(137.27, 34.6, 137.90, 34.9), utsunoya=(138.27, 34.90, 138.34, 34.97)).items()}  # fmt: skip
    for k in got:
        print(k, len(got[k]), "点", got[k][0], got[k][-1])
    got["hime"] = hime(posts["見付"], posts["御油"])
    pass_ = roads("138.27,34.90,138.34,34.97")
    for key, test in dict(
        tsuta=lambda p: p.get("name") == "蔦の細道",
        meiji=lambda p: "明治トンネル" in p.get("name", ""),
        taisho=lambda p: "大正トンネル" in p.get("name", ""),
        route1=lambda p: p.get("name") == "国道1号" and p.get("tunnel") == "yes",
    ).items():
        got[key] = merged([c for c, p in pass_ if test(p)])
        print(key, [(round(km(q) * 1000), [round(v, 4) for v in q[0] + q[-1]]) for q in got[key]])
    got["posts"] = {n: posts[n] for n in "三島 沼津 原 吉原 蒲原 府中 丸子 岡部 見付 浜松 舞阪 新居 白須賀 二川 吉田 御油".split()}
    OUT.write_text(json.dumps(got, ensure_ascii=False))
