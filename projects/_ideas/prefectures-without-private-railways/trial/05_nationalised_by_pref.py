"""国が買った線路 (いまも JR の在来線として残る分) を、県ごとに足す。

再現の手順: 03_origin.py を先に実行し、JP_PREF = jp-admin-2026-09 の prefectures.parquet を指して、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env JP_PREF=... python3 projects/_ideas/prefectures-without-private-railways/trial/05_nationalised_by_pref.py
線分は短いので、線分の真ん中の点が入る県に全部を足す (県境の誤差は 1 km 前後)。
"""
import os
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/prefectures-without-private-railways"
OUT = ROOT / "projects/_ideas/prefectures-without-private-railways/research"
o = gpd.read_parquet(CACHE / "origin.parquet").to_crs(4326)
p = gpd.read_parquet(os.environ["JP_PREF"], columns=["pref_code", "pref", "geometry"]).to_crs(4326)
o["geometry"] = o.geometry.interpolate(0.5, normalized=True)
j = gpd.sjoin(o, p, predicate="within").drop_duplicates(subset=["km", "geometry"])
j["era"] = pd.cut(j.yr.astype(int), [-1, 0, 1907, 1941, 1944], labels=["other", "1906", "1917_41", "1943_44"])
t = j.pivot_table(index=["pref_code", "pref"], columns="era", values="km", aggfunc="sum", observed=True).fillna(0).round(1).reset_index()
now = pd.read_csv(OUT / "now.csv", dtype={"pc": str})
t["private_now"] = t.pref.map(now.set_index("pref").A_km)
t["bought_share"] = ((t["1906"] + t["1917_41"] + t["1943_44"]) / (t["1906"] + t["1917_41"] + t["1943_44"] + t["other"]) * 100).round(1)
t.to_csv(OUT / "nationalised-by-pref.csv", index=False)
print(t.to_string(index=False))
z = t.private_now < .05
for n, d in (("いま無い県", t[z]), ("いま有る県", t[~z])):
    print(n, len(d), "1906〜07 年に買われた線がある県", (d["1906"] > 1).sum(), "真ん中 km", d["1906"].median(), " 1943〜44 年", (d["1943_44"] > 1).sum())
