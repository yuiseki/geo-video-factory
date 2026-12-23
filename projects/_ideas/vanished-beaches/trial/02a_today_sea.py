"""いまの海の面を OpenStreetMap の海岸線から作る。02_beaches.py の前に 1 回だけ実行する。
使い方 (リポジトリの根で、systemd-run の上限つき): python3 trial/02a_today_sea.py tmp/.cache/vanished-beaches/osm
入力は 02_beaches.py の冒頭の手順 1 の tokyo.f.pbf と osaka.f.pbf、出力は sea.gpkg。"""
import sys,json,subprocess,geopandas as gpd,shapely
from shapely.geometry import shape,box
from shapely.ops import polygonize
D=sys.argv[1]
for b,crs,bb in(('tokyo',6677,(139.58,35.18,140.18,35.73)),('osaka',6674,(134.95,34.25,135.55,34.78))):
    subprocess.run(['osmium','tags-filter','--overwrite','-o',f'{D}/{b}.c.pbf',f'{D}/{b}.f.pbf','w/natural=coastline'],check=True,capture_output=True)
    subprocess.run(['osmium','export','--overwrite','-f','geojsonseq','--geometry-types=linestring,polygon','-o',f'{D}/{b}.c.seq',f'{D}/{b}.c.pbf'],check=True,capture_output=True)
    L=[]
    for l in open(f'{D}/{b}.c.seq'):
        g=shape(json.loads(l.strip('\x1e\n'))['geometry'])
        L+= [g] if g.geom_type=='LineString' else [x for p in shapely.get_parts(g) for x in [p.exterior,*p.interiors]]
    B=box(*bb); lines=[shapely.LineString(x.coords) for x in L]
    # 向き: 海は線の右側。面に分け、短い線分の右側の点を数えて海か決める
    net=shapely.union_all([x.intersection(B) for x in lines]+[B.exterior]); P=list(polygonize(net)); t=shapely.STRtree(P)
    v=[[0,0] for _ in P]
    for x in lines:
        c=x.coords
        for a,d in list(zip(c,c[1:]))[::3]:
            dx,dy=d[0]-a[0],d[1]-a[1]; n=(dx*dx+dy*dy)**.5
            if not n: continue
            mx,my=(a[0]+d[0])/2,(a[1]+d[1])/2; e=2e-6
            for s,k in((1,0),(-1,1)):
                q=shapely.Point(mx+s*dy/n*e,my-s*dx/n*e)
                for i in t.query(q,predicate='within'): v[i][k]+=1
    sea=shapely.union_all([p for p,(r,l) in zip(P,v) if r>l])
    g=gpd.GeoDataFrame(geometry=[sea],crs=4326).to_crs(crs); g.to_file(f'{D}/sea.gpkg',layer=b); print(b,len(L),len(P),round(g.area.sum()/1e6,1),'km2')
