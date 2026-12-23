"""消えた線路の上に、いまの道がどれだけ重なるか (福岡市、呉市)。車線は OSM の lanes タグ。
再現: リポジトリの根で python3 projects/_ideas/surviving-tram-cities/trial/track_on_road.py
前もって osmium extract と tags-filter、export で道を tmp/.cache/surviving-tram-cities/{fuk,kure}.geojsonl に出す。
範囲 fuk=130.33,33.55,130.46,33.65  kure=132.52,34.21,132.66,34.27。廃線は手元の OSM 抽出 osm_ab.geojsonl。出典: OpenStreetMap contributors (ODbL)
"""
import json,re,statistics as st
from shapely.geometry import shape
from shapely.ops import transform
from shapely.strtree import STRtree
def load(p): return [json.loads(l.strip('\x1e\n')) for l in open(p) if l.strip('\x1e\n')]
ab=load('tmp/.cache/lost-rail-cities/osm_ab.geojsonl')
for c,pat,la in(('fuk','福岡市内線',33.59),('kure','呉市電',34.24)):
    import math
    pj=lambda x,y,z=None:(x*111320*math.cos(math.radians(la)),y*110950)
    A=[transform(pj,shape(f['geometry'])) for f in ab if f['geometry']['type']=='LineString' and pat in f['properties'].get('name','')]
    H=[(transform(pj,shape(f['geometry'])),f['properties']) for f in load(f'tmp/.cache/surviving-tram-cities/{c}.geojsonl')]
    T=STRtree([h[0] for h in H]);big={'trunk','primary','secondary','tertiary'};n=on=bg=0;La=[]
    for g in A:
        d=5
        while d<g.length:
            p=g.interpolate(d);k=[H[i] for i in T.query(p.buffer(15)) if H[i][0].distance(p)<=15];n+=1;on+=bool(k)
            b=[q for q in k if q[1]['highway'] in big];bg+=bool(b)
            if b:
                q=min(b,key=lambda q:q[0].distance(p))[1]
                if str(q.get('lanes','')).isdigit(): La.append(int(q['lanes'])*(2 if q.get('oneway')=='yes' else 1))
            d+=10
    allk=[int(q['lanes'])*(2 if q.get('oneway')=='yes' else 1) for g,q in H if str(q.get('lanes','')).isdigit() and q['highway'] in big]
    print(c,'線路 km',round(sum(g.length for g in A)/1000,1),'道の15m以内',round(on/n,3),'幹線の道',round(bg/n,3),'車線の中央値(往復)',st.median(La),'4車線以上',round(sum(x>=4 for x in La)/len(La),3),'lanesあり',round(len(La)/max(bg,1),2))
