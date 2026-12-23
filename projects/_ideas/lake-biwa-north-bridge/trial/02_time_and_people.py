"""北湖に橋があったら何分縮まるかと、いま湖の両側を行き来する人の数を出す。
リポジトリの根から: python3 trial/02_time_and_people.py <キャッシュのフォルダ> <国勢調査の滋賀県.xlsx>
道: 01 の冒頭の手順で作った net.osm.pbf。
人: e-Stat「令和2年国勢調査 従業地・通学地による人口・就業状態等集計 第3表」総数 (男女)、常住地が滋賀県の xlsx。
仮定: 速さは道の種類ごとの仮の値 (KMH)。信号、渋滞、料金、一方通行は見ない。
      高速道路を使う場合と使わない場合を分けて出す。橋は両端をいちばん近い道に 40 km/h でつなぐ。
      速さの仮定が答えを変えないか、一般道だけ 1.25 倍速くした場合も出す。"""
import sys,re,json,subprocess,collections
import numpy as np,openpyxl
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
C=sys.argv[1].rstrip('/')+'/'
KMH=dict(motorway=80,trunk=45,primary=40,secondary=35,tertiary=30,unclassified=20,residential=15)
T=Transformer.from_crs(4326,6674,always_xy=True)
W=[];cnt=collections.Counter();xy={}
p=subprocess.Popen(['osmium','add-locations-to-ways','-f','opl','-o','-',C+'net.osm.pbf'],stdout=subprocess.PIPE,text=True)
for l in p.stdout:
    if l[0]!='w':continue
    m=re.search(r'highway=([a-z_]+)',l)
    k=m and m[1].replace('_link','')
    if k not in KMH:continue
    pts=re.findall(r'n(\d+)x([-\d.]+)y([-\d.]+)',l)
    if len(pts)<2:continue
    ns=[int(a[0]) for a in pts]
    for a in pts:xy[int(a[0])]=(float(a[1]),float(a[2]))
    W.append((k,ns));cnt.update(ns);cnt.update((ns[0],ns[-1]))
assert p.wait()==0
ids=list(xy);A=np.array([xy[i] for i in ids]);X=np.c_[T.transform(A[:,0],A[:,1])];at=dict(zip(ids,X))
ix={};pos=[];E=[]
def g(n):
    if n not in ix:ix[n]=len(pos);pos.append(at[n])
    return ix[n]
for k,ns in W:
    a=ns[0];s=0
    for u,v in zip(ns,ns[1:]):
        s+=np.hypot(*(at[u]-at[v]))/1e3
        if cnt[v]>1:E.append((g(a),g(v),s,list(KMH).index(k)));a=v;s=0
pos=np.array(pos);E=np.array(E);n=len(pos);print('節点',n,'辺',len(E))
low=E[:,3]>=1
tree_ids=np.unique(E[low&(E[:,3]<=4)][:,:2].astype(int));  # 街と橋は一般道 (tertiary 以上) につなぐ
# つながっていない小さな網に載らないよう、いちばん大きい網だけ使う
from scipy.sparse.csgraph import connected_components
cc=connected_components(coo_matrix((np.ones(low.sum()),(E[low,0].astype(int),E[low,1].astype(int))),(n,n)),False)[1]
big=np.bincount(cc).argmax();tree_ids=tree_ids[cc[tree_ids]==big];tree=cKDTree(pos[tree_ids])
def near(lon,lat):
    d,i=tree.query(T.transform(lon,lat));return tree_ids[i],d/1e3
TOWN={'高島市役所(新旭)':(136.0357,35.3529),'今津駅':(136.0330,35.4058),'安曇川駅':(136.0128,35.3273),'近江高島駅':(136.0103,35.2962),'マキノ駅':(136.0650,35.4590),
 '彦根駅':(136.2637,35.2747),'長浜駅':(136.2650,35.3790),'米原駅':(136.2899,35.3144),'近江八幡駅':(136.0973,35.1226),'東近江市役所':(136.1973,35.1128),'能登川駅':(136.1660,35.1786),
 '小浜駅':(135.7466,35.4919),'敦賀駅':(136.0763,35.6446),'大垣駅':(136.6177,35.3667),'堅田駅':(135.9170,35.1222),'守山駅':(135.9942,35.0510)}
BR={'新旭から彦根 約19 km':((136.0560,35.3560),(136.2370,35.2790)),
    '明神崎から伊崎 10.4 km':((136.0117,35.2743),(136.0849,35.2029)),
    '塩津湾の口 2.9 km':((136.1556,35.4535),(136.1871,35.4491)),
    '今津から長浜 約20 km':((136.0370,35.4040),(136.2570,35.3790))}
tn={k:near(*v) for k,v in TOWN.items()}
print('街から道までの km',{k:round(v[1],2) for k,v in tn.items()})
def run(extra=None,toll=True,fast=1.0,vb=80):
    v=np.array(list(KMH.values()),float);v[1:]*=fast
    m=np.ones(len(E),bool) if toll else E[:,3]>0
    h=E[m,2]/v[E[m,3].astype(int)]*60;a=E[m,0].astype(int);b=E[m,1].astype(int);L=E[m,2]
    if extra:
        (o,da),(q,db)=near(*extra[0]),near(*extra[1]);s=np.hypot(*(np.array(T.transform(*extra[0]))-T.transform(*extra[1])))/1e3
        h=np.r_[h,s/vb*60+(da+db)/40*60];a=np.r_[a,o];b=np.r_[b,q];L=np.r_[L,s+da+db]
    o=np.lexsort((h,b,a));a,b,h,L=a[o],b[o],h[o],L[o]
    lo,hi=np.minimum(a,b),np.maximum(a,b);o=np.lexsort((h,hi,lo));lo,hi,h,L=lo[o],hi[o],h[o],L[o]
    keep=np.r_[True,(lo[1:]!=lo[:-1])|(hi[1:]!=hi[:-1])];lo,hi,h,L=lo[keep],hi[keep],h[keep],L[keep]
    M=coo_matrix((np.maximum(h,1e-6),(lo,hi)),(n,n)).tocsr();D=dict(zip(zip(lo,hi),L))
    src=[tn[k][0] for k in TOWN];d,pr=dijkstra(M,False,src,return_predecessors=True)
    R={}
    for i,k in enumerate(TOWN):
        for j,q in enumerate(TOWN):
            if j==i:continue
            t=src[j];km=0;ys=[];x=t
            while pr[i,x]>=0:
                y=pr[i,x];km+=D[(min(x,y),max(x,y))];ys.append(pos[x]);x=y
            R[k,q]=(d[i,t],km,np.array(ys))
    return R
IL=Transformer.from_crs(6674,4326,always_xy=True)
def way(P): # 南回り(琵琶湖大橋など) か 北回り(塩津) か
    lon,lat=IL.transform(P[:,0],P[:,1]);return '北' if lat.max()>35.46 else '南' if lat.min()<35.15 else '中'
W_=['高島市役所(新旭)','今津駅','安曇川駅','近江高島駅','マキノ駅','小浜駅'];Ea=['彦根駅','長浜駅','米原駅','近江八幡駅','東近江市役所','能登川駅','大垣駅']
out={}
for toll in(True,False):
    base=run(None,toll);print('\n== いまの道 高速',('使う' if toll else '使わない'))
    for a in W_:print(a,' '.join(f'{b}:{base[a,b][0]:.0f}分/{base[a,b][1]:.0f}km/{way(base[a,b][2])}' for b in Ea))
    for name,ex in BR.items():
        for vb in(80,60):
            r=run(ex,toll,1.0,vb);print('--',name,vb,'km/h  縮む分')
            for a in W_:print('  ',a,' '.join(f'{b}:{base[a,b][0]-r[a,b][0]:.0f}→{r[a,b][0]:.0f}' for b in Ea))
            out[f'{name}|{vb}|{"高速あり" if toll else "高速なし"}']={f'{a}-{b}':[round(base[a,b][0],1),round(r[a,b][0],1),round(base[a,b][1],1),round(r[a,b][1],1)] for a in W_ for b in Ea}
b=run(None,True,1.25);r=run(BR['新旭から彦根 約19 km'],True,1.25)
print('\n== 一般道を 1.25 倍速くした場合、新旭から彦根の橋'); 
for a in W_:print(a,' '.join(f'{q}:{b[a,q][0]:.0f}→{r[a,q][0]:.0f}' for q in Ea))
json.dump(out,open(C+'time.json','w'),ensure_ascii=False,indent=0)
b=run();print('堅田から守山',b['堅田駅','守山駅'][:2],'敦賀から彦根',b['彦根駅','敦賀駅'][:2])
# 人
od={};tot={}
for i,q in enumerate(openpyxl.load_workbook(sys.argv[2],read_only=True).worksheets[0].iter_rows(values_only=True)):
    if i<10 or q[3] is None:continue
    x=[v if isinstance(v,(int,float)) else 0 for v in q[10:13]]
    if str(q[5]).startswith('0_') and q[8].startswith('00000'):tot[q[3]]=x
    elif not q[8].startswith('00000'):
        o=(q[3],q[8]);od[o]=max(od.get(o,[0,0,0]),x)
N=lambda s:s.split('_')[1]
G=collections.defaultdict(lambda:[0,0,0])
for (a,c),x in od.items():G[N(a),N(c)]=x
print('\n高島市に住む就業者と通学者 (総数、就業者、通学者)',{N(k):v for k,v in tot.items() if '高島' in k})
print('高島市から',sorted([(c,x) for (a,c),x in G.items() if a=='高島市' and c!='高島市' and x[0]>=20],key=lambda z:-z[1][0])[:22])
print('高島市へ (県内から)',sorted([(a,x) for (a,c),x in G.items() if c=='高島市' and a!='高島市'],key=lambda z:-z[1][0]))
K=['長浜市','彦根市','米原市','近江八幡市','東近江市','愛荘町','豊郷町','甲良町','多賀町']
f=sum(G['高島市',c][0] for c in K);t=sum(G[c,'高島市'][0] for c in K);print('高島市と湖東湖北 9 市町 行き',f,'来る',t,'合計',f+t,{c:(G['高島市',c][0],G[c,'高島市'][0]) for c in K})
S=['守山市','草津市','野洲市','栗東市'];f=sum(G['大津市',c][0] for c in S);t=sum(G[c,'大津市'][0] for c in S);print('大津市と湖南 4 市 行き',f,'来る',t,'合計',f+t)
