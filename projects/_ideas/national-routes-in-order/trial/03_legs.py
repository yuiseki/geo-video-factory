"""番号順の移動 (n の終点から次の番号の起点まで) を、いちばん早い経路で測る。
使い方: python3 03_legs.py net.pkl ends.json OUT.npz
網の切れ目は、フェリーの端と小さな島の道を、5 km 以内でいちばん近い別の網の道へ直線でつないで埋める (道のりは 1.3 倍、時速 30 km)。"""
import sys,json,pickle,time
import numpy as np
from multiprocessing import Pool
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.spatial import cKDTree
net,ends,out=sys.argv[1:]
N=pickle.load(open(net,'rb'));pos,E=N['pos'],N['E'];n=len(pos)
R={int(k):v for k,v in json.load(open(ends)).items()};order=sorted(R)
u,v=E[:,0].astype(int),E[:,1].astype(int);km,h,f=E[:,2].copy(),E[:,3].copy(),E[:,4]
xy=np.c_[pos[:,0]*91.3,pos[:,1]*111.2]
road=np.zeros(n,bool);road[u[f==0]]=1;road[v[f==0]]=1
extra=[]
ferryend=np.unique(np.r_[u[f==1],v[f==1]]);deg=np.bincount(np.r_[u,v],minlength=n)
fe=ferryend[~road[ferryend]]
ri=np.where(road)[0];T=cKDTree(xy[ri]);d,j=T.query(xy[fe]);d[(deg[fe]>1)&(d>.7)]=9   # 船どうしが交わる点は、岸から 0.7 km 以内だけ港とみなす
extra+=[(a,ri[k],x) for a,k,x in zip(fe,j,d) if 0<x<5]
def comps(ex):
    a=np.r_[u,[e[0] for e in ex]].astype(int);b=np.r_[v,[e[1] for e in ex]].astype(int)
    return connected_components(csr_matrix((np.ones(len(a)),(a,b)),(n,n)),False)[1]
for _ in range(3):
    c=comps(extra);sz=np.bincount(c);big=sz.argmax()
    need=np.array([R[r][k] for r in order for k in 'uv']);lack=[x for x in np.unique(c[need]) if x!=big]
    if not lack:break
    for x in lack:
        a=np.where(c==x)[0];b=np.where((c!=x)&road)[0];d,j=cKDTree(xy[b]).query(xy[a]);k=d.argmin()
        if d[k]<5:extra.append((a[k],b[j[k]],d[k]))
c=comps(extra);big=np.bincount(c).argmax()
print('主な網に入らない端',[(r,k,R[r]['start' if k=='u' else 'end']) for r in order for k in 'uv' if c[R[r][k]]!=big])
eu=np.r_[u,[e[0] for e in extra]].astype(int);ev=np.r_[v,[e[1] for e in extra]].astype(int)
ek=np.r_[km,[e[2]*1.3 for e in extra]];eh=np.r_[h,[e[2]*1.3/30 for e in extra]];ef=np.r_[f,[0]*len(extra)]
o=np.argsort(eh,kind='stable');key=np.minimum(eu,ev)[o]*n+np.maximum(eu,ev)[o];_,i=np.unique(key,return_index=True);o=o[i]   # 同じ組は早い方
o=o[eu[o]!=ev[o]];eu,ev,ek,eh,ef=eu[o],ev[o],ek[o],np.maximum(eh[o],1e-6),ef[o]
G=csr_matrix((np.r_[eh,eh],(np.r_[eu,ev],np.r_[ev,eu])),(n,n))
look={};K=np.minimum(eu,ev)*n+np.maximum(eu,ev);so=np.argsort(K);K=K[so]
P=np.array([R[r][k] for r in order for k in 'uv'])   # 2i: 起点, 2i+1: 終点
def one(i):
    t,p=dijkstra(G,indices=P[i],return_predecessors=True)
    # 全節点の道のりを、早い順にたどって足す
    q=np.argsort(t);q=q[np.isfinite(t[q])][1:];pq=p[q];e=so[np.searchsorted(K,np.minimum(q,pq)*n+np.maximum(q,pq))]
    w=ek[e];wf=w*ef[e];D=np.full(n,np.inf);F=np.zeros(n);D[P[i]]=0
    # 倍々で親をたどる
    par=np.arange(n);par[q]=pq;L=np.zeros(n);L[q]=w;LF=np.zeros(n);LF[q]=wf
    for _ in range(40):
        if (par==par[par]).all():break
        L=L+L[par];LF=LF+LF[par];par=par[par]
    L[~np.isfinite(t)]=np.inf
    return t[P],L[P],LF[P]
if __name__=='__main__':
    t0=time.time()
    with Pool(12) as p:X=p.map(one,range(len(P)),chunksize=8)
    H,D,F=(np.array([x[k] for x in X]) for k in range(3))
    np.savez(out,H=H,D=D,F=F,order=order)
    a=np.arange(len(order)-1);leg=D[2*a+1,2*a+2];lh=H[2*a+1,2*a+2];lf=F[2*a+1,2*a+2]
    print('秒',round(time.time()-t0),'届かない',[(order[i],order[i+1]) for i in a if not np.isfinite(leg[i])])
    g=np.isfinite(leg);print('番号順のつなぎ 道のり',round(leg[g].sum()),'km うちフェリー',round(lf[g].sum()),'km 時間',round(lh[g].sum()),'h')
    for i in np.argsort(-np.where(g,leg,0))[:15]:print(order[i],'→',order[i+1],R[order[i]]['end'],'→',R[order[i+1]]['start'],round(leg[i]),'km フェリー',round(lf[i]))
