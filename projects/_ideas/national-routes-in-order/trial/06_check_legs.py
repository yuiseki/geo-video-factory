"""つなぎ 1 本ずつの経路をたどり、使った船と、通った場所を出す (点検用)。
使い方: python3 06_check_legs.py net.pkl ends.json all.pkl(1995 年の市町村) OUT.json
03_legs.py と同じ網を使う。経路は、いちばん早く着く道で、道のりが最短とは限らない。"""
import sys,json,importlib.util,pathlib,collections
import numpy as np,pandas as pd,shapely
net,ends,adm,out=sys.argv[1:];sys.argv=['03_legs.py',net,ends,'-']
sp=importlib.util.spec_from_file_location('legs',pathlib.Path(__file__).with_name('03_legs.py'));L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
N=L.N;pos=L.pos;E=N['E'];fer={tuple(sorted(map(int,E[i,:2]))):n for i,(n,w) in N['ferry'].items()};wid={n:w for n,w in N['ferry'].values()}
a=pd.read_pickle(adm);pr=a.dissolve('N03_001') if hasattr(a,'dissolve') else None;names=list(pr.index);T=shapely.STRtree(pr.geometry.values)
res=[];use=collections.Counter()
for i in range(len(L.order)-1):
    s,t=L.P[2*i+1],L.P[2*i+2];h,p=L.dijkstra(L.G,indices=s,return_predecessors=True)
    r,q=L.order[i],L.order[i+1]
    if not np.isfinite(h[t]):res.append(dict(a=r,b=q,km=None));continue
    path=[t]
    while path[-1]!=s:path.append(p[path[-1]])
    path=np.array(path[::-1]);e=L.so[np.searchsorted(L.K,np.minimum(path[:-1],path[1:])*L.n+np.maximum(path[:-1],path[1:]))]
    f=collections.OrderedDict()
    for x,y,k in zip(path[:-1],path[1:],e):
        if L.ef[k]:n=fer.get(tuple(sorted((int(x),int(y)))),'?');f[n]=f.get(n,0)+float(L.ek[k])
    use.update(f.keys())
    pts=pos[path[::max(1,len(path)//400)]];I=T.query(shapely.points(pts),'within');o=np.argsort(I[0]);seq=[]
    for j in I[1][o]:
        if names[j] not in seq:seq.append(names[j])
    res.append(dict(a=r,b=q,start=L.R[r]['end'],goal=L.R[q]['start'],km=round(float(L.ek[e].sum()),1),hours=round(float(h[t]),1),ferry={k:round(v) for k,v in f.items()},pref=seq))
json.dump(res,open(out,'w'),ensure_ascii=False)
print('使った船',[(n,c,wid.get(n)) for n,c in use.most_common()])
for x in sorted([x for x in res if x['km']],key=lambda x:-x['km'])[:25]:print(x)
print('届かない',[(x['a'],x['b']) for x in res if not x['km']])
