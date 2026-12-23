"""建つ前の土地を、同じ県の無作為の点 (人口の重み) と比べる。目で分けた 40 か所も数える。
手順: python3 08_land_controls.py C (06 の後)。1997 年度の土地利用、点の升だけ (周り 8 升は使わない) で比べる。出力: out/land_controls.txt"""
import sys,re,numpy as np,pandas as pd,pyproj,zipfile
from pathlib import Path
C=Path(sys.argv[1]);H=Path(__file__).resolve().parent;O=H/'out'
src=(H/'06_land.py').read_text();exec('import struct\n'+src[src.index('def dbf'):src.index('for y,NM in')])
M=pd.read_csv(O/'land.csv');M=M[M.area>=30000];K=pd.read_csv(O/'controls.csv');K=K[K['mode']=='pop']
K=K[K.mall.isin(M.idx)];x,y=pyproj.Transformer.from_crs(4326,4301,always_xy=True).transform(K.lon.values,K.lat.values)
k=[code(int((a-100)*800),int(b*1200)) for a,b in zip(x,y)];T={}
for m in sorted({q[:4] for q in k}):
    f=C/f'l03/97-{m}.zip'
    if f.exists():
        z=zipfile.ZipFile(f);T.update(dbf(z.read([n for n in z.namelist() if n.endswith('.dbf')][0]),[q.encode() for q in k if q[:4]==m]))
    else: print('無い',m)
K['l']=[NAME97.get(T.get(q),'データ無し') for q in k]
out=open(O/'land_controls.txt','w')
def P(*a): print(*a);print(*a,file=out)
P('店',len(M),'比べる点',len(K))
a,b=M.c97.value_counts(normalize=True)*100,K.l.value_counts(normalize=True)*100
for n in b.index.union(a.index): P(f'{n}: 店 {a.get(n,0):.0f} %、比べる場所 {b.get(n,0):.0f} %')
S=pd.read_csv(H/'former-land.csv').merge(pd.read_csv(O/'sample.csv'),on='no');P(S.former.value_counts().to_dict(),'不確か',int((S.sure==0).sum()))
P(pd.crosstab(S.former,S.d_station>1000).to_string())
for n in ('田畑','工場'):
    p=(S.former==n).mean();h=1.96;c=(p+h*h/80)/(1+h*h/40);w=h*np.sqrt(p*(1-p)/40+h*h/6400)/(1+h*h/40);P(n,f'{100*p:.0f} % (95 % の幅 {100*(c-w):.0f}〜{100*(c+w):.0f} %)')
