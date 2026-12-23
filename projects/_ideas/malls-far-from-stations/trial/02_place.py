"""大きな店の住所を位置にし、OSM の店の形に合わせる。
手順: python3 -I 02_place.py C 20000   (C = tmp/.cache/malls-far-from-stations。先に 01_list.py)、2 番目の引数は店舗面積の下限 (20000)
 C/osm/shops.geojsonseq: osmium tags-filter japan-260831.osm.pbf nwr/shop=mall,department_store,supermarket,doityourself,
   furniture,outlet nwr/building=retail nwr/railway=station,halt,stop nwr/landuse=retail を osmium export -u type_id した物。
 住所は国土地理院の住所検索 (msearch.gsi.go.jp) を 1 秒おきに 1 件ずつ引き、C/geo.json に残す。
出力: out/places.csv (届出 1 件ごと。同じ店をまとめる前)
how: osm = OSM の形に合った / addr = 住所だけ
"""
import json,re,sys,time,math,unicodedata,urllib.parse,urllib.request
from pathlib import Path
import pandas as pd,numpy as np,shapely
from shapely.geometry import shape
from shapely.ops import transform
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out'
D=pd.read_csv(O/'list_raw.csv').sort_values('area',ascending=False);D=D[D.area>=float(sys.argv[2])];G=json.load(open(C/'geo.json')) if (C/'geo.json').exists() else {}
def q(r):
    a=re.sub(r'[(（【].*?[)）】]','',str(r.addr));a=re.split(r'外|ほか|他|、|,|・|及び|の内|の一部|街区内',a.replace('外町','＃町').replace('外野','＃野'))[0].replace('＃','外')
    a=re.sub(r'\s','',a);a=re.sub(r'土地区画整理.*','',a)
    g=str(r.gov)
    if a.startswith(('北海道','東京都','京都府','大阪府')) or re.match(r'.{2,3}県',a): return a
    if g.endswith('市') and not a.startswith(g): return g+a
    if g.endswith(('都','道','府','県')): return g+a
    return a
def ask(s):
    if s in G: return G[s]
    u='https://msearch.gsi.go.jp/address-search/AddressSearch?'+urllib.parse.urlencode({'q':s})
    for i in range(3):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'geo-research/1.0'}),timeout=40));break
        except Exception as e: print('再試行',e);time.sleep(10)
    else: return None
    G[s]=[(x['properties']['title'],*x['geometry']['coordinates']) for x in d[:20]];time.sleep(1);return G[s]
def nz(s): return re.sub(r'[\s\-－ー・()（）]','',unicodedata.normalize('NFKC',str(s))).upper()
DROP='ショッピングセンター|ショッピングモール|ショッピングタウン|ショッピングパーク|ショッピング|ジャスコ|イオンモール|イオンタウン|イオン|店舗|仮称|店|SC|プロジェクト|計画'
def bi(s):
    s=re.sub(DROP,'',nz(s));return {s[i:i+2] for i in range(len(s)-1)} or {s}
L=[]
for l in open(C/'osm/shops.geojsonseq'):
    if 'olygon"' not in l: continue
    f=json.loads(l);p=f['properties']
    if not(p.get('shop') or p.get('building')=='retail' or p.get('landuse')=='retail'): continue
    g=shape(f['geometry']);c=g.centroid;k=math.cos(math.radians(c.y))
    a=g.area*111320*110950*k
    if a<3000 or g.area>.001: continue
    L.append((f['id'],p.get('shop') or ('retail' if p.get('building')=='retail' else 'landuse'),p.get('name') or '',' '.join(str(p.get(x) or '') for x in('name','alt_name','old_name','official_name','name:ja','brand')),a,c.x,c.y,p.get('start_date') or '',g))
S=pd.DataFrame(L,columns='id shop name names m2 x y start g'.split());print('OSM の候補',len(S),S.shop.value_counts().to_dict())
S.drop(columns='g').to_csv(C/'osm/cand.csv',index=False)
rows=[]
for r in D.itertuples():
    s=q(r);h=ask(s)
    if not h:
        s2=re.sub(r'[\d\-番地号の]+$','',s);h=ask(s2) or ask(re.sub(r'(大)?字.*','',s2)) or []
    if len(G)%50==0: json.dump(G,open(C/'geo.json','w'),ensure_ascii=False)
    if not h: rows.append((*r[1:],s,'',np.nan,np.nan,'none','','','',np.nan,np.nan,np.nan));continue
    def common(t):
        n=0
        for a,b in zip(nz(t).replace('大字',''),nz(re.sub(r'^.+?[都道府県]','',s)).replace('大字','')):
            if a!=b: break
            n+=1
        return n
    def score(t): return max(common(t),common(re.sub(r'^.+?[都道府県]','',t)))
    t,x,y=max(h,key=lambda z:score(z[0]))
    lev=2 if re.search(r'(番地|番|号)$',t) else 1 if re.search(r'(丁目|大字|字|町)',t) else 0
    dx=(S.x-x)*111.32*math.cos(math.radians(y));dy=(S.y-y)*110.95;d=np.hypot(dx,dy)
    near=S[d<2.5].copy();near['d']=d[d<2.5]
    if len(near):
        b=bi(r.name);near['nm']=[len(b&bi(n))/max(1,min(len(b),len(bi(n)))) if n.strip() else 0 for n in near.names]
        near['sc']=near.nm*4+np.log(near.m2/8000).clip(-2,1.5)-near.d*(1.6 if lev==2 else .9)+near['shop'].map({'mall':.8,'department_store':.3,'landuse':-1.2,'retail':-.3}).fillna(0)
        z=near.sort_values('sc',ascending=False).iloc[0]
        if z.sc>0.2 and (z.nm>=.25 or z.d<.35):
            rows.append((*r[1:],s,t,x,y,'osm',z.id,z['name'],z['shop'],z.m2,z.x,z.y,z.nm,z.d));continue
    rows.append((*r[1:],s,t,x,y,'addr','','','',np.nan,x,y,np.nan,np.nan))
json.dump(G,open(C/'geo.json','w'),ensure_ascii=False)
P=pd.DataFrame([r+(np.nan,)*(26-len(r)) for r in rows]);P=P.iloc[:,:25]
P.columns=[*D.columns,'q','hit','ax','ay','how','osm','osm_name','osm_shop','osm_m2','x','y','nm','d'][:P.shape[1]]
P.to_csv(O/'places.csv',index=False);print(P.how.value_counts());print(P[P.area>=30000].how.value_counts())
