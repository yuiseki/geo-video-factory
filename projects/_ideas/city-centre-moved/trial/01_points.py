"""地価公示 1983〜2026 年を 1 つの表にまとめ、いまの市の範囲と駅を付ける。
再現 (リポジトリの根で): CACHE=tmp/.cache/city-centre-moved に次を置いて実行する。
  zip/      国土数値情報 地価公示 L01-83〜L01-06 の都道府県別と L01-07〜L01-18 の全国の zip
  cities_poly.parquet  いまの市の境界 (jp-admin-2026-09) に 2025 年国勢調査の人口 pop25 を足したもの
  s12.parquet          駅別乗降客数 S12-25 の線の中点
引数: 1 つ目 CACHE、2 つ目 2019〜2026 年の地価公示の parquet のフォルダ
出力: CACHE/raw_points.parquet (市ごと、年ごとの地点。uid は前年度の番号でつないだ同じ地点の印)
"""
import math,sys,glob,zipfile,io,struct,re,csv
from pathlib import Path
import pandas as pd,geopandas as gpd
C=Path(sys.argv[1]);P=Path(sys.argv[2]);H=Path(__file__).parent
def dbf(b):
    n,hl,rl=struct.unpack('<IHH',b[4:12]);f=[];p=32
    while b[p]!=0x0D: f.append((b[p:p+11].split(b'\0')[0].decode(),b[p+16]));p+=32
    o=[]
    for i in range(n):
        r=b[hl+i*rl:hl+(i+1)*rl];q=1;v=[]
        for _,w in f: v.append(r[q:q+w].decode('cp932','replace').strip(' \0'));q+=w
        o.append(v)
    return pd.DataFrame(o,columns=[a for a,_ in f])
def shp(b):
    o=[];p=100
    while p<len(b): o.append(struct.unpack('<dd',b[p+12:p+28]));p+=8+2*struct.unpack('>i',b[p+4:p+8])[0]
    return o
out=[]
for z in sorted((C/'zip').glob('*.zip')):
    y=int(z.name[4:6]);Y=1900+y if y>=83 else 2000+y
    Z=zipfile.ZipFile(z);n=[x for x in Z.namelist() if x.lower().endswith('.dbf')]
    n=[x for x in n if 'utf' not in x.lower()] or n
    for d in n:
        a=dbf(Z.read(d));xy=shp(Z.read(d[:-4]+'.shp'));assert len(a)==len(xy),z
        price='L01_006';addr='L01_023' if Y>=2018 else 'L01_019'
        out.append(pd.DataFrame(dict(year=Y,k1=a.L01_001,k2=a.L01_002,p1=a.L01_003,p2=a.L01_004,price=pd.to_numeric(a[price]),addr=a[addr],lon=[q[0] for q in xy],lat=[q[1] for q in xy])))
for y in range(2019,2027):
    d=pd.read_parquet(P/f'{y}.parquet')
    # 用途の番号と連番。2024 年からは市区町村コードが先頭に入り、列が 1 つずれる
    k=(d.L01_002,d.L01_003,d.L01_005,d.L01_006) if y>=2024 else (d.L01_001,d.L01_002,d.L01_003,d.L01_004)
    out.append(pd.DataFrame(dict(year=y,k1=k[0],k2=k[1],p1=k[2],p2=k[3],price=d.price_yen,addr=d.address,lon=d.lon,lat=d.lat)))
D=pd.concat(out,ignore_index=True);D=D[D.price.notna()&(D.price>0)]
print(D.groupby('year').agg(n=('price','size'),mx=('price','max')).to_string())
for y in(1983,1984,2006,2007,2013,2014,2018,2019,2021,2022,2023,2024,2026): print(D[D.year==y].head(2).to_string(header=False))
g=gpd.read_parquet(C/'cities_poly.parquet')[['name','pop25','cap','geometry']].to_crs(6668)
G=gpd.GeoDataFrame(D,geometry=gpd.points_from_xy(D.lon,D.lat),crs=6668)
J=gpd.sjoin(G,g,predicate='within').drop(columns=['index_right','geometry'])
# 同じ地点をつなぐ: 同じ市の中で、前年の番号が一致し、400 m 以内で、値段の動きが 3 倍以内のもの
# (市区町村コードは合併と政令市への移行で変わるので使わない。位置は年の版で数十 m ずれることがある)
J=J.reset_index(drop=True);J['uid']=-1;nid=0
for city,q in J.groupby('name'):
    prev={}
    for y in range(1983,2027):
        cur={};used=set()
        for i,r in q[q.year==y].iterrows():
            u=-1
            c=[(math.hypot((r.lat-b[1])*111.2,(r.lon-b[0])*91),b[3]) for b in prev.get((r.p1,r.p2),[]) if abs(math.log(r.price/b[2]))<1.1 and b[3] not in used]
            c=[x for x in c if x[0]<.4]
            if c: u=min(c)[1];used.add(u)
            else: u=nid;nid+=1
            J.at[i,'uid']=u;cur.setdefault((r.k1,r.k2),[]).append((r.lon,r.lat,r.price,u))
        prev=cur
J.to_parquet(C/'raw_points.parquet')
for y in range(1984,2027):
    a=set(J[J.year==y-1].uid);b=J[J.year==y].uid;print(y,len(b),'前年から続く',round(b.isin(a).mean(),3),end=' / ')
print();print(len(D),len(J))
