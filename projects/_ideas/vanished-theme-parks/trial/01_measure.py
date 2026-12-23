"""parks.csv の A の行について、まわりの人口、駅、高速の入口、似た施設、宿を測り、out/measured.csv に書く。
再現の手順 (リポジトリの一番上で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/vanished-theme-parks/trial/01_measure.py
入力: 2020 年国勢調査 1 km メッシュ、1995 年国勢調査 1 km メッシュ、国土数値情報 N06 (2025 年度) と S12、OpenStreetMap から抜いた宿 (osmium tags-filter tourism=hotel など)。
距離は点から点までの直線。人口は、中心が円の中にあるメッシュの足し算。"""
import zipfile, io, json, glob
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, duckdb
from shapely.geometry import shape
H=Path(__file__).resolve().parent; C=H.parents[3]/'tmp/.cache'
P=pd.read_csv(H/'parks.csv'); A=P[P.list=='A'].reset_index(drop=True)
def dist(la,lo,LA,LO):
    p=np.pi/180; a=np.sin((LA-la)*p/2)**2+np.cos(la*p)*np.cos(LA*p)*np.sin((LO-lo)*p/2)**2
    return 12742*np.arcsin(np.sqrt(a))
def mesh(k):
    k=k.astype(str); f=lambda i:k.str[i].astype(int)
    return (k.str[:2].astype(int)/1.5+f(4)/12+f(6)/120+1/240).values,(k.str[2:4].astype(int)+100+f(5)/8+f(7)/80+1/160).values
d=duckdb.sql(f"select KEY_CODE k, sum(T001100001::bigint) p from '{C}/estat-census-mesh-2020/T001100.parquet' where length(KEY_CODE)=8 group by 1").df()
m20=(*mesh(d.k),pd.to_numeric(d.p,errors='coerce').fillna(0).values)
L=[]
for z in glob.glob(str(C/'densest-square-kilometre/estat/T000751/*.zip')):
    zf=zipfile.ZipFile(z); L.append(pd.read_csv(io.BytesIO(zf.read(zf.namelist()[0])),encoding='cp932',dtype=str,skiprows=[1])[['KEY_CODE','T000751001']])
d=pd.concat(L).drop_duplicates('KEY_CODE'); d=d[d.KEY_CODE.str.len()==8]
la,lo=mesh(d.KEY_CODE); m95=(la+.0032,lo-.0032,pd.to_numeric(d.T000751001,errors='coerce').fillna(0).values)  # 日本測地系のずれをおおまかに直す
print('全国の人口', m20[2].sum(), m95[2].sum())
J=gpd.read_file(C/'farthest-from-expressway/n06/N06-25_GML/UTF-8/N06-25_Joint.shp'); J=J[J.N06_019.isin(['1','2'])]
i25=J[J.N06_014==9999]; i99=J[(J.N06_012<=1999)&(J.N06_014>=1999)]; print('IC',len(i25),len(i99))
S=gpd.read_parquet(C/'city-centre-moved/s12.parquet') if False else duckdb.sql(f"select * from '{C}/city-centre-moved/s12.parquet'").df()
import shapely
g=shapely.from_wkb([bytes(x) for x in S.geometry]); c=shapely.centroid(g); S['x']=shapely.get_x(c); S['y']=shapely.get_y(c)
last=[x for x in S.columns if x.startswith('S12_0') and x[4:].isdigit()][-1]; print('駅の最後の列',last,pd.to_numeric(S[last],errors='coerce').describe()['max'])
S['n']=pd.to_numeric(S[last],errors='coerce').fillna(0); S['sk']=S.S12_005==1
G=S.groupby('S12_001g').agg(name=('S12_001','first'),x=('x','mean'),y=('y','mean'),n=('n','sum'),sk=('sk','max')).reset_index()
big=G[(G.n>=50000)|G.sk]; print('駅',len(G),'大きな駅',len(big))
ho=[]
for l in open(C/'vanished-theme-parks/hotels.geojson'):
    o=json.loads(l)
    if o['properties'].get('tourism') in('hotel','motel','guest_house','hostel','resort'):
        q=shape(o['geometry']).representative_point(); ho.append((q.y,q.x))
ho=np.array(ho); print('宿',len(ho))
R=[]
for i,r in A.iterrows():
    f=lambda M:dist(r.lat,r.lon,M[0],M[1]); a,b=f(m20),f(m95); o={'name':r['name']}
    for k in(10,50,100): o[f'pop20_{k}']=int(m20[2][a<=k].sum()); o[f'pop95_{k}']=int(m95[2][b<=k].sum())
    s=dist(r.lat,r.lon,big.y.values,big.x.values); o['bigst_km']=round(s.min(),1); o['bigst']=big.name.values[s.argmin()]
    s=dist(r.lat,r.lon,G.y.values,G.x.values); o['st_km']=round(s.min(),1); o['st']=G.name.values[s.argmin()]
    for k,I in(('ic25',i25),('ic99',i99)):
        s=dist(r.lat,r.lon,I.geometry.y.values,I.geometry.x.values); o[k+'_km']=round(s.min(),1)
    s=dist(r.lat,r.lon,A.lat.values,A.lon.values); s[i]=9e9; o['near100']=int((s<=100).sum()); o['near_km']=round(s.min(),1)
    o['hotel10']=int((dist(r.lat,r.lon,ho[:,0],ho[:,1])<=10).sum()); R.append(o)
M=A.merge(pd.DataFrame(R),on='name'); M.to_csv(H/'out/measured.csv',index=False)
print(M[['name','status','pop20_50','pop95_50','pop20_100','bigst_km','bigst','ic25_km','ic99_km','near100','hotel10']].sort_values('pop20_50').to_string())
