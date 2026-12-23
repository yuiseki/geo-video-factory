"""番号順の合計、向きを自由にした場合、賢い順番を比べる。 使い方: python3 04_orders.py ends.json legs.npz OUT.json"""
import sys,json,math
import numpy as np
from numba import njit
R={int(k):v for k,v in json.load(open(sys.argv[1])).items()};Z=np.load(sys.argv[2]);o=[int(x) for x in Z['order']];n=len(o);D=Z['D'].copy();F=Z['F'];ix={r:i for i,r in enumerate(o)}
P=[R[r][k] for r in o for k in('su','sv')]
def st(a,b):
    p,q=math.radians(a[1]),math.radians(b[1]);h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(b[0]-a[0])/2)**2
    return 12742*math.asin(h**.5)
S=np.array([[st(a,b) for b in P] for a in P])
# 網で届かない 2 点: 石垣市は那覇市から海路の直線、隠岐の布施村は松江市側から海路の直線で補う
for r,via in((390,(390,1)),(485,(485,1))):
    a=2*ix[r];b=2*ix[via[0]]+via[1];x=S[a,b]*(1.0 if r==390 else 1.3);D[a,:]=D[b,:]+x;D[:,a]=D[:,b]+x;D[a,a]=0;D[a,b]=D[b,a]=x
assert np.isfinite(D).all();D=(D+D.T)/2
g=S>30;print('道のり÷直線の中央値',round(float(np.median(D[g]/S[g])),2),'1 未満の組',int((D[g]<S[g]*.99).sum()))
a=np.arange(n-1);leg=D[2*a+1,2*a+2];sl=S[2*a+1,2*a+2]
own=np.array([R[r]['stat'][0] for r in o]);unused=np.array([R[r]['stat'][2] for r in o])
print('国道の総延長',round(own.sum()),'未供用',round(unused.sum()))
print('番号順、起点から終点へ: つなぎ 道のり',round(leg.sum()),'直線',round(sl.sum()),'補った区間',[(o[i],o[i+1],round(leg[i])) for i in a if o[i+1] in(390,485)])
top=np.sort(leg)[::-1];print('長い 20 区間の割合',round(top[:20].sum()/leg.sum(),2),'中央値',round(float(np.median(leg))),'500 km 超',int((leg>500).sum()),'10 km 未満',int((leg<10).sum()))
c=np.zeros(2)
for i in range(1,n):c=np.array([min(c[k]+D[2*(i-1)+k,2*i+1-j] for k in(0,1)) for j in(0,1)])
print('番号順、向きは自由',round(c.min()))
@njit(cache=False)
def improve(D,t):   # t: 節点の列 (入口, 出口, 入口, 出口, ...)。国道の列のひっくり返しと移し替え
    m=len(t)//2;ch=True
    while ch:
        ch=False
        for i in range(1,m):
            for j in range(i,m):
                old=D[t[2*i-1],t[2*i]]+(D[t[2*j+1],t[2*j+2]] if j+1<m else 0.);new=D[t[2*i-1],t[2*j+1]]+(D[t[2*i],t[2*j+2]] if j+1<m else 0.)
                if new<old-1e-6:t[2*i:2*j+2]=t[2*i:2*j+2][::-1].copy();ch=True
        for L in range(1,4):
            for i in range(1,m-L+1):
                s=t[2*i:2*(i+L)].copy();r=np.concatenate((t[:2*i],t[2*(i+L):]));mm=m-L
                rem=D[t[2*i-1],s[0]]+(D[s[-1],t[2*(i+L)]]-D[t[2*i-1],t[2*(i+L)]] if i+L<m else 0.)
                best=-1e-6;bk=-1;br=False
                for k in range(1,mm+1):
                    base=D[r[2*k-1],r[2*k]] if k<mm else 0.
                    for rv in(False,True):
                        x,y=(s[-1],s[0]) if rv else (s[0],s[-1])
                        w=D[r[2*k-1],x]+(D[y,r[2*k]] if k<mm else 0.)-base-rem
                        if w<best:best=w;bk=k;br=rv
                if bk>=0:
                    q=s[::-1].copy() if br else s;t[:]=np.concatenate((r[:2*bk],q,r[2*bk:]));ch=True
    return t
cost=lambda t:D[t[1:-1:2],t[2::2]].sum()
rng=np.random.default_rng(20261223);best=None
for trial in range(12):
    if best is None or trial%4==0:
        left=set(range(1,n));t=[0,1]
        while left:
            q=sorted(((D[t[-1],2*i+k],i,k) for i in left for k in(0,1)))[:2 if trial else 1];_,i,k=q[rng.integers(len(q))];t+=[2*i+k,2*i+1-k];left.remove(i)
        t=np.array(t)
    else:   # 今の最良を 4 つに切ってつなぎ替える
        t=best.copy()
        for _ in range(8):
            x=np.sort(rng.choice(np.arange(1,n),3,replace=False))*2;t=np.concatenate((t[:x[0]],t[x[1]:x[2]],t[x[0]:x[1]],t[x[2]:]))
    t=improve(D,t.astype(np.int64))
    if best is None or cost(t)<cost(best):best=t.copy()
    print(trial,round(cost(t)),end=' | ')
assert sorted(best)==list(range(2*n)) and all(best[i]//2==best[i+1]//2 for i in range(0,2*n,2))
print('\n賢い順番 (1 号から、向きは自由) のつなぎ',round(cost(best)),'最初の 15 本',[o[i//2] for i in best[:30:2]],'最後',[o[i//2] for i in best[-10::2]])
T=own.sum()+leg.sum();print('番号順の合計',round(T),'地球',round(T/40075,2),'周 / 賢い順番',round(own.sum()+cost(best)),round((own.sum()+cost(best))/40075,2),'周')
c2=np.cumsum(own+np.r_[0,leg])
for m in(58,244,271,390,449,507):print(m,'号まで',round(c2[ix[m]]),end=' / ')
json.dump(dict(legs=[dict(a=o[i],b=o[i+1],km=round(float(leg[i]),1),straight=round(float(sl[i]),1)) for i in a],best=[[o[i//2],int(i%2)] for i in best[::2]]),open(sys.argv[3],'w'))
k={'東京都中央区→大阪市':(1,0,1,1),'東京都中央区→青森市':(4,0,4,1),'函館市→札幌市':(5,0,5,1),'北九州市→鹿児島市':(3,0,3,1)}
print();[print(x,round(D[2*ix[p]+q,2*ix[r]+s])) for x,(p,q,r,s) in k.items()]
