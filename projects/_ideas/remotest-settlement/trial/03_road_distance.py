"""集落から次の集落までの、道のりの最短。01 と 02 のあとに使う。
使い方: systemd-run ... python3 03_road_distance.py tmp/.cache/remotest-settlement/osm/roads.osm.pbf
人のいるマスの中を通る道の点を、すべて出発点 (0 m) とする。だから道のりは、集落の端のマスの縁から、相手の集落の端のマスの縁まで。
どの出発点に近いかで道の網を塗り分け、色の変わる辺で両側の距離を足した最小が、隣の集落までの道のりになる。
マスに道の点が 1 つも無い集落は、1.5 km 以内のいちばん近い道の点から、直線を足して出発する。
一方通行、冬の通行止め、通行の制限は見ない。船、林道、敷地の中の道は入れない。
出力: road.csv (まとめ方と最低の人数ごと、本土の上位 60)"""
import subprocess,re,sys,array,os,numpy as np,pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
C='tmp/.cache/remotest-settlement/';NET=C+'net.npz'
z=np.load(C+'mesh.npz');lat,lon,p,main,muni,key=(z[k] for k in('lat','lon','p','main','muni','k'))
code=lambda la,lo:np.floor((la-20)*480).astype(np.int64)*100000+np.floor((lo-122)*320).astype(np.int64)
mc=code(lat,lon);so=np.argsort(mc);ms=mc[so]
def mesh_of(la,lo):
    c=code(la,lo);j=np.minimum(np.searchsorted(ms,c),len(ms)-1);return np.where(ms[j]==c,so[j],-1).astype(np.int32)
if not os.path.exists(NET):
    ids=array.array('q');x=array.array('i');y=array.array('i');wl=array.array('i')
    pr=subprocess.Popen(['osmium','cat','-t','node','-f','opl,add_metadata=false','-o','-',sys.argv[1]],stdout=subprocess.PIPE)
    rn=re.compile(rb'n(\d+) .*x([-\d.]+) y([-\d.]+)')
    for l in pr.stdout:
        m=rn.match(l)
        if m:ids.append(int(m[1]));x.append(round(float(m[2])*1e7));y.append(round(float(m[3])*1e7))
    assert pr.wait()==0
    ids=np.frombuffer(ids,np.int64);x=np.frombuffer(x,np.int32);y=np.frombuffer(y,np.int32)
    o=np.argsort(ids);ids=ids[o];x=x[o];y=y[o];del o
    print('道の点',len(ids),flush=True)
    refs=array.array('q')
    pr=subprocess.Popen(['osmium','cat','-t','way','-f','opl,add_metadata=false','-o','-',sys.argv[1]],stdout=subprocess.PIPE)
    for l in pr.stdout:
        r=[int(t.split(b'x')[0]) for t in l.rsplit(b' N',1)[1].strip()[1:].split(b',n')]
        if len(r)>1:refs.extend(r);wl.append(len(r))
    assert pr.wait()==0
    r=np.frombuffer(refs,np.int64);wl=np.frombuffer(wl,np.int32)
    j=np.empty(len(r),np.int32);Q=5_000_000
    for a in range(0,len(r),Q):
        j[a:a+Q]=np.searchsorted(ids,r[a:a+Q]);assert (ids[j[a:a+Q]]==r[a:a+Q]).all()
    del r,refs,ids
    print('道',len(wl),'延べの点',len(j),flush=True)
    M=np.concatenate([mesh_of(y[a:a+Q]/1e7,x[a:a+Q]/1e7) for a in range(0,len(x),Q)])
    end=np.cumsum(wl)-1;st=np.r_[0,end[:-1]+1]
    lastin=np.zeros(len(j),bool);lastin[end]=True
    keep=np.bincount(j,minlength=len(x))>1;keep[j[st]]=True;keep[j[end]]=True
    seg=np.zeros(len(j),np.float32);way=np.zeros(len(j),np.int32);way[st[1:]]=1;way=np.cumsum(way,dtype=np.int32)
    for a in range(0,len(j)-1,Q):
        b=min(a+Q,len(j)-1);A,B=j[a:b],j[a+1:b+1];q=~lastin[a:b]
        ch=q&(M[A]!=M[B]);keep[A[ch]]=True;keep[B[ch]]=True
        la,lb=np.radians(y[A]/1e7),np.radians(y[B]/1e7)
        seg[a+1:b+1]=np.where(q,6371008.8*np.hypot(lb-la,np.radians((x[B]-x[A].astype(np.int64))/1e7)*np.cos(la)),0)
    k=np.where(keep[j])[0];cum=np.cumsum(seg,dtype=np.float64);del seg
    same=way[k[1:]]==way[k[:-1]];w=(cum[k[1:]]-cum[k[:-1]])[same];del cum,way
    new=(np.cumsum(keep)-1).astype(np.int32)
    np.savez(NET,u=new[j[k[:-1]][same]],v=new[j[k[1:]][same]],w=w,lat=y[keep]/1e7,lon=x[keep]/1e7,mesh=M[keep])
    print('縮めた点',keep.sum(),'辺',same.sum(),flush=True)
    sys.exit('網ができた。もう一度実行すると距離を測る')
if __name__=='__main__':
    n=np.load(NET);u,v,w,M=n['u'],n['v'],np.maximum(n['w'],.01),n['mesh'];N=len(M)
    nla,nlo=n['lat'],n['lon']
    R=6371008.8
    def xyz(a,o):
        a,o=np.radians(a),np.radians(o);return R*np.c_[np.cos(a)*np.cos(o),np.cos(a)*np.sin(o),np.sin(a)]
    T=cKDTree(xyz(nla,nlo));has=np.zeros(len(p),bool);has[M[M>=0]]=True
    sd,sj=T.query(xyz(lat,lon));del T
    out=[]
    # src_min は、隣として数える相手の最低の人数。1 なら、1 人でも人がいれば隣とみなす (直線の答えと同じ物差し)
    for ln,pm,src_min in(('1000',10,1),('1000',30,1),('1000',100,1),('1000',300,1),('600',30,1),*((a,b,b) for a,b in(('1000',10),('1000',30),('1000',50),('1000',100),('1000',300),('600',10),('600',30),('600',100),('8n',100)))):
        lab=z['lab_'+ln];pop=np.bincount(lab,p)
        src=np.where(M>=0,lab[M],-1);src=np.where((src>=0)&(pop[src]>=src_min),src,-1)
        ok=np.zeros(len(pop),bool);ok[src[src>=0]]=True
        ex=[i for i in np.where(~ok[lab]&(pop[lab]>=src_min)&(sd<1500))[0]]
        # 仮の点 N+i を足して、いちばん近い道の点へつなぐ
        eu=np.r_[u,N+np.arange(len(ex))].astype(np.int32);ev=np.r_[v,sj[ex]].astype(np.int32);ew=np.r_[w,np.maximum(sd[ex],.01)]
        L=np.r_[src,lab[ex]];K=N+len(ex)
        # 同じ 2 点を結ぶ辺が重なると足されるので、短い方だけを残す
        a,b=np.minimum(eu,ev),np.maximum(eu,ev);o=np.lexsort((ew,b,a));a,b,ww=a[o],b[o],ew[o];d1=np.r_[True,(a[1:]!=a[:-1])|(b[1:]!=b[:-1])]&(a!=b);a,b,ww=a[d1],b[d1],ww[d1]
        G=coo_matrix((ww,(a,b)),shape=(K,K)).tocsr()
        S=np.where(L>=0)[0]
        D,_,s=dijkstra(G,False,indices=S,min_only=True,return_predecessors=True)
        g=np.isfinite(D[a])&np.isfinite(D[b]);la_,lb=L[s[a[g]]],L[s[b[g]]];t=la_!=lb
        dd=(D[a[g]]+ww[g]+D[b[g]])[t];la_,lb=la_[t],lb[t]
        e=pd.DataFrame(dict(l=np.r_[la_,lb],o=np.r_[lb,la_],d=np.r_[dd,dd])).sort_values('d').drop_duplicates('l')
        e=e[pop[e.l]>=pm];e['main']=pd.Series(main).groupby(lab).any()[e.l].values
        miss=set(np.where((pop>=pm))[0])-set(e.l);print(ln,pm,src_min,'集落',int((pop>=pm).sum()),'道で隣に届かない',len(miss),'うち本土',sum(main[lab==q].any() for q in list(miss)[:400]),flush=True)
        for rk,q in enumerate(e[e.main].sort_values('d',ascending=False).head(60).itertuples(),1):
            i=np.where(lab==q.l)[0];h=i[p[i].argmax()];i2=np.where(lab==q.o)[0];h2=i2[p[i2].argmax()]
            out.append(dict(link=ln,pmin=pm,src_min=src_min,rank=rk,road_km=q.d/1000,pop=int(pop[q.l]),lat=lat[h],lon=lon[h],muni=muni[h],key=key[h],to_muni=muni[h2],to_pop=int(pop[q.o]),to_lat=lat[h2],to_lon=lon[h2]))
    pd.DataFrame(out).to_csv(C+'road.csv',index=False)
