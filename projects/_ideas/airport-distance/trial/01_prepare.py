"""空港、都道府県庁、人口 10 万人以上の市役所のまわりを切り出す枠を作り、定期便のある空港を旅客数で確かめる。
使い方: python3 01_prepare.py CACHE ADMIN_DIR
  CACHE: 作業の置き場。mlit/002018023.xlsx (空港管理状況調書、令和 7 年分の暦年・年度別) を先に置く
  ADMIN_DIR: jp-admin-2026-09 の data (代表点は役所の位置)
空港の位置は 00_airports.csv。旅客ターミナルの建物を OpenStreetMap (2026-08-31) で探した点で、滑走路の中心ではない。
kind が 旧 の行は移る前の空港で、位置は国土地理院の昔の空中写真で見た滑走路の中ほど、surface の列は移った年。
続けて、CACHE の中で次を動かす (JAPAN は japan-260831.osm.pbf)
  osmium tags-filter JAPAN w/highway=motorway,trunk,primary,secondary,tertiary,motorway_link,trunk_link,primary_link,secondary_link,tertiary_link -o osm/main.osm.pbf
  osmium extract -p boxes.geojson -s complete_ways JAPAN -o osm/box0.osm.pbf
  osmium tags-filter osm/box0.osm.pbf w/highway=unclassified,residential,living_street,service,road -o osm/box.osm.pbf
その後 02_measure.py、05_people.py、03_map.py の順 (04_world.py は独立)"""
import sys,re,json,openpyxl,warnings,math
import pandas as pd
warnings.filterwarnings('ignore')
C,AD=sys.argv[1:]
A=pd.read_csv(__file__.replace('01_prepare.py','00_airports.csv'))
cur=None;pax={}
for r in openpyxl.load_workbook(f'{C}/mlit/002018023.xlsx',data_only=True).worksheets[1].iter_rows(values_only=True):
    v=[x for x in r if x is not None]
    if v and str(v[0]).startswith('空港名'):cur=re.sub(r'\s|（.*','',str(v[1])) if 'へ' not in str(v[1]) else None
    elif cur and v and str(v[0]).strip()=='7' and len(v)>11 and cur not in pax:pax[cur]=(v[3],v[10],v[11])   # 最初に出る 7 が年度
A['pax']=[pax[k][2] if k in pax else None for k in A.key];A['dom']=[pax[k][1] if k in pax else None for k in A.key]
rest={k:v[2] for k,v in pax.items() if k not in set(A.key) and '計' not in k and 0<=v[2]<1e6}
print('空港',A.key.notna().sum(),'国内線の旅客が 1 万人未満',A[A.dom<10000].name.tolist());print('外した空港と令和 7 年度の旅客数',rest)
P=pd.read_parquet(f'{AD}/prefectures.parquet',columns=['pref','rep_lon','rep_lat','population'])
M=pd.read_parquet(f'{AD}/municipalities.parquet',columns=['pref','city','ward','name','rep_lon','rep_lat','population'])
M=M[(M.population>=100000)&(M.ward.isna()|(M.ward==''))]
T=pd.concat([P.assign(name=P.pref+'庁',type='県庁'),M.assign(type='市')])[['type','pref','name','rep_lon','rep_lat','population']].rename(columns=dict(rep_lon='lon',rep_lat='lat'))
print('県庁',len(P),'市と特別区',len(M),M[M.name.str.endswith('区')].name.tolist())
def box(x,y,k):
    a,b=k/111.3/math.cos(math.radians(y)),k/111;return [[[x-a,y-b],[x+a,y-b],[x+a,y+b],[x-a,y+b],[x-a,y-b]]]
import shapely
U=shapely.union_all([shapely.Polygon(box(x,y,k)[0]) for D,k in((A,4),(T,1.5)) for x,y in zip(D.lon,D.lat)])
json.dump(dict(type='Feature',properties={},geometry=shapely.geometry.mapping(U)),open(f'{C}/boxes.geojson','w'))
A.to_csv(f'{C}/airports.csv',index=False);T.to_csv(f'{C}/targets.csv',index=False)
