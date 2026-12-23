"""付け根の線を動かして、順位が替わるかを見る。
使い方: python3 01b_move_lines.py MESH CACHE   (01_shapes.py のあとに動かす)
動かし方: 半島の長さの 10 %、20 % だけ先へ。10 % だけ外へ。さらに、線の両端を別々に、長さの 15 % までの範囲で 40 回でたらめに前後させる。
"""
import sys,json,pickle,importlib.util
from pathlib import Path
import numpy as np,pandas as pd,shapely
from shapely.geometry import LineString,Point
MESH,C=sys.argv[1:];HERE=Path(__file__).resolve().parent;OUT=HERE/'out'
K=pickle.load(open(Path(C)/'keep.pkl','rb'));V=json.load(open(HERE/'lines.json'))
m=pd.read_parquet(MESH,columns=['KEY_CODE','T001102001']);m=m[m.KEY_CODE.str.len()==10];m['pop']=pd.to_numeric(m.T001102001,errors='coerce').fillna(0);m=m[m['pop']>0]
k=m.KEY_CODE;i=lambda a,b:k.str[a:b].astype(int)
a,b,c,d=(i(8,9)-1)//2,(i(8,9)-1)%2,(i(9,10)-1)//2,(i(9,10)-1)%2
m['lat']=(i(0,2)+i(4,5)/8+i(6,7)/80+a/160+c/320+1/640)/1.5;m['lon']=i(2,4)+100+i(5,6)/8+i(7,8)/80+b/160+d/320+1/640
R=6371.0088;rng=np.random.default_rng(20261224);rows=[]
def cut(land,p,tip,ext):
    u0=(p[0]-p[1])/np.hypot(*(p[0]-p[1]));u1=(p[-1]-p[-2])/np.hypot(*(p[-1]-p[-2]))
    ls=LineString(np.vstack([p[0]+u0*ext,p,p[-1]+u1*ext]));ps=[x for x in shapely.get_parts(land.difference(ls.buffer(.003))) if x.area>.01]
    j=int(np.argmin([x.distance(tip) for x in ps]));return ps[j],ps[:j]+ps[j+1:]
for nm,q in K.items():
    lo,la=q['tip'];cc=np.cos(np.radians(la));land=q['land'];P=q['P'];L=q['LEN'];p=q['line'];tip=Point(0,0)
    x=((m.lon.values-lo)*np.pi/180*R*cc);y=((m.lat.values-la)*np.pi/180*R);bx=land.bounds
    s=(x>bx[0]-1)&(x<bx[2]+1)&(y>bx[1]-1)&(y<bx[3]+1);x,y,w=x[s],y[s],m['pop'].values[s];pts=shapely.points(x,y);shapely.prepare(land);inl=shapely.contains(land,pts)
    u=(p[-1]-p[0])/np.hypot(*(p[-1]-p[0]));n=np.array([-u[1],u[0]]);n=n if n@(np.array(P.centroid.coords[0])-(p[0]+p[-1])/2)>0 else -n
    base=V[nm].get('ext',4.)
    def run(tag,m0,m1):
        t=np.linspace(0,1,len(p))[:,None];z=p+n*((1-t)*m0+t*m1)*L
        best=None
        for ext in (base,base+4,base+8,base+16,base+40):
            for ld in ([P,land] if max(m0,m1)<=.2 and min(m0,m1)>=0 else [land]):
                Q,re=cut(ld,z,tip,ext)
                r=Q.area/P.area;same=m0==m1
                if .3<r<2 and (r>1.003 if same and m0<0 else r<.99 if same and m0>0 else abs(r-1)>1e-4 if m0 or m1 else True):best=Q;break
            if best is not None:break
        if best is None:return
        shapely.prepare(best);i=np.where(shapely.contains(best,pts)|(shapely.dwithin(best,pts,.2)&~inl))[0]
        pop=w[i].sum();rows.append(dict(name=nm,tag=tag,area=best.area,pop=pop,dens=pop/best.area))
    run('base',0,0);run('in10',.1,.1);run('in20',.2,.2);run('out10',-.1,-.1)
    for j in range(40):run(f'r{j}',*rng.uniform(-.15,.15,2))
    r=pd.DataFrame(rows);r=r[r.name==nm];g=r[r.tag.str.startswith('r')]
    print(nm,r[~r.tag.str.startswith('r')].round(1)[['tag','area','pop','dens']].values.tolist(),'乱',len(g),g['pop'].quantile([.05,.5,.95]).round().tolist(),g.dens.quantile([.05,.5,.95]).round(1).tolist(),flush=True)
D=pd.DataFrame(rows);D.round(2).to_csv(OUT/'move_lines.csv',index=False)
for v in('pop','dens'):
    T=D.pivot(index='name',columns='tag',values=v);b=T['base'];T=T.apply(lambda c:c.fillna(b));rk=T.rank()
    print('==',v);
    for t in ('base','in10','in20','out10'):print(t,rk[t].sort_values().index[:6].tolist(),'…',rk[t].sort_values().index[-3:].tolist())
    rr=rk[[c for c in rk if c.startswith('r')]];print('でたらめ 40 回の 1 位',rr.idxmin().value_counts().to_dict(),'最多',rr.idxmax().value_counts().to_dict())
