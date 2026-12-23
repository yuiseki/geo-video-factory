"""確認用の図を 2 枚出す。地図 (橋、候補の線、街) と、幅と深さのグラフ。
リポジトリの根から: python3 trial/04_map.py <キャッシュのフォルダ>
深さは国土地理院の湖沼図 (地理院タイル lake1) の等深線を目で読んだ値。測量は昭和の年代で、誤差は数 m ある。読んだ点の間は直線でつなぎ、点の位置もおおよそ。"""
import sys,csv,pathlib
import numpy as np,geopandas as gpd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from shapely.geometry import LineString,Point
f=fm.findfont('Noto Sans CJK JP');plt.rcParams['font.family']=fm.FontProperties(fname=f).get_name()
C=sys.argv[1].rstrip('/')+'/';O=pathlib.Path(__file__).parent/'out'
g=gpd.read_file(C+'misc.gpkg',layer='multipolygons');lake=g[g.osm_id=='63499'].to_crs(6674)
r=gpd.read_file(C+'net.gpkg',layer='lines',bbox=(135.75,34.9,136.45,35.6));r=r[r.highway.isin(['motorway','trunk','primary'])].to_crs(6674)
def P(lon,lat):
    p=gpd.GeoSeries([Point(lon,lat)],crs=4326).to_crs(6674).iloc[0];return p.x,p.y
fig,ax=plt.subplots(figsize=(11,14));ax.set_facecolor('#f3efe6')
lake.plot(ax=ax,color='#9cc9e3',edgecolor='#4d8fb5',lw=.6);r.plot(ax=ax,color='#b9ad9b',lw=.7)
L=[('琵琶湖大橋 約1.4 km\nいちばん深い所 約8 m',(135.9268,35.1212),(135.9405,35.1215),'#c0392b',5,(135.80,35.150)),
   ('近江大橋 約1.3 km',(135.9035,34.997),(135.9165,34.997),'#c0392b',5,(135.95,34.975)),
   ('県が例に挙げた線\n新旭から彦根 約19 km\nいちばん深い所 約89 m',(136.0560,35.3560),(136.2370,35.2790),'#111111',3,(136.09,35.352)),
   ('東西の最短 10.4 km\nいちばん深い所 約68 m',(136.0117,35.2743),(136.0849,35.2029),'#7d3c98',3,(135.86,35.235)),
   ('北湖で最も狭い所 2.9 km\nいちばん深い所 約60 m',(136.1556,35.4535),(136.1871,35.4491),'#d35400',4,(136.20,35.475))]
for t,a,b,c,w,q in L:
    A,B=P(*a),P(*b);ax.plot([A[0],B[0]],[A[1],B[1]],color=c,lw=w,ls='-' if '大橋' in t else '--',zorder=5);ax.text(*P(*q),t,fontsize=15,color=c,zorder=6,bbox=dict(fc='white',ec='none',alpha=.8,pad=2))
for n,lo,la in[('高島市役所',136.0357,35.3529),('今津',136.0330,35.4058),('彦根',136.2637,35.2747),('長浜',136.2650,35.3790),('堅田',135.9170,35.1222),('守山',135.9942,35.0510),('大津',135.8686,35.0045)]:
    x,y=P(lo,la);ax.plot(x,y,'o',color='#333',ms=6,zorder=7);ax.annotate(n,(x,y),xytext=(-8,6) if lo<136.05 else (8,4),textcoords='offset points',ha='right' if lo<136.05 else 'left',fontsize=14)
x0,y0=P(135.75,34.95);x1,y1=P(136.40,35.53);ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_xticks([]);ax.set_yticks([])
ax.plot([x1-12000,x1-2000],[y0+2500]*2,'k',lw=3);ax.text(x1-7000,y0+3000,'10 km',ha='center',fontsize=13)
ax.set_title('琵琶湖を渡る橋は 2 か所だけで、どちらも南にある',fontsize=19);fig.text(.5,.06,'© OpenStreetMap contributors。深さは国土地理院の湖沼図の等深線を目で読んだ値',ha='center',fontsize=12)
fig.savefig(O/'map.png',dpi=90,bbox_inches='tight')
w=[(35.1213,1.13),(35.14,2.57),(35.16,5.52),(35.18,7.47),(35.20,8.30),(35.22,9.11),(35.24,10.99),(35.26,10.35),(35.30,11.24),(35.32,12.24),(35.34,13.82),(35.38,14.66),(35.40,13.18)]
fig,(a,b)=plt.subplots(2,1,figsize=(12,10));km=[(q[0]-35.1213)*111 for q in w]
a.plot(km,[q[1] for q in w],'o-',color='#2471a3',lw=3);a.set_xlabel('琵琶湖大橋から北へ (km)');a.set_ylabel('西岸から対岸への最短 (km)');a.set_ylim(0,16);a.set_title('琵琶湖大橋の少し北で、湖の幅は急に広がる',fontsize=17);a.grid(alpha=.3)
D={'新旭から彦根 約17.3 km (水の上)':(17.3,[0,.06,.19,.31,.44,.56,.69,.81,.94,1],[0,78,80,88.5,75,58,44,31,6,0],'#111111'),'明神崎から伊崎 10.4 km':(10.35,np.linspace(0,1,10),[0,55,67.3,67,61.5,55.3,48,18,10.5,0],'#7d3c98'),'琵琶湖大橋 約1.1 km (最深の値だけ)':(1.13,[0,.5,1],[0,7.9,0],'#c0392b')}
for n,(l,t,d,c) in D.items():b.plot(np.array(t)*l,d,'-',color=c,lw=3,label=n)
b.invert_yaxis();b.set_xlabel('西岸からの距離 (km)');b.set_ylabel('深さ (m)');b.legend(fontsize=13);b.grid(alpha=.3);b.set_title('橋をかける線の下の深さ (湖沼図の等深線を目で読んだ値)',fontsize=17)
fig.tight_layout();fig.savefig(O/'width_depth.png',dpi=80)
