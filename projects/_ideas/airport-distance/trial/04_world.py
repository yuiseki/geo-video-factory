"""国ごとに同じ定義で、大きな街からいちばん近い定期便の空港までの直線の距離を比べる。
使い方: python3 04_world.py OURAIRPORTS_DIR GEONAMES_DIR OUTDIR
  OURAIRPORTS_DIR: ourairports-2026-08/data/parquet / GEONAMES_DIR: geonames/data/parquet/20261001
空港: OurAirports で scheduled_service があり、type が large_airport か medium_airport のもの。伊豆諸島への便だけの調布は外す。位置は標点 (滑走路の中心の近く)
街: GeoNames の人の住む所 (PPLX と、廃れた所を除く)。人口 10 万人以上と 30 万人以上。中心の街は、30 万人以上で、30 km 以内にもっと大きな街が無いもの。各国の同じ街の重なりは 5 km 以内で大きい方だけ残す"""
import sys,duckdb,numpy as np,pandas as pd
from scipy.spatial import cKDTree
OA,GN,OUT=sys.argv[1:]
C=dict(JP='日本',US='アメリカ',GB='イギリス',DE='ドイツ',FR='フランス',IT='イタリア',ES='スペイン',KR='韓国',TW='台湾',AU='オーストラリア',CA='カナダ',BR='ブラジル',NO='ノルウェー',SE='スウェーデン',TH='タイ')
A=duckdb.sql(f"select name,type,iata_code,iso_country cc,longitude_deg lon,latitude_deg lat from '{OA}/airports.parquet' where scheduled_service and type in('large_airport','medium_airport') and name<>'Chofu Airport'").df()
G=duckdb.sql(f"select name,country_code cc,feature_code fc,longitude lon,latitude lat,population pop from '{GN}/geoname/*.parquet' where feature_class='P' and feature_code not in('PPLX','PPLH','PPLQ','PPLW','PPLCH') and population>=100000 and country_code in {tuple(C)}").df()
s=lambda D:np.c_[np.cos(np.radians(D.lat))*np.cos(np.radians(D.lon)),np.cos(np.radians(D.lat))*np.sin(np.radians(D.lon)),np.sin(np.radians(D.lat))]*6371
R=[];keep=[]
for c,n in C.items():
    g=G[G.cc==c].sort_values('pop',ascending=False).reset_index(drop=True);x=s(g);t=cKDTree(x);drop=set()
    for i in range(len(g)):
        if i not in drop:drop|={j for j in t.query_ball_point(x[i],5) if j>i}
    g=g.drop(index=list(drop)).reset_index(drop=True);x=s(g);a=A[A.cc==c].reset_index(drop=True)
    d,j=cKDTree(s(a)).query(x);g['km'],g['airport']=d,a.name.values[j];keep.append(g)
    L=a[a.type=='large_airport'];dl,_=cKDTree(x).query(s(L));w=g['pop'].values
    g['center']=[not((np.linalg.norm(x-x[i],axis=1)<30)&(g['pop'].values>g['pop'].values[i])).any() for i in range(len(g))]
    keep[-1]=g;dL,_=cKDTree(s(L)).query(x);z=(g['pop']>=300000)&g.center;b=g['pop']>=300000;f=lambda v:round(float(np.median(v)),1)
    R.append((n,len(a),len(g),f(d),round((d<=10).mean()*100),round((d>30).mean()*100),int(b.sum()),f(d[b]),len(L),f(dl),int(z.sum()),f(d[z]),f(dL[z]),round((d[z]<=15).mean()*100)))
R=pd.DataFrame(R,columns=['国','空港','10万人以上の街','街から空港の中央値km','10km以内%','30km超%','30万人以上の街','同じく中央値km','大空港','大空港から10万人の街の中央値km','中心の街','中心の街の中央値km','中心の街から大空港','中心の街15km以内%'])
R.to_csv(f'{OUT}/world.csv',index=False);pd.set_option('display.width',250);print(R.sort_values('中心の街の中央値km').to_string())
K=pd.concat(keep);print(K[(K.cc=='JP')&(K['pop']>=300000)&K.center].sort_values('km')[['name','pop','km','airport']].to_string())
# 各国でいちばん人の多い 10 の街
top=K.sort_values('pop',ascending=False).groupby('cc').head(10);print(top.groupby('cc').km.median().round(1).sort_values())
print(top[top.cc.isin(['US','GB','DE','FR','KR'])][['cc','name','km','airport']].sort_values(['cc','km']).to_string())
