"""いちばん高い地点と駅の距離を、市ごと、年ごとに出し、地点の入れ替わりによる見かけの動きを分ける。
再現: python3 02_centres.py CACHE  (先に 01_points.py。CACHE/s12.parquet は駅別乗降客数 S12-25 の線の中点)
出力: out/centres_by_year.csv (市×年)、out/cities_result.csv (市ごとのまとめ)
距離は直線。駅は cities.csv の station。alt は私鉄などの、もう 1 つの中心の駅。
見分け方
  A その年のいちばん高い地点の駅からの距離 (d1)
  B 上位 3 地点の重心の駅からの距離 (d3)
  C 1983 年の最高地点の周り 400 m (昔の中心) と駅の周り 400 m (駅前) を比べる。同じ地点の前年比だけをつないだ
    指数で、駅前 ÷ 昔の中心 の比がどう変わったか (地点の入れ替えの影響を受けない)
  D 同じ 2 地点の逆転: 昔の中心の 1 地点が高かったのに、後の年に駅前の同じ 1 地点が上回った組があるか
"""
import sys,math,csv
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);H=Path(__file__).parent;(H/'out').mkdir(exist_ok=True)
J=pd.read_parquet(C/'raw_points.parquet');S=gpd.read_parquet(C/'s12.parquet');R=pd.read_csv(H/'cities.csv',dtype=str).fillna('')
G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name')
def km(a,b,c,d): return np.hypot((a-c)*111.13,(b-d)*111.32*np.cos(np.radians(c)))
def sta(n,op,city):
    q=S[(S.S12_001==n)&S.S12_002.str.startswith(op)];q=q[q.within(G.geometry[city].buffer(.01))] if len(q) else q
    assert len(q),(n,op,city);return q.geometry.y.mean(),q.geometry.x.mean()
W=.4;rows=[];out=[];Y=range(1983,2027)
for _,c in R.iterrows():
    a=J[J.name==c.city];s=sta(c.station,c.op,c.city);t=sta(c.alt,c.alt_op,c.city) if c.alt else None
    a=a.assign(d=km(a.lat,a.lon,*s));a['da']=km(a.lat,a.lon,*t) if t else np.nan
    y0=1983;top0=a[a.year==y0].nlargest(1,'price').iloc[0];a['dO']=km(a.lat,a.lon,top0.lat,top0.lon)
    D={}
    for y,q in a.groupby('year'):
        q=q.sort_values('price',ascending=False);p=q.iloc[0];z=q.head(3)
        d3=km(z.lat.mean(),z.lon.mean(),*s);D[y]=(p.d,d3,p.da,p.dO,p.price,p.addr)
        rows.append([c.city,y,round(p.d,3),round(d3,3),'' if not t else round(p.da,3),round(p.dO,3),int(p.price),p.addr.split('　')[-1]])
    # C, D
    far=top0.d>.5
    Z=a[(a.d<=W)|(a.dO<=W)];Z=Z.assign(z=np.where(Z.d<=Z.dO,'S','O'))
    idx={'S':{1983:0.},'O':{1983:0.}};lev={};pairs=0
    P=Z.pivot_table(index='uid',columns='year',values='price',aggfunc='first');zz=Z.groupby('uid').z.first()
    for k in 'SO':
        g=P[zz.reindex(P.index)==k]
        for y in Y:
            if y in g and g[y].notna().any(): lev[k,y]=g[y].max()
            if y>1983:
                r=np.log(g[y]/g[y-1]).dropna() if y in g and y-1 in g else []
                idx[k][y]=idx[k][y-1]+(r.mean() if len(r) else np.nan)
    ys=[y for y in Y if ('S',y) in lev and ('O',y) in lev]
    r0=r1=ri=yb=np.nan
    if far and ys:
        r0=lev['S',ys[0]]/lev['O',ys[0]];r1=lev['S',ys[-1]]/lev['O',ys[-1]]
        ri=r0*math.exp((idx['S'][ys[-1]]-idx['S'][ys[0]])-(idx['O'][ys[-1]]-idx['O'][ys[0]]))
        gS=P[zz.reindex(P.index)=='S'];gO=P[zz.reindex(P.index)=='O'];best=None
        for u,x in gS.iterrows():
            for v,w in gO.iterrows():
                m=(x/w).dropna()
                if len(m)>=2 and m.iloc[0]<1:
                    f=m[m>1]
                    if len(f) and m.iloc[-1]>1:
                        # 昔の中心の側はその年の昔の中心の最高か、それに近い (8 割以上) 地点だけ
                        if w[m.index[0]]>=.8*lev['O',m.index[0]]:
                            pairs+=1;yy=max([y for y in m.index if m[y]<=1])+1
                            if best is None or m.index[0]<best[0]: best=(m.index[0],yy)
        if best: yb=best[1]
    near=[D[y][0]<=.5 for y in Y]
    # 動いた年: それより後の年の 8 割以上で最高地点が駅から 500 m 以内になる最初の年
    ym=next((y for i,y in enumerate(Y) if near[i] and np.mean(near[i:])>=.8 and near[-1]),None)
    out.append(dict(city=c.city,suburb=c.suburb,station=c.station,d83=D[1983][0],d3_83=D[1983][1],d26=D[2026][0],d3_26=D[2026][1],alt=c.alt,da83=D[1983][2],da26=D[2026][2],shift=D[2026][3],year_near=ym,first_both=ys[0] if ys else None,ratio0=r0,ratio26=r1,ratio_idx=ri,pairs=pairs,pair_year=yb,addr83=D[1983][5].split('　')[-1],addr26=D[2026][5].split('　')[-1],castle=c.castle,shinkansen=c.shinkansen,tram=c.tram,pop25=int(G.pop25[c.city]),cap=int(G.cap[c.city])))
pd.DataFrame(rows,columns='city year d1_km d3_km d_alt_km from_old_centre_km price address'.split()).to_csv(H/'out/centres_by_year.csv',index=False)
O=pd.DataFrame(out).round(3);O.to_csv(H/'out/cities_result.csv',index=False)
pd.set_option('display.width',260,'display.max_rows',200,'display.max_columns',40)
for g in '01':
    q=O[O.suburb==g].sort_values('d83',ascending=False)
    print('独立した街' if g=='0' else '近郊の街',len(q));print(q[['city','d83','d3_83','d26','d3_26','da83','da26','shift','year_near','first_both','ratio0','ratio26','ratio_idx','pairs','pair_year','addr83','addr26']].to_string(index=False))
