"""私鉄の遊園地が、起点の駅から線路で何 km の所にあったかを、OSM の線路をたどって測る。

再現の手順 (リポジトリの根で):
1. 手元の OSM の日本の抽出から、osmium tags-filter で railway の線と駅を取り出し、geojsonseq に書き出す
   (球場の企画の trial/01_measure.py の手順 2 と同じ物。tmp/.cache/vanished-ballparks/osm/rail.geojsonseq を読むだけ)
2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I <この script>
弱い所: 今の線路と今の駅で測る。開園のころの起点や駅の位置とは違う所がある。廃線は測れない (列 origin が空の園)。
"""
import json, math, heapq, csv, statistics as S
from pathlib import Path
R=Path(__file__).resolve().parents[4]; H=Path(__file__).resolve().parent
F=R/'tmp/.cache/vanished-ballparks/osm/rail.geojsonseq'
EXTRA={'押上':[(139.8130,35.7102)],'新宿':[(139.6996,35.6902),(139.6990,35.6896)]}
def d(a,b): return math.hypot((a[1]-b[1])*110.95,(a[0]-b[0])*111.32*math.cos(math.radians(a[1])))
rows=list(csv.DictReader(open(H/'parks.csv')))
want={r[k] for r in rows for k in('origin','station','end')}-{''}
G={0:{},1:{}}; st={k:list(v) for k,v in EXTRA.items()}
for l in open(F):
    l=l.strip('\x1e\n ')
    if not l: continue
    j=json.loads(l); p=j['properties']; g=j['geometry']
    if g['type']=='Point':
        if p.get('name') in want: st.setdefault(p['name'],[]).append(tuple(g['coordinates']))
    elif g['type']=='LineString' and p.get('railway') in('rail','light_rail','tram','funicular','narrow_gauge','subway'):
        jr='旅客鉄道' in (p.get('operator') or '') or '新幹線' in (p.get('name') or '')
        c=[tuple(x) for x in g['coordinates']]
        for u,v in zip(c,c[1:]):
            w=d(u,v)
            for k in ((1,) if jr else (0,1)): G[k].setdefault(u,[]).append((v,w)); G[k].setdefault(v,[]).append((u,w))
def cell(q): return (round(q[0]*100),round(q[1]*100))
IX={k:{} for k in G}
for k in G:
    for n in G[k]: IX[k].setdefault(cell(n),[]).append(n)
def near(k,q,ok=None):
    c=cell(q); b=(9,None)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for n in IX[k].get((c[0]+i,c[1]+j),[]):
                if ok is None or n in ok: b=min(b,(d(n,q),n))
    return b
def run(k,s,lim=130):
    D={s:0}; Q=[(0,s)]
    while Q:
        x,u=heapq.heappop(Q)
        if x>D[u] or x>lim: continue
        for v,w in G[k][u]:
            if x+w<D.get(v,1e9): D[v]=x+w; heapq.heappush(Q,(x+w,v))
    return D
out=[]
for r in rows:
    o=dict(name=r['name'],open=r['open'],close=r['close'],status=r['status'],tip=r['tip'],lat=r['lat'],lon=r['lon'],km='',total='',share='',walk='')
    if r['origin']:
        k=int(r['jr']); P=(float(r['lon']),float(r['lat']))
        q=min(st[r['station']],key=lambda x:d(x,P)); o['walk']=round(d(q,P),2)
        D={}
        for n in [n for c in [cell(q)] for i in(-1,0,1) for m in(-1,0,1) for n in IX[k].get((c[0]+i,c[1]+m),[]) if d(n,q)<.05]:
            if n not in D or D[n]>1:
                for a,b in run(k,n).items(): D[a]=min(D.get(a,1e9),b)
        def to(nm):  # 駅から 0.2 km 以内の線路の点のうち、最も短く着く所。並んだ別の線路からの遠回りを避ける
            v=[D[n] for x in st[nm] if d(x,q)<130 for c in [cell(x)] for i in(-1,0,1) for m in(-1,0,1)
               for n in IX[k].get((c[0]+i,c[1]+m),[]) if n in D and d(n,x)<.2]
            return round(min(v)+.15,1) if v else None
        o['km']=to(r['origin'])
        if r['end']:
            e=to(r['end'])
            if o['km'] is not None and e is not None: o['total']=round(o['km']+e,1); o['share']=round(100*o['km']/(o['km']+e))
    out.append(o); print(*[o[x] for x in('name','km','total','share','walk','tip')])
with open(H/'out/along_line.csv','w') as f:
    w=csv.DictWriter(f,out[0].keys()); w.writeheader(); w.writerows(out)
K=[o['km'] for o in out if o['km'] not in('',None)]
print('測れた園',len(K),'中央値',S.median(K),'四分位',[round(x,1) for x in S.quantiles(K,n=4)])
print('10km 未満',sum(x<10 for x in K),'10〜30',sum(10<=x<30 for x in K),'30 以上',sum(x>=30 for x in K))
T=[o for o in out if o['tip']=='1']; print('終点か支線の先',len(T),'/',len(out))
h=[o['share'] for o in out if o['share']!='' and o['tip']=='0']; print('途中の駅の園の、線の中の位置 %',sorted(h),'中央',S.median(h))
W=[o['walk'] for o in out if o['walk']!='']; print('駅からの直線 km 中央',S.median(W),'1km 以内',sum(x<=1 for x in W),'/',len(W))
