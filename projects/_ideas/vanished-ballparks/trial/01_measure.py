"""本拠地の球場の、街の中心と駅からの距離を測る。

再現の手順:
1. research/ballparks.csv に、球場の位置と根拠、前の使い道を置く (空中写真と OSM から決めた)。
2. osmium tags-filter で、日本の OSM 抽出 (2026-08-31) から n/railway=station,halt w/railway=rail,subway,light_rail,tram
   w/leisure=stadium,pitch を抜き、osmium export で tmp/.cache/vanished-ballparks/osm/rail.geojsonseq にする。
3. リポジトリの根で python3 projects/_ideas/vanished-ballparks/trial/01_measure.py
   (実データを読むので、メモリと CPU に上限を掛ける)
出力: research/distances.csv (球場ごと)、research/by-year.csv (年ごと、球団 1 つを 1 と数えた平均)
球団と本拠地の年は、有馬、井上、中野 (2014) の表 1 と、NPB の 12 球団本拠地球場の一覧による。
"""
import csv, json, math, statistics as S
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]; H=Path(__file__).resolve().parents[1]
CORE={'東京':(35.68124,139.76712),'大阪':(34.70249,135.49595),'名古屋':(35.17091,136.88154),'福岡':(33.59130,130.39900),
      '広島':(34.39517,132.45724),'仙台':(38.26013,140.88243),'札幌':(43.06100,141.35640)}  # 東京駅 大阪駅 名古屋駅 天神 紙屋町 仙台駅 大通
ALT={'東京':(35.68960,139.70060),'大阪':(34.66640,135.50130),'名古屋':(35.17000,136.90850),'福岡':(33.58970,130.42070),
     '広島':(34.39770,132.47540),'仙台':(38.26013,140.88243),'札幌':(43.06870,141.35080)}  # 新宿駅 難波駅 栄 博多駅 広島駅 仙台駅 札幌駅
E=2026
HOME={'巨人':[('後楽園球場',1952,1987),('東京ドーム',1988,E)],'ヤクルト':[('後楽園球場',1952,1963),('神宮球場',1964,E)],
'日本ハム':[('後楽園球場',1952,1953),('駒澤球場',1954,1961),('神宮球場',1962,1963),('後楽園球場',1964,1987),('東京ドーム',1988,2003),('札幌ドーム',2004,2022),('エスコンフィールド',2023,E)],
'ロッテ':[('後楽園球場',1952,1961),('東京スタジアム',1962,1972),('宮城球場',1974,1977),('川崎球場',1978,1991),('千葉マリンスタジアム',1992,E)],
'大映':[('後楽園球場',1952,1957)],'高橋':[('川崎球場',1954,1956)],
'DeNA':[('大阪球場',1953,1954),('川崎球場',1955,1977),('横浜スタジアム',1978,E)],
'中日':[('ナゴヤ球場',1952,1996),('ナゴヤドーム',1997,E)],'阪神':[('甲子園球場',1952,E)],
'オリックス':[('西宮球場',1952,1990),('神戸総合運動公園野球場',1991,2004),('大阪ドーム',2005,2005),('神戸総合運動公園野球場',2006,2006),('大阪ドーム',2007,E)],
'ソフトバンク':[('大阪球場',1952,1988),('平和台球場',1989,1992),('福岡ドーム',1993,E)],
'近鉄':[('藤井寺球場',1952,1957),('日生球場',1958,1983),('藤井寺球場',1984,1996),('大阪ドーム',1997,2004)],
'西武':[('平和台球場',1952,1978),('西武の球場 (所沢)',1979,E)],
'広島':[('広島総合グランド',1952,1956),('広島市民球場 (初代)',1957,2008),('広島市民球場 (二代目)',2009,E)],'楽天':[('宮城球場',2005,E)]}
# 大都市圏の中心を決めにくい下関 (大洋 1952) と衣笠 (松竹 1952) は、平均に入れない。1973 年のロッテは本拠地が定まらないので入れない。
def dist(a,b):
    k=math.cos(math.radians((a[0]+b[0])/2)); return math.hypot((a[0]-b[0])*110.95,(a[1]-b[1])*111.32*k)
def main():
    R={r['name']:r for r in csv.DictReader(open(H/'research/ballparks.csv'))}; st=[]
    for l in open(ROOT/'tmp/.cache/vanished-ballparks/osm/rail.geojsonseq'):
        if '"Point"' not in l or ('"station"' not in l and '"halt"' not in l): continue
        d=json.loads(l.strip('\x1e\n ')); p=d['properties']
        if p.get('railway') in('station','halt') and p.get('name'): st.append((d['geometry']['coordinates'][1],d['geometry']['coordinates'][0],p['name']))
    w=csv.writer(open(H/'research/distances.csv','w'),lineterminator='\n'); w.writerow(['name','status','former_class','metro','km_to_core','km_to_alt_core','m_to_nearest_station_2026','nearest_station_2026'])
    for r in R.values():
        pos=r['pos']=(float(r['lat']),float(r['lon'])); m=r['metro']
        n=min((dist(pos,s),s[2]) for s in st if abs(s[0]-pos[0])<.05 and abs(s[1]-pos[1])<.05)
        r['d']=dist(pos,CORE[m]) if m else None; r['d2']=dist(pos,ALT[m]) if m else None; r['s']=n[0]*1000
        w.writerow([r['name'],r['status'],r['former_class'],m,*(['','']if not m else[round(r['d'],1),round(r['d2'],1)]),int(round(n[0]*1000,-1)),n[1]])
    w=csv.writer(open(H/'research/by-year.csv','w'),lineterminator='\n'); w.writerow(['year','teams','mean_km','median_km','mean_km_alt','mean_km_tokyo','mean_km_kansai','teams_within_5km'])
    for y in range(1952,E+1):
        a=[R[b] for v in HOME.values() for b,s,e in v if s<=y<=e]; f=lambda k,q:round(S.mean(r[k] for r in q),1)
        row=[y,len(a),f('d',a),round(S.median(r['d'] for r in a),1),f('d2',a),f('d',[r for r in a if r['metro']=='東京']),f('d',[r for r in a if r['metro']=='大阪']),sum(r['d']<5 for r in a)]
        w.writerow(row)
        if y in(1952,1955,1960,1965,1970,1977,1978,1979,1988,1991,1996,1997,2007,2026): print(row)
    for k in('消滅','現存'): q=[r for r in R.values() if r['status']==k and '武蔵野' not in r['name']]; print(k,len(q),'駅までの中央値',round(S.median(r['s'] for r in q)),'500 m 以内',sum(r['s']<=500 for r in q),{c:sum(r['former_class']==c for r in q) for c in {r['former_class'] for r in q}})
    for a,b in [('西宮球場','甲子園球場'),('大阪球場','日生球場'),('後楽園球場','東京ドーム'),('平和台球場','福岡ドーム'),('広島市民球場 (初代)','広島市民球場 (二代目)'),('ナゴヤ球場','ナゴヤドーム'),('大阪球場','大阪ドーム'),('後楽園球場','神宮球場'),('後楽園球場','東京スタジアム')]:
        p,q=R[a]['pos'],R[b]['pos']; print(a,b,round(dist(p,q),2),'km、東西のずれ',round((p[1]-q[1])*111320*math.cos(math.radians(p[0]))),'m')
if __name__=='__main__': main()
