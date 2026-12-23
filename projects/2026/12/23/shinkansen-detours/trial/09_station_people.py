"""People living within 1 km of every Shinkansen station, and how often a line crosses a prefecture border.

問い: 新幹線の駅のうち、駅から 1 km に住む人がいちばん少ない駅はどこか。東京駅は何番目か。
      東北新幹線は、県境を何回越えるか。
データ: 05_detours_nationwide.py の shinkansen_tracks.json (OSM 2026-08-31。西九州新幹線は両端の 2 駅だけ)、
      令和 2 年国勢調査 250 m メッシュの人口 (HF_DATA/estat-census-mesh-250m-2020)、県の形 (HF_DATA/jp-admin-2026-09)
方法: 250 m メッシュの中心が駅から 1 km 以内にある升の人口を足す。升を割って按分はしない (粗い見積もり)。
出力: 標準出力、tmp/.cache/route-terrain/shinkansen_station_people.json、trial/out/s_station_people*.png
使い方: HF_DATA=<公開データセットの親フォルダ> systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely --with pyarrow python -I 09_station_people.py
"""
import json
import os
import pathlib
import sys

import duckdb
import pyarrow.parquet as pq
import shapely
from PIL import ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shortsfig import CORAL, ICE, WHITE, blank, label, save  # noqa: E402
from terrain import REPO  # noqa: E402

HF = pathlib.Path(os.environ["HF_DATA"])
CACHE, OUT = REPO / "tmp/.cache/route-terrain", HERE / "out"
tracks = json.loads((CACHE / "shinkansen_tracks.json").read_text())

stations = {}
for line, t in tracks.items():
    for name, (lon, lat, _) in t["stations"].items():
        stations.setdefault(name, [lon, lat, []])[2].append(line)

c = duckdb.connect()
c.execute("set memory_limit='4GB'; set threads=2")
c.execute("create table st(name varchar, lon double, lat double)")
c.executemany("insert into st values (?, ?, ?)", [(n, v[0], v[1]) for n, v in stations.items()])
mesh = HF / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
# KEY_CODE は 10 桁。8 桁の 3 次メッシュを、2 回、2x2 に割る (1 南西、2 南東、3 北西、4 北東)。
c.execute(f"""create table m as
  select lat0 + (case when h in (3, 4) then 1 else 0 end) / 240.0 + (case when q in (3, 4) then 1 else 0 end) / 480.0 + 1 / 960.0 lat,
         lon0 + (case when h in (2, 4) then 1 else 0 end) / 160.0 + (case when q in (2, 4) then 1 else 0 end) / 320.0 + 1 / 640.0 lon, p
  from (select cast(substr(k, 1, 2) as int) / 1.5 + cast(substr(k, 5, 1) as int) / 12.0 + cast(substr(k, 7, 1) as int) / 120.0 lat0,
               cast(substr(k, 3, 2) as int) + 100 + cast(substr(k, 6, 1) as int) / 8.0 + cast(substr(k, 8, 1) as int) / 80.0 lon0,
               cast(substr(k, 9, 1) as int) h, cast(substr(k, 10, 1) as int) q, p
        from (select KEY_CODE k, try_cast(T001102001 as int) p from '{mesh}') where p > 0 and length(k) = 10)""")
rows = c.execute("""select name, coalesce(sum(p), 0) from st left join m
  on abs(m.lat - st.lat) < 0.0095 and abs(m.lon - st.lon) < 0.0125
  and 2 * 6371.0088 * asin(sqrt(pow(sin(radians(m.lat - st.lat) / 2), 2)
      + cos(radians(st.lat)) * cos(radians(m.lat)) * pow(sin(radians(m.lon - st.lon) / 2), 2))) <= 1.0
  group by name order by 2""").fetchall()
people = {n: int(p) for n, p in rows}
rank = sorted(people.items(), key=lambda kv: kv[1])
print("駅の数", len(rank))
print("少ない順:", rank[:8])
print("多い順:", rank[-5:][::-1])
for n in ("東京", "岐阜羽島", "品川", "新横浜", "奥津軽いまべつ", "七戸十和田"):
    print(n, people[n], "少ない順で", [k for k, _ in rank].index(n) + 1, "番目")

# 県境を越える回数: 線路を順にたどり、県が変わった回数を数える。
table = pq.ParquetFile(HF / "jp-admin-2026-09/data/prefectures.parquet").read(columns=["pref", "geometry"]).to_pydict()
prefs = {n: shapely.from_wkb(g) for n, g in zip(table["pref"], table["geometry"])}
for g in prefs.values():
    shapely.prepare(g)
crossings = {}
for line, t in tracks.items():
    seq = []
    for x, y, km in t["track"]:
        p = next((n for n, g in prefs.items() if g.contains(shapely.Point(x, y))), None)
        if p and (not seq or seq[-1][0] != p):
            seq.append((p, round(km, 1)))
    crossings[line] = seq
    print(line, "県境を越える回数", len(seq) - 1, "通る県", len({p for p, _ in seq}), seq)
(CACHE / "shinkansen_station_people.json").write_text(json.dumps(dict(people=people, crossings=crossings), ensure_ascii=False, indent=1))


def bars(text):
    img = blank()
    d = ImageDraw.Draw(img)
    pick = rank[:4] + [("東京", people["東京"]), ("岐阜羽島", people["岐阜羽島"]), ("品川", people["品川"])]
    top = max(p for _, p in pick)
    for i, (n, p) in enumerate(pick):
        y = 250 + i * 100
        color = CORAL if n == "東京" else ICE
        d.rounded_rectangle([420, y - 28, 420 + max(6, 430 * p / top), y + 28], 8, fill=color)
        if text:
            label(d, (400, y), n, 46, WHITE, "rm")
            label(d, (436 + max(6, 430 * p / top), y), f"{p:,}", 46, color, "lm")
    if text:
        label(d, (505, 140), "駅から 1 km に住む人", 54, WHITE)
    return img


for text in (False, True):
    save(bars(text), OUT, f"s_station_people{'' if text else '_base'}.png")


# 県境を越える所の地図。東北新幹線の全体と、宮城県と岩手県を行き来する一関の南。
from shortsfig import View, dot, line, relief  # noqa: E402
from terrain import Dem  # noqa: E402

track = tracks["東北"]["track"]


def at(km):
    return min(track, key=lambda p: abs(p[2] - km))[:2]


def outline(d, view, name, color=WHITE, width=4):
    g = prefs[name]
    for poly in getattr(g, "geoms", [g]):
        pts = [view.xy(x, y) for x, y in poly.exterior.coords[::3]]
        if len(pts) > 2:
            d.line(pts + pts[:1], fill=color, width=width)


def borders(view, zoom, high, names, text, title):
    img = relief(view, Dem(zoom), high=high)
    d = ImageDraw.Draw(img)
    for n in names:
        outline(d, view, n)
    line(d, [view.xy(x, y) for x, y, _ in track], ICE, 9)
    for _, km in crossings["東北"][1:]:
        dot(d, view.xy(*at(km)), CORAL, 15)
    if text:
        label(d, (505, 210), title, 54, WHITE)
    return img


VIEWS = {
    "s_tohoku_borders": (View(138.6, 35.4, 142.6, 41.1), 8, 2000, [p for p, _ in crossings["東北"]], "県境を 13 回 越える"),
    "s_tohoku_borders_ichinoseki": (View(140.95, 38.75, 141.3, 39.0), 12, 500, ["宮城県", "岩手県"], "宮城と岩手を 3 回"),
    "s_tohoku_borders_shiroishi": (View(140.4, 37.85, 140.75, 38.1), 12, 800, ["福島県", "宮城県"], "福島と宮城を 3 回"),
}
for name, (view, zoom, high, names, title) in VIEWS.items():
    for text in (False, True):
        save(borders(view, zoom, high, sorted(set(names)), text, title), OUT, f"{name}{'' if text else '_base'}.png")
