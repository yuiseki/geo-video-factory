"""市町村の役所と、人の住む 1 km マスから、いちばん近い高速の入口までの道のりを、定義ごとに測る。
使い方: python3 02_rank.py CACHE OUTDIR   (01_network.py のあと)
定義 (国土数値情報 N06-25、2025-12-31 時点の路線種別)
  A 高速自動車国道だけ (種別 1)
  B 高速自動車国道と、それに並行する自動車専用道路 (種別 1、2)
  C N06 の全部 (B に、一般国道の自動車専用道路、本州四国連絡、都市高速を足す)
  D C に、OSM (2026-08-31) で motorway か motorroad=yes の道を全部足す (2026 年に開いた道と、N06 に無い無料の道)
  E D のうち、上下線の合計が 200 km 以上つながっている網だけ (孤立した短い区間を外す)
入口は、対象の道 (ランプを含む) に入れる最初の点。出口専用のランプは数えない。道のりは最短の km。"""
import sys,pickle,json
import numpy as np,pandas as pd,geopandas as gpd,shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
C,OUT=sys.argv[1:]
N=pickle.load(open(f'{C}/net.pkl','rb'));pos,E,A,M=N['pos'],N['E'],N['A'],N['M'];n=len(pos)
sph=lambda q:np.c_[np.cos(np.radians(q[:,1]))*np.cos(np.radians(q[:,0])),np.cos(np.radians(q[:,1]))*np.sin(np.radians(q[:,0])),np.sin(np.radians(q[:,1]))]*6371
G=f'{C}/n06/N06-25_GML/UTF-8/N06-25_'
S=gpd.read_file(G+'HighwaySection.geojson');S=S[S.N06_003.astype(int)==9999]
J=gpd.read_file(G+'Joint.geojson');J=J[(J.N06_014.astype(int)==9999)&(J.N06_019.astype(int)!=3)].reset_index(drop=True)
L=S.explode(ignore_index=True);pts,ty,nm=[],[],[]
for g,t,r in zip(L.geometry,L.N06_008.astype(int),L.N06_007):
    g=shapely.segmentize(g,.001);c=shapely.get_coordinates(g);pts.append(c);ty+=[t]*len(c);nm+=[r]*len(c)
T=cKDTree(sph(np.vstack(pts)));ty=np.array(ty);nm=np.array(nm)
hi=((E.kind==0)|E.mr).values;H=E[hi].copy()
mid=(pos[H.u]+pos[H.v])/2;d,j=T.query(sph(mid));lim=np.where(H.link,2.0,1.2)
H['typ']=np.where(d<lim,ty[j],0);H['road']=np.where(d<lim,nm[j],'')
# 辺ごとの種別は、道 (way) の中の多数に合わせる
H['typ']=H.groupby('way').typ.transform(lambda s:s.mode()[0])
print('対象の辺 km',H.groupby('typ').km.sum().round().to_dict())
new=H[(H.typ==0)&~H.link].assign(name=lambda x:x.way.map(N['name'])).groupby('name').agg(km=('km','sum'),lon=('u',lambda s:pos[s.iloc[0]][0].round(2)),lat=('u',lambda s:pos[s.iloc[0]][1].round(2)))
print('N06 に無い OSM の道 (往復の km)');print(new.sort_values('km',ascending=False).head(60).to_string())
cc=connected_components(csr_matrix((np.ones(len(H)),(H.u,H.v)),(n,n)),False)[1];sz=np.bincount(cc[H.u],H.km);big=np.where(sz>=200)[0]
sets=dict(A=H.typ==1,B=H.typ.isin([1,2]),C=H.typ>0,D=H.typ>=0,E=np.isin(cc[H.u],big))
f=E.one.values;u,v,km,h=E.u.values,E.v.values,np.maximum(E.km.values,1e-6),np.maximum(E.h.values,1e-7)
a=np.r_[u[f>=0],v[f<=0]];b=np.r_[v[f>=0],u[f<=0]]
def graph(w):
    w=np.r_[w[f>=0],w[f<=0]];o=np.lexsort((w,b,a));k=(a[o]*n+b[o]);_,i=np.unique(k,return_index=True);o=o[i]
    return csr_matrix((w[o],(b[o],a[o])),(n,n))   # 逆向き
GK,GH=graph(km),graph(h)
comp=connected_components(csr_matrix((np.ones(len(E)),(u,v)),(n,n)),False)[1]
c0=comp[A.v];isl={}
for k,p in dict(北海道='札幌市',本州='名古屋市',四国='高松市',九州='熊本市',沖縄本島='那覇市').items():isl[c0[np.where(A.name==p)[0][0]]]=isl.get(c0[np.where(A.name==p)[0][0]],'')+k
print('連なり',isl)
SHI={'徳島県','香川県','愛媛県','高知県'};KYU={'福岡県','佐賀県','長崎県','熊本県','大分県','宮崎県','鹿児島県'}
A['land']=['離島' if c not in isl else '北海道' if p=='北海道' else '沖縄本島' if p=='沖縄県' else '四国' if p in SHI else '九州' if p in KYU else '本州' for c,p in zip(c0,A.pref)]
# 01 の網に無い細い道でつながる入口 (多くはスマート IC) は、N06 の点から 1 km 以内の、高速でない道のいちばん近い点で補う
jp=sph(np.array([(g.x,g.y) for g in J.geometry]));alltg=np.unique(np.r_[H.u[H.one>=0],H.v[H.one<=0]])
low=np.zeros(n,bool);low[u[~hi]]=1;low[v[~hi]]=1;ent=alltg[low[alltg]]
gap=cKDTree(sph(pos[ent])).query(jp)[0]>1.2;li=np.where(low&(np.bincount(comp)[comp]>50))[0];dl,jl=cKDTree(sph(pos[li])).query(jp);dt,jt=T.query(jp)
ex=gap&(dl<1);print('点で補った入口',ex.sum(),J.N06_018[ex].tolist()[:40]);exv=li[jl];ext=ty[jt]
main=np.unique(np.r_[H.u[np.isin(cc[H.u],big)],H.v[np.isin(cc[H.u],big)]]);dm=cKDTree(sph(pos[main])).query(jp)[0]<2   # E には、大きな網のそばの入口だけを足す
ok_ex=dict(A=ex&(ext==1),B=ex&(ext<=2),C=ex,D=ex,E=ex&dm)
far=A.snap_km.values>2;A.loc[far,'land']='離島'   # 網に道が無い島
JT=cKDTree(sph(np.array([(g.x,g.y) for g in J.geometry])));res={}
for k,s in sets.items():
    x=H[np.asarray(s)];t=np.unique(np.r_[x.u[x.one>=0],x.v[x.one<=0],exv[ok_ex[k]]])
    D,_,src=dijkstra(GK,indices=t,min_only=True,return_predecessors=True)
    TT=dijkstra(GH,indices=t,min_only=True)
    A[k]=np.where(far,np.inf,D[A.v]);A[k+'_h']=TT[A.v];M[k]=D[M.v]
    s0=src[A.v];ok=s0>=0;dd,jj=JT.query(sph(pos[np.where(ok,s0,0)]))
    A[k+'_ic']=np.where(ok&(dd<2),J.N06_018.values[jj],'(N06に無い)');A[k+'_lon']=np.where(ok,pos[s0,0],np.nan);A[k+'_lat']=np.where(ok,pos[s0,1],np.nan)
A['line']=0.
pickle.dump((A,M,exv[ex],J),open(f'{C}/rank.pkl','wb'))
fin=lambda k:A[np.isfinite(A[k])&A.population.notna()]
for k in sets:
    print(f'\n== 定義 {k} 上位 20');print(fin(k).nlargest(20,k)[['pref','name','population','land',k,k+'_h',k+'_ic']].round(1).to_string(index=False,header=False))
    for land in ['本州','北海道','四国','九州','沖縄本島']:
        z=fin(k);z=z[z.land==land].nlargest(6,k);print(' ',land,' / '.join(f'{r["name"]} {r[k]:.0f}km ({r[k+"_ic"]})' for _,r in z.iterrows()))
    m=M[np.isfinite(M[k])];q=m.sort_values(k);w=q['pop'].cumsum()/q['pop'].sum()
    print('  人口の半分',round(q[k].values[np.searchsorted(w,.5)],1),'km 9 割',round(q[k].values[np.searchsorted(w,.9)],1),'km','遠い人の数',{x:int(m['pop'][m[k]>x].sum()) for x in(30,50,100,150)})
    z=fin(k)
    for lo in(1e4,3e4,5e4,1e5,2e5):print(f'  人口 {lo:.0f} 以上',' / '.join(f'{r["name"]} {r[k]:.0f}km' for _,r in z[z.population>=lo].nlargest(4,k).iterrows()))
print('\n離島の市町村',(A.land=='離島').sum(),A[A.land=='離島'].name.tolist())
A.drop(columns=['v','line','ward','geometry_source','city']).round(3).to_csv(f'{OUT}/towns.csv',index=False)
