"""政令の起点と終点 (市町村名) を、国道の線の上の点に当てる。
使い方: python3 02_endpoints.py kokudo.xml all.pkl(1995 年の市町村) net.pkl d_genkyou26.xlsm OUT.json
市町村の中 (無ければ最も近い所) にある国道の点のうち、その国道をたどった道のりで相手の端から最も遠い点を端とする。市町村の中のどこかまでは政令からは分からない。
through は、その国道の線だけを通って端から端まで行く最短の道のり (旧道と新道は片方だけ数える)。線の切れ目は直線でつなぐ。"""
import sys,re,json,pickle,collections,math
import xml.etree.ElementTree as ET
import numpy as np,shapely,pandas as pd,openpyxl
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
from scipy.spatial import cKDTree
xml,adm,net,xls,out=sys.argv[1:]
D={c:i for i,c in enumerate('〇一二三四五六七八九')}
def num(s):
    s=s.replace('号','');t=0;c=0
    for x in s:
        if x in D:c=D[x]
        else:t+=(c or 1)*{'十':10,'百':100}[x];c=0
    return t+c
law={}
for tr in ET.parse(xml).getroot().findall('.//TableRow'):
    c=[''.join(''.join(x.itertext()).split()) for x in tr.findall('TableColumn')]
    if c[0].endswith('号'):law[num(c[0])]=c[1:3]
assert len(law)==459
a=pd.read_pickle(adm);cl=lambda s:'' if s is None or s!=s else str(s)
a['pref'],a['gun'],a['name']=a.N03_001.map(cl),a.N03_003.map(cl),a.N03_004.map(cl)
print('N03_003 が市の例',a[a.gun.str.endswith('市')][['pref','gun','name']].drop_duplicates().head(3).values.tolist())
poly={}
for (p,gu,n),q in a.groupby(['pref','gun','name']):poly[p,gu,n]=shapely.union_all(shapely.make_valid(q.geometry.values))
cities=collections.defaultdict(list)
for (p,gu,n),q in poly.items():
    for k in {p+gu+n,gu+n,n}-{''}:cities[k].append(q)
    if gu.endswith('市'):cities[gu].append(q);cities[p+gu].append(q)
    if n.endswith('区') and p=='東京都':cities['東京都'].append(q)
N=pickle.load(open(net,'rb'));pos,E=N['pos'],N['E']
# 港と空港は市町村境界に無いので、おおよその位置を手で入れる (数 km のずれは合計にほぼ効かない)
MANUAL={'那覇空港':(127.6505,26.2045),'新千歳空港':(141.68,42.787),'成田国際空港':(140.386,35.77),'東京国際空港':(139.785,35.55),'羽田空港':(139.785,35.55),
'東京港':(139.758,35.645),'川崎港':(139.735,35.515),'横浜港':(139.645,35.450),'清水港':(138.497,35.015),'名古屋港':(136.883,35.093),'四日市港':(136.640,34.955),'大阪港':(135.437,34.655),
'神戸港':(135.198,34.685),'舞鶴港':(135.325,35.448),'岩国空港':(132.236,34.146),'門司港':(130.962,33.945),'関西国際空港':(135.244,34.436),'高島町':(139.6215,35.459),'沖縄市':(127.806,26.334)}
def match(s,pts):
    """候補が複数あるときは、国道の線に最も近い市町村を選ぶ"""
    s=re.sub(r'（.*?）','',s)
    for k,v in MANUAL.items():
        if k in s:return shapely.Point(v).buffer(.02),'手入力'
    c=cities.get(s) or cities.get(re.sub(r'^.{2,3}?[都道府県]','',s))
    if not c:
        c=next((cities[s[:n]] for n in range(len(s),1,-1) if s[:n] in cities),None)
        if not c:return None,'不明'
    if any(True for _ in c) and re.search('市$',s) and len(c)>1:
        g=shapely.union_all(c)
        if g.bounds[2]-g.bounds[0]<1.2:return g,'政令市'
    mp=shapely.MultiPoint(pts);return min(c,key=lambda g:g.distance(mp)),'一致'
def graph(e,ids):
    """1 本の国道だけの網。離れた線は、最も近い別の線へ直線でつなぐ"""
    a,b=np.searchsorted(ids,e[:,0].astype(int)),np.searchsorted(ids,e[:,1].astype(int));w=e[:,2];q=pos[ids];z=np.c_[q[:,0]*np.cos(np.radians(q[:,1].mean()))*111.32,q[:,1]*111.2];n=len(ids)
    X=[a];Y=[b];W=[np.maximum(w,1e-6)];add=0
    c=connected_components(csr_matrix((np.ones(len(a)),(a,b)),(n,n)),False)[1];deg=np.bincount(np.r_[a,b],minlength=n)
    for i in np.where(deg==1)[0]:   # 行き止まりは 1 km 以内の別の線へ
        o=np.where(c!=c[i])[0]
        if len(o):
            d=np.hypot(*(z[o]-z[i]).T);j=d.argmin()
            if d[j]<1:X.append([i]);Y.append([o[j]]);W.append([max(d[j],1e-6)])
    br=[]
    while True:
        k,c=connected_components(csr_matrix((np.ones(sum(map(len,X))),(np.concatenate(X),np.concatenate(Y))),(n,n)),False)
        if k==1:break
        m=np.bincount(c).argmin();i=np.where(c==m)[0];o=np.where(c!=m)[0];d,j=cKDTree(z[o]).query(z[i]);t=d.argmin();X.append([i[t]]);Y.append([o[j[t]]]);W.append([max(d[t],1e-6)]);add+=d[t];br.append((int(i[t]),int(o[j[t]]),float(d[t])))
    x,y,w=map(np.concatenate,(X,Y,W));k=np.minimum(x,y)*n+np.maximum(x,y);o=np.argsort(w,kind='stable');_,u=np.unique(k[o],return_index=True);o=o[u];o=o[x[o]!=y[o]]
    return csr_matrix((w[o],(x[o],y[o])),(n,n)),add,br
res={};bad=[]
w=openpyxl.load_workbook(xls,read_only=True,data_only=True).worksheets[0]
tot={}
for r in w.iter_rows(values_only=True):
    if isinstance(r[1],str) and re.fullmatch(r'\s*\d+号\s*',r[1]) and not r[0]:tot[int(r[1].strip()[:-1])]=[float(x or 0)/1000 for x in r[2:10]]
print('年報の国道',len(tot),'総延長',round(sum(t[0] for t in tot.values())),'重用',round(sum(t[1] for t in tot.values())),'未供用',round(sum(t[2] for t in tot.values())),'うち海上',round(sum(t[3] for t in tot.values())),'実延長',round(sum(t[4] for t in tot.values())))
km=lambda p,q:math.hypot((p[0]-q[0])*math.cos(math.radians((p[1]+q[1])/2)),p[1]-q[1])*111.2
for r,(s,t) in law.items():
    e=E[N['routes'][r]];ids=np.unique(e[:,:2].astype(int));pts=pos[ids]
    (gs,ms),(gt,mt)=match(s,pts),match(t,pts)
    if gs is None or gt is None:bad.append((r,s,t,ms,mt));continue
    if r==16:gs=gt=match('高島町',pts)[0]   # 横浜市から横浜市への輪。端は西区高島町
    P=shapely.points(pts);cand=[];o=[None,None];G,add,br=graph(e,ids)
    for k,g in enumerate((gs,gt)):
        dist=shapely.distance(P,g);cand.append((np.where(dist<=dist.min()+1e-9)[0],float(dist.min()*100)))
        if dist.min()*100>2:  # 線が足りない国道: 市町村の中心に最も近い、網の上の点
            z=g.centroid;o[k]=int(np.argmin(np.hypot((pos[:,0]-z.x)*.82,pos[:,1]-z.y)))
    loop=s==t;through=None;onpath=[]
    far=lambda i,c:c[np.argmax(dijkstra(G,False,indices=i)[c])]
    if loop:a=b=cand[0][0][0]
    else:
        b=cand[1][0][0]
        for _ in range(3):a=far(b,cand[0][0]);b=far(a,cand[1][0])
        if o==[None,None]:
            t0,pr=dijkstra(G,False,indices=a,return_predecessors=True);through=float(t0[b]);k=b;used=set()
            while k!=a:used.add(frozenset((int(k),int(pr[k]))));k=pr[k]
            onpath=[(int(ids[i]),int(ids[j]),round(d,1)) for i,j,d in br if d>2 and frozenset((i,j)) in used]
    u=o[0] if o[0] is not None else int(ids[a]);v=o[1] if o[1] is not None else int(ids[b]);du,dv=cand[0][1],cand[1][1]
    res[r]=dict(start=s,end=t,u=u,v=v,su=pos[u].tolist(),sv=pos[v].tolist(),gap=[round(du,1),round(dv,1)],line=round(float(e[:,2].sum()),1),straight=round(km(pos[u],pos[v]),1),stat=tot.get(r),through=through and round(through,1),bridged=round(float(add),1),bridges=onpath)
print('当たった',len(res),'不明',bad)
print('境界から 2 km 以上離れた端',[(r,x['start'],x['end'],x['gap']) for r,x in res.items() if max(x['gap'])>2])
print('起点と終点の直線が年報の総延長より長い',[(r,x['straight'],x['stat'][0]) for r,x in res.items() if x['straight']>x['stat'][0]+1])
print('線の長さが年報の半分未満',[(r,x['line'],x['stat'][0]) for r,x in res.items() if x['line']<x['stat'][0]*.5])
json.dump(res,open(out,'w'),ensure_ascii=False)
