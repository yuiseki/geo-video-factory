"""確認用の図 3 枚。使い方: python3 05_figures.py NET.pkl PREF_PARQUET MUNI_PARQUET OUTDIR (02、03、04 のあと。OUTDIR に depth.json、summary.json、municipalities.csv がある)"""
import sys,pickle,json,importlib.util,numpy as np,pandas as pd,geopandas as gpd,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import ListedColormap,BoundaryNorm
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':12})
NET,PREF,MUNI,O=sys.argv[1:]
import re;src=open(__file__.replace('05_figures','03_routes')).read();C=eval(re.search(r"^C=(\{.*?\n '関門'.*?\})",src,re.S|re.M).group(1))
N=['東京湾口','伊勢湾口','紀淡海峡','豊予海峡','早崎瀬戸','長島海峡'];RED,BL,GR='#d1495b','#1f6f9f','#8a8f98'
S=json.load(open(O+'/summary.json'));D=json.load(open(O+'/depth.json'))
P=gpd.read_parquet(PREF,columns=['geometry']);P['geometry']=P.simplify(.004)
d=pickle.load(open(NET,'rb'));pos,E=d['pos'],d['E'];m=(E[:,4]==0)&(np.abs(E[:,2]/np.maximum(E[:,3],1e-12)-80)<.5);seg=np.stack([pos[E[m,0].astype(int)],pos[E[m,1].astype(int)]],1)
def base(a,box=(128.8,145.9,30.8,45.6),roads=True):
    P.plot(ax=a,color='#e9e6dc',lw=0)
    if roads:a.add_collection(LineCollection(seg,colors='#5f7f8c',lw=.9))
    a.set_xlim(box[0],box[1]);a.set_ylim(box[2],box[3]);a.set_aspect(1/np.cos(np.radians(36)));a.set_xticks([]);a.set_yticks([]);a.set_facecolor('#d9e8f0')
f,ax=plt.subplots(1,2,figsize=(19,11))
for a,t in zip(ax,['いま (高速道路などの自動車専用の道)','国の計画に名前が載った海峡の道が全部できた時']):base(a);a.set_title(t,fontsize=18,pad=8)
OFF={'東京湾口':(.9,-.75),'伊勢湾口':(.1,-1.0),'紀淡海峡':(-.35,-1.45),'豊予海峡':(.2,-1.35),'早崎瀬戸':(-1.1,-.75),'長島海峡':(-1.0,-1.25),'関門':(-1.2,.8)}
LB={'早崎瀬戸':'早崎瀬戸 4.4 km','長島海峡':'長島海峡 1.7 km','東京湾口':'東京湾口 11 km','伊勢湾口':'伊勢湾口 20 km','紀淡海峡':'紀淡海峡 10 km','豊予海峡':'豊予海峡 13 km','関門':'関門 (手続き中)'}
for n,L in C.items():
    L=np.array(L);c=RED if n!='関門' else '#e08e1b';ax[1].plot(L[:,0],L[:,1],color=c,lw=5,solid_capstyle='round',zorder=5);q=L.mean(0)
    ax[1].annotate(LB[n],q,(q[0]+OFF[n][0],q[1]+OFF[n][1]),fontsize=14,color=c,weight='bold',arrowprops=dict(arrowstyle='-',color=c),bbox=dict(fc='white',ec='none',alpha=.85),zorder=6)
f.text(.01,.01,'赤は岬から岬への仮の線。計画のルートは決まっていない。道 © OpenStreetMap contributors (ODbL)、行政区域 jp-admin (CC BY 4.0)',fontsize=11);f.tight_layout(rect=(0,.03,1,.97));f.savefig(O+'/map_now_all.png',dpi=85);plt.close(f)
# 断面
K=[('豊予海峡','最大水深 約200 m'),('紀淡海峡','約120 m'),('伊勢湾口','約100 m'),('東京湾口','約80 m'),('早崎瀬戸','約120 m'),('長島海峡','約70 m'),('関門 (彦島と小倉)',''),('明石海峡','橋がある。約110 m'),('東京湾アクアライン','橋とトンネルがある'),('津軽海峡 (岬から岬へ直線)','ここは避けた'),('津軽海峡 (青函トンネルの道すじ)','トンネルがある。約140 m')]
f,ax=plt.subplots(len(K),1,figsize=(17,16),sharex=True,gridspec_kw=dict(hspace=.12))
for a,(n,s) in zip(ax,K):
    v=np.array(D[n]['profile']);x,z=v[:,0],v[:,1]
    if '道すじ' in n:x=x-15;k=(x>=-1)&(x<=26);x,z=x[k],z[k]
    done='ある' in s;col=BL if done else (GR if '避けた' in s else RED)
    a.fill_between(x,-310,np.minimum(z,25),color='#b9a98a',lw=0);a.fill_between(x,np.minimum(z,0),0,where=z<0,color='#bcd9e8',lw=0);a.plot(x,np.minimum(z,25),color='#5a4b32',lw=1.2)
    a.axhline(-110,color=BL,ls=':',lw=1);a.set_xlim(-1,27);a.set_ylim(-310,30);a.set_yticks([0,-100,-200,-300]);a.set_yticklabels(['0','100','200','300'],fontsize=9)
    a.text(26.8,-285,n+('  公的な資料 '+s if s.startswith('約') or s.startswith('最大') else ('  '+s if s else '  (狭く、この格子では粗い)')),ha='right',va='bottom',fontsize=14,color=col,weight='bold',bbox=dict(fc='white',ec='none',alpha=.8))
    for t in ('top','right'):a.spines[t].set_visible(False)
p=ax[0].get_position();ex=(p.height*16/.34)/(p.width*17/28)
ax[0].set_title('海峡の海の底を、同じ縮尺で並べた (縦は横の約 '+str(round(ex))+' 倍に引きのばし、点線は明石海峡の最大水深 110 m)',fontsize=18);ax[-1].set_xlabel('岸からの距離 (km)、縦は深さ (m)');f.text(.12,.045,'粗い図。GEBCO_2026 Grid (15 秒角、約 460 m 間隔) から仮の線の上を読んだ物。航海には使えない。陸は 25 m で切った',fontsize=12)
f.savefig(O+'/sections.png',dpi=72,bbox_inches='tight');plt.close(f)
# 時間
f,(a,b)=plt.subplots(1,2,figsize=(19,10.5),gridspec_kw=dict(width_ratios=[1,1.25]))
pk=[p for p in S['picked'] if p['pair'] not in('横浜-千葉','東京-千葉','大阪-徳島')];y=np.arange(len(pk))[::-1]
hm=lambda t:f'{t//60}時間{t%60:02d}分'
for i,p in zip(y,pk):
    q,r=p['今_道'][0],p['全部B_道'][0];a.plot([r/60,q/60],[i,i],color='#c9c9c9',lw=5,zorder=1);a.scatter(q/60,i,color=GR,s=70,zorder=2);a.scatter(r/60,i,color=RED,s=70,zorder=3)
    a.text(max(q,r)/60+.5,i,f'{hm(q)} → {hm(r)}' if q-r>=1 else f'{hm(q)} 変わらない',va='center',fontsize=11)
a.set_yticks(y);a.set_yticklabels([p['pair'].replace('-','と') for p in pk],fontsize=13);a.set_xlim(0,max(p['今_道'][0] for p in pk)/60+11);a.set_xlabel('時間 (灰はいま、赤は全部できた時。道だけ、休みなし)');a.set_title('県庁所在地どうしの時間',fontsize=18)
for t in ('top','right'):a.spines[t].set_visible(False)
M=gpd.read_parquet(MUNI,columns=['code5','geometry']);T=pd.read_csv(O+'/municipalities.csv',dtype={'code5':str});M['code5']=M.code5.astype(str).str.zfill(5);T['code5']=T.code5.str.zfill(5);M=M.merge(T,on='code5');M['geometry']=M.simplify(.004)
base(b,roads=False);bd=[0,5,10,17,30,46];cm=ListedColormap(['#ececec','#f8d0a6','#ee9a5a','#d2562f','#7a1f1c']);M.plot(ax=b,column='n10',cmap=cm,norm=BoundaryNorm(bd,5),lw=0)
for n in N:L=np.array(C[n]);b.plot(L[:,0],L[:,1],color=BL,lw=3.5)
sm=plt.cm.ScalarMappable(cmap=cm,norm=BoundaryNorm(bd,5));cb=f.colorbar(sm,ax=b,shrink=.5,ticks=bd);cb.set_label('10 分以上近くなる都道府県庁所在地の数 (46 のうち)');b.set_title('市町村ごとに、いくつの県庁所在地が近くなるか',fontsize=18)
f.text(.01,.01,'道 © OpenStreetMap contributors (ODbL)、行政区域 jp-admin (CC BY 4.0)。取り付けの道もあるとした計算。渋滞、料金は入れていない',fontsize=11);f.tight_layout(rect=(0,.03,1,1));f.savefig(O+'/time_change.png',dpi=80)
