"""昭和と今の客の数の比と、仮説の検定、都道府県ごとの源泉と客の比較。
手順 (リポジトリの一番上で):
  1. bash .../trial/01_extract_osm.sh <japan.osm.pbf>
  2. 環境省の https://www.env.go.jp/nature/onsen/pdf/6-7_p_1.pdf を tmp/.cache/hot-spring-town-ranking/env/e1.pdf に取り、pdftotext -layout で e1.txt にする
  3. python3 projects/_ideas/hot-spring-town-ranking/trial/02_analyse.py
入力 towns.csv は、findings.md に書いた出典から手で写した値。"""
import csv,json,math,re,random,pathlib
from scipy.stats import spearmanr
H=pathlib.Path(__file__).parent; C=pathlib.Path("tmp/.cache/hot-spring-town-ranking")
R=list(csv.DictReader(open(H/"towns.csv")))
cen=json.load(open(C/"osm/centers.json")); cen["yamanouchi"]=(36.735,138.423)
def km(a,b):
    la1,lo1,la2,lo2=map(math.radians,(*a,*b)); return 12742*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
for r in R:
    r["ratio"]=float(r["new_k"])/float(r["old_k"]); c=cen[r["key"]]
    r["dist"]=min(km(c,(35.6812,139.7671)),km(c,(34.7025,135.4959)))
    f=C/f"osm/{r['key']}.geojson"; r["bath"]=None
    if f.exists():
        n=set()
        for x in json.load(open(f))["features"]:
            p=x["properties"]
            if p.get("amenity")=="public_bath":
                g=x["geometry"]; q=g["coordinates"]
                while isinstance(q[0],list): q=q[0]
                if km(c,(q[1],q[0]))<=1.0: n.add(p.get("name") or tuple(q))
        r["bath"]=len(n)
R.sort(key=lambda r:-r["ratio"])
print("昔の順位 -> 今の順位 (この 13 か所の中)")
o=sorted(R,key=lambda r:-float(r["old_k"])); n=sorted(R,key=lambda r:-float(r["new_k"]))
for r in R: print(r["name"],r["old_fy"],r["old_k"],"->",r["new_year"],r["new_k"],f"{r['ratio']:.2f}倍",o.index(r)+1,"->",n.index(r)+1,f"{r['dist']:.0f}km 新幹線{r['shinkansen']} {r['terrain']} 共同浴場{r['bath']}")
def perm(x,y,N=20000):
    rho=spearmanr(x,y)[0]; rng=random.Random(0); y=list(y); k=0
    for _ in range(N):
        rng.shuffle(y); k+=abs(spearmanr(x,y)[0])>=abs(rho)-1e-12
    return rho,(k+1)/(N+1)
def test(S,tag):
    y=[r["ratio"] for r in S]; print("==",tag,"n=",len(S))
    for h,f in [("H1 大都市からの距離",lambda r:r["dist"]),("H1 150km以内",lambda r:r["dist"]<=150),("H2 新幹線",lambda r:int(r["shinkansen"])),("H4 谷",lambda r:r["terrain"]=="谷"),("H7 昔の客の数",lambda r:float(r["old_k"]))]:
        print(h,"rho=%.2f p=%.3f"%perm([float(f(r)) for r in S],y,4000))
    B=[r for r in S if r["bath"] is not None]; print("H5 共同浴場の数","rho=%.2f p=%.3f"%perm([r["bath"] for r in B],[r["ratio"] for r in B],4000),"n=",len(B))
test(R,"全部"); test([r for r in R if r["key"] not in("ibusuki","iizaka","yugawara")],"数え方に疑いのある 3 か所を外す")
# 都道府県
rows=[]
for l in open(C/"env/e1.txt"):
    t=l.split()
    if t and re.fullmatch(r"(北海道|東京都|京都府|大阪府|.{2,3}県)",t[0]):
        v=[int(x.replace(",","")) if re.fullmatch(r"[\d,]+",x) else 0 for x in t[1:]]
        if len(v)>=19: rows.append((t[0],v[3],v[12],v[17]))
    elif l.strip()[:3].replace(" ","") in(): pass
print("都道府県",len(rows),"計",[sum(r[i] for r in rows) for i in(1,2,3)])
for i,nm in((1,"源泉数"),(2,"湧出量 L/分"),(3,"宿泊 人")): print(nm,[(r[0],r[i]) for r in sorted(rows,key=lambda r:-r[i])[:7]])
print("源泉数と宿泊 rho=%.2f"%spearmanr([r[1] for r in rows],[r[3] for r in rows])[0],"湧出量と宿泊 rho=%.2f"%spearmanr([r[2] for r in rows],[r[3] for r in rows])[0])
for p in("大分県","静岡県","北海道","神奈川県","鹿児島県","青森県"):
    for r in rows:
        if r[0]==p: print(p,"源泉",sorted(rows,key=lambda r:-r[1]).index(r)+1,"湧出",sorted(rows,key=lambda r:-r[2]).index(r)+1,"宿泊",sorted(rows,key=lambda r:-r[3]).index(r)+1,"1人あたり L/日 %.0f"%(r[2]*1440*365/r[3]))
json.dump(R,open(C/"result.json","w"),ensure_ascii=False)
