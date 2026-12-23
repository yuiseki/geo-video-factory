"""駅前が昔の中心を抜いた時に、駅前の値段は上がっていたか。再現: python3 09_crossing.py CACHE (先に 04)
抜いた年の新しい最高地点と前の最高地点を、同じ地点のまま 5 年前 (無ければ、さかのぼれる最も古い年) から比べる。
"""
import sys
from pathlib import Path
import pandas as pd
J=pd.read_parquet(Path(sys.argv[1])/'raw_points.parquet');T=pd.read_csv(Path(__file__).parent/'out/transitions.csv')
for c,y in dict(盛岡市=2025,新潟市=1988,富山市=2015,金沢市=2008,岐阜市=1989,名古屋市=2008,津市=2001,佐賀市=2007).items():
    a=J[J.name==c];t={k:a[a.year==k].nlargest(1,'price').iloc[0].uid for k in(y-1,y)};n,o=[a[a.uid==t[k]].drop_duplicates('year').set_index('year').price for k in(y,y-1)]
    s=[k for k in range(y-5,y) if k in n.index and k in o.index][0];print(c,s,y,f'駅前 {n[s]}→{n[y]} ({n[y]/n[s]-1:+.0%}) 昔の中心 {o[s]}→{o[y]} ({o[y]/o[s]-1:+.0%})')
