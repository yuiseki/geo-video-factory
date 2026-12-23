"""空港のまわりに住む人の数、標高、滑走路の長さを、いまの空港と移る前の空港で並べる。
使い方: python3 05_people.py OUTDIR OURAIRPORTS_DIR MESH500
  OUTDIR: 02_measure.py の airports.csv がある所 / MESH500: 令和 2 年国勢調査 500 m メッシュ T001141 (JGD2011) の parquet
人の数: 滑走路の中ほど (標点) から 3 km と 5 km 以内に中心があるマスの人口。移る前の空港のまわりは、いま (2020 年) の人口。"""
import sys,duckdb,numpy as np,pandas as pd
from scipy.spatial import cKDTree
OUT,OA,MESH=sys.argv[1:]
R=pd.read_csv(f'{OUT}/airports.csv');R=R[~R.kind.isin(['離島','離島便だけ'])].reset_index(drop=True)
O=duckdb.sql(f"""select a.latitude_deg lat,a.longitude_deg lon,a.elevation_ft*.3048 elev,max(r.length_ft)*.3048 rwy from '{OA}/airports.parquet' a join '{OA}/runways.parquet' r on r.airport_ref=a.id
 where a.iso_country='JP' and a.scheduled_service and coalesce(r.closed,0)=0 group by all""").df()
M=duckdb.sql(f"select KEY_CODE k,try_cast(T001141001 as int) p from '{MESH}'").df().dropna();k=M.k;i=lambda a,b:k.str[a:b].astype(int);q=i(8,9)-1
M['lat']=(i(0,2)+i(4,5)/8+i(6,7)/80+(q//2+.5)/160)/1.5;M['lon']=i(2,4)+100+i(5,6)/8+i(7,8)/80+(q%2+.5)/160
s=lambda D:np.c_[np.cos(np.radians(D.lat))*np.cos(np.radians(D.lon)),np.cos(np.radians(D.lat))*np.sin(np.radians(D.lon)),np.sin(np.radians(D.lat))]*6371
d,j=cKDTree(s(O)).query(s(R));old=(R.kind=='旧').values
R['elev']=np.where(old,np.nan,O.elev.values[j].round());R['rwy']=np.where(old,np.nan,O.rwy.values[j].round())
C=R[['lat','lon']].copy();C.loc[~old,['lat','lon']]=O.loc[j[~old],['lat','lon']].values
t=cKDTree(s(M));P=M.p.values
for r in(3,5):R[f'pop{r}']=[int(P[x].sum()) for x in t.query_ball_point(s(C),r)]
R['detour']=(R.ken_short/R.ken_line).round(2)
R.to_csv(f'{OUT}/sites.csv',index=False);pd.set_option('display.width',250);c=['name','ken_km','ken_min','ken_line','detour','elev','rwy','pop3','pop5']
print(R.sort_values('pop3',ascending=False)[c].to_string());N=R[~old]
hok=N.ken=='北海道庁'
for n,m in(('10 km 未満',N.ken_km<10),('10-20',(N.ken_km>=10)&(N.ken_km<20)),('20-30',(N.ken_km>=20)&(N.ken_km<30)),('30-60',(N.ken_km>=30)&(N.ken_km<60)),('60 以上、北海道を除く',(N.ken_km>=60)&~hok),('60 以上、北海道',(N.ken_km>=60)&hok)):print(n,m.sum(),'標高の中央値',N[m].elev.median(),'5 km の人口の中央値',N[m].pop5.median(),N[m].name.tolist())
for n,m in(('標高 100 m 以上',N.elev>=100),('標高 100 m 未満',N.elev<100)):print(n,m.sum(),'県庁まで',N[m&(~hok)].ken_km.median(),'いちばん近い 10 万人の市',N[m&~hok].city_km.median(),N[m].name.tolist())
