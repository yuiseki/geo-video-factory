"""追加の比べ方。再現: python3 07_more.py CACHE 自動車検査登録情報協会の表を文字にしたファイル
1 駅から 500 m と昔の中心から 400 m の最高値の、1983 年 → 2026 年の変化 (地点は入れ替わるので目安)
2 県の車の持ち方 (2026 年 3 月末、世帯当たり)、2001 年の働く人の比と、動いた街、離れたままの街
"""
import sys,re,random,statistics as st
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);H=Path(__file__).parent
J=pd.read_parquet(C/'raw_points.parquet');V=pd.read_csv(H/'out/verdict.csv');V=V[V.suburb==0];K=pd.read_csv(H/'cities.csv',dtype=str).fillna('').set_index('city');S=gpd.read_parquet(C/'s12.parquet');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name');Q=pd.read_csv(H/'out/jobs.csv').set_index('city')
km=lambda a,b,c,d:np.hypot((a-c)*111.13,(b-d)*111.32*np.cos(np.radians(c)))
P='北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄'.split();car={}
for l in open(sys.argv[2],encoding='utf8'):
    m=re.match(r'\s*\d+\s+\d+\s+(\D+?)\s+([01]\.\d{3})\s',l)
    if m: car[re.sub(r'\s','',m[1])]=float(m[2])
print('県の数',len(car))
o=[]
for r in V[V.verdict.isin(['動いた','離れたまま'])].itertuples():
    c=r.city;q=S[(S.S12_001==K.station[c])&S.S12_002.str.startswith(K.op[c])];q=q[q.within(G.geometry[c].buffer(.01))];s=q.geometry.y.mean(),q.geometry.x.mean();a=J[J.name==c];t=a[a.year==1983].nlargest(1,'price').iloc[0];d=km(a.lat,a.lon,*s);e=km(a.lat,a.lon,t.lat,t.lon);f=lambda m,y:a[m&(a.year==y)].price.max()
    n=P[int(G.code5[c][:2])-1];o.append([c,r.verdict,f(d<=.5,1983),f(d<=.5,2026),f(e<=.4,1983),f(e<=.4,2026),car.get(n,np.nan),Q.r01[c],Q.r21[c]])
O=pd.DataFrame(o,columns='city verdict st83 st26 old83 old26 car r01 r21'.split());O['st_x']=(O.st26/O.st83).round(2);O['old_x']=(O.old26/O.old83).round(2);O.to_csv(H/'out/zones.csv',index=False);pd.set_option('display.width',250);print(O.to_string(index=False))
def perm(x,y,n=20000):
    random.seed(0);d=abs(st.median(x)-st.median(y));z=x+y;c=0
    for _ in range(n): random.shuffle(z);c+=abs(st.median(z[:len(x)])-st.median(z[len(x):]))>=d-1e-12
    return c/n
for k in('car','r01','st_x','old_x'):
    x,y=[O[O.verdict==v][k].dropna().tolist() for v in('動いた','離れたまま')];print(k,'中央値',round(st.median(x),3),len(x),round(st.median(y),3),len(y),'p',perm(x,y))
