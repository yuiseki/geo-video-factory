"""空港の旅客ターミナルから、都道府県庁と、人口 10 万人以上の市役所 (特別区を含む) までの道のりを測る。
使い方: python3 02_measure.py CACHE MAIN.osm.pbf OUTDIR   (01_prepare.py のあと)
道の網: 高速から都道府県道・市道の主な道 (tertiary まで) は全国。空港の 4 km、役所の 1.5 km 以内だけ細い道も入れる。
道のり: 時間がいちばん短い経路の km。速さは仮の値 (KMH)。最短の km も別に測る。一方通行と有料かどうかは見ない。フェリーは使わない。
airports.csv の列: ken_* は同じ都道府県の県庁、kinken_* はいちばん近い県庁、city_* はいちばん近い市役所。km は速い経路、min は仮の速さの分、short は最短の km、line は直線"""
import subprocess,re,sys,array
import numpy as np,pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
C,MAIN,OUT=sys.argv[1:]
KMH=dict(motorway=80,trunk=45,primary=40,secondary=35,tertiary=30,unclassified=20,residential=15,living_street=10,service=15,road=15)
KEYS=list(KMH)
ids=array.array('q');lon=array.array('d');lat=array.array('d');st=array.array('q',[0]);kind=array.array('b')
for f in(MAIN,f'{C}/osm/box.osm.pbf'):
    p=subprocess.Popen(['osmium','add-locations-to-ways','-f','opl','-o','-',f],stdout=subprocess.PIPE,text=True)
    for l in p.stdout:
        if l[0]!='w':continue
        t=dict(x.split('=',1) for x in re.search(r' T(\S*)',l)[1].split(',') if '=' in x)
        k=t.get('highway','').replace('_link','')
        if k not in KMH or t.get('area')=='yes' or t.get('access') in('no','private') or t.get('motor_vehicle') in('no','private') or t.get('service')=='parking_aisle':continue
        pts=re.findall(r'n(\d+)x([-\d.]+)y([-\d.]+)',re.search(r' N(\S*)',l)[1])
        if len(pts)<2:continue
        for a,b,c in pts:ids.append(int(a));lon.append(float(b));lat.append(float(c))
        st.append(len(ids));kind.append(KEYS.index(k))
    if p.wait():sys.exit('osmium 失敗')
ids,lon,lat,st,kind=map(np.array,(ids,lon,lat,st,kind))
u,first,inv,cnt=np.unique(ids,return_index=True,return_inverse=True,return_counts=True);X=np.c_[lon[first],lat[first]];del ids,lon,lat
way=np.repeat(np.arange(len(st)-1),np.diff(st));q=np.where(way[1:]==way[:-1])[0]
cc=connected_components(csr_matrix((np.ones(len(q),bool),(inv[q],inv[q+1])),(len(u),len(u))),False)[1]
ok=np.zeros(len(u),bool);ok[inv[kind[way]!=0]]=1;ok&=np.bincount(cc)[cc]>300;U=np.where(ok)[0]
s3=lambda a:np.c_[np.cos(np.radians(a[:,1]))*np.cos(np.radians(a[:,0])),np.cos(np.radians(a[:,1]))*np.sin(np.radians(a[:,0])),np.sin(np.radians(a[:,1]))]*6371
tree=cKDTree(s3(X[U]))
def snap(D):
    d,j=tree.query(s3(D[['lon','lat']].values));return d,U[j]
A=pd.read_csv(f'{C}/airports.csv');T=pd.read_csv(f'{C}/targets.csv')
A['snap'],A['v']=snap(A);T['snap'],T['v']=snap(T)
print('道からいちばん離れた空港と役所 (km)');print(A.nlargest(6,'snap')[['name','snap']].to_string(),T.nlargest(5,'snap')[['name','snap']].to_string())
keep=cnt>1;keep[inv[st[:-1]]]=1;keep[inv[st[1:]-1]]=1;keep[A.v]=1;keep[T.v]=1;new=np.cumsum(keep)-1;n=keep.sum()
def d(a,b):
    a,b=np.radians(a),np.radians(b);return 12742*np.arcsin(np.sqrt(np.sin((b[:,1]-a[:,1])/2)**2+np.cos(a[:,1])*np.cos(b[:,1])*np.sin((b[:,0]-a[:,0])/2)**2))
seg=np.r_[0,d(X[inv[:-1]],X[inv[1:]])];seg[st[:-1]]=0;cum=np.cumsum(seg)
q=np.where(keep[inv])[0];s,e=q[:-1],q[1:];m=way[s]==way[e];s,e=s[m],e[m]
eu,ev,km=new[inv[s]],new[inv[e]],np.maximum(cum[e]-cum[s],1e-6);h=km/np.array(list(KMH.values()))[kind[way[s]]]
def graph(w):
    a,b=np.minimum(eu,ev),np.maximum(eu,ev);o=np.lexsort((w,b,a));o=o[a[o]!=b[o]];k=a[o]*n+b[o];o=o[np.r_[True,k[1:]!=k[:-1]]]
    return csr_matrix((w[o],(a[o],b[o])),(n,n)),dict(k=a[o]*n+b[o],km=km[o])
GH,look=graph(h);GK,_=graph(km);print('節点',n,'辺',len(km))
Av,Tv=new[A.v],new[T.v]
Hh=np.empty((len(A),len(T)));Hk=Hh.copy();S=Hh.copy();paths={}
for i in range(len(A)):
    t,p=dijkstra(GH,False,Av[i],return_predecessors=True,limit=12);Hh[i]=t[Tv]
    S[i]=dijkstra(GK,False,Av[i],limit=600)[Tv]
    for j,b in enumerate(Tv):
        if not np.isfinite(t[b]):Hk[i,j]=np.inf;continue
        c=[b]
        while c[-1]!=Av[i]:c.append(p[c[-1]])
        c=np.array(c);a,b2=np.minimum(c[1:],c[:-1]),np.maximum(c[1:],c[:-1]);Hk[i,j]=look['km'][np.searchsorted(look['k'],a*n+b2)].sum()
        paths[i,j]=c
con=(A.snap.values[:,None]+T.snap.values)*1.3;Hk+=con;S+=con;Hh+=con/15
L=np.array([d(np.tile(a,(len(T),1)),T[['lon','lat']].values) for a in A[['lon','lat']].values])
pref=dict(zip(A.name,'千葉 愛知 大阪 大阪 東京 北海 北海 北海 北海 宮城 新潟 広島 香川 愛媛 高知 福岡 福岡 長崎 熊本 大分 宮崎 鹿児 沖縄 北海 北海 秋田 山形 山口 北海 北海 北海 青森 岩手 秋田 山形 福島 富山 石川 長野 静岡 兵庫 和歌 鳥取 島根 島根 岡山 佐賀 北海 青森 茨城 石川 鳥取 山口 徳島 東京 愛知 兵庫 熊本 北海 北海 東京 東京 東京 東京 東京 島根 長崎 長崎 長崎 鹿児 鹿児 鹿児 鹿児 鹿児 鹿児 鹿児 沖縄 沖縄 沖縄 沖縄 沖縄 沖縄 沖縄 沖縄 広島 大分 鹿児 熊本 香川 秋田 岡山 福岡 北海'.split()))
R=A.drop(columns=['v']);kc=np.where(T.type=='県庁')[0];cc=np.where(T.type=='市')[0];best={}
for i in range(len(A)):
    own=[j for j in kc if T.pref[j].startswith(pref[A.name[i]])][0]
    for lab,j in(('ken',own),('kinken',kc[Hh[i,kc].argmin()]),('city',cc[Hh[i,cc].argmin()])):
        R.loc[i,lab]=T.name[j] if lab=='ken' or np.isfinite(Hh[i,j]) else None
        for c,M in(('km',Hk),('min',Hh*60),('short',S),('line',L)):R.loc[i,f'{lab}_{c}']=round(M[i,j],1) if np.isfinite(M[i,j]) else np.nan
        best[lab,i]=j
R.to_csv(f'{OUT}/airports.csv',index=False)
pos=X[keep];np.savez(f'{C}/paths.npz',**{f'{A.name[i]}':pos[paths[i,best['ken',i]]] for i in range(len(A)) if (i,best['ken',i]) in paths})
# 県庁の側から: いちばん早く着く空港
main=~A.kind.isin(['離島','離島便だけ','旧']).values;r=[]   # 調布は伊豆諸島への便だけなので外す
for j in kc:
    i=np.where(main,Hh[:,j],np.inf).argmin();r.append((T.pref[j],A.name[i],round(Hk[i,j],1),round(Hh[i,j]*60),round(L[i,j],1)))
K=pd.DataFrame(r,columns=['pref','airport','km','min','line']).sort_values('km');K.to_csv(f'{OUT}/prefectures.csv',index=False)
pd.set_option('display.width',250);M=R[~R.kind.isin(['離島','離島便だけ','旧'])]
print(M.sort_values('ken_km')[['name','kind','ken','ken_km','ken_min','ken_short','ken_line','kinken','kinken_km','city','city_km','city_line']].to_string())
print(R[R.kind=='離島'][['name','ken_line','city','city_km']].to_string());print(K.to_string())
print('調布',R[R.kind=='離島便だけ'].iloc[0].to_dict());W=M.pax;print('中央値 県庁',M.ken_km.median(),'いちばん近い県庁',M.kinken_km.median(),'市',M.city_km.median(),'直線',M.ken_line.median(),M.city_line.median(),'旅客で重み',(M.ken_km*W).sum()/W.sum())
