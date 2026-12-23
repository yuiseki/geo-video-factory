"""追加の計算。冬の通行止め、空港までの道のり、道は通るのに入口が無い町、工事中の道が全部できたとき。
使い方: python3 04_extra.py CACHE ADMIN AIRPORTS   (02_rank.py のあと。対象は 02 の定義 D)
  AIRPORTS: ourairports の airports の parquet か csv / CACHE/a.osm.pbf: highway=construction を含む抽出"""
import sys,pickle,re,subprocess
import numpy as np,pandas as pd,shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
C,ADMIN,AIR=sys.argv[1:]
N=pickle.load(open(f'{C}/net.pkl','rb'));pos,E,M=N['pos'],N['E'],N['M'];n=len(pos);A,_,EX,J=pickle.load(open(f'{C}/rank.pkl','rb'))
sph=lambda q:np.c_[np.cos(np.radians(q[:,1]))*np.cos(np.radians(q[:,0])),np.cos(np.radians(q[:,1]))*np.sin(np.radians(q[:,0])),np.sin(np.radians(q[:,1]))]*6371
def graph(E,w,rev=True):
    f=E.one.values;u,v=E.u.values,E.v.values;w=np.maximum(w,1e-7)
    a=np.r_[u[f>=0],v[f<=0]];b=np.r_[v[f>=0],u[f<=0]];w=np.r_[w[f>=0],w[f<=0]]
    o=np.lexsort((w,b,a));_,i=np.unique(a[o]*n+b[o],return_index=True);o=o[i]
    return csr_matrix((w[o],(b[o],a[o]) if rev else (a[o],b[o])),(n,n))
hi=(E.kind==0)|E.mr;H=E[hi];tg=np.unique(np.r_[H.u[H.one>=0],H.v[H.one<=0],EX])
P=pd.read_parquet(ADMIN,columns=['code5','ward','geometry']);P=P[P.ward.isna()|(P.ward=='')].set_index('code5')
G=graph(E,E.km.values);d0=dijkstra(G,indices=tg,min_only=True)
# 1. 冬: 知床横断道路と、国道252号 六十里越の県境のあたりを閉じる
def near(lon,lat,r):return (np.linalg.norm(sph((pos[E.u]+pos[E.v])/2)-sph(np.array([[lon,lat]])),axis=1)<r)
for nm,(lon,lat,r),towns in [('知床峠',(145.105,44.055,4),['羅臼町','標津町','斜里町']),('六十里越',(139.23,37.37,6),['只見町','檜枝岐村'])]:
    cut=near(lon,lat,r);print(nm,'閉じる辺',cut.sum(),'km',E.km[cut].sum().round(1));g=graph(E[~cut],E.km[~cut].values)
    d1,_,s1=dijkstra(g,indices=tg,min_only=True,return_predecessors=True);h1=dijkstra(graph(E[~cut],E.h[~cut].values),indices=tg,min_only=True)
    for t in towns:
        x=A[A.name==t].iloc[0];print(' ',t,'ふだん',round(d0[x.v],1),'冬',round(d1[x.v],1),'時間',round(h1[x.v],2),'冬の入口',pos[s1[x.v]].round(3))
# 2. 空港
a=pd.read_parquet(AIR) if AIR.endswith('parquet') else pd.read_csv(AIR)
a=a[(a.iso_country=='JP')&(a.scheduled_service.astype(str).isin(['yes','True','1','true']))].reset_index(drop=True)
road=np.unique(np.r_[E.u[~hi],E.v[~hi]]);_,j=cKDTree(sph(pos[road])).query(sph(a[['longitude_deg','latitude_deg']].values.astype(float)));av=road[j]
da,_,sa=dijkstra(graph(E,E.km.values),indices=np.unique(av),min_only=True,return_predecessors=True);name={v:k for k,v in zip(a.name,av)}
print('\n空港のほうが近い順 (D の入口 km、空港 km)')
A['air']=da[A.v]
for t in ['羅臼町','檜枝岐村','標津町','えりも町','中標津町','稚内市','根室市','珠洲市','天草市','苓北町','佐井村','大間町','十津川村','紋別市','只見町']:
    x=A[A.name==t].iloc[0];print(' ',t,round(x.D,1),round(x.air,1),name.get(sa[x.v]))
z=A[np.isfinite(A.D)&A.population.notna()];print('入口より空港のほうが近い市町村',(z.air<z.D).sum(),'/',len(z),z[z.air<z.D].nlargest(12,'D').name.tolist())
# 3. 道は通るのに入口が無い
geo=shapely.from_wkb(P.geometry.reindex(A.code5).values);ok=np.array([g is not None for g in geo]);idx=np.where(ok)[0];tr=shapely.STRtree(geo[idx])
mw=H[~H.link&(H.kind==0)];ends=pos[mw.u];ends2=pos[mw.v]
i,k=tr.query(shapely.linestrings(np.stack([ends,ends2],1)),predicate='intersects');thru=pd.Series(mw.km.values[i]).groupby(idx[k]).sum()
# 入口: 高速でない道から高速の道へ移れる点
low=np.zeros(n,bool);low[E.u[~hi]]=1;low[E.v[~hi]]=1;ent=tg[low[tg]]
i,k=tr.query(shapely.points(pos[ent]),predicate='intersects');cnt=pd.Series(1,index=idx[k]).groupby(level=0).sum()
i,k=tr.query(np.array(J.geometry),predicate='intersects');cn2=pd.Series(1,index=idx[k]).groupby(level=0).sum()
A['thru']=thru.reindex(A.index).fillna(0);A['ent']=cnt.reindex(A.index).fillna(0)+cn2.reindex(A.index).fillna(0)
z=A[(A.thru>4)&(A.ent==0)&A.population.notna()]
print('\n高速が通るのに入口が無い市町村',len(z));print(z.nlargest(15,'population')[['pref','name','population','thru','D']].round(1).to_string(index=False,header=False));print(' 役所から遠い順');print(z.nlargest(12,'D')[['pref','name','population','thru','D','D_ic']].round(1).to_string(index=False,header=False))
print('高速の道も入口も無い市町村',((A.thru==0)&(A.ent==0)&A.population.notna()&(A.land!='離島')).sum(),'離島',((A.land=='離島')&A.population.notna()).sum(),'全部',A.population.notna().sum())
# 4. 工事中
subprocess.run(['osmium','tags-filter',f'{C}/a.osm.pbf','w/highway=construction,proposed','--overwrite','-o',f'{C}/con.osm.pbf'],check=True)
p=subprocess.run(['osmium','export','-f','geojsonseq','-x','print_record_separator=false','--geometry-types=linestring',f'{C}/con.osm.pbf'],capture_output=True,text=True,check=True).stdout
import json
R=[]
for l in p.splitlines():
    f=json.loads(l);q=f['properties']
    if f['geometry']['type']!='LineString':continue
    c=q.get('construction') or q.get('proposed') or ''
    if c in('motorway','motorway_link') or (c.startswith('trunk') and (q.get('motorroad')=='yes' or re.search('自動車道|高規格|縦貫|横断',q.get('name','')))):R.append((q['highway'],c,q.get('name',''),shapely.length(shapely.from_geojson(json.dumps(f['geometry'])))*100,f['geometry']['coordinates']))
print('\n工事中や計画の線',len(R));print(pd.DataFrame(R,columns=['hw','c','name','km','g']).groupby(['hw','name']).km.sum().sort_values(ascending=False).head(50).round(1).to_string())
q=np.vstack([r[4] for r in R]);roads=cKDTree(sph(pos[road]));dd,jj=roads.query(sph(q));t2=np.unique(np.r_[tg,road[jj[dd<.3]]])
d2=dijkstra(G,indices=t2,min_only=True);A['F']=d2[A.v]
print('\n工事中と計画の線を全部足したとき');print(A[np.isfinite(A.F)&A.population.notna()].nlargest(15,'F')[['pref','name','population','D','F']].round(1).to_string(index=False,header=False))
