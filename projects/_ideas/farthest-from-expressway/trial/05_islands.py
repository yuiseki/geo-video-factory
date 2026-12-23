"""高速の網の飛び地 (ほかの高速とつながっていない区間) を数える。確かめとして、羅臼町の公式の道のりとも比べる。
使い方: python3 05_islands.py CACHE   (02_rank.py のあと。対象は定義 D)"""
import sys,pickle
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
C=sys.argv[1];N=pickle.load(open(f'{C}/net.pkl','rb'));pos,E,nm=N['pos'],N['E'],N['name'];n=len(pos);A=pickle.load(open(f'{C}/rank.pkl','rb'))[0]
for title,sel in [('自動車専用 (motorway) だけ',E.kind==0),('定義 D (motorway と motorroad)',(E.kind==0)|E.mr)]:
    H=E[sel];cc=connected_components(csr_matrix((np.ones(len(H)),(H.u,H.v)),(n,n)),False)[1][H.u]
    H=H.assign(cc=cc,main=~H.link);H['k']=np.where(H.one!=0,H.km/2,H.km)*H.main   # 上下が別の線なら半分に
    g=H.groupby('cc').agg(km=('k','sum'),w=('way',lambda s:' / '.join(pd.Series([nm.get(x,'') for x in s if nm.get(x)]).value_counts().index[:3])),u=('u','first'));g=g[g.km>1.5].sort_values('km',ascending=False)
    print(title,'つながっている塊',len(g),'100 km 以上',(g.km>=100).sum(),'延長',round(g.km.sum()))
    for _,r in g.iterrows():
        if r.km>=100 or pos[r.u][1]>41.3:print('  ',round(r.km,1),'km',r.w[:90],pos[r.u].round(2))
f=(E.u.values,E.v.values);w=np.maximum(E.km.values,1e-6);k=np.minimum(*f)*n+np.maximum(*f);o=np.lexsort((w,k));_,i=np.unique(k[o],return_index=True);o=o[i]
G=csr_matrix((w[o],(f[0][o],f[1][o])),(n,n));a=A.set_index('name').v
for x,y,km in [('羅臼町','標津町',47.6),('羅臼町','中標津町',65.7),('羅臼町','斜里町',68.1),('羅臼町','弟子屈町',128.4),('羅臼町','根室市',137.6),('羅臼町','釧路市',160.7)]:
    print(x,y,'計算',round(dijkstra(G,False,indices=a[x])[a[y]],1),'羅臼町の公式 (国道だけ)',km)
t=(A.D<20).sum()
