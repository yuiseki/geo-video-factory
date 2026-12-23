"""全国地図と、駅から街の中心までの図。compare.py の後に、リポジトリの根で実行する。背景は N02 の鉄道の線 (国土数値情報 CC BY 4.0)。"""
import csv,json,sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.collections import LineCollection
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'); plt.rcParams['font.family']='Noto Sans CJK JP'
H=Path(__file__).parent;R=list(csv.DictReader(open(H/'cities.csv')));D={r['city']:r for r in csv.DictReader(open(H/'out/center_distance.csv'))}
C={'stay':'#d1495b','partial':'#edae49','gone':'#5b6c7d'};N={'stay':'市内の網が残った 13','partial':'一部だけ残った 4','gone':'全部消えた 27'}
fig,ax=plt.subplots(figsize=(12,12))
F=json.load(open(sys.argv[1]))['features'];ax.add_collection(LineCollection([f['geometry']['coordinates'] for f in F],colors='#d5d9dd',lw=.6))
for g in('gone','partial','stay'):
    q=[r for r in R if r['group']==g];ax.scatter([float(r['lon']) for r in q],[float(r['lat']) for r in q],s=90,c=C[g],label=N[g],zorder=3,edgecolor='w')
for r in R: ax.annotate(r['city'],(float(r['lon']),float(r['lat'])),xytext=(5,4),textcoords='offset points',fontsize=10,color=C[r['group']] if r['group']!='partial' else '#a06a00',zorder=4)
ax.set(xlim=(129,145),ylim=(31,44.5),aspect=1.22);ax.axis('off');ax.legend(fontsize=15,loc='upper left');ax.set_title('1960年末に電車が道を走っていた44の街は、いまどうなったか',fontsize=19)
fig.savefig(H/'out/map.png',dpi=110,bbox_inches='tight');plt.close()
fig,axs=plt.subplots(1,2,figsize=(14,8),sharex=True)
for ax,g,t in((axs[0],'stay','電車が残った街'),(axs[1],'gone','電車が消えた街 (地下鉄の無い街だけ)')):
    sub={r['city'] for r in R if r['subway']};q=sorted([d for d in D.values() if d['group']==g and d['city'] not in sub and float(d['km1983'])>=1],key=lambda d:float(d['km1983']))
    for i,d in enumerate(q):
        a,b=float(d['km1983']),float(d['km2026']);ax.plot([a,b],[i,i],color='#b9c0c7',lw=3,zorder=1);ax.scatter(a,i,s=130,facecolor='w',edgecolor=C[g],lw=2.5,zorder=2);ax.scatter(b,i,s=130,color=C[g],zorder=3)
    ax.set_yticks(range(len(q)),[d['city'] for d in q],fontsize=16);ax.set_title(t,fontsize=18);ax.set_xlabel('国鉄・JRの駅から、いちばん高い土地まで (km)',fontsize=13);ax.set_xlim(-.05,2.7);ax.spines[['top','right']].set_visible(False)
fig.suptitle('1983年 (白丸) に街の中心が駅から1km以上離れていた街の、2026年 (塗り)',fontsize=18);fig.savefig(H/'out/center_shift.png',dpi=100,bbox_inches='tight')
