"""国の鉄道統計年報 (2024 年度) と N02 の線で、電化の割合を会社ごと、県ごとに出す。

再現の手順: 鉄道統計年報 [令和6年度] https://www.mlit.go.jp/tetudo/tetudo_tk1_000077.html の
  (4) 営業キロ及び走行キロ表 002047410.xlsx と (14) 電路設備表 002047422.xlsx を $C/nenpo に置く。02_rank.py のあとに
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
年報の割合は、電車線こう長 (複線でも 1 倍) を旅客の年度末営業キロで割った値。線路を持つ会社と走らせる会社が違うと 100 % を超える所がある。
出力: research/prefectures.csv、research/operators.csv
"""
from pathlib import Path
import geopandas as gpd, openpyxl, pandas as pd
C = Path("tmp/.cache/towns-without-electric-trains"); R = Path(__file__).resolve().parents[1] / "research"
def rows(n):
    return [r for r in openpyxl.load_workbook(C / f"nenpo/{n}.xlsx", read_only=True).worksheets[0].iter_rows(values_only=True)]
num = lambda v: v if isinstance(v, (int, float)) else 0
a = {str(r[0]).strip(): r for r in rows("002047410")[7:] if r[0] and r[1] is None}
b = {str(r[0]).strip(): r for r in rows("002047422")[5:] if r[0] and r[1] is None}
o = pd.DataFrame([dict(op=k, km=num(r[2]), wire=num(b[k][9]) if k in b else 0, ec=num(r[8]), dc=num(r[9])) for k, r in a.items() if num(r[2]) > 0])
o["share"] = (o.wire / o.km * 100).round(1); o.to_csv(R / "operators.csv", index=False)
print(o[o.op.str.contains("旅客鉄道|計")].to_string())
print("電車線があるのに電車が自分の線を走らない会社\n", o[(o.wire > 1) & (o.ec == 0)].to_string())
print("気動車が電車より多く走る会社 (電車線あり)\n", o[(o.wire > 1) & (o.dc > o.ec)].to_string())
s = gpd.read_parquet(C / "sections.parquet").set_crs(4326, allow_override=True)
s["cls"] = s.biz.map({"1": "新幹線", "2": "JR 在来線", "3": "公営", "4": "民営", "5": "第三セクター"})
def show(d, k):
    q = d.groupby(k).apply(lambda x: pd.Series(dict(km=x.km.sum(), el=x.km[x.elec == 1].sum())), include_groups=False); q["share"] = q.el / q.km * 100; return q
print(show(s, "cls").round(1)); x = s[s.biz != "1"]; print("新幹線を除く", x.km.sum(), x.km[x.elec == 1].sum() / x.km.sum())
print("N02 全体", s.km.sum(), s.km[s.elec == 1].sum() / s.km.sum())
print(show(s[s.op.str.contains("旅客鉄道") & (s.biz == "2")], "op").round(1))
g = gpd.read_parquet(C / "muni.parquet")
# 県への割り振り: 線を約 100 m ごとの点に分け、点が入る市町村の県へ長さを配る
import numpy as np, shapely
P, idx, w = [], [], []
for n, (geom, km) in enumerate(zip(s.geometry.values, s.km)):
    k = max(1, int(km * 10)); P.append(shapely.line_interpolate_point(geom, (np.arange(k) + .5) / k, normalized=True)); idx += [n] * k; w += [km / k] * k
d = gpd.GeoDataFrame(s[["line", "op", "biz", "elec"]].iloc[idx].reset_index(drop=True), geometry=np.concatenate(P), crs=4326); d["km"] = w
i = gpd.sjoin(d, g[["code5", "pref", "geometry"]], predicate="within")
print("海の上などで県に入らない長さ km", round(d.km.sum() - i.km.sum(), 1))
q = show(i, "pref"); q["share_no_shinkansen"] = show(i[i.biz != "1"], "pref").share; q = q.sort_values("share_no_shinkansen")
q.round(1).to_csv(R / "prefectures.csv"); print(q.round(1).to_string())
z = g[(g.n_st > 0) & (g.n_el == 0)].groupby("pref").size(); print("電車の来ない市町村が多い県", z.sort_values(ascending=False).head(12).to_dict())
for v in ("奈良県", "沖縄県", "神奈川県", "大阪府", "香川県", "和歌山県", "滋賀県", "静岡県", "埼玉県", "山梨県", "福井県", "長野県"):
    d = i[(i.pref == v) & (i.elec == 0)]; print(v, d.groupby("line").km.sum().round(1).to_dict())
