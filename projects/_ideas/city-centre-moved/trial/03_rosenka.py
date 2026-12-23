"""国税庁の「都道府県庁所在都市の最高路線価」の場所と、駅の距離を年ごとに並べる (地価公示とは別の物差し)。
再現: python3 03_rosenka.py CACHE 国勢調査の小地域の境界のフォルダ(r2kaNN.parquet)
入力 rosenka_places.csv: 1959 年と 1964 年は財務省広報誌「ファイナンス」2021 年 8 月号と 2024 年 8 月号の表、
1978 年と 1991 年は個人のサイト「都道府県市区町村」落書き帳の写し、2026 年は国税庁の別表。町名は、いまの町名に読み替えた。
距離は、町 (丁目が分かれば丁目) の面の中心から駅まで。町の大きさの分、100〜300 m の誤差がある。
出力: out/rosenka_distance.csv
"""
import sys,re,unicodedata
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);B=Path(sys.argv[2]);H=Path(__file__).parent
P=pd.read_csv(H/'rosenka_places.csv').fillna('');K=pd.read_csv(H/'cities.csv',dtype=str).set_index('city');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name');S=gpd.read_parquet(C/'s12.parquet')
kan='一二三四五六七八九'
n=lambda s:unicodedata.normalize('NFKC',s).replace('ケ','ヶ').replace('ｹ','ヶ')
o=[]
for _,r in P.iterrows():
    pc=G.code5[r.city][:2];b=pd.read_parquet(B/f'r2ka{pc}.parquet',columns=['CITY_NAME','S_NAME','AREA','X_CODE','Y_CODE'])
    b=b[b.CITY_NAME.fillna('').str.startswith(r.city)];b['n']=b.S_NAME.fillna('').map(n);b[['AREA','X_CODE','Y_CODE']]=b[['AREA','X_CODE','Y_CODE']].astype(float)
    q=S[(S.S12_001==K.station[r.city])&S.S12_002.str.startswith(K.op[r.city])];q=q[q.within(G.geometry[r.city].buffer(.01))];sy,sx=q.geometry.y.mean(),q.geometry.x.mean();d={'city':r.city}
    for k in P.columns[1:]:
        t=n(r[k])
        if not t: d[k]=np.nan;continue
        m=re.match(r'(.*?)(\d*)$',t);w=re.sub(r'\d',lambda x:kan[int(x[0])-1],m[1])
        z=b[b.n.str.startswith(w)]
        if m[2]:
            zz=z[z.n.str.contains(w+kan[int(m[2])-1]+'(?:丁目|番町)?$',regex=True)]
            if len(zz): z=zz
        if not len(z): print('見つからない',r.city,k,t,[x for x in b.n if x[:2]==w[:2]][:8]);d[k]=np.nan;continue
        ey=np.average(z.Y_CODE,weights=z.AREA);ex=np.average(z.X_CODE,weights=z.AREA);d[k]=round(float(np.hypot((ey-sy)*111.13,(ex-sx)*111.32*np.cos(np.radians(sy)))),2)
    o.append(d)
O=pd.DataFrame(o);O.to_csv(H/'out/rosenka_distance.csv',index=False);print(O.to_string(index=False))
for w in(.4,.5,.6):
    print(f'駅から {w} km 以内の街',{k:f'{(O[k]<=w).sum()}/{O[k].notna().sum()}' for k in O.columns[1:]})
