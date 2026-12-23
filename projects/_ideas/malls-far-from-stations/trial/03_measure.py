"""同じ店をまとめ、駅、高速道路の出口、市町村の境、太い道までの距離を測る。比べる場所 (無作為) も同じように測る。
手順: python3 -I 03_measure.py C N02 N06 MUNI MESH  (先に 01、02)
 N02: 国土数値情報 鉄道 N02-25 の Station.geojson (2025-12-31 時点、CC BY 4.0) / N06: 高速道路時系列 N06-25 の Joint.geojson
 MUNI: 市区町村の境 (municipalities.parquet) / MESH: 2020 年国勢調査 500 m メッシュの人口
 C/osm/roads.geojsonseq: OSM の motorway、trunk、primary
 位置の直し: fixes.csv (OSM の id、住所、addr = 住所の点を使う)
出力: out/malls.csv (1 店 1 行)、out/controls.csv (比べる場所)
"""
import json,sys,math,re,time,urllib.parse,urllib.request
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,shapely
from shapely.geometry import shape,Point
C=Path(sys.argv[1]);N02,N06,MUNI,MESH=sys.argv[2:6];O=Path(__file__).resolve().parent/'out'
P=pd.read_csv(O/'places.csv');F=pd.read_csv(O.parent/'fixes.csv')
G=json.load(open(C/'geo.json'))
def ask(s):
    if s not in G:
        u='https://msearch.gsi.go.jp/address-search/AddressSearch?'+urllib.parse.urlencode({'q':s});time.sleep(1)
        G[s]=[(x['properties']['title'],*x['geometry']['coordinates']) for x in json.load(urllib.request.urlopen(u,timeout=40))[:20]];json.dump(G,open(C/'geo.json','w'),ensure_ascii=False)
    return G[s][0]
used=set()
for f in F.itertuples():
    m=P[(P.kind==f.kind)&(P.fy==f.fy)&P['name'].str.startswith(F.at[f.Index,'name'])]
    if len(m)!=1: print('直しが合わない',F.at[f.Index,'name'],len(m))
    for i in m.index:
        u=f.use
        if u=='addr': P.loc[i,['how','osm','osm_name','osm_shop']]=['addr','','',''];P.loc[i,['x','y']]=P.loc[i,['ax','ay']].values
        elif re.fullmatch(r'a\d+',u): P.loc[i,['how','osm']]=['osm',u]
        else: t=ask(u);print(u,'→',t[0]);P.loc[i,['how','osm']]=['addr',''];P.loc[i,['x','y']]=[t[1],t[2]];P.loc[i,'hit']=t[0]
SH={}
want=set(P.osm.dropna())
for l in open(C/'osm/shops.geojsonseq'):
    if 'olygon"' not in l: continue
    k=l.find('"id":"');i=l[k+6:l.find('"',k+6)]
    if i in want: f=json.loads(l);SH[i]=(shape(f['geometry']),f['properties'].get('name',''),f['properties'].get('start_date',''))
bad=(P.how=='addr')&~P.hit.fillna('').str.contains('番|丁目|町.|村.|字|市.+[^区]$')
P.loc[bad&~P.hit.fillna('').str.contains('番|丁目'),'how']='rough'
P.loc[P.how=='none','how']='rough'
P['g']=[SH[r.osm][0] if r.how=='osm' and r.osm in SH else (Point(r.x,r.y) if r.x==r.x else None) for r in P.itertuples()]
P.loc[P.how=='osm','osm_name']=[SH[o][1] if o in SH else '' for o in P[P.how=='osm'].osm]
P=gpd.GeoDataFrame(P,geometry='g',crs=4326)
P['lon']=P.g.apply(lambda g:g.centroid.x if g else np.nan);P['lat']=P.g.apply(lambda g:g.centroid.y if g else np.nan)
# 同じ店をまとめる: 同じ OSM の形か、中心が 250 m 以内 (どちらも OSM の形があって id が違えば別の店)
P=P.sort_values('area',ascending=False).reset_index(drop=True);keep=[];first={}
for r in P.itertuples():
    hit=None
    for k in keep:
        q=P.loc[k]
        if r.how=='rough' or q.how=='rough': continue
        dd=math.hypot((r.lon-q.lon)*111.32*math.cos(math.radians(q.lat)),(r.lat-q.lat)*110.95)
        if (r.how=='osm' and q.how=='osm' and r.osm==q.osm) or (dd<.25 and not(r.how=='osm' and q.how=='osm')): hit=k;break
    if hit is None: keep.append(r.Index);first[r.Index]=[r]
    else: first[hit].append(r)
M=P.loc[keep].copy()
M['kinds']=[''.join(sorted({x.kind for x in first[i]})) for i in M.index]
M['n']=[len(first[i]) for i in M.index]
M['first_new']=[min([str(x.opens)[:10] for x in first[i] if x.kind=='N'] or ['']) for i in M.index]
M['first_fy']=[min([x.fy for x in first[i] if x.kind=='N'] or [0]) for i in M.index]
# K が先にあり N も有る店は「前からある」と数える
M['era']=np.where(M.kinds.str.contains('K'),'K','N')
M['new_area']=[max([x.area for x in first[i] if x.kind=='N'] or [0]) for i in M.index]
DEP='大丸|三越|伊勢丹|[高髙]島屋|松坂屋|そごう|西武百貨|西武池袋|百貨店|岩田屋|天満屋|福屋|井筒屋|鶴屋|山形屋|浜屋|さいか屋|近鉄|京王|小田急|東急東横|東武会館|阪急ビル|阪神ビル|名鉄|めいてつ|丸栄|うすい|トキハ|フォーラス|丸井今井|藤崎|伊予鉄|佐世保玉屋'
M['depart']=(M['name'].fillna('')+M.osm_name.fillna('')).str.contains(DEP)|(M.osm_shop=='department_store')|M.core1.fillna('').str.fullmatch('大和|山形屋|そごう')
# 駅
S=gpd.read_file(N02);TRAM_OK='大阪市高速電気軌道|近畿日本鉄道|京阪電気鉄道|北大阪急行電鉄|名古屋鉄道'
S['tram']=(S.N02_001=='21')&~S.N02_004.str.contains(TRAM_OK);S=S[~S.N02_001.isin(['13','17'])]
IC=gpd.read_file(N06);IC=IC[(IC.N06_014.astype(int)==9999)&~IC.N06_018.fillna('').str.contains('JCT|ＪＣＴ|PA$|SA$|ＰＡ$|ＳＡ$')]
print('出口',len(IC),IC.columns.tolist())
mu=gpd.read_parquet(MUNI).to_crs(4326);mu['muni']=mu.city.fillna('').where(mu.city.notna()|mu.ward.isna(),'');mu['muni']=np.where(mu.city.isna()|(mu.city==''),mu.name,mu.city)
ku=mu.pref.eq('東京都')&mu['name'].str.endswith('区');whole=mu.ward.isna()|(mu.ward=='')|ku
mu=mu[whole].reset_index(drop=True);mu['geometry']=mu.geometry.simplify(.00005);print('市区町村',len(mu))
roads=[]
for l in open(C/'osm/roads.geojsonseq'):
    f=json.loads(l)
    if f['properties'].get('highway') in('trunk','primary') : roads.append(shape(f['geometry']))
R=gpd.GeoSeries(roads,crs=4326);print('道',len(R))
UTM={}
def utm(lon): return 32600+max(52,int((lon+180)//6)+1)  # 八重山と宮古は那覇と同じ帯で測る
layers={}
def layer(z):
    if z not in layers:
        lo=(z-32600-1)*6-180
        cut=lambda g:g[(g.bounds.minx<lo+7)&(g.bounds.maxx>lo-1)]
        s=S.set_geometry(S.geometry);a=cut(s[~s.tram]).to_crs(z);b=cut(s).to_crs(z)
        layers[z]=(a.reset_index(drop=True),b.reset_index(drop=True),cut(IC).to_crs(z).reset_index(drop=True),cut(R).to_crs(z).reset_index(drop=True),mu[(mu.bounds.minx<lo+7)&(mu.bounds.maxx>lo-1)].to_crs(z).reset_index(drop=True))
    return layers[z]
def near(sidx,g): 
    i,d=sidx.nearest(g,return_distance=True,return_all=False);return int(i[1][0]) if i.ndim==2 else int(i[0]),float(d[0])
def border(mb,h):
    """自分のいる市区町村のほかで、いちばん近い市区町村までの距離 (海岸は境に入れない)"""
    own=mb.sindex.query(h,predicate='intersects');own=set(own.tolist())
    for w in(3000,15000,60000):
        c=[k for k in mb.sindex.query(h.buffer(w)) if k not in own]
        if c:
            v=mb.geometry.iloc[c].distance(h).min()
            if v<=w: return float(v),(mb.muni[min(own)] if own else ''),(mb.pref[min(own)] if own else '')
    return float('nan'),(mb.muni[min(own)] if own else ''),(mb.pref[min(own)] if own else '')
COL='station line d_station d_station_tram c_station c_ic c_road c_border muni_now pref_now'.split()
def measure(geoms):
    """d_ は店の形の端から、c_ は中心の点から"""
    out=[]
    for g in geoms:
        if g is None or g.is_empty: out.append([None]*len(COL));continue
        z=utm(g.centroid.x);a,b,ic,ro,mb=layer(z);h=gpd.GeoSeries([g],crs=4326).to_crs(z).iloc[0];p=h.centroid
        i,ds=near(a.sindex,h);_,dt=near(b.sindex,h);_,cs=near(a.sindex,p);_,di=near(ic.sindex,p);_,dr=near(ro.sindex,p);bd,mn,pf=border(mb,p)
        out.append([a.N02_005[i],a.N02_003[i],round(ds),round(dt),round(cs),round(di),round(dr),bd,mn,pf])
    return pd.DataFrame(out,columns=COL)
M=M.reset_index(drop=True);D=measure(M.g);M=pd.concat([M.drop(columns=['g','q','ax','ay','x','y','withdrawn']),D],axis=1)
MET='東京都|神奈川県|埼玉県|千葉県|愛知県|岐阜県|三重県|大阪府|京都府|兵庫県|奈良県';M['metro']=M.pref_now.fillna('').str.contains(MET)
M.to_csv(O/'malls.csv',index=False);print(len(M),'店');print(M[M.area>=30000].groupby(['era','how']).size())
# 比べる場所
H=pd.read_parquet(MESH);k='KEY_CODE';H=H[[k,'T001141001']].copy();H['p']=pd.to_numeric(H.T001141001,errors='coerce');H=H[H.p>0]
c=H[k].astype(str);la=c.str[:2].astype(int)/1.5+c.str[4].astype(int)/12+c.str[6].astype(int)/120;lo=c.str[2:4].astype(int)+100+c.str[5].astype(int)/8+c.str[7].astype(int)/80
q=c.str[8].astype(int);la=la+np.where(q>2,1/240,0);lo=lo+np.where(q%2==0,1/160,0);H['la']=la;H['lo']=lo
HJ=gpd.sjoin(gpd.GeoDataFrame(H,geometry=gpd.points_from_xy(lo+1/320,la+1/480),crs=4326),mu[['pref','geometry']],how='inner')
rng=np.random.default_rng(20261224);rows=[]
for r in M[(M.area>=30000)&M.pref_now.notna()&(M.how!='rough')].itertuples():
    h=HJ[HJ.pref==r.pref_now]
    for mode,w in(('pop',h.p/h.p.sum()),('cell',None)):
        for t in rng.choice(len(h),20,p=w): rows.append((r.Index,mode,h.lo.iloc[t]+rng.random()/160,h.la.iloc[t]+rng.random()/240))
K=pd.DataFrame(rows,columns='mall mode lon lat'.split());K=pd.concat([K,measure([Point(x,y) for x,y in zip(K.lon,K.lat)])],axis=1);K.drop(columns=['station','line','d_station_tram']).to_csv(O/'controls.csv',index=False);print(len(K),'比べる場所')
