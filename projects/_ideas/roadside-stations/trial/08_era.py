"""登録の時期ごとに、場所の性質がどう変わったかを見る。手順は 06 と同じ囲みで python3 <このファイル>。入力は data/places.parquet"""
import re, pandas as pd
s = pd.read_parquet("tmp/.cache/roadside-stations/data/places.parquet")
def fy(t):
    a = re.match(r"([HR])(\d+)\.(\d+)", t); return int(a[2]) + (1988 if a[1] == "H" else 2018) - (int(a[3]) < 4)
s["fy"] = s.ym.map(fy); s["era"] = pd.cut(s.fy, [1992, 2000, 2010, 2020, 2030], labels=["1993-2000", "2001-2010", "2011-2020", "2021-"])
g = s.groupby("era", observed=True); t = g[["did", "pop5", "elev", "coast", "rail"]].median().round(1); t["n"] = g.size(); t["DID の 3km 以内 %"] = g.did.apply(lambda x: round((x < 3).mean() * 100, 1)); t["国道 150m 以内 %"] = g.d_trunk.apply(lambda x: round((x < .15).mean() * 100, 1)); print(t.to_string())
print("海が見える 5km を県ごとに多い順", s.groupby("pref").sea5.agg(["sum", "size"]).sort_values("sum").tail(6)[::-1].to_string())
i = s.set_index("name"); print(i.loc[["川口・あんぎょう", "いちかわ", "八王子滝山", "川場田園プラザ", "掛合の里"], ["lat", "lon", "did", "pop5"]])
