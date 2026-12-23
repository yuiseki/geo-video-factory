"""閉店した店の跡地のまわり (600 m ほど) の OSM の建物や施設の名前を見る。
手順: python3 05_sites.py config W > W/sites.json ; (18か所を一度に切ると 5 GB を超えるので、3か所ずつに分けて) osmium extract -c W/sites.json 日本の抽出.osm.pbf ; 各 pbf を osmium export -f geojsonseq で W/site_<名>.geojsonl に ; python3 05_sites.py show W"""
import json,re,sys
P={'tochigi':(139.7336,36.3825),'ishinomaki':(141.3027,38.4344),'kawaguchi':(139.7186,35.8022),'omura':(129.9570,32.9135),'komatsu':(136.4525,36.4025),'hirakata':(135.6490,34.8163),'miyakonojo':(131.0640,31.7245),'suwa':(138.1155,36.0465),'hachioji':(139.3390,35.6555),'matsudo':(139.9010,35.7845),'obihiro':(143.2020,42.9215),'takamatsu':(134.0524,34.3388),'kagoshima':(130.5567,31.5908),'imabari':(132.9975,34.0665),'ageo':(139.5930,35.9735),'muroran':(141.0200,42.3480),'aizu':(139.9300,37.4950),'kofu':(138.5690,35.6675)}
W=sys.argv[2]
if sys.argv[1]=='config':
    print(json.dumps(dict(directory=W,extracts=[dict(output=f'site_{k}.osm.pbf',output_format='pbf',bbox=[x-.009,y-.008,x+.009,y+.008]) for k,(x,y) in P.items()])))
else:
    X='百貨店|そごう|大丸|伊勢丹|デパート|市役所|ららテラス|プラット|アズ|T-?SITE|まるまる|[Mm]all|アーク諏訪|セレオ|CELEO|[Kk][Ii][Tt][Ee]|藤丸|FLAG|マルヤ|どんどび|ヤマダ|ヨドバシ|まるひろ|図書館|大和|公立小松'
    for k in P:
        s={}
        for l in open(f'{W}/site_{k}.geojsonl'):
            l=l.lstrip('\x1e').strip()
            if not l: continue
            p=json.loads(l)['properties']
            t=' '.join(str(p.get(q,'')) for q in ('name','old_name','description','was:name','disused:name'))
            if re.search(X,t) and any(q in p for q in ('building','shop','amenity','landuse','disused:shop','tourism','leisure')): s[p.get('name','')]={q:p[q] for q in('old_name','shop','amenity','building','landuse','disused:shop','start_date') if q in p}
        print(k,s)
