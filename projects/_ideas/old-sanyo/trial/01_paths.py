"""神戸、福山と尾道、岡山のショートの線を取り出し、長さを測る。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/old-sanyo/trial/01_paths.py
入力: 江戸主要街道データセット edo-road-v4.gpkg の西国街道 (CODH、CC BY 4.0、doi:10.20676/00000452)。置き方は projects/_ideas/tokaido-post-town-stations/trial の 01 と 02。
徳川道、古代の山陽道、付け替える前の岡山の山陽道は、線のデータが無い。資料に出る地名を順に結んだ模式の線。
地名の位置は、江戸宿場データセット (CODH、doi:10.20676/00000477)、国土数値情報の駅 (N02-25)、OpenStreetMap の地名 (2026-08-31 の抽出) で確かめた目安。
出力: projects/2026/12/24/shorts-ideas/out/data/os-paths.json (公開リポジトリには入れない)
"""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "tmp/.cache/tokaido-post-town-stations/codh/gpkg/geopackage/edo-road-v4.gpkg"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data/os-paths.json"

AT = dict(
    # 神戸。東から西
    石屋川=(135.2500, 34.7135), 杣谷峠=(135.2099, 34.7418), 桜谷=(135.1959, 34.7414), 森林植物園=(135.1760, 34.7400), 小部=(135.1520, 34.7330),
    鈴蘭台の西=(135.1342, 34.7290), 藍那=(135.1181, 34.7325), 白川=(135.1013, 34.7043), 高塚山=(135.0620, 34.6900), 長坂=(135.0357, 34.6770),
    大蔵谷=(135.0055, 34.6455), 居留地=(135.1935, 34.6885),
    # 備後。東から西
    高屋=(133.4320, 34.5831), 神辺=(133.3814, 34.5421), 国分寺=(133.3900, 34.5640), 駅家=(133.3253, 34.5489), 新市=(133.2705, 34.5539), 府中=(133.2366, 34.5683),
    御調=(133.1465, 34.5134), 本郷=(132.9840, 34.4097), 今津=(133.2517, 34.4512), 尾道=(133.2033, 34.4104), 三原=(133.0821, 34.4014),
    # 岡山。東から西
    藤井=(134.0055, 34.6946), 国府市場=(133.9652, 34.6921), 中島=(133.9432, 34.6870), 三野=(133.9340, 34.6920), 一宮=(133.8637, 34.6791),
    二本松=(133.9590, 34.6731), 森下=(133.9421, 34.6628), 京橋=(133.9321, 34.6581), 矢坂=(133.8816, 34.6758), 岡山城=(133.9363, 34.6648),
)  # fmt: skip
SKETCH = dict(
    tokugawa="石屋川 杣谷峠 桜谷 森林植物園 小部 鈴蘭台の西 藍那 白川 高塚山 長坂 大蔵谷",
    kodai="高屋 国分寺 駅家 新市 府中 御調 本郷",
    kita="藤井 国府市場 中島 三野 一宮",
)


def km(p):
    p = np.asarray(p, float)
    d = np.diff(p, axis=0) * [111.32 * np.cos(np.radians(p[:, 1].mean())), 110.95]
    return float(np.hypot(*d.T).sum())


def part(p, a, b):
    """線のうち、2 つの地名のいちばん近い点の間 (a から b の向き)。"""
    i, j = (int(np.argmin(np.hypot(*((p - AT[n]) * [0.82, 1]).T))) for n in (a, b))
    for n, k in ((a, i), (b, j)):
        print(f"  {n} から街道の線まで {km([AT[n], p[k]]):.2f} km")
    return p[i : j + 1] if i <= j else p[j : i + 1][::-1]


if __name__ == "__main__":
    r = gpd.read_file(SRC)
    road = r[r.numbering == "R700"].geometry.iloc[0]
    got = {k: [AT[n] for n in v.split()] for k, v in SKETCH.items()}
    for k, b, ends in (("kobe", (134.90, 34.55, 135.40, 34.80), ("石屋川", "大蔵谷")), ("bingo", (132.90, 34.3, 133.55, 34.65), ("高屋", "本郷")), ("okayama", (133.78, 34.6, 134.12, 34.75), ("藤井", "一宮"))):
        c = road.intersection(box(*b))
        w = np.array(max(getattr(c, "geoms", [c]), key=lambda q: q.length).coords)[:, :2]
        print(k)
        q = part(w, *ends)
        print(f"  {ends[0]} から {ends[1]} まで、街道 {km(q):.1f} km、まっすぐ {km([q[0], q[-1]]):.1f} km")
        got[k], got[k + "-long"] = q.tolist(), w[::-1].tolist()
    print(f"徳川道の模式の線 {km(got['tokugawa']):.1f} km (資料は 34 km)")
    sea = np.array(got["bingo"])
    print(f"御調の市村から、海ぞいの街道のいちばん近い点まで {min(km([AT['御調'], q]) for q in sea):.1f} km")
    x = sea[np.argmin(abs(sea[:, 0] - AT["府中"][0]))]
    print(f"府中から真南の街道まで {km([AT['府中'], x]):.1f} km")
    got["at"] = AT
    OUT.write_text(json.dumps(got, ensure_ascii=False))
