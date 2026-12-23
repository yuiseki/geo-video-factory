"""3 つの測り方 (年報の車道 5.5 m 未満、国土地理院の道路縁 5.5 m 未満、OpenStreetMap の 1 車線) を、県と路線で突き合わせる。
使い方: python3 06_compare.py pts.parquet research/ OUT.csv"""
import sys,pandas as pd
d=pd.read_parquet(sys.argv[1]);R=sys.argv[2]
p=pd.read_csv(f'{R}/prefectures.csv');p=p[(p.table==19)&(p.code>0)].set_index('name')
two=~d.oneway.isin(['yes','-1'])&(d.mw!=1)&~d.hw.fillna('').str.endswith('_link')&~d.hw.fillna('').str.startswith('motorway')
d['osm1']=two&d.lanes.isin(['1','1.5','1.8'])
p['gsi']=d[d.narrow].groupby('pref').m.sum()/1000;p['osm1']=d[d.osm1].groupby('pref').m.sum()/1000
x=p[['km','narrow','gsi','osm1']].fillna(0).sort_values('narrow',ascending=False).round(1);print(x.to_string());print(x.sum());print('順位相関',x.corr('spearman'))
r=pd.read_csv(f'{R}/routes.csv').set_index('ref')
e=d[d.ref!=''].assign(ref=lambda q:q.ref.str.split(';')).explode('ref');e['ref']=e.ref.astype(int)
r['gsi']=e[e.narrow].groupby('ref').m.sum()/1000;r['osm1']=e[e.osm1].groupby('ref').m.sum()/1000
y=r[['km','narrow','gsi','osm1']].fillna(0).round(1);print(y.sort_values('narrow',ascending=False).head(25).to_string());print('順位相関',y.corr('spearman'))
y.to_csv(sys.argv[3]);y['diff']=y.gsi-y.narrow;print(y.sort_values('diff').head(12));print(y.sort_values('diff').tail(8))
print('両方の印',pd.crosstab(d[two].narrow,d[two].osm1,values=d[two].m/1000,aggfunc='sum').round(0))
