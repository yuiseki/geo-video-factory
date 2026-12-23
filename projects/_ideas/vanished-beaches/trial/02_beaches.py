"""東京湾と大阪湾の昔の海水浴場 28 か所と、名簿の外の数か所の、昔の渚の位置、いまの海までの距離、いまの土地利用を測る。

再現の手順:
  1. tmp/.cache/vanished-beaches/osm/ に、Geofabrik の日本の OpenStreetMap (2026-08-31 時点) から
     osmium extract -s complete_ways で東京湾 (139.55,35.15,140.20,35.75) と大阪湾 (134.93,34.22,135.60,34.80) を切り出す
     tags-filter で landuse、leisure、natural、amenity、aeroway、highway、building、man_made を残し、tokyo.f.pbf、osaka.f.pbf とする
  2. 海岸線から海の面を作り sea.gpkg の層 tokyo、osaka とする (海は線の右側)
  3. 国土調査の土地履歴調査 (明治の 5 万分の 1 地形図の読み取り、PL21 の 12 が水部) から昔の海を作る
     東京湾は tmp/.cache/edo-coastline-population/out/reclaimed.gpkg の層 sea1909、大阪湾は lf/ の図幅 5 枚
  4. リポジトリの根で systemd-run の上限を付けて python3 trial/02_beaches.py
点は、資料の町名や施設の前の、昔の渚 (明治の海岸線) のいちばん近い所に置く。
"""
import csv, glob, json, subprocess
from pathlib import Path
import geopandas as gpd, pandas as pd, shapely
from shapely.geometry import Point, shape
R=Path(__file__).resolve().parents[4]; C=R/'tmp/.cache/vanished-beaches'; H=Path(__file__).resolve().parents[1]
rows=[r for r in csv.DictReader(open(H/'research/beaches_input.csv',encoding='utf-8'))]
EP={'tokyo':6677,'osaka':6674}
def oldsea(b):
    f=C/f'out/oldsea_{b}.gpkg'
    if f.exists(): return gpd.read_file(f).geometry.iloc[0]
    if b=='tokyo': g=gpd.read_file(R/'tmp/.cache/edo-coastline-population/out/reclaimed.gpkg',layer='sea1909').to_crs(6677).union_all()
    else:
        L=[]
        for p in glob.glob(str(C/'lf/*/PL21*.shp')):
            d=gpd.read_file(p,encoding='cp932'); L.append(d[d.code.astype(str)=='12'].to_crs(6674)[['geometry']])
        w=pd.concat(L).geometry.make_valid().union_all().buffer(15).buffer(-15)
        P=shapely.get_parts(w.buffer(-60)); m=max(P,key=lambda p:p.area); g=shapely.union_all([p for p in P if p is m or (p.area>2e5 and p.distance(m)<800)]).buffer(60)
    gpd.GeoDataFrame(geometry=[g],crs=EP[b]).to_file(f); return g
def join(sea,b):
    """海岸線の内側に描かれた運河、水路、川の水面のうち、海とつながる物を海に足す。"""
    f=C/f'osm/{b}.water.gpkg'
    if not f.exists():
        subprocess.run(['osmium','tags-filter','--overwrite','-o',str(C/f'osm/{b}.w.pbf'),str(C/f'osm/{b}.f.pbf'),'a/natural=water'],check=True,capture_output=True)
        subprocess.run(['osmium','export','--overwrite','--geometry-types=polygon','-f','geojsonseq','-o',str(C/f'osm/{b}.w.seq'),str(C/f'osm/{b}.w.pbf')],check=True,capture_output=True)
        L=[shape(json.loads(l.strip('\x1e\n'))['geometry']) for l in open(C/f'osm/{b}.w.seq')]
        gpd.GeoDataFrame(geometry=L,crs=4326).to_crs(EP[b]).to_file(f)
    w=gpd.read_file(f).geometry.make_valid(); u=shapely.union_all([sea.buffer(3),*w.buffer(3)])
    m=max(shapely.get_parts(u),key=lambda p:p.area); return m.buffer(-3)
URB={'residential','commercial','retail','institutional','religious','education'}; IND={'industrial','port','railway','harbour','depot'}
def kind(p):
    lu=p.get('landuse',''); le=p.get('leisure',''); na=p.get('natural',''); am=p.get('amenity','')
    if p.get('aeroway'): return '空港'
    if le in('park','garden','pitch','sports_centre','stadium','golf_course','swimming_pool','track','playground','nature_reserve','marina','water_park') or lu in('recreation_ground','grass','village_green','forest','cemetery') or na in('wood','grassland'): return '公園と緑'
    if na in('beach','sand'): return '砂浜'
    if na=='water' or lu in('basin','reservoir'): return '水面'
    if am in('school','university','hospital','college','kindergarten','place_of_worship') or lu in URB: return '街'
    if lu in IND or p.get('man_made') in('works','wastewater_plant','storage_tank'): return '工場と港'
    if am=='parking': return '街'
    return None
ORDER=['空港','水面','砂浜','公園と緑','工場と港','街']; WID=dict(motorway=22,trunk=22,primary=18,secondary=14,tertiary=10,residential=6,unclassified=6,service=4,living_street=5)
out=[]
for b in('tokyo','osaka'):
    E=EP[b]; sea=gpd.read_file(C/'osm/sea.gpkg',layer=b).to_crs(E).geometry.union_all(); all_=join(sea,b); core=shapely.get_parts(all_.buffer(-100)); big=max(core,key=lambda p:p.area); wide=big.buffer(100).intersection(all_); sea=all_
    old=oldsea(b); shore=old.boundary
    S=[r for r in rows if r['湾']=={'tokyo':'東京湾','osaka':'大阪湾'}[b]]
    a=gpd.GeoSeries([Point(float(r['目印の経度']),float(r['目印の緯度'])) for r in S],crs=4326).to_crs(E)
    pts=[]
    for r,p in zip(S,a):
        q=p if r['渚へ動かす']=='0' else shapely.ops.nearest_points(shore,p)[0]; pts.append(q); r['_動']=round(q.distance(p))
    disc=shapely.union_all([p.buffer(320) for p in pts]); T=C/f'osm/{b}.near.seq'
    if not T.exists():
        bb=gpd.GeoSeries([p.buffer(700) for p in pts],crs=E).to_crs(4326)
        gj={'type':'Feature','properties':{},'geometry':shapely.geometry.mapping(shapely.geometry.MultiPolygon([g for g in shapely.get_parts(bb.union_all())]))}
        (C/f'osm/{b}.poly.geojson').write_text(json.dumps(gj))
        subprocess.run(['osmium','extract','-p',str(C/f'osm/{b}.poly.geojson'),'-s','smart','--overwrite','-o',str(C/f'osm/{b}.near.pbf'),str(C/f'osm/{b}.f.pbf')],check=True,capture_output=True)
        subprocess.run(['osmium','export','--overwrite','-f','geojsonseq','-o',str(T),str(C/f'osm/{b}.near.pbf')],check=True,capture_output=True)
    pol=[];rd=[]
    for l in open(T,encoding='utf-8'):
        d=json.loads(l.strip('\x1e\n')); p=d['properties']; g=shape(d['geometry'])
        if g.geom_type.endswith('Polygon'):
            k=kind(p)
            if k: pol.append((k,g))
            elif p.get('building'): pol.append(('街',g))
        elif g.geom_type=='LineString' and p.get('highway') in WID: rd.append((WID[p['highway']],g))
    G=gpd.GeoDataFrame({'k':[k for k,_ in pol]},geometry=[g for _,g in pol],crs=4326).to_crs(E); G['geometry']=G.make_valid(); Rd=gpd.GeoDataFrame({'w':[w for w,_ in rd]},geometry=[g for _,g in rd],crs=4326).to_crs(E)
    for r,q in zip(S,pts):
        c=q.buffer(300); A=c.area; res={}; rest=c
        rr=Rd[Rd.intersects(c)]; road=shapely.union_all(list(rr.buffer(rr.w/2))).intersection(c).difference(sea) if len(rr) else shapely.Polygon()
        ss=c.intersection(sea); res['海']=ss.area/A; rest=rest.difference(ss); res['道路']=road.area/A; rest=rest.difference(road)
        for k in ORDER:
            u=G[(G.k==k)&G.intersects(c)]; x=(shapely.union_all(list(u.geometry)).intersection(rest) if len(u) else shapely.Polygon()); res[k]=x.area/A; rest=rest.difference(x)
        res['分からない']=rest.area/A
        ll=gpd.GeoSeries([q],crs=E).to_crs(4326).iloc[0]
        r.update(経度=round(ll.x,5),緯度=round(ll.y,5),目印から動かした距離m=r.pop('_動'),広い海まで_m=round(q.distance(wide)),いちばん近い海の水まで_m=round(q.distance(sea)),**{f'{k}%':round(v*100) for k,v in res.items()}); out.append(r)
D=pd.DataFrame(out).sort_values('広い海まで_m',ascending=False); D.to_csv(H/'research/beaches.csv',index=False)
pd.set_option('display.width',250,'display.max_rows',99,'display.max_columns',30,'display.unicode.east_asian_width',True)
print(D[['名簿','名前','分類','位置','目印から動かした距離m','広い海まで_m','いちばん近い海の水まで_m']+[c for c in D if c.endswith('%')]].to_string())
