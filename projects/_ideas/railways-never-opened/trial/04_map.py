"""開業しなかった 13 線と、戦争で止まった線の全国地図を描く。リポジトリの直下で動かす。
使い方: tmp/.cache/lost-rail-cities/venv/bin/python projects/_ideas/railways-never-opened/trial/04_map.py <Natural Earth 10m の ne_10m_admin_0_countries.zip>
丸の場所は区間の端 (駅の跡か、いまの駅) の中ほど。細かい線の形は描かない。丸の面積は土台がほぼ出来た長さ。
"""
import csv,sys,geopandas as gpd,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
H=Path(__file__).parent; f='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; fm.fontManager.addfont(f); plt.rcParams['font.family']=fm.FontProperties(fname=f).get_name()
X={'美幸線':(142.60,44.72,'l',10),'名羽線':(142.0,44.31,'l',0),'興浜線':(142.86,44.66,'r',12),'白糠線':(143.6,43.25,'r',-6),'芦別線':(142.17,43.57,'l',-4),
'佐久間線':(137.82,34.92,'r',-14),'中津川線':(137.78,35.48,'r',12),'阪本線 (五新線)':(135.71,34.28,'r',-22),'今福線の新線':(132.16,34.88,'l',14),'岩日北線':(131.95,34.31,'l',0),
'油須原線':(130.85,33.61,'r',-6),'呼子線':(129.92,33.51,'l',-6),'高千穂線':(131.22,32.77,'r',-8),'戸井線':(140.95,41.76,'r',10),'今福線の旧線':None,'大間線':(141.0,41.45,'r',-16),'根北線':(145.0,43.72,'r',-10)}
g=gpd.read_file(sys.argv[1]); g=g[g.ADMIN=='Japan'].clip((126,30,148,47))
fig,a=plt.subplots(figsize=(16,9),dpi=110); fig.patch.set_facecolor('#dfe9ee'); a.set_facecolor('#dfe9ee')
g.plot(ax=a,color=['#f6f3ea' if n=='Japan' else '#e6e6e2' for n in g.ADMIN],edgecolor=['#9aa5a8' if n=='Japan' else 'none' for n in g.ADMIN],linewidth=.5)
for r in csv.DictReader(open(H/'lines.csv',encoding='utf-8')):
    v=X.get(r['name'])
    if not v: continue
    k=float(r['base_km']); war=r['group']=='戦争'; c='#5b6f8f' if war else '#c8442e'
    a.scatter(v[0],v[1],s=max(k,1.5)*11,color=c,alpha=.75,edgecolor='white',zorder=3)
    t=f"{r['name']} {k:.1f} km" if k else f"{r['name']} 長さ不明"
    a.annotate(t,(v[0],v[1]),(26 if v[2]=='r' else -26,v[3]),textcoords='offset points',ha='left' if v[2]=='r' else 'right',va='center',fontsize=13,color=c,zorder=4)
a.set_xlim(123,150.5); a.set_ylim(30.8,45.8); a.set_aspect(1.27); a.axis('off')
a.text(.02,.95,'土台まで造ったのに、列車が走らなかった鉄道',transform=a.transAxes,fontsize=25,color='#222')
a.text(.02,.89,'国鉄と鉄道公団の新線 13 本  土台がほぼ出来た長さ 約 196 km',transform=a.transAxes,fontsize=17,color='#c8442e')
a.text(.02,.845,'戦争で止まった線は別に数える (今福線の旧線 約 15 km は同じ場所)',transform=a.transAxes,fontsize=13,color='#5b6f8f')
a.text(.99,.02,'地図: Natural Earth  長さの出典は findings.md  漏れがありうる',transform=a.transAxes,fontsize=11,color='#555',ha='right')
fig.subplots_adjust(0,0,1,1); fig.savefig(H/'out/map.png')
