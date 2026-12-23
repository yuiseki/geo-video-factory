"""海峡ごとに、陸と陸の最も短い距離と、島づたいに渡るときのいちばん広い海を測る。
使い方: python3 01_gaps.py ADMIN_PARQUET OUT.json
  ADMIN_PARQUET: jp-admin-2026-09 の municipalities.parquet (市区町村の形)
島づたいの道は、海のいちばん広い所が最も狭くなる道 (最小の最大)。0.02 km2 未満の岩は使わない。"""
import sys,json,heapq
import geopandas as gpd,numpy as np
from shapely.geometry import box
from shapely.ops import nearest_points,unary_union
ADMIN,OUT=sys.argv[1:]
# 名前: (範囲, 片側の点, もう片側の点)  点はその陸の上
S={
 '東京湾口':((139.60,35.10,140.0,35.40),(139.70,35.25),(139.93,35.25)),
 '伊勢湾口':((136.70,34.25,137.35,34.80),(137.25,34.65),(136.80,34.42)),
 '紀淡海峡':((134.75,34.10,135.25,34.45),(135.17,34.24),(134.87,34.32)),
 '豊予海峡':((131.70,33.10,132.40,33.50),(132.20,33.41),(131.78,33.20)),
 '早崎瀬戸':((129.95,32.35,130.40,32.80),(130.25,32.68),(130.08,32.42)),
 '長島海峡':((129.90,32.05,130.35,32.40),(130.02,32.28),(130.13,32.13)),
 '関門 (新しい道)':((130.80,33.86,130.925,33.965),(130.905,33.945),(130.87,33.875)),
 '明石海峡':((134.90,34.52,135.10,34.70),(135.05,34.66),(134.95,34.55)),
 '津軽海峡 (西)':((139.95,41.10,140.40,41.65),(140.35,41.13),(140.20,41.55)),
}
a=gpd.read_parquet(ADMIN,columns=['pref','name','geometry']);R={}
for n,(b,p,q) in S.items():
    B=box(*b);g=a[a.intersects(B)];u=unary_union(g.geometry.buffer(0)).intersection(B.buffer(.1))
    crs=g.estimate_utm_crs();parts=gpd.GeoSeries(list(getattr(u,'geoms',[u])),crs=a.crs).to_crs(crs)
    parts=parts[parts.area>2e4].reset_index(drop=True)
    pt=gpd.GeoSeries(gpd.points_from_xy([p[0],q[0]],[p[1],q[1]]),crs='EPSG:4326').to_crs(crs)
    i,j=[int(parts.distance(x).idxmin()) for x in pt]
    w=lambda x:gpd.GeoSeries([x],crs=crs).to_crs(4326).iloc[0].coords[0]
    if i==j:print(n,'同じ陸',i);continue
    m=nearest_points(parts[i],parts[j]);d0=m[0].distance(m[1])/1000
    D=np.array([parts.distance(x) for x in parts])
    best={i:(0,0)};prev={};h=[(0,0,i)]
    while h:
        mx,s,k=heapq.heappop(h)
        if (mx,s)>best[k]:continue
        for l in range(len(parts)):
            c=(max(mx,D[k,l]),s+D[k,l])
            if l!=k and (l not in best or c<best[l]):best[l]=c;prev[l]=k;heapq.heappush(h,(*c,l))
    path=[j]
    while path[-1]!=i:path.append(prev[path[-1]])
    path=path[::-1];hops=[]
    for k,l in zip(path,path[1:]):
        x=nearest_points(parts[k],parts[l]);hops.append(dict(km=round(D[k,l]/1000,2),a=[round(v,4) for v in w(x[0])],b=[round(v,4) for v in w(x[1])]))
    R[n]=dict(shore_km=round(d0,2),shore=[[round(v,4) for v in w(x)] for x in m],widest_hop_km=round(best[j][0]/1000,2),hops=hops)
    print(n,'岸から岸',R[n]['shore_km'],'km',R[n]['shore'],'/ 島づたいのいちばん広い海',R[n]['widest_hop_km'],'km',[x['km'] for x in hops])
json.dump(R,open(OUT,'w'),ensure_ascii=False,indent=1)
