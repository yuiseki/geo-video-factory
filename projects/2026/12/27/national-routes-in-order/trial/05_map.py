"""番号順と賢い順番のつなぎを並べた確認用の地図。使い方: python3 05_map.py net.pkl ends.json orders.json OUT.png
つなぎは直線で描く (実際の経路ではない)。"""
import sys,json,pickle
import numpy as np,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
plt.rcParams['font.family']='Noto Sans CJK JP'
N=pickle.load(open(sys.argv[1],'rb'));pos=N['pos'];E=N['E'];R=json.load(open(sys.argv[2]));O=json.load(open(sys.argv[3]))
ids=np.unique(np.concatenate(list(N['routes'].values())));e=E[ids];e=e[e[:,4]==0]
bg=np.stack([pos[e[:,0].astype(int)],pos[e[:,1].astype(int)]],1)
a=[(R[str(l['a'])]['sv'],R[str(l['b'])]['su']) for l in O['legs']];t=O['best']
p=lambda r,k:R[str(r)]['sv' if k else 'su']
b=[(p(x[0],1-x[1]),p(y[0],y[1])) for x,y in zip(t,t[1:])]
f,ax=plt.subplots(1,2,figsize=(19.2,10.8),facecolor='#10131a')
for x,s,c,h in((ax[0],a,'#FFFF00','番号順: 移動だけで 約10万km'),(ax[1],b,'#FFFF00',f'賢い順番: 約{round(O["smart"],-3):,.0f}km')):
    x.add_collection(LineCollection(bg,colors='#4a5a70',lw=.6));x.add_collection(LineCollection(s,colors=c,lw=.9,alpha=.75))
    x.set_xlim(123.5,146.5);x.set_ylim(24,46);x.set_aspect(1/np.cos(np.radians(36)));x.axis('off');x.set_title(h,color='w',fontsize=38,fontweight='bold')
plt.figtext(.99,.01,'© OpenStreetMap contributors / 黄色の線は移動の始まりと終わりを直線で結んだもの',color='#aaa',ha='right',fontsize=13)
plt.tight_layout();plt.savefig(sys.argv[4],dpi=100,facecolor=f.get_facecolor())
