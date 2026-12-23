"""琵琶湖を渡る橋を全部挙げ、北湖のどこに線を引けばいちばん短いかを調べる。
リポジトリの根から: python3 trial/01_bridges_and_width.py <キャッシュのフォルダ>
キャッシュの中身の作り方 (japan.osm.pbf は Geofabrik の日本の抽出、2026-08-31):
  osmium extract -b 135.55,34.75,136.65,35.85 -s complete_ways japan.osm.pbf -o shiga.osm.pbf
  osmium tags-filter shiga.osm.pbf w/highway w/railway=rail w/route=ferry r/route=ferry -o net.osm.pbf
  osmium tags-filter shiga.osm.pbf nwr/natural=water nwr/water nwr/place=island,islet nwr/amenity=ferry_terminal nwr/boundary=national_park,protected_area nwr/place=city,town,village,hamlet nwr/railway=station -o misc.osm.pbf
  ogr2ogr -f GPKG misc.gpkg misc.osm.pbf multipolygons points lines
  ogr2ogr -f GPKG net.gpkg net.osm.pbf lines
橋: bridge のある道と線路のうち、湖の面の中を 100 m より長く通るもの。
幅: 岸を 250 m ごとの点にし、2 点を結ぶ線がすべて水の上を通る組だけを見る。
    「回り道」は岸の線に沿った長さ (短いほう)。入り江を渡るだけの線と、湖を渡る線を分けるために使う。"""
import sys,json
import numpy as np,geopandas as gpd,pandas as pd
from shapely.geometry import LineString,Polygon,Point
from shapely import prepared,contains_xy
C=sys.argv[1].rstrip('/')+'/'
CRS=6674
g=gpd.read_file(C+'misc.gpkg',layer='multipolygons')
lake=g[g.osm_id=='63499'].to_crs(CRS).geometry.iloc[0].geoms[0]
print('湖の面積 km2 (島を除く)',round(lake.area/1e6,1),'島や岩の数',len(lake.interiors))
r=gpd.read_file(C+'net.gpkg',layer='lines',bbox=(135.8,34.9,136.4,35.6)).to_crs(CRS)
b=r[r.other_tags.fillna('').str.contains('"bridge"=>')].copy()
b['m']=b.geometry.intersection(lake).length;b=b[b.m>100]
ll=b.geometry.centroid.to_crs(4326);b['lat']=ll.y;b['lon']=ll.x
print(b.sort_values('lat',ascending=False)[['osm_id','name','highway','m','lat','lon']].round(4).to_string())
ring=lake.exterior;L=ring.length;n=int(L//250);s=np.arange(n)*L/n
P=np.array([ring.interpolate(x).coords[0] for x in s]);print('岸の長さ km',round(L/1e3,1),'点',n)
inner=Polygon(ring).buffer(5);prep=prepared.prep(inner)
wgs=gpd.GeoSeries([Point(p) for p in P],crs=CRS).to_crs(4326);lat=wgs.y.values;lon=wgs.x.values
yb=35.135 # 琵琶湖大橋より北だけ
idx=np.where(lat>yb)[0]
rows=[]
for a_,i in enumerate(idx):
    j=idx[a_+1:]
    d=np.hypot(*(P[j]-P[i]).T);w=np.abs(s[j]-s[i]);w=np.minimum(w,L-w)
    k=(w>15000)&(d<22000);
    for jj,dd,ww in zip(j[k],d[k],w[k]):rows.append((i,jj,dd,ww))
R=np.array(rows);R=R[np.argsort(R[:,2])]
def ok(i,j):return prep.contains(LineString([P[int(i)],P[int(j)]]))
out=[]
for need in (15,20,30,40,50,60,70,80,90,100):
    for i,j,d,w in R[R[:,3]>=need*1000]:
        if ok(i,j):
            out.append(dict(need_km=need,width_km=round(d/1e3,2),shore_km=round(w/1e3,1),a=[round(lat[int(i)],4),round(lon[int(i)],4)],b=[round(lat[int(j)],4),round(lon[int(j)],4)]));print(out[-1]);break
json.dump(out,open(C+'width.json','w'))

print('--- 西の岸の点ごとの、東の岸までのいちばん短い線')
def near(la,lo):return int(np.argmin((lat-la)**2+((lon-lo)*.82)**2))
E0,E1=near(35.1213,135.944),near(35.4491,136.1871)  # 東の岸: 琵琶湖大橋の東詰から塩津湾の口の東側
W0,W1=near(35.1213,135.926),near(35.4535,136.1556)  # 西の岸: 琵琶湖大橋の西詰から葛籠尾崎
def arc(p,q):
    f=np.arange(p,q+1) if p<=q else np.r_[np.arange(p,n),np.arange(0,q+1)]
    h=np.arange(q,p+1) if q<=p else np.r_[np.arange(q,n),np.arange(0,p+1)]
    return f if len(f)<len(h) else h
east=arc(E0,E1);west=arc(W0,W1);print('東の点',len(east),'西の点',len(west))
prof=[]
for i in west:
    d=np.hypot(*(P[east]-P[i]).T)
    for k in np.argsort(d)[:400]:
        if ok(i,east[k]):prof.append((lat[i],lon[i],lat[east[k]],lon[east[k]],d[k]/1e3));break
p=pd.DataFrame(prof,columns=['wlat','wlon','elat','elon','km'])
p.to_csv(C+'width_profile.csv',index=False)
for a in np.arange(35.12,35.50,.02):
    q=p[(p.wlat>=a)&(p.wlat<a+.02)]
    if len(q):print(round(a,2),q.loc[q.km.idxmin()].round(4).to_dict())
q=p[p.wlat>35.25];print('高島市の側 (北緯 35.25 度より北) でいちばん短い線',q[q.wlon<136.1].nsmallest(3,'km').round(4).to_dict('records'))
print('--- 街と街を結ぶ線の、水の上の長さ')
T={'新旭':(35.350,136.055),'彦根':(35.283,136.245),'今津':(35.396,136.036),'長浜':(35.378,136.262),'安曇川 (船木)':(35.313,136.079),'能登川 (愛知川河口)':(35.218,136.155),'高島 (大溝)':(35.286,136.018),'米原':(35.322,136.285)}
from pyproj import Transformer
tr=Transformer.from_crs(4326,CRS,always_xy=True)
for a,b_ in (('新旭','彦根'),('今津','長浜'),('今津','彦根'),('新旭','長浜'),('安曇川 (船木)','彦根'),('安曇川 (船木)','能登川 (愛知川河口)'),('高島 (大溝)','能登川 (愛知川河口)'),('新旭','米原')):
    l=LineString([tr.transform(*T[x][::-1]) for x in (a,b_)]);w=l.intersection(inner)
    print(a,b_,'全体',round(l.length/1e3,1),'水の上',round(w.length/1e3,1))
