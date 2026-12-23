"""確認用の図を 3 枚書く。使い方: python3 03_map.py CACHE RESEARCH_DIR JP_ADMIN_DIR OUTDIR
distance-map.png: 空港から同じ都道府県の県庁までの経路と距離 / moved.png: 移った空港の前と後の道のりと、3 km 以内の人口 / strip.png: 57 空港を県庁からの道のりで並べた帯"""
import sys,numpy as np,pandas as pd,geopandas as gpd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Noto Sans CJK JP'
C,RD,AD,OUT=sys.argv[1:];BG='#10131a'
S=pd.read_csv(f'{RD}/sites.csv');P=np.load(f'{C}/paths.npz')
import shapely
D=pd.read_parquet(f'{AD}/prefectures.parquet');geo=gpd.GeoSeries(shapely.from_wkb(D.geometry)).simplify(.01);N=S[S.kind!='旧']
col=lambda k:'#36d1ff' if k<20 else '#ffe14d' if k<60 else '#ff6b5e'
f=plt.figure(figsize=(19.2,10.8),facecolor=BG);ax=f.add_axes([0,.03,1,.97]);geo.plot(ax=ax,color='#2a3242',edgecolor='#4a5a70',lw=.2)
for r in N.itertuples():
    if r.name in P:q=P[r.name];ax.plot(q[:,0],q[:,1],color=col(r.ken_km),lw=2.2)
    ax.plot(r.lon,r.lat,'o',color=col(r.ken_km),ms=8,mec='w',mew=.8)
for n,dx,dy in(('福岡',-120,-4),('宮崎',12,-6),('松山',14,4),('富山',10,8),('鳥取',-60,14),('広島',-10,12),('鹿児島',-150,-4),('大分',-60,14),('石見',-120,12),('但馬',12,8),('中標津',14,-4),('稚内',14,-14),('函館',14,-6),('成田',12,-4),('庄内',-130,-4),('岩国',-150,14)):
    r=N[N.name==n].iloc[0];ax.annotate(f'{n} {r.ken_km:.0f}km',(r.lon,r.lat),xytext=(dx,dy),textcoords='offset points',color='w',fontsize=17,fontweight='bold')
i=ax.inset_axes([.80,.06,.15,.27]);geo.plot(ax=i,color='#2a3242',edgecolor='#4a5a70',lw=.5);i.set_xlim(127.5,128.4);i.set_ylim(26,26.95);r=N[N.name=='那覇'].iloc[0];q=P['那覇'];i.plot(q[:,0],q[:,1],color=col(5),lw=3);i.annotate(f'那覇 {r.ken_km:.1f}km',(r.lon,r.lat),color='w',fontsize=15,fontweight='bold');i.set_facecolor(BG);i.set_xticks([]);i.set_yticks([])
ax.set_xlim(122.8,147.4);ax.set_ylim(30.9,45.7);ax.set_aspect(1.24);ax.axis('off');ax.text(123.2,44.6,'空港から県庁まで、道のりは？',color='w',fontsize=38,fontweight='bold')
for k,(c,t) in enumerate((('#36d1ff','20km未満'),('#ffe14d','20〜60km'),('#ff6b5e','60km以上'))):ax.text(123.2,43.5-k*.8,'● '+t,color=c,fontsize=25,fontweight='bold')
plt.figtext(.99,.01,'© OpenStreetMap contributors / デジタル庁 アドレス・ベース・レジストリ / 国土交通省 空港管理状況調書',color='#aaa',ha='right',fontsize=13);plt.savefig(f'{OUT}/distance-map.png',dpi=100,facecolor=BG);plt.close()
O=S[S.kind=='旧'].copy();O['n']=O.name.str[1:];M=O.merge(N,left_on='n',right_on='name',suffixes=('','_new'));M=M[~M.n.isin(['北九州','帯広'])].sort_values('ken_km_new')
f,ax=plt.subplots(1,2,figsize=(19.2,10.8),facecolor=BG);y=np.arange(len(M))
for a,u,v,t,g in((ax[0],M.ken_km,M.ken_km_new,'県庁までの道のり (km)','{:.0f}km'),(ax[1],M.pop3/1e4,M.pop3_new/1e4,'3km以内に住む人 (万人、2020年)','{:.1f}万人')):
    a.set_facecolor(BG);a.barh(y+.2,u,.36,color='#9aa7ba');a.barh(y-.2,v,.36,color='#ff6b5e')
    for k,(p,q) in enumerate(zip(u,v)):a.text(p,k+.2,' '+g.format(p),color='w',va='center',fontsize=20);a.text(q,k-.2,' '+('%d人'%round(q*1e4) if 'x' in g or (g.endswith('万人') and q<.1) else g.format(q)),color='w',va='center',fontsize=20)
    a.set_yticks(y,M.n,color='w',fontsize=26,fontweight='bold');a.set_title(t,color='w',fontsize=28,fontweight='bold');a.set_xticks([]);a.set_xlim(0,max(u.max(),v.max())*1.25);[s.set_visible(False) for s in a.spines.values()]
plt.figtext(.5,.02,'灰色: 移る前  赤: いま    人口は令和2年国勢調査 500mメッシュ (総務省統計局) を加工',color='#ccc',ha='center',fontsize=17);plt.tight_layout(rect=(0,.05,1,1));plt.savefig(f'{OUT}/moved.png',dpi=100,facecolor=BG);plt.close()
f,ax=plt.subplots(figsize=(19.2,10.8),facecolor=BG);ax.set_facecolor(BG);T=N.sort_values('ken_km').reset_index(drop=True);ax.bar(T.index,T.ken_km,color=[col(k) for k in T.ken_km]);ax.set_xticks(T.index,T.name.str.replace(r'\(.*','',regex=True),rotation=90,color='w',fontsize=14)
[ax.text(k,v+3,f'{v:.0f}',color='w',ha='center',fontsize=11) for k,v in enumerate(T.ken_km)];ax.set_yticks([]);ax.set_title('57の空港から、同じ都道府県の県庁までの道のり (km)',color='w',fontsize=30,fontweight='bold');plt.tight_layout();plt.savefig(f'{OUT}/strip.png',dpi=100,facecolor=BG)
