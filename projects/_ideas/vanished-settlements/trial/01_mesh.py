"""国勢調査の 1 km マスで、1995 年に人がいて 2020 年は 0 人のマスを数える。決まりは 00_rules.md。

再現の手順 (リポジトリの一番上で実行する):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/vanished-settlements/trial/01_mesh.py P1995 PAST P2020 ADMIN G04D A22 OUT
  P1995  e-Stat 1995 年 1 km (T000751) の zip の置き場 (取り方は densest-square-kilometre/trial/02_download_past.py)
  PAST   2000、2005、2010、2015 年の 1 km の zip。年ごとのフォルダ (取り方は largest-empty-circle の 06_download_past.py)
  P2020  2020 年 250 m (T001102、JGD2000) の parquet
  ADMIN  市区町村の境 (jp-admin の municipalities.parquet)
  G04D   国土数値情報 G04-d の 250 m 標高 (列 k, e)
  A22    国土数値情報 A22-2016 豪雪地帯の zip の置き場
  OUT    計算の置き場。mesh1km.parquet を書く
"""
import sys,glob,io,csv,zipfile,re,json,numpy as np,pandas as pd,geopandas as gpd,shapely
from scipy import ndimage
P95,PAST,P20,ADM,G04,A22,OUT=sys.argv[1:8]
R0,C0=2400,0;H,W=3200,2600   # 1 km の行 (緯度 20 度から) と列 (経度 122 度から)。北緯 20〜46.7 度
def rc(k):  # 1 km の行と列。緯度 = r/120、経度 = 100 + c/80
    k=np.asarray(k).astype(np.int64);a=k//10**4;b=k//100%100;c=k%100
    return (a//100)*80+(b//10)*10+c//10,(a%100)*80+(b%10)*10+c%10
def read(pat):
    d={}
    for f in sorted(glob.glob(pat)):
        z=zipfile.ZipFile(f);rows=csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding='cp932'));h=next(rows)
        v=next(i for i,c in enumerate(h) if re.fullmatch(r'T\d+001',c))
        for r in rows:
            if r[0].isdigit() and r[v].strip().isdigit():
                q=(f if '2015' in f else 0,int(r[0]));d[q]=int(r[v])  # 2015 年は県ごとの表なので、県境のマスを足す
    s=pd.Series({}, dtype=int) if not d else pd.DataFrame([(k[1],v) for k,v in d.items()],columns=['k','p']).groupby('k').p.sum()
    return s
def grid(s):
    g=np.zeros((H,W),np.int32);r,c=rc(s.index.values);g[r-R0,c-22*80]=s.values;return g
G={'1995':grid(read(P95+'/*.zip'))}
for y in('2000','2005','2010','2015'):G[y]=grid(read(f'{PAST}/{y}/*.zip'))
d=pd.read_parquet(P20);kc=[c for c in d.columns if 'KEY' in c.upper()][0];pc=[c for c in d.columns if re.fullmatch(r'T\d+001',c)][0]
d=pd.DataFrame({'k':d[kc].astype(str),'p':pd.to_numeric(d[pc],errors='coerce').fillna(0).astype(int)});d=d[d.k.str.fullmatch(r'\d{10}')]
r,c=rc(d.k.str[:8].astype(int));a=d.k.str[8].astype(int).values-1;b=d.k.str[9].astype(int).values-1
fr=(r-R0)*4+(a//2)*2+b//2;fc=(c-22*80)*4+(a%2)*2+b%2
F=np.zeros((H*4,W*4),np.int32);np.add.at(F,(fr,fc),d.p.values)
agg=lambda f:f.reshape(H,4,W,4).sum((1,3))
G['2020']=agg(F)
for y,g in G.items():print(y,'人口',g.sum(),'人のいるマス',(g>0).sum(),'10 人以上',(g>=10).sum())
print('== 座標のずれの確かめ。2020 年を 250 m ずつずらし、1995 年との差 (人口の絶対差の合計) を見る')
for dr in range(-2,3):print('  北へ',dr*0.23,'km:',[int(np.abs(agg(np.roll(F,(dr,dc),(0,1)))-G['1995']).sum()/1e4) for dc in range(-2,3)],'万人 (東へ -2..2)')
def gone(old,new,t):
    near=ndimage.maximum_filter(new,3);return (old>=t)&(near==0),(old>=1)&(new==0)
o,n=G['1995'],G['2020']
for t in(1,10,30,50,100):
    s,w=gone(o,n,t);q,_=gone(n,o,t);print(f'{t} 人以上: 狭い数え方 {s.sum()} マス、その人口 {o[s].sum()} / 逆向き {q.sum()} マス、{n[q].sum()} 人')
print('広い数え方',((o>0)&(n==0)).sum(),'逆向き',((n>0)&(o==0)).sum(),' 10人以上で、そのマスだけ 0',((o>=10)&(n==0)).sum())
bad=agg(np.roll(F,(2,-1),(0,1)));bs,bw=gone(o,bad,10);print('もし測地系を直さず約 0.45 km ずれたまま比べたら: 狭い',bs.sum(),' 広い',((o>0)&(bad==0)).sum(),' 10人以上でそのマスだけ 0',((o>=10)&(bad==0)).sum())
ok=(o>=10);r,c=np.nonzero(ok|((o>0)&(n==0)));X=pd.DataFrame({'r':r,'c':c,**{'p'+y:g[r,c] for y,g in G.items()},**{'n'+y:ndimage.maximum_filter(g,3)[r,c] for y,g in G.items()}})
X['lat']=(X.r+R0+.5)/120;X['lon']=122+(X.c+.5)/80
# 標高 (陸の 250 m マスの平均)、海までの距離、島の大きさ
e=pd.read_parquet(G04,columns=['k','e']);k=e.k.values.astype(np.int64);r,c=rc(k//100);a=k%100//10-1;b=k%10-1
fr=(r-R0)*4+(a//2)*2+b//2;fc=(c-22*80)*4+(a%2)*2+b%2;m=(fr>=0)&(fr<H*4)&(fc>=0)&(fc<W*4)
del F,bad
fr=fr[m];fc=fc[m];ee=e.e.values[m].astype(np.float32);del e,k,r,c,a,b,m
i1=(fr//4)*W+fc//4;Em=(np.bincount(i1,ee,H*W)/np.maximum(np.bincount(i1,minlength=H*W),1)).reshape(H,W);X['elev']=Em[X.r,X.c];del i1,Em
land=np.zeros((H*2,W*2),bool);land[fr//2,fc//2]=True;del fr,fc,ee   # ここから先は 500 m の粗さ
sea,_=ndimage.label(~land);sz=np.bincount(sea.ravel());sz[0]=0;S=sea==sz.argmax();del sea
lab,_=ndimage.label(land,np.ones((3,3)));sz=np.bincount(lab.ravel())*0.21;sz[0]=0
isl=sz[lab].reshape(H,2,W,2).max((1,3));X['island_km2']=isl[X.r,X.c];del lab,isl
D=ndimage.distance_transform_edt(~S,sampling=(.462,.568));X['sea_km']=D[X.r*2+1,X.c*2+1];del D,S,land
A=gpd.read_parquet(ADM);print(list(A.columns));pt=gpd.GeoDataFrame(X[[]],geometry=gpd.points_from_xy(X.lon,X.lat),crs=4326)
A=A.to_crs(4326);j=gpd.sjoin(pt,A,predicate='within',how='left');j=j[~j.index.duplicated()]
miss=j.index[j.index_right.isna()];A['geometry']=A.geometry.simplify(.002)   # 中心が海に出たマスは、0.1 度以内のいちばん近い市区町村
print('中心が海のマス',len(miss),flush=True);q=gpd.sjoin_nearest(pt.loc[miss],A,max_distance=.1,how='left');q=q[~q.index.duplicated()];j.loc[miss]=q.reindex(miss)[j.columns]
for col in A.columns:
    if col!='geometry' and col.lower() not in('lat','lon'):X['m_'+col]=j[col]
X['snow']=0
for f in sorted(glob.glob(A22+'/*.zip')):
    z=zipfile.ZipFile(f);g=[x for x in z.namelist() if x.endswith('.geojson')][0];q=gpd.read_file(io.BytesIO(z.read(g)));cc=[x for x in q.columns if x.endswith('009')][0]
    q=q[[cc,'geometry']].copy();q.geometry=shapely.make_valid(q.geometry.values);q=q.set_crs(4326,allow_override=True)
    h=gpd.sjoin(pt.iloc[np.where(X.lat.between(q.total_bounds[1],q.total_bounds[3])&X.lon.between(q.total_bounds[0],q.total_bounds[2]))[0]],q,predicate='within')
    v=pd.to_numeric(h[cc]).groupby(h.index).max();X.loc[v.index,'snow']=np.maximum(X.loc[v.index,'snow'],v)
# 街: 1 km2 に 4,000 人以上のマスのまとまり (人口 5 万人以上)
cl,_=ndimage.label(n>=4000,np.ones((3,3)));cp=np.bincount(cl.ravel(),n.ravel());cp[0]=0;city=cp[cl]>=50000
print('街のまとまり',(cp>=50000).sum());cD=ndimage.distance_transform_edt(~city,sampling=(.924,1.13));X['city_km']=cD[X.r,X.c]
r,c=np.nonzero(city);np.savez(OUT+'/city.npz',lat=(r+R0+.5)/120,lon=122+(c+.5)/80)
X.to_parquet(OUT+'/mesh1km.parquet');print(X.describe().T.to_string());print('== done ==')
