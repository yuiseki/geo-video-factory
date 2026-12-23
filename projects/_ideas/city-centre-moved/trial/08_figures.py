"""図と地図。再現: python3 08_figures.py CACHE 小地域の境界のフォルダ N02-25の UTF-8 のフォルダ (先に 01〜07)
出力: out/all_cities.png、out/maps.png、out/fall.png
"""
import sys
from pathlib import Path
import pandas as pd,geopandas as gpd,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='Noto Sans CJK JP'
C=Path(sys.argv[1]);B=Path(sys.argv[2]);N=Path(sys.argv[3]);H=Path(__file__).parent
V=pd.read_csv(H/'out/verdict.csv');V=V[(V.suburb==0)&(V.city!='那覇市')];K=pd.read_csv(H/'cities.csv',dtype=str).fillna('').set_index('city');J=pd.read_parquet(C/'raw_points.parquet');S=gpd.read_parquet(C/'s12.parquet');G=gpd.read_parquet(C/'cities_poly.parquet').set_index('name')
src='出典: 国土数値情報 地価公示 (国土交通省) を加工。いちばん高い公示の地点を街の中心と見なした'
R,O,GR='#c8321e','#1f5f99','#999'
q=V[V.d83>.5].sort_values(['verdict','d83'],ascending=[True,True]);q=pd.concat([q[q.verdict=='離れたまま'],q[q.verdict.str.contains('追加')],q[q.verdict=='動いた']])
f,a=plt.subplots(figsize=(16,15));y=0;t=[]
for v,z in q.groupby('verdict',sort=False):
    for r in z.itertuples():
        x=min(r.d26,4.2);c=R if v=='動いた' else(GR if '追加' in v else O);a.annotate('',(x,y),(r.d83,y),arrowprops=dict(arrowstyle='->',color=c,lw=2.6));a.plot(r.d83,y,'o',mfc='white',mec=c,ms=9,mew=2);a.plot(x,y,'o',color=c,ms=9)
        if r.d26>4.2: a.text(x+.06,y,f'{r.d26:.1f} km (新幹線の駅のそばへ)',va='center',fontsize=13)
        t.append((y,r.city[:-1]));y+=1
    a.text(4.9,y-1-(len(z)-1)/2,{'動いた':'駅前へ動いた 11','離れたまま':'駅から離れたまま 22'}.get(v,'動いたように見えるが\n調べる地点が加わった 3'),ha='right',va='center',fontsize=19,color=c);y+=1
a.axvspan(0,.5,color='#f6dfc8',zorder=0);a.set_yticks([i for i,_ in t],[s for _,s in t],fontsize=14);a.set_xlim(0,5);a.tick_params(axis='x',labelsize=14);a.set_xlabel('中心の駅から、いちばん高い土地までの距離 (km)',fontsize=16);a.set_ylim(-1,y)
a.set_title('いちばん高い土地は、駅前へ引っ越したか。1983 年 (白い丸) から 2026 年 (塗った丸)',fontsize=21,loc='left');a.spines[['top','right']].set_visible(False);f.text(.01,.005,src+'。1983 年に駅から 500 m より遠かった 36 の街',fontsize=12);f.tight_layout(rect=(0,.02,1,1));f.savefig(H/'out/all_cities.png',dpi=90);plt.close()
rail=gpd.read_file(next(N.glob('*RailroadSection.geojson')));f,ax=plt.subplots(1,3,figsize=(24,10.5))
for a,(c,ti) in zip(ax,(('金沢市','金沢: 片町から駅前へ (2008 年)'),('新潟市','新潟: 古町から駅前へ (1988 年)'),('熊本市','熊本: 下通のまま、43 年動かない'))):
    s=S[(S.S12_001==K.station[c])&S.S12_002.str.startswith(K.op[c])];s=s[s.within(G.geometry[c].buffer(.01))];sy,sx=s.geometry.y.mean(),s.geometry.x.mean()
    b=pd.read_parquet(B/f'r2ka{G.code5[c][:2]}.parquet',columns=['CITY_NAME','KIHON1','geometry']);b=b[b.CITY_NAME.fillna('').str.startswith(c)];g=gpd.GeoSeries(gpd.GeoSeries.from_wkb(b.geometry) if isinstance(b.geometry.iloc[0],bytes) else b.geometry)
    p=J[J.name==c];u={k:p[p.year==k].nlargest(1,'price').iloc[0] for k in(1983,2026)};cy,cx=(sy+u[1983].lat)/2,(sx+u[1983].lon)/2;k=np.cos(np.radians(cy));w=.0165
    g.plot(ax=a,fc='#f3f1ec',ec='#d2cdc2',lw=.7);rail.plot(ax=a,color='#444',lw=2.4)
    z=p[p.year==2026];a.scatter(z.lon,z.lat,s=z.price/u[2026].price*700,color='#e0a24a',alpha=.6,lw=0)
    a.plot(sx,sy,'s',ms=17,color='#222');a.text(sx,sy-.0016,K.station[c]+'駅',ha='center',va='top',fontsize=18,weight='bold')
    same=np.hypot(u[1983].lat-u[2026].lat,u[1983].lon-u[2026].lon)<.003
    a.plot(u[1983].lon,u[1983].lat,'*',ms=32,mfc='white',mec=O,mew=3);a.text(u[1983].lon,u[1983].lat-.0017,'1983 年と 2026 年の最高' if same else '1983 年の最高',ha='center',va='top',fontsize=18,color=O,weight='bold')
    if not same:
        a.annotate('',(u[2026].lon,u[2026].lat),(u[1983].lon,u[1983].lat),arrowprops=dict(arrowstyle='-|>',color=R,lw=4,shrinkA=18,shrinkB=16));a.plot(u[2026].lon,u[2026].lat,'*',ms=32,color=R);a.text(u[2026].lon,u[2026].lat+.0014,'2026 年の最高',ha='center',va='bottom',fontsize=18,color=R,weight='bold')
    a.set_xlim(cx-w/k,cx+w/k);a.set_ylim(cy-w*1.15,cy+w*1.15);a.set_aspect(1/k);a.set_xticks([]);a.set_yticks([]);a.set_title(ti,fontsize=24,loc='left');x0=cx-w/k*.92;y0=cy-w*1.08;a.plot([x0,x0+.5/111.32/k],[y0,y0],color='k',lw=4);a.text(x0,y0+.0006,'500 m',fontsize=15)
f.text(.01,.01,'出典: 国土数値情報 地価公示、鉄道 (国土交通省)、2020 年国勢調査の小地域の境界 (総務省統計局) を加工。だいだいの円は 2026 年の公示の地点、大きいほど高い',fontsize=15);f.tight_layout(rect=(0,.03,1,1));f.savefig(H/'out/maps.png',dpi=80);plt.close()
P=pd.read_csv(H/'out/pairs.csv').set_index('city').loc[['金沢市','新潟市','富山市','盛岡市','岐阜市','津市','佐賀市','名古屋市']];f,a=plt.subplots(figsize=(15,9))
for i,(c,r) in enumerate(P.iterrows()):
    for d,v,co in((-.19,r.old_change,O),(.19,r.sta_change,R)): a.barh(i+d,v*100,.36,color=co);a.text(v*100+(3 if v>0 else -3),i+d,f'{v*100:+.0f}%',va='center',ha='left' if v>0 else 'right',fontsize=15)
a.set_yticks(range(len(P)),[f'{c[:-1]} ({r.y0}→{r.y1})' for c,r in P.iterrows()],fontsize=16);a.invert_yaxis();a.axvline(0,color='k');a.set_xlim(-115,240);a.set_xticks([]);a.spines[['top','right','bottom']].set_visible(False)
a.text(60,1,'青: 昔の中心の地点',color=O,fontsize=22);a.text(60,2,'赤: 駅前の地点',color=R,fontsize=22);a.set_title('多くの街で駅前も下がり、昔の中心がもっと下がった (同じ 2 地点の値段の変化)',fontsize=22,loc='left');f.text(.01,.01,'出典: 国土数値情報 地価公示を加工。両方の地点がそろう最も長い期間。始まりの年が街ごとに違い、土地の値段が高かった年を含む',fontsize=12);f.tight_layout(rect=(0,.03,1,1));f.savefig(H/'out/fall.png',dpi=80)
