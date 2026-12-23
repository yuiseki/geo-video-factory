"""市区町村の面と 2020 年国勢調査の人口を用意する。最初に実行する。
入力: jp-admin-2026-09 の municipalities.parquet (場所は第 1 引数)。政令市は区の面だけを残し、city は市の名でまとめる。東京 23 区は区ごと。"""
import sys, geopandas as gpd
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "tmp/.cache/arcade-shopping-streets"
m = gpd.read_parquet(sys.argv[1])[["pref","city","ward","name","code5","population","geometry"]].copy()
m["ward"] = m.ward.fillna(""); m["city"] = m.city.where(m.city.notna() & (m.city != ""), m.name)
wd = set(map(tuple, m[m.ward != ""][["pref","city"]].drop_duplicates().values))
m = m[[not (w == "" and (p, c) in wd) for p, c, w in zip(m.pref, m.city, m.ward)]].to_crs(4326)
m.to_parquet(C / "muni.parquet"); print(len(m), m.population.sum())
