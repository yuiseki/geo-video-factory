"""確かめ用の図 4 枚と、2005 年から 2020 年の同じ作り方の数え直し (市区町村つき)。集落調査の数は findings.md の報告書から手で写した。
使い方: systemd-run ... python3 06_figures.py MESH_DIR municipalities.parquet OUT_DIR FONT"""
import sys,os,numpy as np,pandas as pd,geopandas as gpd,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt;from matplotlib import font_manager as fm
D,ADM,O,FONT=sys.argv[1:5];fm.fontManager.addfont(FONT);plt.rcParams.update({'font.family':fm.FontProperties(fname=FONT).get_name(),'font.size':17,'axes.spines.top':False,'axes.spines.right':False})
A=gpd.read_parquet(ADM);A=A.to_crs(4326);F='田村市 南相馬市 川俣町 楢葉町 富岡町 川内村 大熊町 双葉町 浪江町 葛尾村 飯舘村 広野町'.split()
S=A[['pref','city','name','geometry']].copy();S['geometry']=S.geometry.simplify(.005).buffer(0)
for f in('gone0520.csv','gone0520_any.csv'):
    g=pd.read_csv(f'{D}/{f}');P=gpd.GeoDataFrame(g,geometry=gpd.points_from_xy(g.lon,g.lat),crs=4326);j=gpd.sjoin_nearest(P,S,max_distance=.1,how='left');j=j[~j.index.duplicated()];k=(j.pref=='福島県')&j.city.isin(F)|(j.pref=='福島県')&j.name.isin(F)
    print(f,len(j),'うち原発事故の避難の市町村',int(k.sum()),'残り',int((~k).sum()),j[~k].p2005.sum(),'人',j[~k].pref.value_counts().head(8).to_dict())
Y=pd.read_parquet(D+'/y2.parquet');X=pd.read_parquet(D+'/mesh1km.parquet')
# 0 人のマスになりにくさ: 小さいマス (10〜49 人) の、周り 8 マスの人口
q=X[(X.p1995>=10)&(X.p1995<50)]
for nm,l in(('中国',['鳥取県','島根県','岡山県','広島県','山口県']),('四国',['徳島県','香川県','愛媛県','高知県']),('北海道',['北海道'])):
    a=q[q.m_pref.isin(l)];print(nm,'10〜49 人のマス',len(a),' 2020 年にそのマスは 0 人',(a.p2020==0).sum(),f'({(a.p2020==0).mean():.1%})',' 周りまで 0 人',(a.n2020==0).sum(),f'({(a.n2020==0).mean():.1%})')
U=A[['pref','geometry']].copy();U['geometry']=U.geometry.simplify(.004).buffer(.006);base=U.dissolve('pref').geometry.buffer(-.004);src='国勢調査 地域メッシュ統計 (e-Stat)、国土数値情報をもとに作成'
fig,ax=plt.subplots(figsize=(11,11));gpd.GeoSeries(base,crs=4326).plot(ax=ax,color='#e9ecef',edgecolor='#ced4da',lw=.5);g=Y[Y.gone];ax.scatter(g.lon,g.lat,s=16,c='#c1440e',lw=0,alpha=.85);ax.set_xlim(128.5,146);ax.set_ylim(30.8,45.7);ax.set_aspect(1.24);ax.axis('off')
ax.text(128.7,45.1,f'1995 年に 10 人以上が住み、2020 年は\n周り 3 km 四方まで 0 人になった所\n{len(g)} マス (1 マス約 1 km 四方)',fontsize=20,va='top',weight='bold');ax.text(136.2,31.1,'原発事故の避難の市町村は別に数え、ここに入れていない\n点は場所を示す目安。山小屋や工事の宿舎も混じる\n'+src,fontsize=12);fig.savefig(O+'/01_map.png',dpi=100,bbox_inches='tight');plt.close()
fig,ax=plt.subplots(figsize=(14,7.5));w=[7,4,5,4,5];v=[191,93,190,164,296];l=['1999〜2006','2006〜2010','2010〜2015','2015〜2019','2019〜2024'];b=ax.bar(range(5),v,color='#c1440e',width=.6);ax.bar(2,27,color='#1f6f8b',width=.6);ax.text(2,13,'津波の被災地 27',ha='center',va='center',fontsize=13,color='white')
for i in range(5):ax.text(i,v[i]+5,str(v[i]),ha='center',fontsize=24,weight='bold');ax.text(i,-52,f'1 年に {v[i]/w[i]:.0f}',ha='center',fontsize=16,color='#495057')
ax.set_xticks(range(5),l);ax.set_yticks([]);ax.spines['left'].set_visible(False);ax.set_ylim(0,345);ax.set_title('国の調査で、住む人がいなくなったと答えられた集落',fontsize=23,weight='bold',loc='left');fig.text(.08,-.06,'調べた範囲と集落の数は、回ごとに違う。出典: 国土交通省、総務省の集落の調査 (平成 18、22、27、令和元、6 年度) をもとに作成',fontsize=13);fig.savefig(O+'/02_survey.png',dpi=95,bbox_inches='tight');plt.close()
fig,ax=plt.subplots(figsize=(14,7.5));n=[419,423,452,558,499];r=[61,35,41,53,63];y=['1999 年に答えた 419','2006 年に答えた 423','2010 年に答えた 452','2015 年に答えた 558','2019 年に答えた 499'];t=['7 年後','4 年後','5 年後','4 年後','5 年後']
for i in range(5):
    p=r[i]/n[i]*100;ax.barh(-i,100,color='#cfe3d4',height=.6);ax.barh(-i,p,color='#c1440e',height=.6);ax.text(p+1,-i,f'{t[i]}までに {r[i]} ({p:.0f}%)',va='center',fontsize=19,weight='bold')
ax.set_yticks([-i for i in range(5)],y);ax.set_xticks([]);ax.spines[['left','bottom']].set_visible(False);ax.set_title('「10 年以内に無くなる」と答えられた集落のうち、次の調査までに人がいなくなった数',fontsize=21,weight='bold',loc='left',x=-.2);fig.text(.0,.03,'緑は、無くなったと報告されなかった分 (ほかの集落とまとまった物も含む)。10 年たつ前の数字。出典: 図 02 と同じ',fontsize=13);fig.savefig(O+'/03_forecast.png',dpi=95,bbox_inches='tight');plt.close()
fig,ax=plt.subplots(figsize=(14,7.5));s=Y[(Y.p1995<50)&(Y.elev<1000)];e=[-10,100,200,300,400,500,600,800,1000];k=pd.cut(s.elev,e,right=False);z=s.groupby(k,observed=True).gone.agg(['size','sum']);p=z['sum']/z['size']*100;ax.bar(range(len(p)),p,color='#c1440e',width=.65)
for i,(a,m,c) in enumerate(zip(p,z['size'],z['sum'])):ax.text(i,a+.04,f'{a:.1f}%\n({c}/{m:,})',ha='center',fontsize=14)
ax.set_xticks(range(len(p)),['100 m 未満']+[f'{a}〜{b}' for a,b in zip(e[1:-1],e[2:])],fontsize=14);ax.set_yticks([]);ax.spines['left'].set_visible(False);ax.set_ylim(0,p.max()*1.2);ax.set_title('1995 年に 10〜49 人だった 1 km 四方のうち、2020 年に周りまで 0 人になった割合 (標高ごと)',fontsize=19,weight='bold',loc='left');fig.text(.08,-.02,src+'。標高 1,000 m 以上は山小屋が多く混じるので除いた',fontsize=13);fig.savefig(O+'/05_elevation.png',dpi=95,bbox_inches='tight')
print({f:os.path.getsize(O+'/'+f) for f in os.listdir(O)});print(z.assign(p=p.round(2)))
