"""狭い点をつないで、続きの長さを出す。500 m に満たない続き (出入り口、交差点の脇、枝の線) は地図から外す。
使い方: python3 08_runs.py pts.parquet OUT.parquet
80 m 以内の狭い点どうしを同じ続きとみなす。広い所が 80 m を超えて入れば、そこで切れる。"""
import sys,math,numpy as np,pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d=pd.read_parquet(sys.argv[1]);n=d[d.narrow].copy()
X=n[['lon','lat']].to_numpy()*[111190*math.cos(math.radians(35)),111190]
p=cKDTree(X).query_pairs(80,output_type='ndarray')
k,l=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),shape=(len(n),)*2),directed=False)
n['run']=l;n['run_km']=n.groupby('run').m.transform('sum')/1000
d['run']=-1;d['run_km']=0.;d.loc[n.index,['run','run_km']]=n[['run','run_km']]
d['keep']=d.run_km>=.5;d.to_parquet(sys.argv[2])
print('全部',n.m.sum()/1000,'500 m 以上の続き',d[d.keep].m.sum()/1000,'続きの数',n[n.run_km>=.5].run.nunique())
for a in (1,2,5,10,20):print(a,'km 以上',n[n.run_km>=a].drop_duplicates('run').shape[0],'本',round(n[n.run_km>=a].m.sum()/1000))
g=n.groupby('run').agg(km=('run_km','first'),ref=('ref',lambda s:s.value_counts().index[0]),pref=('pref',lambda s:'/'.join(s.unique())),lon=('lon','mean'),lat=('lat','mean')).sort_values('km',ascending=False);print(g.head(15).to_string())
