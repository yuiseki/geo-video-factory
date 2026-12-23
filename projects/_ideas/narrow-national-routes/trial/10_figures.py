"""全国の狭い国道の地図、長さの移り変わり、指定の年の組ごとの割合を PNG にする。
使い方: python3 10_figures.py runs.parquet pref_rings.json research/ d_genkyou01-1.xlsx OUT_DIR"""
import sys,json,numpy as np,pandas as pd,openpyxl
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
plt.rcParams['font.family']='Noto Sans CJK JP'
R=sys.argv[3];O=sys.argv[5]
d=pd.read_parquet(sys.argv[1]);A=json.load(open(sys.argv[2]))['prefectures']
def base(ax):
    ax.add_collection(PolyCollection([r for v in A.values() for r in v['rings'] if len(r)>3],facecolors='#ececec',edgecolors='#ececec',linewidths=.5))
def draw(ax,s=1):
    q=d[~d.keep];ax.scatter(q.lon[::6],q.lat[::6],s=.12*s,c='#8a9bb0',lw=0,rasterized=True)
    q=d[d.keep];ax.scatter(q.lon,q.lat,s=1.6*s,c='#d7191c',lw=0,rasterized=True)
fig=plt.figure(figsize=(16,9),dpi=120);ax=fig.add_axes([.0,0,.62,1]);base(ax);draw(ax)
ax.set(xlim=(127.6,146),ylim=(30.8,47.6),aspect=1/np.cos(np.radians(37)));ax.axis('off')
b=fig.add_axes([.62,.04,.37,.76]);base(b);draw(b,5);b.set(xlim=(134.9,136.7),ylim=(33.4,34.9),aspect=1/np.cos(np.radians(34)));b.set_xticks([]);b.set_yticks([]);b.set_title('紀伊半島',fontsize=18)
fig.text(.02,.95,'道の縁から縁まで 5.5 m 未満の所が 500 m 以上続く国道 (赤)',fontsize=20,weight='bold',va='top')
fig.text(.02,.9,f'地図で拾えた長さ 約 {d[d.keep].m.sum()/1000:,.0f} km。灰青はほかの国道。\n車道の幅で数えた国の統計では 3,386 km',fontsize=13,va='top')
fig.text(.02,.02,'国土地理院 最適化ベクトルタイル、© OpenStreetMap contributors、国土数値情報から作成',fontsize=10)
fig.savefig(f'{O}/map-narrow.png');plt.close()
# 移り変わり
X=[];Y=[];y0=None
for r in openpyxl.load_workbook(sys.argv[4],data_only=True).active.iter_rows(values_only=True):
    n=str(r[0] or '').strip().replace('（','(').replace('）',')').replace('２','2').replace('３','3').replace('４','4').replace('５','5').replace('６','6').replace('７','7').replace('８','8').replace('９','9')
    if not(isinstance(r[8],(int,float)) and r[8]>10000 and isinstance(r[9],(int,float))):continue
    a=r[8]/(1000 if r[8]>1e6 else 1);b=r[9]/(1000 if r[9]>1e6 else 1);X.append(n);Y.append(a-b)
yr=[];e=1925
for n in X:
    first='初' in n;k=n.replace('昭和','').replace('令和','').replace('(初)','').strip()
    if '初' in n and k in('','平成元'):k='1'
    if k=='元':k='1'
    if n.startswith('令和') :e=2018
    v=int(k)
    if yr and e==1925 and v+e<yr[-1]-1:e=1988
    yr.append(v+e+(0 if first else 1))
pd.DataFrame(dict(april=yr,label=X,not_improved_km=np.round(Y,1))).to_csv(f'{R}/history.csv',index=False)
fig,ax=plt.subplots(figsize=(12,6.5),dpi=110);ax.plot(yr,Y,color='#d7191c',lw=3)
for y,t in ((1963,'1963'),(1970,'1970'),(1975,'1975'),(1982,'1982'),(1993,'1993')):
    ax.axvline(y,color='#888',ls=':',lw=1);ax.text(y+.3,17500,t+'\n追加',fontsize=12,va='top')
ax.set_ylim(0,18000);ax.set_ylabel('km');ax.set_title('5.5 m 以上に改良されていない国道の長さ。指定が増えるたびに増えた',fontsize=16);ax.spines[['top','right']].set_visible(False)
fig.text(.01,.01,'道路統計年報 2025 表1-1 から計算',fontsize=10);fig.savefig(f'{O}/history.png');plt.close()
c=pd.read_csv(f'{R}/routes.csv');g=c.groupby('cohort')[['km','narrow']].sum();g['n']=c.groupby('cohort').size();g['pct']=100*g.narrow/g.km;g.round(1).to_csv(f'{R}/cohorts.csv');print(g)
fig,ax=plt.subplots(figsize=(11,6),dpi=110);ax.bar(range(len(g)),g.pct,color='#d7191c')
for i,(p,n,k) in enumerate(zip(g.pct,g.n,g.narrow)):ax.text(i,p+.3,f'{p:.1f} %\n{k:,.0f} km',ha='center',fontsize=13)
ax.set_xticks(range(len(g)),[f'{i}\n({n} 路線)' for i,n in zip(g.index,g.n)],fontsize=12);ax.set_ylim(0,20);ax.set_title('新しい番号の国道ほど、狭い所の割合が高い',fontsize=17);ax.spines[['top','right']].set_visible(False)
fig.text(.01,.01,'横軸は番号が付いた年の組。道路統計年報 2025 表27 から計算',fontsize=10);fig.subplots_adjust(bottom=.16);fig.savefig(f'{O}/cohorts.png')
