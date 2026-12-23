"""建つ前の土地 (土地利用細分メッシュ 1997 年度と 1976 年度) と、いまの用途地域を調べる。
手順: python3 06_land.py C YOUTO SENBIKI
 C/l03/<年>-<1 次メッシュ>.zip: 国土数値情報 L03-b の 1997 年度 (97) と 1976 年度 (76)。使用許諾は商用可。座標は日本測地系
 YOUTO、SENBIKI: 都市計画決定 GIS データ (2025 年度) の用途地域と区域区分
決め方: 店の中心の升と周り 8 升 (約 300 m 四方) の、いちばん多い区分。同数なら中心の升。
出力: out/land.csv、out/land.txt"""
import sys,zipfile,io,struct,numpy as np,pandas as pd,geopandas as gpd,pyproj
from pathlib import Path
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out'
M=pd.read_csv(O/'malls.csv');M['idx']=M.index;M=M[(M.how!='rough')&(M.area>=20000)&(M.era=='N')].reset_index(drop=True)
tr=pyproj.Transformer.from_crs(4326,4301,always_xy=True);M['tx'],M['ty']=tr.transform(M.lon.values,M.lat.values)
print('測地系のずれ (度)',(M.tx-M.lon).median(),(M.ty-M.lat).median())
def dbf(b,want):
    n,h,l=struct.unpack('<IHH',b[4:12]);F=[];p=32;o=1
    while b[p]!=13: F.append((b[p:p+11].split(b'\0')[0].decode('ascii','replace'),o,b[p+16]));o+=b[p+16];p+=32
    a=np.frombuffer(b,'S1',n*l,h).reshape(n,l);g=lambda i:np.ascontiguousarray(a[:,F[i][1]:F[i][1]+F[i][2]]).view(f'S{F[i][2]}').ravel()
    k,v=g(0),g(1);m=np.isin(k,np.array(sorted(want),k.dtype));return dict(zip(k[m].astype(str),np.char.strip(v[m]).astype(str)))
NAME97={'1':'田','2':'畑など','5':'森林','6':'荒地','7':'建物','9':'道路と鉄道','A':'その他の用地 (造成地、学校、港など)','B':'川と湖','E':'海浜','F':'海','G':'ゴルフ場'}
NAME76={'1':'田','2':'畑など','3':'畑など','4':'畑など','5':'森林','6':'荒地','7':'建物','8':'建物','9':'道路と鉄道','A':'その他の用地 (造成地、学校、港など)','B':'川と湖','C':'川と湖','D':'海浜','E':'海浜','F':'海'}
def code(ix,iy):
    p,q=iy//800,ix//800;a,b=iy%800,ix%800
    return f'{p:02d}{q-0:02d}{a//100}{b//100}{a%100//10}{b%100//10}{a%10}{b%10}'
for y,NM in((97,NAME97),(76,NAME76)):
    v=[];c0=[];raw=set();CS=[]
    for x,yy in zip(M.tx,M.ty):
        ix=int((x-100)*800);iy=int(yy*1200);CS.append([code(ix+dx,iy+dy) for dy in(-1,0,1) for dx in(-1,0,1)])
    want={k for cs in CS for k in cs};T={}
    for m in sorted({k[:4] for k in want}):
        try: z=zipfile.ZipFile(C/f'l03/{y}-{m}.zip')
        except Exception as e: print('無い',y,m);continue
        T.update(dbf(z.read([n for n in z.namelist() if n.endswith('.dbf')][0]),[k.encode() for k in want if k[:4]==m]))
    for ks in CS:
        cs=[T.get(k,'?') for k in ks];raw|=set(cs)
        cc=[NM.get(q,'?'+q) for q in cs];s=pd.Series(cc).value_counts();top=s[s==s.max()].index
        v.append(cc[4] if cc[4] in top else top[0]);c0.append(cc[4])
    M[f'l{y}']=v;M[f'c{y}']=c0;print(y,sorted(raw))
P=gpd.GeoDataFrame(M[['idx']],geometry=gpd.points_from_xy(M.lon,M.lat),crs=4326)
for col,f,c in(('zone',sys.argv[2],'YoutoName'),('senbiki',sys.argv[3],'AreaType')):
    g=gpd.read_parquet(f,columns=[c,'geometry']);g=g.set_crs(4326,allow_override=True) if g.crs is None else g.to_crs(4326)
    j=gpd.sjoin(P,g[g.intersects(__import__('shapely').box(*P.total_bounds))] if len(g)<1 else g,how='left',predicate='intersects');j=j[~j.index.duplicated()];M[col]=j[c].values;print(col,g[c].value_counts().head(20).to_dict())
M.drop(columns=['tx','ty']).to_csv(O/'land.csv',index=False)
out=open(O/'land.txt','w')
def P_(*a): print(*a);print(*a,file=out)
def tab(t,s): 
    n=s.notna().sum();P_(f'{t} ({len(s)} 店):',', '.join(f'{k} {v} ({100*v/len(s):.0f} %)' for k,v in s.fillna('データ無し').value_counts().items()))
B=M[M.area>=30000]
for t,g in(('3 万以上',B),('  地方',B[~B.metro]),('  大都市',B[B.metro]),('  駅から 1 km 超',B[B.d_station>1000]),('  駅から 300 m 以内',B[B.d_station<=300]),('2 万以上',M)):
    tab(t+' 1997 年度',g.l97);tab(t+' 1976 年度',g.l76)
Z=B.zone.str.replace('１','1').str.replace('２','2')
tab('用途地域 (2025 年度) 2007 年度までの届出',Z[B.first_fy<=2007]);tab('用途地域 2008 年度から',Z[B.first_fy>=2008]);tab('用途地域なし・調整区域の別',B.senbiki[B.zone.isna()])
