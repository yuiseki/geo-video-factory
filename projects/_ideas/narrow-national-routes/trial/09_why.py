"""なぜ広がらないのかを、狭い所と広い所の比較で確かめる。
比べる条件 (2026-12-24、計算の前に決めた):
  対象は県と政令指定都市が管理する国道だけ (国の管理には狭い所がほぼ無いため)。
  A. 車の数: 交通センサスの区間を、5.5 m 以上に改良済みの割合で 0 %、100 % に分ける。24 時間交通量の長さで重みを付けた中央値を、山地部の中だけで比べる。
     半分以下なら「車が少ない」を理由の候補に残す。
  B. 山: 狭い長さのうち山地部にある割合を、広い長さの割合と比べる。1.5 倍以上なら残す。
  C. 傾き: 同じ路線、同じ県の中で狭い点と広い点を 1 組ずつ選び (1 県 1 路線から最大 12 組)、半径 100 m の円の標高差を比べる。
     組の 6 割以上で狭い方が大きければ残す。
  D. となりの道: 点から 100〜1,000 m に、向きの差が 30 度以内の別の主な道 (OSM の motorway、trunk、primary で、同じ路線番号でも別の線なら数える) がある割合。
     C と同じ組で比べ、狭い方が 5 ポイント以上高ければ残す。
  E. 旧道: センサスの現道旧道区分が 2 (旧道) の区間が、狭い長さの何割か。
使い方: python3 09_why.py sections.csv runs.parquet main.osm.pbf(国道の線を含む) DEM_DIR"""
import sys,os,math,io,time,subprocess,re,urllib.request
import numpy as np,pandas as pd
from PIL import Image
from scipy.spatial import cKDTree
c=pd.read_csv(sys.argv[1]);c=c[(c.desig==2)&(c.km>0)]
c['nar']=c.km*(100-c.k55)/100;c['wide']=c.km-c.nar
def wm(v,w):
    o=np.argsort(v.to_numpy());v=v.to_numpy()[o];w=w.to_numpy()[o].cumsum();return v[np.searchsorted(w,w[-1]/2)]
q=c[c.t24.notna()]
for name,z in (('山地部',q[q.side==5]),('平地部',q[q.side==4]),('全部',q)):
    a=z[z.k55==0];b=z[z.k55==100];print('A',name,'狭い(0 %)',len(a),round(a.km.sum()),'km 中央値',wm(a.t24,a.km),'| 広い(100 %)',len(b),round(b.km.sum()),'km 中央値',wm(b.t24,b.km),'| 狭い長さの 500 台未満',round(100*a[a.t24<500].km.sum()/a.km.sum()),'% 広い',round(100*b[b.t24<500].km.sum()/b.km.sum()),'%')
print('A 交通量の記録の無い区間',round(c[c.t24.isna()].km.sum()),'km')
s=c.groupby('side')[['nar','wide']].sum();print('B',(100*s/s.sum()).round(1).to_string())
print('E 旧道の区分の割合 (1 現道 2 旧道 3 新道)',(100*c.groupby('old')[['nar','wide']].sum()/c[['nar','wide']].sum()).round(1).to_string())
print('E 旧道の中の狭い割合',round(100*c[c.old==2].nar.sum()/c[c.old==2].km.sum(),1),'現道',round(100*c[c.old==1].nar.sum()/c[c.old==1].km.sum(),1))
d=pd.read_parquet(sys.argv[2]).reset_index(drop=True);d['ref1']=d.ref.str.split(';').str[-1]
d=d[(d.pref!='')&(d.ref!='')&d.tunnel.isna()]
wide=d[~d.lt55&(d.mw!=1)&~d.oneway.isin(['yes','-1'])&d.hw.eq('trunk')];nar=d[d.keep]
rng=np.random.RandomState(1224);A=[];B=[]
W={k:g for k,g in wide.groupby(['pref','ref'])}
for k,g in nar.groupby(['pref','ref']):
    if k not in W:continue
    n=min(12,len(g)//4,len(W[k])//4)
    if n:A.append(g.sample(n,random_state=rng));B.append(W[k].sample(n,random_state=rng))
A=pd.concat(A);B=pd.concat(B);print('C D 組',len(A),'路線と県',A.groupby(['pref','ref']).ngroups)
D=sys.argv[4];os.makedirs(D,exist_ok=True);Z=13;cache={}
def tile(x,y):
    if (x,y) in cache:return cache[x,y]
    p=f'{D}/{Z}_{x}_{y}.png'
    if not os.path.exists(p):
        try:b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png',timeout=30).read()
        except urllib.error.HTTPError:b=b''
        open(p,'wb').write(b);time.sleep(.04)
    b=open(p,'rb').read()
    if not b:v=np.full((256,256),np.nan,'f4')
    else:
        a=np.array(Image.open(io.BytesIO(b)).convert('RGB')).astype(int);r=a[...,0]*65536+a[...,1]*256+a[...,2]
        v=np.where(r==8388608,np.nan,np.where(r>8388608,r-16777216,r)*.01).astype('f4')
    if len(cache)>400:cache.clear()
    cache[x,y]=v;return v
def relief(lon,lat):
    n=2**Z*256;fx=(lon+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n;m=40075016.7*math.cos(math.radians(lat))/n;h=[]
    for a in range(16):
        for r in (33,66,100):
            x=int(fx+r/m*math.cos(a*math.pi/8));y=int(fy+r/m*math.sin(a*math.pi/8));h.append(tile(x//256,y//256)[y%256,x%256])
    return np.nanmax(h)-np.nanmin(h)
order=lambda q:[relief(*p) for p in zip(q.lon,q.lat)]
ra=np.array(order(A));rb=np.array(order(B));ok=~np.isnan(ra)&~np.isnan(rb)
print('C 標高差 狭い 中央値',round(np.median(ra[ok]),1),'m 広い',round(np.median(rb[ok]),1),'m 狭い方が大きい組',round(100*(ra[ok]>rb[ok]).mean(),1),'%')
# D
def lines():
    p=subprocess.Popen(['osmium','export','-f','geojsonseq','-x','print_record_separator=false','--geometry-types=linestring','-a','id',sys.argv[3]],stdout=subprocess.PIPE,text=True)
    yield from p.stdout
import json
P=[];H=[]
for l in lines():
    o=json.loads(l);t=o['properties']
    if t.get('highway') not in('motorway','trunk','primary'):continue
    g=o['geometry']['coordinates']
    for a,b in zip(g,g[1:]):
        dx=(b[0]-a[0])*111190*math.cos(math.radians(a[1]));dy=(b[1]-a[1])*111190;L=math.hypot(dx,dy);k=max(1,round(L/50))
        for i in range(k):P.append((a[0]+(b[0]-a[0])*(i+.5)/k,a[1]+(b[1]-a[1])*(i+.5)/k));H.append(math.atan2(dy,dx))
P=np.array(P);H=np.array(H);S=np.array([111190*math.cos(math.radians(35.5)),111190]);T=cKDTree(P*S)
def near(q):
    X=q[['lon','lat']].to_numpy()*S;_,i=T.query(X);h=H[i];r=[]
    for x,hh,js in zip(X,h,T.query_ball_point(X,1000)):
        js=np.array(js,int);v=P[js]*S-x;dist=np.hypot(*v.T);dh=np.abs((H[js]-hh+math.pi/2)%math.pi-math.pi/2)
        # 自分の道のつづら折りを数えないよう、道と直角の向きに 100 m 以上離れた点だけ
        off=np.abs(-math.sin(hh)*v[:,0]+math.cos(hh)*v[:,1]);al=np.abs(math.cos(hh)*v[:,0]+math.sin(hh)*v[:,1])
        r.append(((off>100)&(al<100)&(dh<math.radians(30))).any())
    return np.array(r)
na=near(A);nb=near(B);print('D となりに並ぶ道がある 狭い',round(100*na.mean(),1),'% 広い',round(100*nb.mean(),1),'%')
