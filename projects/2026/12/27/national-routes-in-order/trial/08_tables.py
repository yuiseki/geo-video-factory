"""台本用の表と、番号と緯度の図を書き出す。
使い方: python3 08_tables.py ends.json orders.json range.json routes.json RESEARCH_DIR OUT.png
legs.csv: つなぎ 1 本 1 行 / cumulative.csv: 番号順に走ったとき、その国道を始める時点と終える時点の累計 km"""
import sys,json,csv,pathlib
import numpy as np,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Noto Sans CJK JP'
R,O,G,T=(json.load(open(x)) for x in sys.argv[1:5]);d=pathlib.Path(sys.argv[5]);R={int(k):v for k,v in R.items()};o=sorted(R)
f=csv.writer(open(d/'legs.csv','w'),lineterminator='\n');f.writerow('from,from_end,to,to_start,road_km,straight_km'.split(','))
for l in O['legs']:f.writerow([l['a'],R[l['a']]['end'],l['b'],R[l['b']]['start'],l['km'],l['straight']])
own=lambda r:R[r]['stat'][0];c=0;w=csv.writer(open(d/'cumulative.csv','w'),lineterminator='\n');w.writerow('route,start,end,order,begin_km,finish_km'.split(','));leg=[0]+[l['km'] for l in O['legs']]
for i,r in enumerate(o):c+=leg[i];b=c;c+=own(r);w.writerow([r,R[r]['start'],R[r]['end'],i+1,round(b),round(c)])
print('短いつなぎ (2 km 未満)',[(l['a'],l['b'],l['km']) for l in O['legs'] if l['km']<2])
B=[(1,58),(101,271),(272,332),(333,390),(391,449),(450,507)]
for x,y in B:
    q=[r for r in o if x<=r<=y];s=sum(own(r) for r in q);g=sum(l['km'] for l in O['legs'] if x<=l['a'] and l['b']<=y);j=[l['km'] for l in O['legs'] if l['b']==x]
    lat=np.array([R[r]['su'][1]+R[r]['sv'][1] for r in q])/2
    print(f'{x}-{y}',len(q),'本 国道',round(s),'中のつなぎ',round(g),'前の組からの移動',[round(v) for v in j],'最初',R[q[0]]['start'],'最後',R[q[-1]]['end'],'番号と緯度の相関',round(float(np.corrcoef(q,lat)[0,1]),2))
top=sorted([t for t in T if t['km']],key=lambda t:-t['km'])[:12]
for t in top:
    a,b=R[t['a']]['sv'],R[t['b']]['su'];l=next(l for l in O['legs'] if l['a']==t['a']);print(t['a'],t['b'],t['start'],[round(v,3) for v in a],t['goal'],[round(v,3) for v in b],l['km'],'直線',l['straight'],'比',round(l['km']/l['straight'],2),t['ferry'])
f,ax=plt.subplots(figsize=(19.2,10.8),facecolor='#10131a');ax.set_facecolor('#10131a')
i=np.arange(len(o));lat=[(R[r]['su'][1]+R[r]['sv'][1])/2 for r in o]
ax.plot(i,lat,color='#FFFF00',lw=1.6,marker='o',ms=4)
for x,y in B:
    k=o.index(x);ax.axvline(k-.5,color='#5a6a80',lw=1);ax.text(k+1,46.2,f'{x}〜{y}号',color='w',fontsize=20)
ax.set_ylim(23.5,47.2);ax.set_xticks([]);ax.set_yticks([26.2,35.7,43.1],['那覇','東京','札幌'],color='w',fontsize=22);ax.grid(axis='y',color='#39465a')
ax.set_title('国道を番号順に並べると、北から南への往復になる',color='w',fontsize=34);plt.figtext(.99,.01,'縦: 起点と終点の緯度の平均 / © OpenStreetMap contributors、国土数値情報',color='#aaa',ha='right',fontsize=13)
plt.tight_layout();plt.savefig(sys.argv[6],dpi=100,facecolor=f.get_facecolor())
