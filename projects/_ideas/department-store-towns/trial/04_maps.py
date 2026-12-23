"""図を 4 枚作る。手順: python3 04_maps.py MUNI S12 NET 137.8926,36.1842 137.96795,36.22964  (03_split.py の out/towns.csv を使う。最後の 2 つは OSM にあるアイシティ21と井上本店の位置)"""
import sys,pickle
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
plt.rcParams['font.family']='Noto Sans CJK JP';O=Path(__file__).parent/'out'
T=pd.read_csv(O/'towns.csv');KEEP,GONE,NEWC,INK='#0b6fa4','#d9622b','#2a9d5c','#333333'
M=gpd.read_parquet(sys.argv[1]);L=M.geometry.simplify(0.003)
S=[('残った街',(T.old>0)&(T.new>0),KEEP,'o'),('無くなった街',(T.old>0)&(T.new==0),GONE,'X'),('新しく載った街',(T.old==0),NEWC,'^')]
fig,ax=plt.subplots(figsize=(13,11));A=ax.inset_axes([.02,.62,.26,.24])
for a in (ax,A):
    L.plot(ax=a,color='#dcd8cb',edgecolor='#dcd8cb',lw=.6)
    for n,q,c,m in S: a.scatter(T.lon[q],T.lat[q],s=62,c=c,marker=m,edgecolor='white',lw=.7,zorder=3,label=f'{n} {q.sum()}')
    a.set_xticks([]);a.set_yticks([])
ax.set_xlim(128.5,146);ax.set_ylim(30.5,45.8);ax.set_aspect(1/np.cos(np.radians(37)));A.set_xlim(126.5,129);A.set_ylim(25.8,27.4);A.set_aspect(1/np.cos(np.radians(27)));A.set_title('沖縄',fontsize=12)
ax.legend(loc='lower right',bbox_to_anchor=(1,.09),fontsize=17,frameon=True);ax.set_title('日本百貨店協会の会員の店がある街　1999年11月 150 → 2026年9月 93',fontsize=20)
ax.text(.01,.01,'日本百貨店協会の店の一覧 (1999年11月の保存版と2026年9月1日現在) から計算。街は2026年の市町村、東京23区は1つ。\n位置はアドレス・ベース・レジストリ (デジタル庁) の町の代表点。陸の形は国土数値情報 (国土交通省) を加工。',transform=ax.transAxes,fontsize=10,va='bottom')
fig.savefig(O/'map_japan.png',dpi=100,bbox_inches='tight');plt.close()
# 人口の段ごとの残った割合
X=T[T.old>0];b=[(0,1e5,'10万人未満'),(1e5,2e5,'10万〜20万人'),(2e5,3e5,'20万〜30万人'),(3e5,5e5,'30万〜50万人'),(5e5,1e9,'50万人以上')]
fig,ax=plt.subplots(figsize=(11,6))
for i,(l,h,n) in enumerate(b):
    q=X[(X['pop']>=l)&(X['pop']<h)];k=(q.new>0).sum();t=len(q);ax.barh(i,k/t*100,color=KEEP);ax.barh(i,100-k/t*100,left=k/t*100,color='#f0cdbb');ax.text(k/t*100-1.5 if k/t>.2 else k/t*100+1.5,i,f'{k/t*100:.0f}%',va='center',ha='right' if k/t>.2 else 'left',color='white' if k/t>.2 else INK,fontsize=17);ax.text(101,i,f'{t}のうち{k}',va='center',fontsize=14)
ax.set_yticks(range(5),[x[2] for x in b],fontsize=15);ax.invert_yaxis();ax.set_xlim(0,117);ax.set_xticks([]);[s.set_visible(False) for s in ax.spines.values()]
ax.set_title('1999年に百貨店があった150の街のうち、2026年9月も残る割合',fontsize=17,loc='left');fig.text(.01,.01,'人口は2020年国勢調査。店は日本百貨店協会の一覧から計算。',fontsize=10);fig.savefig(O/'by_population.png',dpi=100,bbox_inches='tight');plt.close()
# 推移
fig,ax=plt.subplots(figsize=(12,6.5));C=pd.read_csv(O/'counts.csv');C=C[C.note!='途中までの一覧'];C=C[C.date!='1997-06-30'];yr=lambda d:pd.to_datetime(d).year+(pd.to_datetime(d).dayofyear-1)/365
ax.plot([1960,1971],[82,145],'s--',color='#8a8a8a',ms=9,lw=1.5);[ax.plot([yr(d) for d in q.date],q.machi,'o-',color=KEEP,ms=6,lw=2.5) for q in (C[C.date<'2010'],C[C.date>'2010'])];e=C[C.date.between('2003','2019-08')];ax.plot([yr(d) for d in e.date],e.machi,'--',color=KEEP,lw=1.5);x=yr('2026-12-01');ax.plot([x],[92],'o',color=GONE,ms=10)
for a,y,t,dy in [(1962,82,'1960年 82都市',-14),(1971,145,'1971年 145都市',8),(1999.85,150,'1999年11月 150の街',8),(2027.6,93,'2026年9月 93',2),(2019.55,116,'2019年7月 116',6),(2027.6,92,'2026年12月 92',-9)]: ax.text(a,y+dy,t,fontsize=14,ha='center' if a<2019 else 'left' if a<2028 else 'right')
ax.text(1958,40,'灰色: 大規模店舗の所在する都市\n(国立国会図書館 レファレンス 2010年9月。数え方が違う)',fontsize=11,color='#666');ax.text(1996,40,'青: 日本百貨店協会の会員の店がある街\n(協会の一覧から計算。2004〜2018年は一覧が無く、破線)',fontsize=11,color=KEEP)
ax.set_ylim(0,175);ax.set_xlim(1956,2036);ax.set_ylabel('街の数',fontsize=14);[ax.spines[s].set_visible(False) for s in ('top','right')];ax.grid(axis='y',alpha=.3);ax.set_title('百貨店のある街の数',fontsize=18,loc='left');fig.savefig(O/'trend.png',dpi=100,bbox_inches='tight');plt.close()
# 松本市と山形村
s=gpd.read_parquet(sys.argv[2]);c=s.geometry.centroid;d=pickle.load(open(sys.argv[3],'rb'));P=np.asarray(d['pos']);E=np.asarray(d['E']);bx=(137.84,138.01,36.13,36.27)
u=E[:,0].astype(int);v=E[:,1].astype(int);q=(P[u,0]>bx[0]-.05)&(P[u,0]<bx[1]+.05)&(P[u,1]>bx[2]-.05)&(P[u,1]<bx[3]+.05);E=E[q];u=u[q];v=v[q];sp=E[:,2]/np.maximum(E[:,3],1e-9)
fig,ax=plt.subplots(figsize=(12,11));m=M[M.name.isin(['山形村','松本市'])];M.plot(ax=ax,color='#f4f2ec',edgecolor='#b8b2a3',lw=.8);M[M.name=='山形村'].plot(ax=ax,color='#dfeee4',edgecolor='#7aa88a')
for lo,hi,w,co in [(0,43,1,'#c9c4b8'),(43,70,2.4,'#e0a458'),(70,999,4,'#7d8fb3')]:
    k=(sp>=lo)&(sp<hi);ax.add_collection(LineCollection(np.stack([P[u[k]],P[v[k]]],1),lw=w,color=co))
z=(c.x>bx[0])&(c.x<bx[1])&(c.y>bx[2])&(c.y<bx[3]);ax.scatter(c.x[z],c.y[z],s=45,c=INK,marker='s',zorder=4)
for nm in ('松本','村井','塩尻'):
    k=z&(s.S12_001==nm)
    if k.any(): ax.annotate(nm+'駅',(c.x[k].iloc[0],c.y[k].iloc[0]),xytext=(9,9),textcoords='offset points',fontsize=15)
I,Y=(float(x) for x in (sys.argv[4]).split(','));ax.scatter([I],[Y],s=260,c=KEEP,zorder=5,edgecolor='white');ax.annotate('アイシティ21の井上 (山形村)\n会員の店として営業中',(I,Y),xytext=(-60,-52),textcoords='offset points',fontsize=16,backgroundcolor='#ffffffcc',color=KEEP)
I2,Y2=(float(x) for x in (sys.argv[5]).split(','));ax.scatter([I2],[Y2],s=260,c=GONE,marker='X',zorder=5,edgecolor='white');ax.annotate('井上 本店 (松本市)\n2025年3月31日に閉店',(I2,Y2),xytext=(-150,-62),textcoords='offset points',fontsize=16,backgroundcolor='#ffffffcc',color=GONE)
ax.set_xlim(bx[0],bx[1]);ax.set_ylim(bx[2],bx[3]);ax.set_aspect(1/np.cos(np.radians(36.2)));ax.set_xticks([]);ax.set_yticks([]);ax.set_title('松本駅の前の店が、人口約8千人の村の店へまとまった',fontsize=19)
ax.text(.01,.01,'太い青: 高速道路、橙: 国道など、灰: ほかの主な道、四角: 駅。道は OpenStreetMap (ODbL)、駅と陸の形は国土数値情報 (国土交通省)。',transform=ax.transAxes,fontsize=10.5,backgroundcolor='white');fig.savefig(O/'map_matsumoto_yamagata.png',dpi=95,bbox_inches='tight')
km=lambda a,b:np.hypot((a[0]-b[0])*np.cos(np.radians(36.2))*111.32,(a[1]-b[1])*111);D=[km((I,Y),(x,y)) for x,y in zip(c.x,c.y)];j=int(np.argmin(D));print('アイシティ21から最寄り駅',s.S12_001.iloc[j],round(D[j],2),'km、2店の間',round(km((I,Y),(I2,Y2)),1),'km');D=[km((I2,Y2),(x,y)) for x,y in zip(c.x,c.y)];j=int(np.argmin(D));print('井上本店から',s.S12_001.iloc[j],round(D[j],2))
print(M[M.name.isin(['山形村'])][['name','population']])
