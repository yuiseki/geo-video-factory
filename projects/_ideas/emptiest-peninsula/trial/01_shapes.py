"""29 の半島の形、人口、混み具合、付け根から先への減り方を計算する。
使う物:
  MESH:  令和 2 年国勢調査 250 m メッシュ T001102.parquet
  ELEV:  国土数値情報 標高・傾斜度 5 次メッシュ (2011) の平均、最高、最低標高の CSV (G04-d、商用可)
手順:
  0. 00_mainland.py で本土の陸の形を作る
  1. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 01_shapes.py MESH ELEV CACHE
  2. 続けて 02_factors.py、03_1920.py、04_figures.py
付け根の線は lines.json。線の選び方は research/findings.md の 1 に、計算の前に書いた。
"""
import sys,json,pickle
from pathlib import Path
import numpy as np,pandas as pd,shapely
from shapely import wkb
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import split,transform
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
MESH,ELEV,CACHE=sys.argv[1:];HERE=Path(__file__).resolve().parent;OUT=HERE/'out'
LINES=json.load(open(HERE/'lines.json'))
R=6371.0088
def proj(lon0,lat0):
    c=np.cos(np.radians(lat0))
    return lambda x,y:((np.asarray(x)-lon0)*np.pi/180*R*c,(np.asarray(y)-lat0)*np.pi/180*R)
# 本土の陸。北海道、本州、四国、九州のいちばん大きい多角形だけを使う (島は入らない)
f=Path(CACHE)/'mainland.pkl'
main=pickle.load(open(f,'rb'))   # 00_mainland.py が作る
m=pd.read_parquet(MESH,columns=['KEY_CODE','T001102001','HTKSYORI'])
m=m[m.KEY_CODE.str.len()==10];m['pop']=pd.to_numeric(m.T001102001,errors='coerce').fillna(0)
def ll(k):
    i=lambda a,b:k.str[a:b].astype(int)
    q=lambda c:((c-1)//2,(c-1)%2)
    a,b=q(i(8,9));c,d=q(i(9,10))
    lat=(i(0,2)+i(4,5)/8+i(6,7)/80+a/160+c/320+1/640)/1.5
    lon=i(2,4)+100+i(5,6)/8+i(7,8)/80+b/160+d/320+1/640
    return lon.values,lat.values
m['lon'],m['lat']=ll(m.KEY_CODE)
e=pd.read_csv(ELEV,dtype={'code10':str}).dropna()
e['lon'],e['lat']=ll(e.code10)
print('mesh',len(m),m['pop'].sum(),'elev',len(e),flush=True)
EXT=4.
def cut(land,line,tip,mv=(0.,0.),ext=EXT):
    """線の両端を ext km のばして陸を切り、先端のある側を返す。mv だけ線を平行に動かす。"""
    p=np.array(line,float)+np.array(mv)
    d0=(p[0]-p[1])/np.hypot(*(p[0]-p[1]));d1=(p[-1]-p[-2])/np.hypot(*(p[-1]-p[-2]))
    ls=LineString(np.vstack([p[0]+d0*ext,p,p[-1]+d1*ext]))
    ps=[x for x in shapely.get_parts(land.difference(ls.buffer(.003))) if x.area>.01]
    t=Point(tip);i=int(np.argmin([x.distance(t) for x in ps]));rest=shapely.union_all([x for j,x in enumerate(ps) if j!=i])
    return ps[i],rest,ls
def inward(line,P):
    """付け根の線に直角で、半島の重心の側を向く向き。"""
    u=np.array(line[-1])-np.array(line[0]);u=u/np.hypot(*u);n=np.array([-u[1],u[0]]);g=np.array(P.centroid.coords[0])-(np.array(line[0])+np.array(line[-1]))/2
    return n if n@g>0 else -n
rows=[];prof=[];keep={}
for nm,v in LINES.items():
    lon0,lat0=v['tip'];pr=proj(lon0,lat0);tip=(0.,0.)
    isl=min(main,key=lambda k:main[k].distance(Point(lon0,lat0)))
    ln=np.array(v['line'],float);Lx,Ly=pr(ln[:,0],ln[:,1]);line=np.c_[Lx,Ly]
    D=max(np.hypot(Lx,Ly))
    dl=(D*1.8+15)/111;bb=box(lon0-dl*1.35,lat0-dl,lon0+dl*1.35,lat0+dl)
    raw=main[isl].intersection(bb)
    land=shapely.transform(raw,lambda a:np.c_[pr(a[:,0],a[:,1])])
    land0=land
    if 'extra' in v:   # 海峡の橋や埋め立てで、陸がつながって見える所をもう 1 本の線で切る
        ex=np.array(v['extra'],float);land=land.difference(LineString(np.c_[pr(ex[:,0],ex[:,1])]).buffer(.03))
    P,rest,seg=cut(land,line,tip,ext=v.get('ext',EXT));n=inward(line,P)
    share=P.area/sum(x.area for x in shapely.get_parts(land) if x.intersects(seg.buffer(.05)) or x is P)
    x0,y0,x1,y1=bb.bounds
    mm=m[m.lon.between(x0,x1)&m.lat.between(y0,y1)].copy();mm['x'],mm['y']=pr(mm.lon,mm.lat)
    ee=e[e.lon.between(x0,x1)&e.lat.between(y0,y1)].copy();ee['x'],ee['y']=pr(ee.lon,ee.lat)
    # 海の上に中心があるマス: 200 m 以内の本土に付ける。小さな島の人が混じる分は、市町村の数との検算で見る
    neck=seg.intersection(land).length
    def pop_in(Q,Z):
        pts=shapely.points(mm.x.values,mm.y.values);shapely.prepare(Q);s=shapely.dwithin(Q,pts,.2)
        i=np.where(s)[0];s[i]=shapely.distance(Q,pts[i])<=shapely.distance(Z,pts[i]);return s
    s=pop_in(P,rest);M=mm[s].copy()
    # 陸の道のり (250 m のマス目を 8 方向に伝う)
    g=.25;bx=P.bounds;nx=int((bx[2]-bx[0])/g)+3;ny=int((bx[3]-bx[1])/g)+3
    gx=bx[0]-g+np.arange(nx)*g;gy=bx[1]-g+np.arange(ny)*g;X,Y=np.meshgrid(gx,gy)
    shapely.prepare(P);inn=shapely.dwithin(P,shapely.points(X,Y),.13);idx=-np.ones(inn.shape,int);idx[inn]=np.arange(inn.sum())
    I=[];J=[];W=[]
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=idx[:ny-dy,max(0,-dx):nx-max(0,dx)];b=idx[dy:,max(0,dx):nx+min(0,dx)]
        ok=(a>=0)&(b>=0);I.append(a[ok]);J.append(b[ok]);W.append(np.full(ok.sum(),g*np.hypot(dx,dy)))
    N=inn.sum();cx=np.c_[X[inn],Y[inn]]
    ds=shapely.distance(seg,shapely.points(cx));src=np.where(ds<=g*.75)[0]
    I.append(np.full(len(src),N));J.append(src);W.append(ds[src]+1e-6)
    G=coo_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),(N+1,N+1)).tocsr()
    dist=dijkstra(G,False,N)[:N];fin=np.isfinite(dist);cx=cx[fin];dist=dist[fin]
    from scipy.spatial import cKDTree
    T=cKDTree(cx);M['d']=dist[T.query(M[['x','y']].values)[1]];LEN=dist.max()
    # 海岸線: 半島の縁から付け根の線を除いた所
    coast=P.boundary.difference(seg.buffer(.3))
    M['c']=shapely.distance(coast,shapely.points(M.x.values,M.y.values))
    cc=shapely.distance(coast,shapely.points(cx))
    in_=shapely.contains(P,shapely.points(ee.x.values,ee.y.values));E=ee[in_];flat=((E.elev_max-E.elev_min)<=15)&(E.elev_mean>-50)
    A=P.area;pop=M['pop'].sum()
    r=dict(name=nm,island=isl,area=A,pop=pop,dens=pop/A,neck=neck,length=LEN,ratio=LEN/max(neck,.1),flat=flat.mean(),elev=E.elev_mean.mean(),
      coast2_pop=M['pop'][M.c<=2].sum()/pop,coast2_land=(cc<=2).mean(),inhab=(M['pop']>0).sum()*.0625/A,peak=M.groupby([(M.x//1),(M.y//1)])['pop'].sum().max())
    q=np.minimum((dist/LEN*5).astype(int),4);qp=np.minimum((M.d/LEN*5).astype(int),4)
    for i in range(5):
        a=A*(q==i).mean();p=M['pop'][qp==i].sum();prof.append(dict(name=nm,part=i,area=a,pop=p,dens=p/a))
        r[f'd{i+1}']=p/a
    for tag,sh in(('in10',.1),('in20',.2),('out10',-.1)):
        Q,Z,_=cut(P if sh>0 else land,line,tip,n*sh*LEN,EXT+30 if sh>0 else EXT)
        if sh<0 and Q.area>P.area*2.5:print(nm,tag,'外へ動かすと切れない');continue
        pp=mm['pop'][pop_in(Q,shapely.union_all([Z,rest]) if sh>0 else Z)].sum();r['pop_'+tag]=pp;r['area_'+tag]=Q.area;r['dens_'+tag]=pp/Q.area
    rows.append(r);keep[nm]=dict(P=P,line=line,tip=v['tip'],land=land,M=M[['KEY_CODE','x','y','lon','lat','pop','d','c']],cx=cx,dist=dist,LEN=LEN)
    print(nm,isl,round(share,2),len(shapely.get_parts(seg.intersection(land))),f"面積{A:.0f} 人口{pop:.0f} 密度{pop/A:.1f} 首{neck:.1f} 長さ{LEN:.0f} 平ら{flat.mean():.2f}",flush=True)
D=pd.DataFrame(rows);D['r_pop']=D['pop'].rank();D['r_dens']=D.dens.rank()
D.round(4).to_csv(OUT/'peninsulas.csv',index=False);pd.DataFrame(prof).round(2).to_csv(OUT/'profile.csv',index=False)
pickle.dump(keep,open(Path(CACHE)/'keep.pkl','wb'))
