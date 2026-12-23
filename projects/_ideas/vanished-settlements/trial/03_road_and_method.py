"""(1) 同じ作り方の年どうし (2005 年と 2020 年) で数え直す。2005 年から人を置く点が増え、人のいるマスが 14.8 万から 18.2 万に変わったため。結果を見たあとに足した確かめ。
(2) いちばん近い街までの道のり。道の網は remotest-settlement/trial/03 が作った net.npz (OSM、2026 年 8 月)。いまの道で測る。
使い方: systemd-run ... python3 03_road_and_method.py MESH_DIR net.npz"""
import sys,numpy as np,pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
D,NET=sys.argv[1:3];X=pd.read_parquet(D+'/mesh1km.parquet');Y=pd.read_parquet(D+'/y.parquet').merge(X[['r','c','p2000','p2005','p2010','p2015','p2020','n2005','n2010','n2015','n2020']],on=['r','c'])
B=Y[Y.p2005>=10];b=B[B.n2020==0];print('2005 年に 10 人以上 (1995 年も 10 人以上) で、2020 年は周りまで 0 人:',len(b),'マス',b.p2005.sum(),'人 / 母数',len(B));print(b.pref.value_counts().head(8).to_dict(),b.kind.value_counts().to_dict())
for c,k in(('elev',[-10,100,300,500,800,3000]),('snow',[0,1,2,3]),('sea_km',[0,2,10,20,40,200])):
    q=B[B.p2005<50];r=q.assign(g=q.n2020==0).groupby(pd.cut(q[c],k,right=False),observed=True).g.agg(['size','sum']);r['%']=(r['sum']/r['size']*100).round(2);print(c,'(2005 年に 10〜49 人)');print(r.T.to_string())
g=Y[Y.gone];z=g[(g.p2000>=10)&(g.p2005==0)];print('2000 年に 10 人以上で 2005 年に 0 人:',len(z),'(作り方の変わり目)')
print('標高 1,000 m 以上の 0 人のマス',int((g.elev>=1000).sum()),'。山小屋や旅館、工事の宿舎が混じると考えられる')
n=np.load(NET);la,lo=n['lat'].astype(np.float32),n['lon'].astype(np.float32);N=len(la);G=coo_matrix((np.maximum(n['w'],.01).astype(np.float32),(n['u'].astype(np.int32),n['v'].astype(np.int32))),shape=(N,N)).tocsr()
ci=np.load(D+'/city.npz');k=np.cos(np.radians(36));T=cKDTree(np.c_[la,lo*k]);_,s=T.query(np.c_[ci['lat'],ci['lon']*k]);print('街の出発点',len(s),flush=True)
d=dijkstra(G,directed=False,indices=np.unique(s),min_only=True);dd,i=T.query(np.c_[Y.lat,Y.lon*k]);Y['road_km']=(d[i]/1000+dd*111).astype(np.float32);Y.loc[~np.isfinite(Y.road_km),'road_km']=np.nan
Y.to_parquet(D+'/y2.parquet');m=Y[Y.kind!='小さな島']
for nm,q in(('全部',m),('10〜49 人',m[m.p1995<50]),('10〜49 人、北海道を除く',m[(m.p1995<50)&(m.pref!='北海道')])):
    r=q.groupby(pd.cut(q.road_km,[0,10,20,30,40,60,80,120,1000],right=False),observed=True).gone.agg(['size','sum']);r['%']=(r['sum']/r['size']*100).round(2);print(nm,'街までの道のり km');print(r.T.to_string())
print('中央値 0 人になったマス',m[m.gone].road_km.median(),' 残ったマス (10〜49 人)',m[(~m.gone)&(m.p1995<50)].road_km.median());print('== done ==')
