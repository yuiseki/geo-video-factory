"""令和 2 年国勢調査の小地域の境界 (e-Stat、CC BY 4.0 互換) から、本土 4 つの陸の形を作る。
使い方: python3 00_mainland.py estat-boundary-2020/data/parquet CACHE
海の上に引かれた「水面調査区」(HCODE 8154) を必ず外す。入れたままだと、三河湾や名古屋港が陸になる。
"""
import sys,glob,pickle
import numpy as np,pandas as pd,shapely
from shapely.geometry import Polygon,Point
B,C=sys.argv[1:];groups=dict(北海道=[1],本州=[*range(2,36)],四国=[*range(36,40)],九州=[*range(40,47)]);main={}
for k,v in groups.items():
    us=[]
    for i in v:
        d=pd.read_parquet(f'{B}/r2ka{i:02d}.parquet',columns=['HCODE','geometry']);d=d[d.HCODE.astype(str).str.startswith('8101')]
        us.append(shapely.union_all(shapely.set_precision(shapely.make_valid(shapely.from_wkb(d.geometry.values)),1e-6)))
    u=shapely.union_all(us);ps=sorted((p for p in shapely.get_parts(u) if p.geom_type=='Polygon'),key=lambda p:-p.area);q=ps[0]
    big=[(round(Polygon(h).area*9000),Polygon(h)) for h in q.interiors if Polygon(h).area*9000>10]
    # 湖と境界のすき間は陸に数える (公表の面積と同じ)。大村湾だけは海なので穴のまま残す
    keep=[h.exterior for a,h in big if h.contains(Point(129.86,32.96))]
    m=Polygon(q.exterior,keep).simplify(1e-4);m=m if m.is_valid else max(shapely.get_parts(shapely.make_valid(m)),key=lambda z:z.area);main[k]=m
    print(k,len(ps),'広い穴',[(a,tuple(np.round(h.centroid.coords[0],2))) for a,h in big],shapely.get_num_coordinates(m),flush=True)
pickle.dump(main,open(f'{C}/mainland.pkl','wb'))
