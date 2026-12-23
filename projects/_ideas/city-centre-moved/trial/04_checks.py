"""見かけの動きを除く確認と、動いた街と動かなかった街の比べ方。
再現: python3 04_checks.py CACHE  (先に 01〜03)
1 最高地点が 400 m 以上動いた年ごとに、新しい最高地点が前の年にもあったか (あれば値段の逆転、無ければ地点の追加の疑い)
2 1995 年と 2026 年の両方にある同じ地点だけで、駅前 (駅から 700 m 以内) ÷ 昔の中心 (1983 年の最高地点から 400 m 以内) の比
3 判定: 1983 年に 0.5 km より遠く、2026 年に 0.5 km 以内で、同じ 2 地点の逆転がある街を「動いた」とする
4 条件ごとの比べ方 (Fisher の正確検定、並べ替え検定)
出力: out/transitions.csv、out/verdict.csv
"""
import sys,random,statistics as st
from math import comb
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np
C=Path(sys.argv[1]);H=Path(__file__).parent
J=pd.read_parquet(C/'raw_points.parquet');O=pd.read_csv(H/'out/cities_result.csv');K=pd.read_csv(H/'cities.csv',dtype=str).fillna('').set_index('city')
S=gpd.read_parquet(C/'s12.parquet');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name')
def km(a,b,c,d): return np.hypot((a-c)*111.13,(b-d)*111.32*np.cos(np.radians(c)))
def sta(n,op,c):
    q=S[(S.S12_001==n)&S.S12_002.str.startswith(op)];q=q[q.within(G.geometry[c].buffer(.01))];return q.geometry.y.mean(),q.geometry.x.mean()
T=[];rr={}
for c in O.city:
    a=J[J.name==c];s=sta(K.station[c],K.op[c],c);a=a.assign(d=km(a.lat,a.lon,*s))
    top={y:q.nlargest(1,'price').iloc[0] for y,q in a.groupby('year')}
    for y in range(1984,2027):
        p,q=top[y-1],top[y];m=km(p.lat,p.lon,q.lat,q.lon)
        if m>.4:
            b=a[(a.year==y-1)&(a.uid==q.uid)];x=a[(a.year==y)&(a.uid==p.uid)]
            T.append([c,y,round(m,2),round(p.d,2),round(q.d,2),p.addr.split('　')[-1],q.addr.split('　')[-1],int(len(b)>0),int(len(x)>0),round(b.price.iloc[0]/p.price,2) if len(b) else '', round(q.price/x.price.iloc[0],2) if len(x) else ''])
    t=top[1983];a['dO']=km(a.lat,a.lon,t.lat,t.lon)
    w=a[a.year.isin([1995,2026])].pivot_table(index='uid',columns='year',values=['price','d','dO']).dropna()
    if len(w) and t.d>.9:
        i=(w['d'][2026]<=.7);j=(w['dO'][2026]<=.4)&~i
        if i.any() and j.any(): rr[c]=(int(i.sum()),int(j.sum()),round(w['price'][1995][i].max()/w['price'][1995][j].max(),2),round(w['price'][2026][i].max()/w['price'][2026][j].max(),2))
T=pd.DataFrame(T,columns='city year move_km d_before d_after from to new_point_existed_last_year old_point_still_exists ratio_last_year ratio_this_year'.split());T.to_csv(H/'out/transitions.csv',index=False)
O['same_pt_1995']=O.city.map(lambda c:rr.get(c,(0,0,np.nan,np.nan))[2]);O['same_pt_2026']=O.city.map(lambda c:rr.get(c,(0,0,np.nan,np.nan))[3])
pd.set_option('display.width',250);print(T[T.city.isin(O.city[O.suburb==0])].to_string(index=False))
def v(r):
    if r.city=='那覇市': return '駅が無かった'
    if r.d83<=.5: return '初めから駅前' if r.d26<=.5 else '駅前から離れた'
    if r.d26<=.5: return '動いた' if r.pairs>0 else '動いたように見える (地点の追加)'
    return '離れたまま'
O['verdict']=O.apply(v,axis=1);O.to_csv(H/'out/verdict.csv',index=False)
for g in(0,1): print('独立' if g==0 else '近郊',O[O.suburb==g].groupby('verdict').city.agg(['size',' '.join]).to_string())
for w in(.3,.4,.5,.6,.7): q=O[(O.suburb==0)&(O.city!='那覇市')];print('境目',w,'km 1983年に遠い',(q.d83>w).sum(),'うち2026年に以内',((q.d83>w)&(q.d26<=w)).sum(),'逆に離れた',((q.d83<=w)&(q.d26>w)).sum())
q=O[(O.suburb==0)&(O.city!='那覇市')];print('中央値 d1',q.d83.median(),q.d26.median(),'d3',q.d3_83.median(),q.d3_26.median())
A=O[(O.suburb==0)&(O.verdict=='動いた')];B=O[(O.suburb==0)&(O.verdict=='離れたまま')]
def fisher(a,b,c,d):
    n=a+b+c+d;r=a+b;k=a+c;p=lambda x:comb(k,x)*comb(n-k,r-x)/comb(n,r);p0=p(a);return sum(p(x) for x in range(max(0,r+k-n),min(r,k)+1) if p(x)<=p0*1.0000001)
def perm(x,y,n=20000):
    random.seed(0);d=abs(st.median(x)-st.median(y));z=x+y;c=0
    for _ in range(n): random.shuffle(z);c+=abs(st.median(z[:len(x)])-st.median(z[len(x):]))>=d-1e-12
    return c/n
sy=lambda r:int(str(r.shinkansen)[:4]) if str(r.shinkansen)[:4].isdigit() else 0
F={'城下町':lambda r:r.castle==1,'新幹線が中心の駅に来た (いつでも、ミニ新幹線も)':lambda r:sy(r)>0,'新幹線が 1983 年より後に中心の駅に来た':lambda r:sy(r)>1983,'路面電車が今も走る':lambda r:r.tram==1,'昔の中心が私鉄か地下鉄の中心の駅から 400 m 以内':lambda r:r.da83<=.4,'昔の中心が駅から 1 km より遠い':lambda r:r.d83>1,'県庁所在地':lambda r:r.cap==1,'2025 年の人口 50 万人以上':lambda r:r.pop25>=5e5}
print('動いた',list(A.city),'離れたまま',list(B.city))
for k,f in F.items():
    a=[r.city for r in A.itertuples() if f(r)];b=[r.city for r in B.itertuples() if f(r)];print(k,f'動いた {len(a)}/{len(A)} 離れたまま {len(b)}/{len(B)} p={fisher(len(a),len(A)-len(a),len(b),len(B)-len(b)):.3f}',a,b)
for k in('d83','ratio0','pop25'):
    x=A[k].dropna().tolist();y=B[k].dropna().tolist();print(k,'中央値',round(st.median(x),2),len(x),round(st.median(y),2),len(y),'p',perm(x,y))
print(O[(O.suburb==0)&O.same_pt_1995.notna()][['city','verdict','same_pt_1995','same_pt_2026']].to_string(index=False))
