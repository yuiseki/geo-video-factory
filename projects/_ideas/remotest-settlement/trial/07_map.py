"""確認用の地図 2 枚。01、04、05 のあとに使う。
python3 07_map.py  → trial/out/national.png (上位の集落と、隣の人までの距離)、trial/out/niupu.png (仁宇布のまわりの、人のいるマスと無人の円)
仁宇布の中のマスは 1 つの丸にまとめ、家の並びが読めないようにする。"""
import os,numpy as np,pandas as pd,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('tmp/.cache/fonts/ZenAntique-Regular.ttf');plt.rcParams['font.family']=fm.FontProperties(fname='tmp/.cache/fonts/ZenAntique-Regular.ttf').get_name()
H=os.path.dirname(os.path.abspath(__file__))+'/out/';C='tmp/.cache/remotest-settlement/'
land=np.load('tmp/.cache/largest-empty-circle/land_muni.npy',mmap_mode='r')
o=pd.read_csv(C+'robust.csv');t=o[(o.link==1000)&(o.pmin==30)]
pr=pd.read_csv(C+'profile.csv');pr=pr[(pr.link==1000)&(pr.pmin==30)]
S=pr[pr.region=='全体'].head(9);S=pd.concat([S,pr[pr.region.isin(['四国','九州'])&(pr['rank']==1)]]).drop_duplicates('name')
f,a=plt.subplots(figsize=(12,12),dpi=110)
L=np.asarray(land[::8,::8])>0;a.imshow(np.where(L,.85,1),extent=(122,154,20,46),cmap='gray',vmin=0,vmax=1,aspect=1.28)
a.set_xlim(128.5,146.5);a.set_ylim(30.5,45.8)
lab={'美深町':'仁宇布','仙北市':'玉川 (宿で働く人)','上士幌町':'ぬかびら源泉郷','十津川村':'内原 (1 世帯 146 人の施設)','小坂町':'十和田湖の西岸','日光市':'湯西川','上ノ国町':'小砂子','松前町':'原口','檜枝岐村':'檜枝岐','馬路村':'魚梁瀬','延岡市':'上鹿川'}
for r in S.itertuples():
    n=next((v for k,v in lab.items() if r.name.startswith(k)),r.name);big=n=='仁宇布'
    a.scatter(r.lon,r.lat,s=r.km**2*6,c='#c0392b' if big else '#2c6fbb',alpha=.6)
    a.annotate(f'{n} {r.km:.1f} km',(r.lon,r.lat),xytext=(14,{'原口':-12,'檜枝岐':-14}.get(n,4)),textcoords='offset points',fontsize=15 if big else 11)
a.set_title('30 人以上の集落から、いちばん近い「ほかの人」のいるマスまで (直線、本土)');a.axis('off')
f.text(.5,.06,'令和2年国勢調査 (総務省統計局) 250m メッシュを加工して作成。まとめ方 1,000 m',ha='center');f.savefig(H+'national.png',bbox_inches='tight')
z=np.load(C+'mesh.npz');la,lo,p=z['lat'],z['lon'],z['p'];y,x=44.549,142.573;k=np.cos(np.radians(y))
X,Y=(lo-x)*111.2*k,(la-y)*111.2;q=(abs(X)<34)&(abs(Y)<34);me=(abs(X)<4)&(abs(Y)<4)
f,a=plt.subplots(figsize=(12,12),dpi=110)
n=np.load(C+'net.npz');nx,ny=(n['lon']-x)*111.2*k,(n['lat']-y)*111.2;u,v=n['u'],n['v'];e=(abs(nx[u])<34)&(abs(ny[u])<34)&(abs(nx[v])<34)&(abs(ny[v])<34)
from matplotlib.collections import LineCollection
a.add_collection(LineCollection(np.stack([np.c_[nx[u[e]],ny[u[e]]],np.c_[nx[v[e]],ny[v[e]]]],1),colors='#bbb',lw=.6))
s=q&~me;a.scatter(X[s],Y[s],s=9,c='#2c6fbb',marker='s');a.scatter(0,0,s=500,c='#c0392b')
a.add_patch(plt.Circle((0,0),12.8,fill=False,ec='#c0392b',lw=2));a.text(1.5,1.5,'仁宇布 約60人',fontsize=20);a.text(-13,-16.5,'いちばん近い人のいるマス 12.8 km',fontsize=13)
a.set_xlim(-32,32);a.set_ylim(-32,32);a.set_aspect('equal');a.set_title('仁宇布のまわりで、人のいる 250 m マス (青)');a.set_xlabel('km')
f.text(.5,.05,'令和2年国勢調査 (総務省統計局) を加工。道 © OpenStreetMap contributors (曲がりを省いた線)',ha='center');f.savefig(H+'niupu.png',bbox_inches='tight')
