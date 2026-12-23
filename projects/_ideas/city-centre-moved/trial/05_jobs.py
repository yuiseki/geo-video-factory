"""土地の値段のほかの物差し: 働く人がいちばん集まる場所は駅へ動いたか。
再現: python3 05_jobs.py CACHE
入力 CACHE/mesh/: e-Stat 統計 GIS の 500 m メッシュ。2001 年 事業所・企業統計調査 T000388 (全産業)、2021 年 経済センサス活動調査 T001147 (大分類、世界測地系 JGD2000)
やり方: 駅から 700 m の円の中と、1983 年の最高地点から 700 m の円の中の働く人の数を、升の面積の重なりで割り振って足す
 (2 つの円が重なる 1.2 km 未満の街は使わない)。いちばん働く人の多い升と駅の距離も出す。
出力: out/jobs.csv
"""
import sys,zipfile,io,random,statistics as st
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);H=Path(__file__).parent
V=pd.read_csv(H/'out/verdict.csv');V=V[V.suburb==0];K=pd.read_csv(H/'cities.csv',dtype=str).fillna('').set_index('city');J=pd.read_parquet(C/'raw_points.parquet')
S=gpd.read_parquet(C/'s12.parquet');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name')
def load(i,cols):
    o=[]
    for z in sorted((C/'mesh').glob(i+'_*.zip')):
        Z=zipfile.ZipFile(z);d=pd.read_csv(Z.open(Z.namelist()[0]),encoding='cp932',encoding_errors='replace',dtype=str).iloc[1:];o.append(d[['KEY_CODE']+cols])
    d=pd.concat(o);k=d.KEY_CODE;f=lambda a,b:k.str[a:b].astype(int);h=f(8,9)
    d['lat']=f(0,2)/1.5+f(4,5)/12+f(6,7)/120+(h>2)/240+1/480;d['lon']=f(2,4)+100+f(5,6)/8+f(7,8)/80+((h-1)%2)/160+1/320
    for c in cols: d[c]=pd.to_numeric(d[c],errors='coerce').fillna(0)
    return d.reset_index(drop=True)
M={2001:load('T000388',['T000388002']),2021:load('T001147',['T001147022','T001147032'])}
print({y:(len(m),m.iloc[:,1].sum()) for y,m in M.items()})
g=(np.arange(10)+.5)/10-.5
def ring(m,c,la,lo,R=.7):
    q=m[((m.lat-la).abs()<.015)&((m.lon-lo).abs()<.02)];t=0
    for a,b,v in zip(q.lat,q.lon,q[c]):
        A,B=np.meshgrid(a+g/240,b+g/160);t+=v*np.mean(np.hypot((A-la)*111.13,(B-lo)*111.32*np.cos(np.radians(la)))<=R)
    return t
o=[]
for r in V.itertuples():
    q=S[(S.S12_001==K.station[r.city])&S.S12_002.str.startswith(K.op[r.city])];q=q[q.within(G.geometry[r.city].buffer(.01))];s=(q.geometry.y.mean(),q.geometry.x.mean())
    a=J[(J.name==r.city)&(J.year==1983)].nlargest(1,'price').iloc[0];z=dict(city=r.city,verdict=r.verdict,d83=r.d83)
    for y,c in((2001,'T000388002'),(2021,'T001147022')):
        m=M[y];n=m[np.hypot((m.lat-s[0])*111.13,(m.lon-s[1])*111.32*np.cos(np.radians(s[0])))<4];p=n.nlargest(1,c).iloc[0]
        z[f'peak_km_{y}']=round(float(np.hypot((p.lat-s[0])*111.13,(p.lon-s[1])*111.32*np.cos(np.radians(s[0])))),2)
        if r.d83>=1.2: z[f'st_{y}']=round(ring(m,c,*s));z[f'old_{y}']=round(ring(m,c,a.lat,a.lon))
    if r.d83>=1.2: z['shop_st_2021']=round(ring(M[2021],'T001147032',*s));z['shop_old_2021']=round(ring(M[2021],'T001147032',a.lat,a.lon))
    o.append(z)
O=pd.DataFrame(o);O['r01']=(O.st_2001/O.old_2001).round(2);O['r21']=(O.st_2021/O.old_2021).round(2);O.to_csv(H/'out/jobs.csv',index=False)
pd.set_option('display.width',250);print(O[O.d83>=1.2].sort_values('verdict').to_string(index=False))
for v,x in O.groupby('verdict'): print(v,len(x),'働く人の最多の升から駅まで 中央値',x.peak_km_2001.median(),x.peak_km_2021.median(),'駅 ÷ 昔の中心',x.r01.median(),x.r21.median(),'比が上がった街',(x.r21>x.r01).sum(),'/',x.r01.notna().sum(),'駅前の働く人が昔の中心より多い',(x.r01>1).sum(),(x.r21>1).sum())
