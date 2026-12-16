"""全国の数: 01 と 02 の出力から、沿道の人口が多い (500 m マスの平均 2000 人以上) まっすぐな道 1 km 以上のうち、
朝日か夕日が道の真正面に来る日がある道の数と、月ごとの数 (平らな地平線)。
使い方: uv run --no-project --python-preference only-managed --with pandas --with pyarrow python -I 05_counts.py
"""
import pathlib

import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/street-sunrise-day"
st = pd.read_parquet(C / "streets.parquet")
ev = pd.read_parquet(C / "streets_dates.parquet")
u = st[st.pop500_mean >= 2000]
eu = ev[ev.pop500_mean >= 2000]
print("1 km 以上のまっすぐな道 (重複除去後):", len(st))
print("そのうち沿道の人口が多い道:", len(u), " 2 km 以上:", int((u.length_km >= 2).sum()))
print("朝日か夕日が並ぶ日がある道:", eu.comp.nunique(), f"({eu.comp.nunique()/len(u):.1%})")
print("朝日が並ぶ道:", eu[eu.kind == 'rise'].comp.nunique(), " 夕日が並ぶ道:", eu[eu.kind == 'set'].comp.nunique())
print("月ごとの、並ぶ日の数 (朝日と夕日の合計):")
print(eu.groupby(["month", "kind"]).size().unstack(fill_value=0).to_string())
jm = eu[(eu.month <= 3)]
print("1〜3 月に並ぶ日がある道:", jm.comp.nunique(), " うち 2 km 以上:", jm[jm.length_km >= 2].comp.nunique())
