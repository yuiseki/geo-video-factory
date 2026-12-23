"""計画の海峡の道を足した時に、県庁所在地どうしと市町村からの道のりと時間がどれだけ縮むかを計算する。
使い方: python3 03_routes.py NET.pkl CAPITALS.csv ADMIN_PARQUET OUTDIR [local]   (local を付けると、両岸の町どうしだけを out/local.csv に出す)
  NET.pkl: ../../national-routes-in-order/trial/01_network.py の出力 (道とフェリーの網)
  CAPITALS.csv: ../../farthest-capital-by-time/trial/capitals.csv / ADMIN_PARQUET: jp-admin-2026-09 の municipalities.parquet
仮定は research/findings.md の冒頭 (計算の前に書いた物)。"""
import sys,pickle,json,itertools
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
NET,CAP,ADM,OUT=sys.argv[1:5];LOCAL='local' in sys.argv;d=pickle.load(open(NET,'rb'));pos=d['pos'];E=d['E'];fer=d['ferry'];N=len(pos)
u,v,km,h,isf=E[:,0].astype(int),E[:,1].astype(int),E[:,2],E[:,3],E[:,4]>0
mot=~isf&(np.abs(km/np.maximum(h,1e-12)-80)<.5)
def hav(a,b):
    a,b=np.radians(a),np.radians(b);x=np.sin((b[...,1]-a[...,1])/2)**2+np.cos(a[...,1])*np.cos(b[...,1])*np.sin((b[...,0]-a[...,0])/2)**2
    return 12742*np.arcsin(np.sqrt(x))
road=~isf
cc=connected_components(csr_matrix((np.ones(road.sum()),(u[road],v[road])),(N,N)),False)[1]
n2=np.argsort(np.bincount(cc))[-2:]   # 本州、四国、九州のまとまりと、北海道
ok=np.zeros(N,bool);g=road&~mot;ok[u[g]]=ok[v[g]]=1;ok&=np.isin(cc,n2)
sph=lambda q:np.c_[np.cos(np.radians(q[:,1]))*np.cos(np.radians(q[:,0])),np.cos(np.radians(q[:,1]))*np.sin(np.radians(q[:,0])),np.sin(np.radians(q[:,1]))]*6371
def snapper(mask):
    I=np.where(mask)[0];t=cKDTree(sph(pos[I]));return lambda q:(lambda r:(r[0],I[r[1]]))(t.query(sph(np.atleast_2d(np.array(q,float)))))
near=snapper(ok);mm=np.zeros(N,bool);mm[u[mot]]=mm[v[mot]]=1;nearM=snapper(mm)
C={ # 海の線 (岸、間の島、岸)。02_depth.py の LINES と同じ
 '東京湾口':[(139.745,35.258),(139.862,35.222)],
 '伊勢湾口':[(137.0154,34.5797),(136.990,34.552),(136.968,34.545),(136.915,34.530),(136.858,34.517),(136.835,34.495)],
 '紀淡海峡':[(135.0665,34.2755),(135.044,34.284),(135.012,34.284),(134.998,34.276),(134.9585,34.2778)],
 '豊予海峡':[(132.013,33.3434),(131.9029,33.2675)],
 '早崎瀬戸':[(130.1677,32.5905),(130.1697,32.5508)],
 '長島海峡':[(130.0977,32.2287),(130.1068,32.215)],
 '関門':[(130.892,33.948),(130.862,33.900)]}
# B で陸の道が向かう先。いちばん近い自動車専用の道が海の向こうになる 2 か所は、計画の区間の端に合わせる
TO={(137.0154,34.5797):(137.53,34.80),(132.013,33.3434):(132.52,33.49)}  # 三ヶ日、大洲
def cross(n,B):
    """足す辺 (u,v,km,h)。海の線の端は、近い道の点へ直につなぐ。B なら自動車専用の道まで直線の 1.2 倍の道も足す。"""
    L=np.array(C[n]);sea=hav(L[:-1],L[1:]).sum();a,b=near(L[0]),near(L[-1]);x,y=int(a[1][0]),int(b[1][0]);s=sea+a[0][0]+b[0][0];out=[(x,y,s)]
    info=dict(sea_km=round(sea,1),ends=[])
    if B:
        for p,q in((L[0],x),(L[-1],y)):
            if (n,tuple(p)) in((('早崎瀬戸'),tuple(C['早崎瀬戸'][-1])),(('長島海峡'),tuple(C['長島海峡'][0]))):continue
            t=TO.get(tuple(p));e,m=nearM(t if t else p);e=[float(hav(np.array(p),pos[m[0]]))];out.append((q,int(m[0]),1.2*e[0]));info['ends'].append(round(1.2*e[0],1))
        if n=='長島海峡':
            p,q=np.array(C['早崎瀬戸'][-1]),L[0];k=1.2*float(hav(p,q));out.append((int(near(p)[1][0]),x,k));info['ends'].append(round(k,1))
    return out,info
SHIPS={ # 公表の時間 (分)。待ち 30 分を足す。出典は findings.md
 '東京湾フェリー':((139.7152,35.2206),(139.8177,35.1694),40),'伊勢湾フェリー':((136.8471,34.4809),(137.0196,34.5844),60),
 '国道九四フェリー':((131.8653,33.2499),(132.119,33.392),70),'島鉄フェリー':((130.1872,32.6106),(130.1872,32.5465),30),
 '牛深-蔵之元':((130.0279,32.1944),(130.1035,32.1886),30),'南海フェリー':((135.143,34.219),(134.588,34.040),130),
 '青森-函館':((140.700,40.836),(140.717,41.812),220),'熊本-島原':((130.590,32.768),(130.367,32.773),60),'多比良-長洲':((130.300,32.872),(130.443,32.926),45),
 '徳山-竹田津':((131.803,34.049),(131.571,33.684),120),'八幡浜-臼杵':((132.421,33.459),(131.811,33.126),145),'八幡浜-別府':((132.421,33.459),(131.505,33.302),170)}
def graph(cr=(),B=True,ships=False):
    m=road|(isf if ships else False);U,V,K,H=[u[m]],[v[m]],[km[m]],[h[m]]
    for n in cr:
        for x,y,k in cross(n,B)[0]:U.append([x]);V.append([y]);K.append([k]);H.append([k/80])
    for w,(p,q,t) in SHIPS.items():
        if ships or w=='青森-函館':U.append(near(p)[1]);V.append(near(q)[1]);K.append([float(hav(np.array(p),np.array(q)))]);H.append([(t+30)/60])
    U,V,K,H=map(np.concatenate,(U,V,K,H));H=np.maximum(H,1e-7);a,b=np.r_[U,V],np.r_[V,U];K,H=np.r_[K,K],np.r_[H,H]
    o=np.lexsort((H,b,a));a,b,K,H=a[o],b[o],K[o],H[o];f=np.r_[True,(a[1:]!=a[:-1])|(b[1:]!=b[:-1])];a,b,K,H=a[f],b[f],K[f],H[f]
    return csr_matrix((H,(a,b)),(N,N)),a*N+b,K
def run(src,**k):
    G,key,K=graph(**k);D=np.empty((len(src),N),np.float32);X=np.empty((len(src),N),np.float32)
    for i,s in enumerate(src):
        t,p=dijkstra(G,indices=s,return_predecessors=True);q=np.where(p>=0)[0];w=np.zeros(N);w[q]=K[np.searchsorted(key,p[q].astype(np.int64)*N+q)]
        # 道のりは、親をたどる倍々の足し合わせで求める
        par=np.where(p>=0,p,np.arange(N))
        for _ in range(22):
            w=w+w[par];par=par[par]
        D[i]=t;X[i]=w
    return D,X
cap=pd.read_csv(CAP);cap=cap[cap.capital!='那覇'];cap=pd.concat([cap,pd.DataFrame([dict(capital='東京',pref='東京都',lat=35.6895,lon=139.6917)])]) if '東京' not in set(cap.capital) else cap;cap=cap.reset_index(drop=True);sd,cap['v']=near(cap[['lon','lat']].values);print('県庁から道まで最大',sd.max().round(2),'km',len(cap))
A=pd.read_parquet(ADM,columns=['code5','pref','city','ward','name','rep_lon','rep_lat','population']);A=A[A.ward.isna()|(A.ward=='')].reset_index(drop=True)
A['snap'],A['v']=near(A[['rep_lon','rep_lat']].values);A=A[(A.snap<4)&(A.pref!='沖縄県')].reset_index(drop=True);print('市町村',len(A),'人口',A.population.sum())
F=['東京湾口','伊勢湾口','紀淡海峡','豊予海峡','早崎瀬戸','長島海峡']
print({n:cross(n,True)[1] for n in C})
SC={'今_道':dict(),'全部B_道':dict(cr=F),'全部A_道':dict(cr=F,B=False),'関門もB_道':dict(cr=F+['関門']),'今_船':dict(ships=True),'全部B_船':dict(cr=F,ships=True),'全部A_船':dict(cr=F,B=False,ships=True)}
for n in F[:4]:SC[n+'だけ']=dict(cr=[n])
SC['島原天草長島だけ']=dict(cr=F[4:])
if LOCAL:  # 海峡の両岸の町どうし
    PQ=[('横須賀市','富津市'),('横須賀市','館山市'),('田原市','鳥羽市'),('田原市','伊勢市'),('和歌山市','洲本市'),('伊方町','大分市'),('南島原市','天草市'),('天草市','長島町'),('南島原市','出水市')]
    W={x:int(A.v[(A['name']==x)&((x!='長島町')|(A.pref=='鹿児島県'))].iloc[0]) for q in PQ for x in q};src=sorted({q[0] for q in PQ});L=[]
    for s in ('今_道','今_船','全部B_道','全部A_道'):
        D,X=run([W[x] for x in src],**SC[s])
        for a,b in PQ:L.append(dict(pair=f'{a}-{b}',case=s,minutes=round(float(D[src.index(a),W[b]])*60),km=round(float(X[src.index(a),W[b]]))))
    T=pd.DataFrame(L).pivot(index='pair',columns='case',values=['minutes','km']);print(T.to_string());T.to_csv(f'{OUT}/local.csv');sys.exit()
R={}
for n,k in SC.items():R={}
for n,k in SC.items():
    D,X=run(cap.v,**k);R[n]=(D[:,cap.v],X[:,cap.v],D[:,A.v],X[:,A.v]);print(n,'済',np.isinf(D[:,A.v]).sum(),flush=True)
pickle.dump(dict(R=R,cap=cap,A=A),open(f'{OUT}/routes.pkl','wb'))
