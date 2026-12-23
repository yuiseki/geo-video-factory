"""市町村の役所、人の住む 1 km マス、高速の道を載せた、交差点だけの道路の網を作る。
使い方: python3 01_network.py CACHE ADMIN MESH
  CACHE: 作業の置き場。main.osm.pbf と n06/ (国土数値情報 N06-25 を解凍した物) を先に置く
  ADMIN: jp-admin-2026-09 の municipalities.parquet / MESH: 令和 2 年国勢調査 1 km メッシュ T001171 の parquet
原本の抽出: osmium tags-filter japan-260831.osm.pbf w/highway=motorway,trunk,primary,secondary,tertiary,motorway_link,trunk_link,primary_link,secondary_link,tertiary_link w/route=ferry -o main.osm.pbf
続けて 02_rank.py、03_map.py の順に動かす。フェリーは網に入れない。
高速のランプだけは一方通行を守る (出口専用のランプを入口に数えないため)。ほかの道の一方通行は見ない。"""
import subprocess,re,sys,array,pickle
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
C,ADMIN,MESH=sys.argv[1:]
KMH=dict(motorway=80,trunk=45,primary=40,secondary=35,tertiary=30)
KEYS=list(KMH)
ids=array.array('q');lon=array.array('d');lat=array.array('d');st=array.array('q',[0]);kind=array.array('b');link=array.array('b');one=array.array('b');mr=array.array('b');wid=array.array('q')
uni=lambda s:re.sub('%([0-9a-f]+)%',lambda m:chr(int(m[1],16)),s)
name={}
p=subprocess.Popen(['osmium','add-locations-to-ways','-f','opl','-o','-',f'{C}/main.osm.pbf'],stdout=subprocess.PIPE,text=True)
for l in p.stdout:
    if l[0]!='w':continue
    t=dict(x.split('=',1) for x in re.search(r' T(\S*)',l)[1].split(',') if '=' in x)
    h=t.get('highway','');k=h.replace('_link','')
    if k not in KMH or t.get('area')=='yes':continue
    pts=re.findall(r'n(\d+)x([-\d.]+)y([-\d.]+)',re.search(r' N(\S*)',l)[1])
    if len(pts)<2:continue
    for a,b,c in pts:ids.append(int(a));lon.append(float(b));lat.append(float(c))
    st.append(len(ids));w=int(l.split(' ',1)[0][1:]);wid.append(w)
    kind.append(KEYS.index(k));link.append(h.endswith('_link'))
    o=t.get('oneway','');mway=k=='motorway'
    one.append(-1 if o=='-1' else 1 if mway and o not in('no',) else 0)
    m=t.get('motorroad')=='yes';mr.append(m)
    if mway or m:name[w]=uni(t.get('name',''))
if p.wait():sys.exit('osmium 失敗')
ids,lon,lat,st=map(np.array,(ids,lon,lat,st));kind,link,one,mr,wid=map(np.array,(kind,link,one,mr,wid))
u,first,inv,cnt=np.unique(ids,return_index=True,return_inverse=True,return_counts=True)
X=np.c_[lon[first],lat[first]];del ids,lon,lat
way=np.repeat(np.arange(len(st)-1),np.diff(st))
flat=lambda a:np.c_[a[:,0]*np.cos(np.radians(a[:,1]))*111.32,a[:,1]*111.0]   # 近い点を探すためだけの平面
# 役所とマスは、高速以外の道のいちばん近い点へ付ける
usable=np.zeros(len(u),bool);usable[inv[(kind[way]!=0)&~mr[way].astype(bool)]]=1
# 切れ端の道に付かないように、10 km 以上つながっている道だけを使う
from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components
q=np.where(way[1:]==way[:-1])[0];cc=connected_components(csr_matrix((np.ones(len(q),bool),(inv[q],inv[q+1])),(len(u),len(u))),False)[1]
usable&=np.bincount(cc)[cc]>300
U=np.where(usable)[0]
def snap(a):
    # 緯度で伸び縮みするので、3 次元の球で探す
    s=lambda q:np.c_[np.cos(np.radians(q[:,1]))*np.cos(np.radians(q[:,0])),np.cos(np.radians(q[:,1]))*np.sin(np.radians(q[:,0])),np.sin(np.radians(q[:,1]))]*6371
    d,j=cKDTree(s(X[U])).query(s(a));return d,U[j]
A=pd.read_parquet(ADMIN,columns=['code5','pref','city','ward','name','rep_lon','rep_lat','population','geometry_source'])
A=A[A.ward.isna()|(A.ward=='')].reset_index(drop=True)
A['snap_km'],A['v']=snap(A[['rep_lon','rep_lat']].values)
M=pd.read_parquet(MESH,columns=['KEY_CODE','T001171001']);M=M[M.KEY_CODE.str.len()==8]
M['pop']=pd.to_numeric(M.T001171001,errors='coerce').fillna(0);k=M.KEY_CODE;i=lambda a,b:k.str[a:b].astype(int)
M['lat']=(i(0,2)+i(4,5)/8+(i(6,7)+.5)/80)/1.5;M['lon']=i(2,4)+100+i(5,6)/8+(i(7,8)+.5)/80
M=M[M['pop']>0].reset_index(drop=True);M['snap_km'],M['v']=snap(M[['lon','lat']].values)
keep=cnt>1;keep[inv[st[:-1]]]=1;keep[inv[st[1:]-1]]=1;keep[A.v]=1;keep[M.v]=1
new=np.cumsum(keep)-1
P=np.radians(X[inv]);a,b=P[:-1],P[1:]
h=np.sin((b[:,1]-a[:,1])/2)**2+np.cos(a[:,1])*np.cos(b[:,1])*np.sin((b[:,0]-a[:,0])/2)**2
d=np.r_[0,12742*np.arcsin(np.sqrt(h))];d[st[:-1]]=0;cum=np.cumsum(d);del P,a,b,h
q=np.where(keep[inv])[0];s,e=q[:-1],q[1:];ok=way[s]==way[e];s,e=s[ok],e[ok];w=way[s]
E=pd.DataFrame(dict(u=new[inv[s]],v=new[inv[e]],km=cum[e]-cum[s],kind=kind[w],link=link[w].astype(bool),one=one[w],mr=mr[w].astype(bool),way=wid[w]))
E['h']=E.km/np.array([KMH[k] for k in KEYS])[E.kind]
A['v']=new[A.v];M['v']=new[M.v]
pickle.dump(dict(pos=X[keep],E=E,A=A,M=M[['KEY_CODE','pop','lon','lat','snap_km','v']],name=name),open(f'{C}/net.pkl','wb'))
print('節点',keep.sum(),'辺',len(E),'市町村',len(A),'マス',len(M),'人口',M['pop'].sum(),'役所から道まで最大',A.snap_km.nlargest(10).round(2).tolist())
print(A.nlargest(8,'snap_km')[['pref','name','snap_km']].to_string())
