"""確認用の地図。左: 高速自動車国道だけ (定義 A)、右: 無料の飛び地まで全部 (定義 D)。人の住む 1 km マスを、入口までの道のりで塗る。
使い方: python3 03_map.py CACHE OUT.png   (02_rank.py のあと)"""
import sys,pickle
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams['font.family']=next(f.name for f in fm.fontManager.ttflist if 'Noto Sans CJK JP' in f.name or 'IPAexGothic' in f.name)
C,OUT=sys.argv[1:];A,M,EX,J=pickle.load(open(f'{C}/rank.pkl','rb'));N=pickle.load(open(f'{C}/net.pkl','rb'));pos,E=N['pos'],N['E']
H=E[((E.kind==0)|E.mr)&~E.link];fig,ax=plt.subplots(1,2,figsize=(19,11),facecolor='white')
for a,k,t in zip(ax,'AD',['高速自動車国道だけ','無料の飛び地の道まで全部']):
    m=M[np.isfinite(M[k])].sort_values(k);s=a.scatter(m.lon,m.lat,c=m[k],s=1.2,cmap='YlOrRd',vmin=0,vmax=120,lw=0)
    if k=='D':a.plot(np.c_[pos[H.u,0],pos[H.v,0],np.full(len(H),np.nan)].ravel(),np.c_[pos[H.u,1],pos[H.v,1],np.full(len(H),np.nan)].ravel(),c='#1565c0',lw=.9)
    z=A[np.isfinite(A[k])&A.population.notna()&(A.land!='離島')]
    z=z.loc[z.groupby('land')[k].idxmax()];z=z[z.land!='沖縄本島']
    for _,r in z.iterrows():
        a.plot([r.rep_lon,r[k+'_lon']],[r.rep_lat,r[k+'_lat']],'k-',lw=1);a.plot(r.rep_lon,r.rep_lat,'k*',ms=13)
        a.annotate(f'{r["name"]} {r[k]:.0f} km',(r.rep_lon,r.rep_lat),xytext=(-8,8),textcoords='offset points',fontsize=15,ha='right' if r.land!='九州' else 'right',weight='bold')
    a.set_title(t+': 役所から入口までの道のり',fontsize=18);a.set_xlim(127.8,146.2);a.set_ylim(30.8,46.6);a.set_aspect(1/np.cos(np.radians(38)));a.axis('off')
fig.colorbar(s,ax=ax,shrink=.5,label='km (120 km 以上は同じ色)');fig.text(.12,.06,'© OpenStreetMap contributors / 国土数値情報 (高速道路時系列データ、2025-12-31 時点) / 令和 2 年国勢調査 を加工。離島は入れていない',fontsize=12)
fig.savefig(OUT,dpi=75,bbox_inches='tight')
