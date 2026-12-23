"""距離の答えと、仮説の当たり外れを数える。手順: python3 04_answer.py (先に 03)。出力: 画面と out/answer.txt"""
import sys,numpy as np,pandas as pd
from pathlib import Path
O=Path(__file__).resolve().parent/'out';M=pd.read_csv(O/'malls.csv');K=pd.read_csv(O/'controls.csv')
out=open(O/'answer.txt','w')
def P(*a): print(*a);print(*a,file=out)
M=M[(M.how!='rough')&M.d_station.notna()]
def line(t,g,c='d_station'):
    d=g[c];P(f"{t}: {len(g)} 店、中央値 {d.median():.0f} m、300 m 以内 {100*(d<=300).mean():.0f} %、1 km 超 {100*(d>1000).mean():.0f} % ({(d>1000).sum()})、2 km 超 {100*(d>2000).mean():.0f} % ({(d>2000).sum()})")
B=M[M.area>=30000]
N=B[B.era=='N']
P('== 店舗面積 3 万 m2 以上');line('全部',B);line('全部、百貨店を除く',B[~B.depart])
for e,n in(('N','2000 年度からの新しい店'),('K','前からある店')):
    g=B[B.era==e];line(n,g);line(n+'、百貨店を除く',g[~g.depart]);line(n+'、大都市の 11 都府県',g[g.metro]);line(n+'、地方',g[~g.metro])
line('新しい店、電停も駅に数える',N,'d_station_tram');line('新しい店、OSM の形がある店だけ',N[N.how=='osm'])
P('== 面積を変える (新しい店)')
for a in(20000,30000,40000,50000):
    g=M[(M.era=='N')&(M.new_area>=a)];line(f'{a} 以上',g);line(f'  うち地方',g[~g.metro])
P('== いちばん遠い店');
for r in B.sort_values('d_station',ascending=False).head(12).itertuples(): P(r.pref_now,r.muni_now,r.osm_name if r.osm_name==r.osm_name else r.name,r.era,r.d_station,r.station)
P('== 県ごと (新しい店、5 店以上)');g=N.groupby('pref_now').d_station.agg(['size','median']);P(g[g['size']>=5].sort_values('median').to_string())
P('== 届出の年度と場所 (新しい店)')
for a,b in((2000,2004),(2005,2007),(2008,2012),(2013,2017),(2018,2022)): line(f'{a}〜{b} 年度',N[N.first_fy.between(a,b)])
line('2007 年度まで',N[N.first_fy<=2007]);line('2008 年度から',N[N.first_fy>=2008]);line('  地方 2007 まで',N[(N.first_fy<=2007)&~N.metro]);line('  地方 2008 から',N[(N.first_fy>=2008)&~N.metro])
S=M[(M.era=='N')&(M.new_area>=20000)];line('2 万 m2 以上 2007 年度まで',S[S.first_fy<=2007]);line('2 万 m2 以上 2008 年度から',S[S.first_fy>=2008])
P('== 比べる場所 (同じ県、中心の点から)。対の比べ: 店の値が、同じ県の 20 点の何番目か')
K=K[K.d_station.notna()]
for t,g in(('新しい店',N),('新しい店、地方',N[~N.metro]),('新しい店、大都市',N[N.metro]),('前からある店',B[B.era=='K'])):
    for mode in('pop','cell'):
        k=K[(K['mode']==mode)&K.mall.isin(g.index)]
        for c,n,th in(('c_station','駅',1000),('c_ic','高速の出口',3000),('c_road','太い道',300),('c_border','市町村の境',1000)):
            x=g[c];y=k[c];w=k[k.mall.isin(g.index)].groupby('mall')[c].apply(list)
            rk=np.array([(np.array(w[i])<x[i]).mean()+.5*(np.array(w[i])==x[i]).mean() for i in g.index if i in w.index])
            rng=np.random.default_rng(1);bs=[rng.choice(rk,len(rk)).mean() for _ in range(2000)]
            P(f"{t} [{mode}] {n}: 店 中央値 {x.median():.0f} m、比べる場所 {y.median():.0f} m。{th} m 以内 {100*(x<=th).mean():.0f} % 対 {100*(y<=th).mean():.0f} %。順位の平均 {rk.mean():.2f} ({np.percentile(bs,2.5):.2f}〜{np.percentile(bs,97.5):.2f}、0.5 なら差なし)")
