"""仮の計算: 予定の終点の近くに住み、いまの駅から遠い人を 2020 年のメッシュで数える。リポジトリの直下で動かす。
駅の跡や予定地が資料で分かる 4 か所だけ。予定の全部の駅ではない。いまの駅は国土数値情報 N02 (2025 年度)。"""
import json,duckdb,numpy as np
M=np.array(duckdb.sql("select lon,lat,pop from 'tmp/.cache/sunless-villages/mesh250.parquet' where pop>0").fetchall(),float)
S=np.array([f['geometry']['coordinates'][0] for f in json.load(open('tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson'))['features']])
P={'美幸線 北見枝幸':(142.5774,44.9397),'岩日北線 六日市':(131.9355,34.3612),'呼子線 呼子':(129.8936,33.543),'高千穂線 高千穂':(131.3066,32.7147)}
T=0
for n,p in P.items():
    k=lambda A:np.hypot((A[:,0]-p[0])*np.cos(np.radians(p[1]))*111.32,(A[:,1]-p[1])*110.95)
    m=M[k(M)<=2]
    e=np.array([np.min(np.hypot((S[:,0]-x)*np.cos(np.radians(y))*111.32,(S[:,1]-y)*110.95)) for x,y,_ in m])
    q=int(m[e>2,2].sum()); T+=q
    print(n,'2 km 以内',int(m[:,2].sum()),'うち いまの駅から 2 km より遠い',q,'いちばん近い いまの駅まで',round(float(np.min(k(S))),1),'km')
print('合計',T)
