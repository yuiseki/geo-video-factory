"""国勢調査 2020 の 250 m マスを集落にまとめ、次の集落までの直線距離を測る。
再現: リポジトリの根で、環境変数 HF_DATA に手元のデータセットの置き場を入れて
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/remotest-settlement/trial/01_settlements.py
順番: 01_settlements.py → 02_road_net.sh → 03_road_distance.py → 04_profile.py → 05_robust.py → 06_past.py → 07_map.py
入力: estat-census-mesh-250m-2020 (T001142 と T001102)、estat-boundary-2020、
      tmp/.cache/largest-empty-circle/land_muni.npy (陸のマス。陸のかたまりで本土と島を分ける)
まとめ方: 人のいるマスの中心どうしが LINK m 以内なら同じ集落。8 近傍 (400 m)、600 m、1,000 m の 3 通り。
距離: 集落のマスと、ほかの集落 (同じ最低人数以上) のマスの、中心どうしの最短 (楕円体に近い平面の近似)。
any は最低人数に関係なく、同じ集落に入らない人のいるマスまで。
出力: tmp/.cache/remotest-settlement/ の mesh.npz と rank.csv"""
import os,numpy as np,duckdb,pandas as pd
from scipy import ndimage
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H=os.environ['HF_DATA'];C='tmp/.cache/remotest-settlement/'
R=6371008.8
def load(t):
    q=','.join(f'sum(try_cast({t}{c} as int)) as {n}' for c,n in(('001','p'),('034','hh'),('004','kids'),('019','aged')))
    d=duckdb.sql(f"select KEY_CODE as k,{q} from '{H}/estat-census-mesh-250m-2020/data/parquet/{t}.parquet' group by 1").df()
    k=d.k.str;i=lambda a,b:k[a:b].astype(int)
    lat=i(0,2)/1.5+i(4,5)/12+i(6,7)/120;lon=i(2,4)+100+i(5,6)/8+i(7,8)/80
    for pos,s in((8,240),(9,480)):
        q=i(pos,pos+1)-1;lat+=(q//2)/s;lon+=(q%2)/s*1.5
    d['lat']=lat+1/960;d['lon']=lon+1/640
    return d[d.p>0].reset_index(drop=True)
def xyz(d):
    a,o=np.radians(d.lat),np.radians(d.lon);return R*np.c_[np.cos(a)*np.cos(o),np.cos(a)*np.sin(o),np.sin(a)]
def cluster(X,link):
    p=cKDTree(X).query_pairs(link,output_type='ndarray')
    return connected_components(coo_matrix((np.ones(len(p),bool),(p[:,0],p[:,1])),shape=(len(X),)*2),False)[1]
def nearest_other(X,lab,ids):
    """ids の集落どうしで、いちばん近いほかの集落までの距離と相手。"""
    m=np.isin(lab,ids);idx=np.where(m)[0];t=cKDTree(X[idx]);L=lab[idx]
    best=pd.Series(np.inf,index=ids);to=pd.Series(-1,index=ids);todo=idx;k=16
    while len(todo):
        kk=min(k,len(idx));d,j=t.query(X[todo],k=kk);o=L[j]!=lab[todo][:,None]
        has=o.any(1);f=o.argmax(1);r=np.arange(len(todo))
        dd=np.where(has,d[r,f],d[:,-1])
        df=pd.DataFrame(dict(l=lab[todo],d=dd,has=has,j=idx[j[r,f]]))
        g=df[df.has].sort_values('d').drop_duplicates('l').set_index('l')
        upd=g.index[g.d<best[g.index]];best[upd]=g.d[upd];to[upd]=g.j[upd]
        # まだ相手が見つからないマスのうち、今の最短より近い可能性が残るものだけ続ける
        todo=todo[(~has)&(dd<best[lab[todo]].values)]
        if kk==len(idx):break
        k*=6
    return best,to
if __name__=='__main__':
    os.makedirs(C,exist_ok=True)
    d=load('T001142');print('マス',len(d),'人口',d.p.sum());X=xyz(d)
    land=np.load('tmp/.cache/largest-empty-circle/land_muni.npy',mmap_mode='r')
    comp,n=ndimage.label(np.asarray(land)>0,np.ones((3,3)));sz=np.bincount(comp.ravel());sz[0]=0
    r=np.floor((46-d.lat)*480).astype(int);c=np.floor((d.lon-122)*320).astype(int)
    big=np.argsort(-sz)[:12];print('陸のかたまり (マス数)',sz[big])
    cc=comp[r,c]
    miss=cc==0
    ri,ci=np.nonzero(comp);near=cKDTree(np.c_[ri,ci]).query(np.c_[r,c][miss])[1];cc[miss]=comp[ri[near],ci[near]]
    muni=np.asarray(land)[r,c];mm=muni.copy();mm[miss]=np.asarray(land)[ri[near],ci[near]]
    tab=pd.read_parquet('tmp/.cache/largest-empty-circle/muni_table.parquet').set_index('idx')
    names=(tab.pref+tab.city+tab.ward).to_dict()
    main=[]
    for la,lo in((43.06,141.35),(35.68,139.6),(33.8,133.0),(32.8,130.75)):main.append(comp[int((46-la)*480),int((lo-122)*320)])
    print('本土 4 島のかたまり',main,sz[main]);assert 0 not in main
    d['main']=np.isin(cc,main);d['land']=cc;d['muni']=[names.get(x,'') for x in mm]
    out=[];labs={}
    for ln,link in(('8n',400),('600',600),('1000',1000)):
        lab=cluster(X,link);labs[ln]=lab
        pop=np.bincount(lab,d.p);anyd,_=nearest_other(X,lab,np.unique(lab))
        for pm in(1,10,30,50,100,300,1000):
            ids=np.where(pop>=pm)[0];b,to=nearest_other(X,lab,ids)
            q=pd.DataFrame(dict(lab=ids,d=b.values,to=to.values,anyd=anyd[ids].values));q['pop']=pop[ids]
            q['main']=pd.Series(d.main.values).groupby(lab).any()[ids].values
            q=q.sort_values('d',ascending=False)
            for m in(True,False):
                z=q[q.main==m].head(60 if m else 15)
                for rk,x in enumerate(z.itertuples(),1):
                    i=np.where(lab==x.lab)[0];w=i[d.p.values[i].argmax()]
                    out.append(dict(link=ln,pmin=pm,main=m,rank=rk,km=x.d/1000,any_km=x.anyd/1000,pop=int(x.pop),meshes=len(i),hh=int(d.hh.values[i].sum()),kids=np.nansum(d.kids.values[i]),aged=np.nansum(d.aged.values[i]),lat=d.lat[w],lon=d.lon[w],muni=d.muni[w],to_muni=d.muni[x.to] if x.to>=0 else '',to_lat=d.lat[x.to],to_lon=d.lon[x.to],key=d.k[w]))
            print(ln,pm,'集落',len(ids),'うち本土',int(q.main.sum()))
    o=pd.DataFrame(out);o.to_csv(C+'rank.csv',index=False)
    np.savez_compressed(C+'mesh.npz',k=d.k.values.astype('U10'),p=d.p.values,lat=d.lat.values,lon=d.lon.values,main=d.main.values,muni=d.muni.values.astype('U30'),**{'lab_'+k:v for k,v in labs.items()})
