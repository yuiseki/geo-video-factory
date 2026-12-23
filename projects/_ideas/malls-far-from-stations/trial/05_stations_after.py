"""モールの後にできた駅を、国土数値情報 鉄道 (N02) の年ごとの版で探す。
手順: python3 05_stations_after.py C   (C/n02/<年>/ に N02-05、08、11、13、15、19、23 を解凍し、N02-25 は第 2 引数)
いちばん近い駅までの距離 (店の中心から) が版の間で 300 m 以上縮んだ、または新しい駅名がいちばん近くに現れた店を出す。
出力: out/after.csv"""
import sys,glob,math,numpy as np,pandas as pd,geopandas as gpd
from pathlib import Path
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out'
M=pd.read_csv(O/'malls.csv');M=M[(M.how!='rough')&(M.area>=20000)].reset_index(drop=True)
FS={2005:'05/N02-05/N02-05-g_Station.shp',2008:'08/N02-08-g_Station.shp',2011:'11/N02-11_Station.shp',2013:'13/N02-13/N02-13_Station.shp',2015:'15/N02-15_Station.shp',2019:'19/N02-19_Station.geojson',2023:'23/UTF-8/N02-23_Station.geojson',2025:None}
P=gpd.GeoSeries(gpd.points_from_xy(M.lon,M.lat),crs=4326).to_crs(6677);R={}
for y,f in FS.items():
    s=gpd.read_file(C/'n02'/f if f else sys.argv[2],**({'encoding':'cp932'} if y in(2011,2013) else {}));s=s.set_crs(4326,allow_override=True) if s.crs is None else s
    ty=list(s.columns[:5]);t=s[ty[0]].astype(str);op=s[ty[3]].fillna('')
    s=s[~t.isin(['13','17'])&~((t=='21')&~op.str.contains('大阪市|近畿日本鉄道|京阪電気鉄道|北大阪急行|名古屋鉄道'))].copy()
    # 店のまわりは局所の縮尺で測る
    s['px']=s.geometry.centroid.x;s['py']=s.geometry.centroid.y;n=[];d=[]
    for lo,la in zip(M.lon,M.lat):
        q=s[(abs(s.px-lo)<.35)&(abs(s.py-la)<.3)]
        if not len(q): n.append('');d.append(np.nan);continue
        k=math.cos(math.radians(la));g=q.geometry.affine_transform([111320*k,0,0,110950,-lo*111320*k,-la*110950]);e=g.distance(__import__('shapely').Point(0,0));i=e.idxmin();n.append(q.loc[i,ty[4]]);d.append(round(e[i]))
    R[y]=(n,d);print(y,len(s))
rows=[]
Y=list(FS)
for i,r in M.iterrows():
    for a,b in zip(Y,Y[1:]):
        if R[b][1][i]<R[a][1][i]-300 and R[a][0][i]!=R[b][0][i]:
            op=r.first_new if r.era=='N' else '2000 年より前';rows.append((r.osm_name if r.osm_name==r.osm_name else r['name'],r['name'],r.pref_now,r.muni_now,r.era,r.area,op,a,R[a][0][i],R[a][1][i],b,R[b][0][i],R[b][1][i]))
D=pd.DataFrame(rows,columns='mall filed pref muni era area opens v0 st0 d0 v1 st1 d1'.split());D.to_csv(O/'after.csv',index=False);print(D.drop(columns='filed').to_string())
B=(M.area>=30000)&(M.era=='N');d5=pd.Series(R[2005][1])[B];d25=pd.Series(R[2025][1])[B];print('新しい店 3 万以上 中心から: 2005 年の駅で',d5.median(),(d5>1000).mean(),' 2025 年の駅で',d25.median(),(d25>1000).mean())
