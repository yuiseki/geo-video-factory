"""合計がどれだけ動くかを、数え方を変えて調べる。
使い方: python3 07_range.py net.pkl ends.json legs.npz orders.json OUT.json
国道の長さ 4 通り (総延長、旧道を除く、線を端から端まで 1 回だけ、線の切れ目を実際の回り道に替える) と、つなぎ 2 通り (早い道、短い道)。"""
import sys,json,importlib.util,pathlib
import numpy as np
from scipy.sparse import csr_matrix
net,ends,npz,orders,out=sys.argv[1:];sys.argv=['x',net,ends,'-']
sp=importlib.util.spec_from_file_location('legs',pathlib.Path(__file__).with_name('03_legs.py'));L=importlib.util.module_from_spec(sp);sp.loader.exec_module(L)
R=L.R;o=L.order;O=json.load(open(orders));S={r:R[r]['stat'] for r in o}   # 総延長, 重用, 未供用, 海上, 実延長, 現道, 旧道, 新道
tot=sum(s[0] for s in S.values());old=sum(s[6] for s in S.values());sea=sum(s[3] for s in S.values());un=sum(s[2] for s in S.values())
miss=[r for r in o if not R[r]['through']]
once={r:R[r]['through'] or S[r][0]-S[r][6] for r in o}
print('総延長',round(tot),'旧道',round(old),'未供用',round(un),'うち海上',round(sea),'陸の未供用',round(un-sea))
print('線を 1 回だけ',round(sum(once.values())),'線が足りず年報の値 (旧道を除く) を使った',miss)
det=[]
for r in o:
    for a,b,d in R[r]['bridges']:
        h,p=L.dijkstra(L.G,indices=a,return_predecessors=True)
        if not np.isfinite(h[b]):det.append((r,d,None));continue
        k=b;s=0
        while k!=a:e=L.so[np.searchsorted(L.K,min(k,p[k])*L.n+max(k,p[k]))];s+=L.ek[e];k=p[k]
        det.append((r,d,round(float(s),1)))
print('線の切れ目 (国道, 直線 km, 道と船で回る km)',det)
extra=sum(max(0,x-d) for r,d,x in det if x);print('切れ目を回り道に替えると増える',round(extra))
W=csr_matrix((np.r_[L.ek,L.ek],(np.r_[L.eu,L.ev],np.r_[L.ev,L.eu])),(L.n,L.n));short=0;fast=0
for i,l in enumerate(O['legs']):
    fast+=l['km'];x=L.dijkstra(W,indices=L.P[2*i+1])[L.P[2*i+2]];short+=x if np.isfinite(x) else l['km']
print('つなぎ 早い道',round(fast),'最も短い道',round(short))
own=dict(総延長=tot,旧道を除く=tot-old,旧道と海上を除く=tot-old-sea,線を1回だけ=sum(once.values()),線を1回と回り道=sum(once.values())+extra)
for k,v in own.items():
    for n,g in(('早い道',fast),('短い道',short)):print(k,round(v),'+',n,round(g),'=',round(v+g),'地球',round((v+g)/40075,2),'周、つなぎの割合',round(g/(v+g),2))
Z=np.load(npz);H=Z['H'];a=np.arange(len(o)-1);h=H[2*a+1,2*a+2];h=float(h[np.isfinite(h)].sum());print('つなぎの時間 (仮の速さ)',round(h),'国道を 40 km/h',round(own['線を1回だけ']/40),'1 日 8 時間なら',round((h+own['線を1回だけ']/40)/8),'日')
json.dump(dict(own=own,fast=fast,short=short,once=once,detours=det),open(out,'w'),ensure_ascii=False)
