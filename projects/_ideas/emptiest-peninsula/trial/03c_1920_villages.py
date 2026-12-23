"""村ごとの人口が全部読めた 8 つの半島で、付け根から先への混み具合を 1920 年と 2020 年で比べる。
使い方: python3 03c_1920_villages.py CACHE N03_1920.parquet
2020 年の人口は、250 m メッシュの中心が入る 1920 年の村に足す。半島の線で割れる村 (面積の 8 割より少ない) は外す。離島は足さない。
"""
import sys,re,pickle
from pathlib import Path
import pandas as pd,numpy as np,shapely
from shapely import STRtree
C,N=sys.argv[1:];H=Path(__file__).resolve().parent;V={}
for l in open(H.parent/'research/pop1920.txt'):
    if l[0]=='#':continue
    a,b=l.split('|');p,g=a.split()[:2]
    for w in b.split():
        n,x=w.split('=')
        if x!='?':V[p,g+n]=int(x)
m=pd.read_csv(Path(C)/'muni1920.csv');d=pd.read_parquet(N);K=pickle.load(open(Path(C)/'keep.pkl','rb'));out=[]
for p in ('松前','積丹','男鹿','牡鹿','三浦','渥美','佐田岬','宇土'):
    k=K[p];lo,la=k['tip'];c=np.cos(np.radians(la));R=6371.0088;M=k['M'];x=(M.lon-lo)*np.pi/180*R*c;y=(M.lat-la)*np.pi/180*R;pt=shapely.points(x,y)
    for t in m[(m.半島==p)&(m.本土割合>=.8)].itertuples():
        g=shapely.make_valid(shapely.from_wkb(d[(d.pref==t.県)&(d.name==t.名)].wkb.iloc[0]));g=shapely.transform(g,lambda a:np.c_[(a[:,0]-lo)*np.pi/180*R*c,(a[:,1]-la)*np.pi/180*R])
        ar=g.intersection(k['P']).area;q=M['pop'][shapely.contains(shapely.prepare(g) or g,pt)|(shapely.dwithin(g,pt,.05)&~shapely.contains(g,pt)&False)].sum()
        v=V.get((t.県,t.名))
        if p=='三浦' and '横須賀市' in t.名:v=89879
        out.append((p,t.名,t.先への位置,round(ar,2),v,q))
r=pd.DataFrame(out,columns='半島 名 位置 面積 人口1920 人口2020'.split());print('読めていない',r[r.人口1920.isna()].名.tolist())
r['密度1920']=r.人口1920/r.面積;r['比']=r.人口2020/r.人口1920;print(r.round(2).to_string())
for p,g in r.groupby('半島',sort=False):
    a=[g[(g.位置>=i)&(g.位置<j)] for i,j in((0,.5),(.5,1.01))];print(p,[(round(z.人口1920.sum()/z.面積.sum()),round(z.人口2020.sum()/z.面積.sum()),round(z.人口2020.sum()/z.人口1920.sum(),2)) if len(z) else None for z in a])
r.round(3).to_csv(H/'out/villages1920.csv',index=False)
