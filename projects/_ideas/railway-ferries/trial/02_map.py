"""16 の航路を地図に描く。
使い方: python3 02_map.py routes.tsv ne_10m_admin_0_countries.shp coast.geojsonseq OUT.png
  陸の形: Natural Earth 10m (パブリックドメイン)。拡大図の海岸線: OpenStreetMap の natural=coastline (ODbL、(c) OpenStreetMap contributors)
囲み: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 ...
線は両端のおよその位置を直線で結んだもので、船が通った線ではない。"""
import sys,csv,json
import geopandas as gpd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
plt.rcParams['font.family']='Noto Sans CJK JP'
exec(open(__file__.replace('02_map','01_count')).read().split('# 年表の図')[1].split('\n')[1])  # 色 C を共有
R=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
g=gpd.read_file(sys.argv[2]).cx[122:150,28:52]
V={'瀬戸内海':(132.05,134.2,33.82,34.72),'関門海峡':(130.90,130.975,33.905,33.962),'若狭湾と山陰':(133.1,135.9,35.38,35.75),'宮島':(132.29,132.33,34.29,34.32)}
seg={k:[] for k in V}
for l in open(sys.argv[3]):
    q=json.loads(l.strip('\x1e \n'))['geometry']
    if q['type']!='LineString':continue
    q=q['coordinates']
    x0,x1=min(p[0] for p in q),max(p[0] for p in q);y0,y1=min(p[1] for p in q),max(p[1] for p in q)
    for k,(a,b,c,d) in V.items():
        if x1>a and x0<b and y1>c and y0<d:seg[k].append(q)
f=plt.figure(figsize=(19.2,10.8),facecolor='white')
def routes(ax,box,lab,fs=13):
    for r in R:
        x=[float(r['a_lon']),float(r['b_lon'])];y=[float(r['a_lat']),float(r['b_lat'])]
        if not all(box[0]<=u<=box[1] for u in x) or not all(box[2]<=u<=box[3] for u in y):continue
        ax.plot(x,y,color=C[r['after']],lw=4,solid_capstyle='round',zorder=5)
        if r['id'] in lab:
            dx,dy,ha=lab[r['id']];ax.annotate(r['name'],((x[0]+x[1])/2,(y[0]+y[1])/2),(dx,dy),textcoords='offset points',ha=ha,va='center',fontsize=fs,zorder=6,path_effects=[pe.withStroke(linewidth=3,foreground='white')])
def base(rect,box,title):
    ax=f.add_axes(rect);ax.set_facecolor('#dcebf5');ax.set_xlim(*box[:2]);ax.set_ylim(*box[2:]);ax.set_aspect(1/0.82);ax.set_xticks([]);ax.set_yticks([]);ax.set_title(title,fontsize=15,loc='left');return ax
m=(127.5,146.5,31,47.3)
ax=base((.01,.03,.44,.88),m,'');g.plot(ax=ax,color='#f3efe4',edgecolor='#8d8877',lw=.6);ax.set_xlim(*m[:2]);ax.set_ylim(*m[2:]);ax.set_aspect(1/0.79)
routes(ax,m,{'seikan':(14,0,'left'),'chihaku':(14,0,'left'),'kanpu':(-4,22,'center'),'hakufu':(20,-26,'center'),'maisakai':(0,18,'center')},14)
P={'瀬戸内海':((.47,.50,.52,.40),{'uko':(12,0,'left'),'okataka':(12,12,'left'),'onotado':(0,18,'center'),'nihori':(12,0,'left'),'oshima':(16,-4,'left'),'miyajima':(12,6,'left')}),
 '若狭湾と山陰':((.47,.30,.52,.17),{'maisakai':(0,12,'center'),'maioba':(0,-13,'center'),'maimiya':(12,6,'left'),'miyawan':(-6,14,'right')}),
 '関門海峡':((.47,.02,.24,.25),{'kanmon':(0,-14,'center'),'kanshin':(-12,-10,'right')}),'宮島':((.72,.02,.24,.25),{'miyajima':(14,8,'left')})}
for k,(rect,lab) in P.items():
    a=base(rect,V[k],k)
    for q in seg[k]:a.plot(*zip(*q),color='#8d8877',lw=1)
    routes(a,V[k],lab)
h=[plt.Line2D([0],[0],color=v,lw=5) for v in C.values()];ax.legend(h,C,loc='lower right',fontsize=13,title='いま、何に変わったか',title_fontsize=14)
f.text(.01,.945,'国の鉄道と JR が運んだ海の航路は 16。橋かトンネルに変わったのは 5',fontsize=26,weight='bold')
f.text(.01,.008,'線は両端を直線で結んだもので、船が通った線ではない。陸: Natural Earth、拡大図の海岸線: © OpenStreetMap contributors',fontsize=11)
plt.savefig(sys.argv[4],dpi=100)
