"""1920 年の市町村のうち、29 の半島に入る物を並べる。
使い方: python3 03_1920_list.py CACHE N03_1920.parquet
  N03_1920: 国土数値情報 行政区域 (1920 年、商用可) を市町村ごとに溶かした物。
            作り方は projects/_ideas/river-stranded-borders/trial/00_n03_1920.py と同じ。
出力: CACHE/muni1920.csv (半島、県、郡と市町村、半島に入る面積の割合、島を除いた割合)
"""
import sys,pickle
from pathlib import Path
import numpy as np,pandas as pd,shapely
C,N=sys.argv[1:];K=pickle.load(open(Path(C)/'keep.pkl','rb'))
d=pd.read_parquet(N);g=shapely.make_valid(shapely.from_wkb(d.wkb.values));b=shapely.bounds(g)
rows=[]
for nm,k in K.items():
    lo,la=k['tip'];c=np.cos(np.radians(la));R=6371.0088;f=lambda a:np.c_[(a[:,0]-lo)*np.pi/180*R*c,(a[:,1]-la)*np.pi/180*R]
    P=k['P'];x0,y0,x1,y1=P.bounds;q=lambda x,y:(lo+x/(R*c)*180/np.pi,la+y/R*180/np.pi)
    X0,Y0=q(x0,y0);X1,Y1=q(x1,y1);s=np.where((b[:,0]<X1)&(b[:,2]>X0)&(b[:,1]<Y1)&(b[:,3]>Y0))[0]
    h=shapely.transform(g[s],f);s2=P.buffer(.3);LA=k['land']
    from scipy.spatial import cKDTree
    T=cKDTree(k['cx'])
    for i,z in zip(s,h):
        a=z.area
        if a<=0:continue
        o=z.intersection(s2).area/a
        if o<.02:continue
        o2=z.intersection(P).area/a      # 島はここで 0 に近くなる
        if o2<.02:continue
        o3=z.intersection(P).area/max(z.intersection(LA).area,1e-9)   # 本土の側だけで見た割合。島を持つ村で使う
        cc=z.intersection(P).representative_point();dd=k['dist'][T.query([cc.x,cc.y])[1]]/k['LEN']
        rows.append((nm,d.pref[i],d.name.iloc[i] if False else d['name'][i],d.code[i],round(a,2),round(o2,3),round(o3,3),round(dd,3)))
r=pd.DataFrame(rows,columns='半島 県 名 code 面積 割合 本土割合 先への位置'.split());r.to_csv(Path(C)/'muni1920.csv',index=False)
print(len(r));print(r.groupby('半島').agg(数=('名','size'),一部=('割合',lambda x:(x.between(.05,.95)).sum())).to_string())
