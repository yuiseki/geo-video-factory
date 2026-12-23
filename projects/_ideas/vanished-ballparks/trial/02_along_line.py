"""私鉄の路線の中で、球場の最寄り駅が端から何 km にあるかを OSM の線路で測る。

先に 01_measure.py の手順 2 で rail.geojsonseq を作る。リポジトリの根で実行する。
線路の名前で会社を絞り、駅に最も近い線路の点どうしを最短でつなぐ。駅の点と停車位置のずれで、公式の営業キロと 0.3 km ほど違う。
"""
import json, math, heapq
from pathlib import Path
F=Path(__file__).resolve().parents[4]/'tmp/.cache/vanished-ballparks/osm/rail.geojsonseq'
def d(a,b): return math.hypot((a[1]-b[1])*110.95,(a[0]-b[0])*111.32*math.cos(math.radians(a[1])))
T=[('阪急神戸',('神戸線','神戸本線'),'阪急',(135.4983,34.7053),(135.1925,34.6930),[('西宮北口',(135.3580,34.7455))]),
   ('阪神本線',('阪神本線','本線','阪神電気鉄道本線'),'阪神',(135.4961,34.7010),(135.1935,34.6935),[('甲子園',(135.3637,34.7241))]),
   ('近鉄南大阪',('南大阪線',),'近',(135.5139,34.6454),(135.7930,34.4880),[('藤井寺',(135.5935,34.5716))])]
lines=[]
for l in open(F):
    if '"LineString"' not in l: continue
    j=json.loads(l.strip('\x1e\n ')); p=j['properties']
    if p.get('railway')=='rail': lines.append((p.get('name',''),p.get('operator',''),j['geometry']['coordinates']))
for name,keys,op,a,b,mids in T:
    G={}; n=0
    for nm,o,c in lines:
        if any(k in nm for k in keys) and (op in nm or op in o) and 135.1<c[0][0]<135.9 and 34.4<c[0][1]<34.8:
            n+=1
            for u,v in zip(c,c[1:]):
                u,v=tuple(u),tuple(v); w=d(u,v); G.setdefault(u,[]).append((v,w)); G.setdefault(v,[]).append((u,w))
    if not G: print(name,'線路なし'); continue
    near=lambda q:min(G,key=lambda x:d(x,q))
    s=near(a); D={s:0}; H=[(0,s)]
    while H:
        x,u=heapq.heappop(H)
        if x>D[u]: continue
        for v,w in G[u]:
            if x+w<D.get(v,1e9): D[v]=x+w; heapq.heappush(H,(x+w,v))
    comp=list(D)
    get=lambda q:min(((d(x,q),D[x]) for x in comp))
    e=get(b)
    print(name,n,'全長 %.1f km (端の外れ %.2f km)'%(e[1],e[0]))
    for m,q in mids: g=get(q); print('  ',m,'%.1f km、全体の %.0f %%、外れ %.2f km'%(g[1],100*g[1]/e[1],g[0]))
