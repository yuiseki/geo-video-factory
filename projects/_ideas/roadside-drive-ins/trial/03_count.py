"""いまの「ドライブイン」と名の付く店を数え、国道ぞいと、並行する高速道路の有無で比べる。
手順: 01 と 02 のあと、systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  python3 trial/03_count.py <データ置き場> <N06-25_HighwaySection.geojson>
前に作る物: osmium tags-filter で name に「ドライブイン」が入る物 (di.jsonl) と highway=trunk の線 (trunk.jsonl)
出力: shops.json (点), research/routes.csv
"""
import sys,json,csv,re,unicodedata,collections,pathlib,datetime
import numpy as np, pyproj
from shapely.geometry import shape,Point,LineString
from shapely.ops import transform
from shapely.strtree import STRtree
D=pathlib.Path(sys.argv[1]); N06=sys.argv[2]
RES=pathlib.Path(__file__).resolve().parents[1]/"research"
P=pyproj.Transformer.from_crs(4326,"+proj=lcc +lat_1=33 +lat_2=43 +lat_0=37 +lon_0=137 +ellps=GRS80",always_xy=True).transform
nf=lambda s:re.sub(r"\s+","",unicodedata.normalize("NFKC",s or ""))
PAT=re.compile("ドライ[ブヴ][・-]?イン"); BAD=re.compile("シアター|ドライブイン前")
TODAY="2026/12/24"
# 1. 許可の一覧
raw=0;tot=0;kinds=collections.Counter();per={};auth=collections.Counter()
for f in sorted((D/"permits").glob("[0-9]*.csv")):
    with open(f,encoding="utf-8-sig",newline="") as h:
        for r in csv.DictReader(h):
            tot+=1; n=nf(r.get("営業施設名称、屋号又は商号"))
            if not PAT.search(n) or BAD.search(n): continue
            raw+=1; kinds[r["営業の種類"]]+=1
            if "飲食店営業" not in r["営業の種類"] or r["廃業年月日"]: continue
            if r["許可満了日"] and r["許可満了日"]<TODAY: continue
            a=nf(r["営業施設所在地"]); t=re.search("[^都道府県市区町村郡]{1,6}[市区町村]",a[3:]) # 市区町村名の欄は役所の場所なので、住所から取る
            k=(r["都道府県名"],t.group() if t else "",n)
            o=per.setdefault(k,dict(name=n,pref=k[0],city=k[1],addr=a,lat=None,lon=None,first=r["初回許可年月日"],kind=r["業態"]))
            if r["緯度"] and r["経度"]:
                try:o["lat"],o["lon"]=float(r["緯度"]),float(r["経度"])
                except ValueError:pass
# 結果を見たあとの直し (2026-12-24): 露店、自動車、出張、期間限定の許可と、チェーンのたこ焼き店を除く。同じ敷地 (100 m 以内) は 1 軒にまとめる
per=[p for p in per.values() if not re.search("露店|自動車|長期臨時",p["kind"]) and not re.search("築地銀だこ|ケータリング|1号車|一円",p["name"]+p["addr"])]
keep=[]
for p in per:
    if p["lat"] and any(q["lat"] and abs(p["lat"]-q["lat"])<.001 and abs(p["lon"]-q["lon"])<.001 for q in keep): continue
    keep.append(p)
per=keep; print("一覧の全行",tot,"名前が合う行",raw,"軒",len(per),"座標なし",sum(p["lat"] is None for p in per)); print(kinds.most_common(8))
# 2. OSM (食事か店の札が付く物だけ。旧、廃墟、宿、停留所は除く)
osm=[]
for l in open(D/"di.jsonl"):
    j=json.loads(l);p=j["properties"];n=nf(p.get("name"))
    if not PAT.search(n) or BAD.search(n) or n.startswith("旧"):continue
    if not(p.get("amenity") in("restaurant","cafe","fast_food","food_court") or p.get("shop") or p.get("highway")in("services","rest_area")):continue
    c=shape(j["geometry"]).centroid
    q=Point(P(c.x,c.y))
    if any(q.distance(o["pt"])<300 for o in osm):continue
    osm.append(dict(name=n,lat=c.y,lon=c.x,pt=q))
print("OSM の軒数",len(osm))
key=lambda s:PAT.sub("",re.sub("株式会社|有限会社|\\(.*?\\)|レストラン|食堂","",s))
for p in per: p["pt"]=Point(P(p["lon"],p["lat"])) if p["lat"] else None; p["osm"]=False
from collections import defaultdict
names=defaultdict(list)
for p in per:
    if not p["pt"]: names[key(p["name"])].append(p)
m=0
for o in osm:
    o["per"]=False
    for p in per:
        if p["pt"] and (p["pt"].distance(o["pt"])<300 or (p["pt"].distance(o["pt"])<5000 and key(p["name"])==key(o["name"]))): o["per"]=p["osm"]=True
    m+=o["per"]
n1,n2=len(per),len(osm); est=(n1+1)*(n2+1)/(m+1)-1
se=((n1+1)*(n2+1)*(n1-m)*(n2-m)/((m+1)**2*(m+2)))**.5
print(f"両方 {m}  和 {n1+n2-m}  推定 {est:.0f} (95% {est-1.96*se:.0f}-{est+1.96*se:.0f})")
allp=[dict(p,src="permit") for p in per if p["pt"]]+[dict(o,src="osm") for o in osm if not o["per"]]
# 許可の店のうち、OSM にも載る割合
print("座標のある許可の店のうち、OSM にも載る割合", m, "/", sum(p["pt"] is not None for p in per))
print("県ごと",collections.Counter(p["pref"] for p in per).most_common(15))
# 3. 国道と高速道路
seg=[];ref=[]
for l in open(D/"trunk.jsonl"):
    j=json.loads(l);p=j["properties"]
    if p.get("highway")!="trunk":continue
    rs=[r for r in re.split("[;,]",p.get("ref","")) if r.strip().isdigit()]
    seg.append(transform(P,shape(j["geometry"])));ref.append((min(map(int,rs)) if rs else 0,rs,p.get("oneway")=="yes"))
T=STRtree(seg)
H=[]
for f in json.load(open(N06))["features"]:
    H.append((transform(P,shape(f["geometry"])),f["properties"]["N06_002"],f["properties"]["N06_007"]))
HT=STRtree([h[0] for h in H])
def near(pt):
    i=T.query_nearest(pt); i=min(i,key=lambda k:pt.distance(seg[k])); return pt.distance(seg[i]),ref[i]
def exp(pt):
    i=HT.query_nearest(pt)[0]; return pt.distance(H[i][0])
for a in allp:
    a["d"],r=near(a["pt"]); a["ref"]=[int(x) for x in r[1]]; a["dx"]=exp(a["pt"])
# 国道の長さ (片側ずつ描いた道は半分) を、高速道路からの距離で分ける
L=collections.Counter();LR=collections.Counter()
for s,r in zip(seg,ref):
    w=s.length/1000*(.5 if r[2] else 1); d=exp(s.interpolate(.5,normalized=True))
    L["all"]+=w
    for x in(5,10,20):
        if d<=x*1000:L[x]+=w
    for q in r[1]:LR[int(q)]+=w
print("国道の線 km",{k:round(v) for k,v in L.items()})
for b in(50,150,300):
    A=[a for a in allp if a["d"]<=b]; print(f"国道から {b} m 以内 {len(A)} / 座標のある店 {len(allp)}")
    for x in(5,10,20):
        n=sum(a["dx"]<=x*1000 for a in A);print(f"  高速から {x} km 以内: {n} 軒 {1000*n/L[x]:.1f}/1000km  それより遠い: {len(A)-n} 軒 {1000*(len(A)-n)/(L['all']-L[x]):.1f}/1000km")
A=[a for a in allp if a["d"]<=150]; c=collections.Counter(q for a in A for q in a["ref"])
print("国道ごと",c.most_common(20)); print("1号",[a["name"] for a in A if 1 in a["ref"]]); print("4号",[a["name"] for a in A if 4 in a["ref"]]); print("5号",[a["name"] for a in A if 5 in a["ref"]])
with open(RES/"routes.csv","w") as f:
    f.write("route,shops,km_osm\n"+"".join(f"{q},{n},{LR[q]:.0f}\n" for q,n in c.most_common()))
json.dump([{k:v for k,v in a.items() if k!="pt"} for a in allp],open(D/"shops.json","w"),ensure_ascii=False)
