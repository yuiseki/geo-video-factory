"""分かれ目の仮説 1〜6 を数で確かめる。
使い方: python3 02_factors.py CACHE NET N02 N06
  NET: farthest-from-expressway の 01_network.py が作る道路の網 (OSM 2026-08-31、フェリー無し)
  N02: 国土数値情報 鉄道 N02-25 の Station.geojson / N06: 高速道路時系列 N06-25 の Joint (接続点) の geojson
仮説と判定の線は research/findings.md の 1 に、計算の前に書いた。
"""
import sys,json,pickle,re
from pathlib import Path
import numpy as np,pandas as pd,shapely,geopandas as gpd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.stats import spearmanr,mannwhitneyu
C,NET,N02,N06=sys.argv[1:];HERE=Path(__file__).resolve().parent;OUT=HERE/'out'
K=pickle.load(open(Path(C)/'keep.pkl','rb'));D=pd.read_csv(OUT/'peninsulas.csv').set_index('name')
# 重要港湾より上の港 (港湾法施行令 別表第一、2025-11 施行の版)。半島の中 (付け根の線の先) にある物を手で割り当てた
PORT=dict(渡島='函館',亀田='函館',津軽='',下北='むつ小川原',男鹿='秋田船川 (船川地区)',房総='木更津、千葉 (一部)',三浦='横須賀',能登='七尾',渥美='',知多='名古屋 (一部)、衣浦 (一部)',
 紀伊='和歌山下津、日高、尾鷲、津松阪 (一部)',児島='宇野、水島 (一部)',高縄='今治、松山、東予 (一部)',薩摩='鹿児島、川内 (一部)',大隅='志布志 (一部)',宇土='三角',根室='根室',)
stn=gpd.read_file(N02);stn['g']=stn.geometry.centroid
ic=gpd.read_file(N06);ic=ic[(ic.N06_014==9999)&~ic.N06_018.fillna('').str.contains('JCT')]  # いまある入口だけ。ジャンクションは除く
net=pickle.load(open(NET,'rb'));E=net['E'];pos=net['pos'];A=net['A'];n=len(pos)
big=A[(A.population>=500000)&A.pref.ne('東京都')];tk=A[(A.pref=='東京都')&(A.city.str.endswith('区',na=False)|A.name.str.endswith('区',na=False))]
print('50 万以上',len(big),big.name.tolist(),'東京',len(tk),tk.name.tolist()[:3])
u,v,h=E.u.values,E.v.values,E.h.values;fw=E.one.values>=0;bw=E.one.values<=0
def graph(rev):
    a=np.r_[u[fw],v[bw]];b=np.r_[v[fw],u[bw]];w=np.r_[h[fw],h[bw]]+1e-7
    return coo_matrix((w,(b,a) if rev else (a,b)),(n,n)).tocsr()
G=graph(True)
src=list(big.v)+[int(tk.v.iloc[0])];sn=list(big.name)+['東京 23 区']
if '新宿区' in tk.name.values:src[-1]=int(tk[tk.name=='新宿区'].v.iloc[0])
dist,_,S=dijkstra(G,True,src,min_only=True,return_predecessors=True)
lab=dict(zip(src,sn))
R=6371.0088;M=net['M']
from scipy.spatial import cKDTree
sph=lambda lo,la:np.c_[np.cos(np.radians(la))*np.cos(np.radians(lo)),np.cos(np.radians(la))*np.sin(np.radians(lo)),np.sin(np.radians(la))]*R
T=cKDTree(sph(M.lon.values,M.lat.values))
for nm,k in K.items():
    lo,la=k['tip'];c=np.cos(np.radians(la));f=lambda x,y:((np.asarray(x)-lo)*np.pi/180*R*c,(np.asarray(y)-la)*np.pi/180*R)
    P=k['P'];shapely.prepare(P)
    x,y=f(stn.g.x,stn.g.y);s=shapely.contains(P,shapely.points(x,y));ss=stn[s]
    D.loc[nm,'stations']=ss.N02_005.nunique() if 'N02_005' in ss else s.sum()
    if s.any():
        dd=k['dist'][cKDTree(k['cx']).query(np.c_[x[s],y[s]])[1]]/k['LEN'];D.loc[nm,'rail_reach']=dd.max();D.loc[nm,'rail_last']=ss.N02_005.values[dd.argmax()]
        nj=[r for r in ss.N02_003.unique()];D.loc[nm,'lines']='、'.join(nj[:12])
    x,y=f(ic.geometry.x,ic.geometry.y);D.loc[nm,'ic']=shapely.contains(P,shapely.points(x,y)).sum()
    m=k['M'];m=m[m['pop']>0];j=T.query(sph(m.lon.values,m.lat.values))[1];vv=M.v.values[j]
    t=dist[vv];w=m['pop'].values;ok=np.isfinite(t);o=np.argsort(t[ok]);cw=np.cumsum(w[ok][o])
    D.loc[nm,'h_city']=t[ok][o][np.searchsorted(cw,cw[-1]/2)]
    D.loc[nm,'city']=pd.Series(w[ok]).groupby([lab.get(q,'?') for q in S[vv][ok]]).sum().idxmax()
    far=m.d.values>=.9*k['LEN'];ff=far&ok;D.loc[nm,'h_tip']=np.median(t[ff]) if ff.any() else np.nan
    D.loc[nm,'port']=PORT.get(nm,'')
D['has_rail']=D.stations>0;D['has_ic']=D.ic>0;D['has_port']=D.port!=''
D.round(4).to_csv(OUT/'factors.csv')
X=D.drop(['渡島','志摩']);y=np.log(X.dens)
print('数',len(X))
for lab_,c in(('平らな土地','flat'),('駅の数/面積',None),('時間','h_city'),('細長さ','ratio')):
    z=X[c] if c else X.stations/X.area;r=spearmanr(z,y);print(lab_,round(r.statistic,2),round(r.pvalue,5))
for c in('has_rail','has_ic','has_port'):
    a,b=X.dens[X[c]],X.dens[~X[c]];print(c,len(a),len(b),'中央値',round(a.median(),1),round(b.median(),1),'p',round(mannwhitneyu(a,b).pvalue,5) if len(b) else None)
# 残差: 時間と平らを一緒に入れる
Z=np.c_[np.ones(len(X)),X.h_city,X.flat];be,_,_,_=np.linalg.lstsq(Z,y,rcond=None);pr=Z@be;print('時間と平らで説明',1-((y-pr)**2).sum()/((y-y.mean())**2).sum(),be)
print((y-pr).sort_values().round(2).to_string())
print(X.sort_values('dens')[['area','pop','dens','flat','stations','ic','port','h_city','city','h_tip','rail_reach','rail_last']].round(2).to_string())
