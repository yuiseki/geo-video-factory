"""確認用の図 4 枚を trial/out/ に PNG で作る。
使い方: python3 04_figures.py CACHE   (01〜03 のあと)
map.png 全国の半島の地図 / shapes.png 同じ縮尺で並べた形 / profile.png 付け根から先への減り方 / change1920.png 1920 年と 2020 年
地図の投影: map.png は緯度 37 度で縦横を合わせた正距円筒図法。shapes.png は半島ごとの km の平面。北は上。
"""
import sys,pickle
from pathlib import Path
import numpy as np,pandas as pd,shapely,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm,LinearSegmentedColormap
from matplotlib.cm import ScalarMappable
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out';plt.rcParams['font.family']='Noto Sans CJK JP'
BG='#16161D';LAND='#3A3A44';FG='#F2F2F2';plt.rcParams.update({'text.color':FG,'axes.labelcolor':FG,'xtick.color':FG,'ytick.color':FG,'axes.edgecolor':'#77777F','figure.facecolor':BG,'axes.facecolor':BG,'savefig.facecolor':BG})
K=pickle.load(open(C/'keep.pkl','rb'));D=pd.read_csv(O/'peninsulas.csv').set_index('name');L=pickle.load(open(C/'mainland.pkl','rb'))
cm=LinearSegmentedColormap.from_list('x',['#D7263D','#E98A8A','#EDEDED','#6FC3B2','#0E8F7E']);nm=LogNorm(5,3500);col=lambda d:cm(nm(d))
def poly(ax,g,f=lambda a:a,**k):
    for p in shapely.get_parts(g):
        if p.geom_type=='Polygon':
            a=f(np.asarray(p.exterior.coords));ax.fill(a[:,0],a[:,1],lw=0,**k)
R=6371.0088
fig,ax=plt.subplots(figsize=(16,16),dpi=100);s=1/np.cos(np.radians(37))
for g in (L.values() if isinstance(L,dict) else [L]):poly(ax,shapely.simplify(g,.004),color=LAND)
OFF=dict(渡島=(-1.6,.5),亀田=(1.7,.2),松前=(-1.7,.35),積丹=(-1.2,.4),知床=(.7,.5),根室=(.4,-.5),津軽=(-1.7,-.5),下北=(1.6,-.2),男鹿=(-1.5,.1),牡鹿=(1.1,-.2),房総=(1.2,-.2),三浦=(.3,-1.2),伊豆=(-.2,-1.0),能登=(-.6,1.0),渥美=(.3,-1.0),知多=(-.5,1.3),紀伊=(-.6,-1.3),志摩=(.9,-.7),丹後=(-.6,.9),児島=(.5,1.2),島根=(-1.0,1.0),高縄=(.5,-1.6),佐田岬=(-.2,-1.2),国東=(.3,1.2),西彼杵=(-1.3,.3),島原=(-2.1,-.35),宇土=(-1.9,-1.0),薩摩=(-1.3,-.4),大隅=(.9,-.5))
for n,k in sorted(K.items(),key=lambda t:-t[1]['P'].area):
    if n in('渡島','志摩'):continue
    lo,la=k['tip'];c=np.cos(np.radians(la));f=lambda a:np.c_[lo+a[:,0]/(R*c)*180/np.pi,la+a[:,1]/R*180/np.pi]
    poly(ax,shapely.simplify(k['P'],.3),f,color=col(D.dens[n]));dx,dy=OFF[n];ctr=f(np.array([k['P'].representative_point().coords[0]]))[0]
    ax.annotate(f"{n}\n{D.dens[n]:,.0f} 人",ctr,(lo+dx,la+dy),fontsize=15,ha='center',va='center',arrowprops=dict(arrowstyle='-',color='#AAAAB2',lw=.8))
ax.set_xlim(128,146.8);ax.set_ylim(30.3,45.8);ax.set_aspect(s);ax.axis('off')
ax.set_title('日本の半島 27 と、1 km 四方あたりの人数 (2020 年)',fontsize=26,pad=8)
cb=fig.colorbar(ScalarMappable(nm,cm),ax=ax,orientation='horizontal',fraction=.025,pad=.01,ticks=[10,100,1000]);cb.ax.set_xticklabels(['10 人','100 人','1,000 人'],fontsize=15);cb.outline.set_visible(False)
SRC='出典: 総務省 2020 年国勢調査 (地域メッシュ統計、小地域の境界) を加工'
fig.text(.98,.01,SRC,ha='right',fontsize=12);fig.savefig(O/'map.png',bbox_inches='tight');plt.close()
# 同じ縮尺
o=[n for n in D.sort_values('dens').index if n not in('渡島','志摩')];fig,ax=plt.subplots(figsize=(19.2,12.5),dpi=100);x=0;y=0;rows=[[]];W=780
for n in o:
    b=K[n]['P'].bounds;w=max(b[2]-b[0],62)
    if sum(q[1]+16 for q in rows[-1])+w>W:rows.append([])
    rows[-1].append((n,w,b))
for r in rows:
    h=max(q[2][3]-q[2][1] for q in r);x=0
    for n,w,b in r:
        ox=x+(w-(b[2]-b[0]))/2;oy=y-(b[3]-b[1]);poly(ax,shapely.simplify(K[n]['P'],.25),lambda a:np.c_[a[:,0]-b[0]+ox,a[:,1]-b[1]+oy],color=col(D.dens[n]))
        ax.text(x+w/2,y+6,f'{n}  {D.dens[n]:,.0f} 人',ha='center',va='bottom',fontsize=14);x+=w+16
    y-=h+34
ax.plot([W-120,W-20],[y+20]*2,color=FG,lw=3);ax.text(W-70,y+24,'100 km',ha='center',va='bottom',fontsize=16)
ax.set_xlim(-5,W+5);ax.set_ylim(y+5,28);ax.set_aspect('equal');ax.axis('off');ax.set_title('同じ縮尺で並べた半島 (すいている順、数字は 1 km 四方あたりの人数)',fontsize=24)
fig.text(.98,.01,SRC,ha='right',fontsize=12);fig.savefig(O/'shapes.png',bbox_inches='tight');plt.close()
# 減り方
def kind(n):
    q=D.loc[n,'d5']/D.loc[n,'d1'];return '先へ減る' if q<.5 else '先が多い' if q>2 else '変わらない'
CO={'先へ減る':'#E4576B','変わらない':'#C9C9D1','先が多い':'#2FB7A3'};fig,axs=plt.subplots(4,7,figsize=(19.2,11),dpi=100,sharex=True)
for a,n in zip(axs.flat,sorted(o,key=lambda n:(['先へ減る','変わらない','先が多い'].index(kind(n)),D.loc[n,'d5']/D.loc[n,'d1']))):
    v=D.loc[n,['d1','d2','d3','d4','d5']].values.astype(float);a.bar(range(5),v,color=CO[kind(n)],width=.85);a.set_title(n,fontsize=17,pad=3);a.set_xticks([0,4]);a.set_xticklabels(['付け根','先'],fontsize=13);a.tick_params(axis='y',labelsize=10);[a.spines[z].set_visible(False) for z in('top','right')]
for a in axs.flat[len(o):]:a.axis('off')
for i,(k,c) in enumerate(CO.items()):fig.text(.87,.19-.035*i,f'■ {k} {sum(kind(n)==k for n in o)}',color=c,fontsize=19)
fig.suptitle('付け根から先まで 5 つに分けた、1 km 四方あたりの人数 (2020 年、縦の目盛りは半島ごとに違う)',fontsize=21);fig.text(.98,.005,SRC,ha='right',fontsize=12)
fig.tight_layout(rect=(0,.02,1,.97));fig.savefig(O/'profile.png');plt.close();print({k:[n for n in o if kind(n)==k] for k in CO})
# 1920
r=pd.read_csv(O/'rank1920.csv').set_index('name').sort_values('x');fig,ax=plt.subplots(figsize=(15,13),dpi=100)
for i,(n,t) in enumerate(r.iterrows()):
    c='#E4576B' if t.x<1 else '#2FB7A3';ax.plot([t.dens1920,t.dens],[i,i],color=c,lw=4);ax.plot(t.dens1920,i,'o',ms=9,mfc=BG,mec=FG,mew=2);ax.plot(t.dens,i,'o',ms=11,color=c);ax.text(max(t.dens,t.dens1920)*1.12,i,f'{t.x:.2f} 倍',va='center',fontsize=14)
ax.set_xscale('log');ax.set_yticks(range(len(r)));ax.set_yticklabels(r.index,fontsize=16);ax.invert_yaxis();ax.set_xlim(4,7000);ax.set_xticks([10,100,1000]);ax.set_xticklabels(['10 人','100 人','1,000 人'],fontsize=15);ax.grid(axis='x',alpha=.2);[ax.spines[z].set_visible(False) for z in('top','right','left')]
ax.set_title('1 km 四方あたりの人数  白い丸 1920 年 → 色の丸 2020 年',fontsize=22);fig.text(.98,.005,'出典: 1920 年国勢調査 第 33 表、2020 年国勢調査、国土数値情報 (行政区域) を加工',ha='right',fontsize=12);fig.tight_layout(rect=(0,.02,1,1));fig.savefig(O/'change1920.png')
