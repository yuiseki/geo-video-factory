"""駅から 1 km の範囲に住む人を、2000 年・2010 年・2020 年の国勢調査メッシュで数える。

2000 年と 2010 年は 500 m 格子、2020 年は 250 m 格子。格子の中心が円の中に入れば数える。
格子の大きさの違いをならすため、2020 年は 500 m 格子に足し合わせた値も使う。
計画のころ (1960 年前後) のメッシュ人口は公開されていないので、市町村の人口で補う。
"""
import csv
import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
from shapely import contains_xy
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/muroto-missing-railway"


def center(c):
    """9 桁の地域メッシュコード (2 分の 1 メッシュ) の中心"""
    p, u, q, v, r, w, m = int(c[:2]), int(c[2:4]), int(c[4]), int(c[5]), int(c[6]), int(c[7]), int(c[8])
    lat = p / 1.5 + q / 12 + r / 120 + ((m - 1) // 2) / 240 + 1 / 480
    lon = u + 100 + v / 8 + w / 80 + ((m - 1) % 2) / 160 + 1 / 320
    return lon, lat


def half(tid):
    o = []
    for f in sorted((C / "estat" / tid).glob("*.txt")):
        for r in csv.reader(open(f, encoding="cp932", errors="replace")):
            if r[0].isdigit() and len(r[0]) == 9 and r[1].isdigit():
                o.append((*center(r[0]), int(r[1])))
    return np.array(o)


Q = duckdb.sql(f"select cast(code as varchar), lon, lat, pop from '{ROOT}/tmp/.cache/sunless-villages/mesh250.parquet' where lon between 133.4 and 134.8 and lat between 33.1 and 34.2").fetchall()
agg = {}
for c, x, y, p in Q:
    agg[c[:9]] = agg.get(c[:9], 0) + p
P = {
    "T000386": half("T000386"),
    "T000609": half("T000609"),
    "2020": np.array([(*center(c), p) for c, p in agg.items()]),
}
duckdb.sql("load spatial")
muni = {n: shape(json.loads(g)) for n, g in duckdb.sql(f"select name, st_asgeojson(geometry) from '{sys.argv[1]}' where code5 in ('39202', '39301', '39302')").fetchall()}
print("市町村の合計 (どの年の表かの確かめ)")
for n, g in muni.items():
    print(n, {y: int(a[contains_xy(g, a[:, 0], a[:, 1]), 2].sum()) for y, a in P.items()})

L = json.load(open(C / "lines.json"))
st = {}
for f in json.load(open(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"))["features"]:
    p = f["properties"]
    if p["N02_003"] in ("阿佐東線", "阿佐線"):
        g = f["geometry"]["coordinates"]
        st[p["N02_005"]] = tuple(g[len(g) // 2])
print("N02 の駅", list(st))
M = json.load(open(C / "model.json"))["stops"]
NEW = {"野根": M["野根"], "佐喜浜": M["佐喜浜"], "室戸": M["室戸"], "吉良川": M["吉良川"], "羽根": M["羽根"]}
WEST = ["奈半利", "田野", "安田", "唐浜", "下山", "伊尾木", "安芸", "あき総合病院前", "球場前", "穴内", "赤野", "和食", "西分", "夜須", "香我美", "あかおか", "よしかわ", "のいち", "立田", "後免町", "後免"]
EAST = ["海部", "宍喰", "甲浦"]


def within(pts, a, r=1.0):
    k = math.cos(math.radians(33.4))
    d = np.min([np.hypot((a[:, 0] - x) * k, a[:, 1] - y) * 111.2 for x, y in pts], axis=0)
    return int(a[d <= r, 2].sum())


miss = [s for s in WEST + EAST if s not in st]
print("座標の無い駅", miss)
GR = {"途切れた区間 5 か所": NEW, "東 海部-甲浦": {s: st[s] for s in EAST if s in st}, "西 奈半利-安芸": {s: st[s] for s in WEST[:7] if s in st}, "西 奈半利-後免": {s: st[s] for s in WEST if s in st}}
print("駅から 1 km (重なりは 1 回だけ数える)")
for g, s in GR.items():
    print(g, len(s), "駅", {y: within(list(s.values()), a) for y, a in P.items()})
print("1 か所ずつ")
for g in list(GR)[:3]:
    for n, q in GR[g].items():
        print(" ", n, {y: within([q], a) for y, a in P.items()})
road = [p for p in L["海岸"]][::5]
print("甲浦-奈半利の国道55号から 1 km", {y: within(road, a) for y, a in P.items()})
print("後免-奈半利の線路から 1 km", {y: within(L["後免奈半利"][::3], a) for y, a in P.items()})
