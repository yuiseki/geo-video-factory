"""国土地理院の国道の線を 50 m ごとの点にし、いちばん近い OpenStreetMap の国道 (40 m 以内) から番号、一方通行、車線の数を写す。
使い方: python3 05_match.py gsi_lines.pkl osm.pkl pref_rings.json OUT.parquet
狭い (narrow) と数えるのは、国土地理院の幅員区分が 5.5 m 未満で、自動車専用の道、一方通行の線 (上下の車線が別の線になった所や出入り口)、連絡路を除いた所。"""
import sys,pickle,math,json
import numpy as np,pandas as pd,shapely
from scipy.spatial import cKDTree
G=pickle.load(open(sys.argv[1],'rb'));O=pickle.load(open(sys.argv[2],'rb'))
K=111190.;KX=K*math.cos(math.radians(35.5))
def dens(g,step):
    P=[]
    for a,b in zip(g,g[1:]):
        d=math.hypot((a[0]-b[0])*K*math.cos(math.radians(a[1])),(a[1]-b[1])*K);n=max(1,round(d/step))
        P+=[(a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n,d/n) for i in range(n)]
    return P
BAD={'planned','construction','proposed','path','footway','steps','abandoned','disused','razed'}
op=[];oi=[]
for j,(i,r,t,g) in enumerate(O):
    if t['highway'] in BAD:continue
    q=dens(g,15);op+=[(x,y) for x,y,_ in q];oi+=[j]*len(q)
op=np.array(op);oi=np.array(oi);tr=cKDTree(op*[KX,K])
rows=[];gi=[]
for j,(w,m,g,km,_) in enumerate(G):
    q=dens(g,50);rows+=q;gi+=[j]*len(q)
P=np.array(rows);gi=np.array(gi)
d,ix=tr.query(P[:,:2]*[KX,K],workers=2);hit=d<=40;j=np.where(hit,oi[np.minimum(ix,len(oi)-1)],-1)
get=lambda k:[O[a][2].get(k) if a>=0 else None for a in j]
df=pd.DataFrame(dict(lon=P[:,0],lat=P[:,1],m=P[:,2],line=gi,w=[G[a][0] for a in gi],mw=[G[a][1] for a in gi],d=d.round(1),osm=[O[a][0] if a>=0 else 0 for a in j],
 ref=[';'.join(map(str,O[a][1])) if a>=0 else '' for a in j],hw=get('highway'),oneway=get('oneway'),lanes=get('lanes'),owidth=get('width'),tunnel=get('tunnel')))
A=json.load(open(sys.argv[3]))['prefectures'];it=A.items() if isinstance(A,dict) else [(a.get('code') or a.get('name'),a.get('rings')) for a in A]
polys=[];names=[]
for n,rings in it:
    if isinstance(rings,dict):rings=rings.get('rings')
    for r in rings:
        if len(r)>=4:polys.append(shapely.Polygon(r));names.append(n)
st=shapely.STRtree(polys);a,b=st.query(shapely.points(P[:,0],P[:,1]),predicate='within')
pf=np.full(len(P),'',object);pf[a]=np.array(names,object)[b];df['pref']=pf
df['lt55']=df.w.isin(['3m未満','3m-5.5m未満'])
df['narrow']=df.lt55&(df.mw!=1)&~df.oneway.isin(['yes','-1'])&~df.hw.fillna('').str.endswith('_link')&~df.hw.fillna('').str.startswith('motorway')
df.to_parquet(sys.argv[4])
print('全長',df.m.sum()/1000,'5.5 m 未満',df[df.lt55].m.sum()/1000,'narrow',df[df.narrow].m.sum()/1000,'OSM と合わない',df[~hit].m.sum()/1000,'うち狭い',df[~hit&df.narrow].m.sum()/1000,'県なし',(df.pref=='').sum())
