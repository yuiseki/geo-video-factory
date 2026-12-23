"""動いた街で、駅前は上がったのか、昔の中心が下がったのか。同じ地点の対で見る。
再現: python3 06_why.py CACHE (先に 01、04、05)
各街で、昔の中心 (1983 年の最高地点から 400 m 以内、駅から 700 m より遠い) と駅前 (駅から 500 m 以内) の地点の対のうち、
両方の値段がそろう初めの年に昔の中心が高く、終わりの年に駅前が高い対を選び、いちばん長い年の対を 1 つ出す。
出力: out/pairs.csv
"""
import sys
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);H=Path(__file__).parent
J=pd.read_parquet(C/'raw_points.parquet');V=pd.read_csv(H/'out/verdict.csv');K=pd.read_csv(H/'cities.csv',dtype=str).fillna('').set_index('city');S=gpd.read_parquet(C/'s12.parquet');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name')
km=lambda a,b,c,d:np.hypot((a-c)*111.13,(b-d)*111.32*np.cos(np.radians(c)))
o=[]
for r in V[(V.suburb==0)&(V.d83>.5)&(V.d26<=.5)].itertuples():
    c=r.city;q=S[(S.S12_001==K.station[c])&S.S12_002.str.startswith(K.op[c])];q=q[q.within(G.geometry[c].buffer(.01))];s=q.geometry.y.mean(),q.geometry.x.mean()
    a=J[J.name==c];t=a[a.year==1983].nlargest(1,'price').iloc[0];a=a.assign(d=km(a.lat,a.lon,*s),dO=km(a.lat,a.lon,t.lat,t.lon))
    A=a[a.d<=.5];B=a[(a.dO<=.4)&(a.d>min(.7,r.d83-.1))]
    pa=A.pivot_table(index='year',columns='uid',values='price');pb=B.pivot_table(index='year',columns='uid',values='price');best=None
    for u in pa:
        for w in pb:
            z=pd.concat([pa[u],pb[w]],axis=1).dropna()
            if len(z)<6: continue
            z.columns=['n','o']
            if z.n.iloc[0]<z.o.iloc[0] and z.n.iloc[-1]>z.o.iloc[-1]:
                sc=(z.index[-1]-z.index[0],z.o.iloc[0])
                if best is None or sc>best[0]: best=(sc,u,w,z)
    if best is None: print(c,'対が無い');continue
    _,u,w,z=best;y=z.index[z.n>z.o][0];ad=lambda f,x:f[f.uid==x].sort_values('year').addr.iloc[-1].split('　')[-1]
    o.append([c,z.index[0],z.index[-1],ad(A,u),z.n.iloc[0],z.n.iloc[-1],round(z.n.iloc[-1]/z.n.iloc[0]-1,2),ad(B,w),z.o.iloc[0],z.o.iloc[-1],round(z.o.iloc[-1]/z.o.iloc[0]-1,2),y])
O=pd.DataFrame(o,columns='city y0 y1 station_point sta_y0 sta_y1 sta_change old_point old_y0 old_y1 old_change first_year_over'.split());O.to_csv(H/'out/pairs.csv',index=False);pd.set_option('display.width',260);print(O.to_string(index=False))
R=pd.read_csv(H/'out/rosenka_distance.csv').set_index('city')
# 町の面で距離が出せない街は、地価公示の近い点の距離か、駅前でないことだけを入れる (9 = 駅前でない)
for c,v in {'京都市':[9]*5,'長野市':[9,9,.42,.15,.15],'徳島市':[None,None,.2,.2,None],'山口市':[None,None,None,None,9]}.items():
    for k,x in zip(R.columns,v):
        if x is not None: R.loc[c,k]=x
R=R.dropna();print('5 つの年がそろう街',len(R));print({w:{k:int((R[k]<=w).sum()) for k in R} for w in(.4,.5,.6)})
