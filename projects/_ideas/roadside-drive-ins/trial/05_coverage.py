"""許可の一覧がどれだけそろっているかを、都道府県ごとに確かめ、国道1号と4号の県の中の長さあたりの軒数を出す。
手順: python3 trial/05_coverage.py <データ置き場> <municipalities.parquet>   (03 のあと、同じ上限を付けて)
"""
import sys,json,csv,collections,pathlib
import geopandas as gpd
from shapely.geometry import shape,Point
D=pathlib.Path(sys.argv[1]); g=gpd.read_parquet(sys.argv[2]); print(list(g.columns)[:12])
col=next(c for c in g.columns if c.lower() in("pref","pref_name","prefecture","n03_001")); g=g[[col,g.geometry.name]].to_crs(4326); s=g.sindex
def pref(x,y):
    p=Point(x,y); i=[k for k in s.query(p,predicate="intersects")]; return g.iloc[i[0]][col] if i else None
rows=collections.Counter()
for f in (D/"permits").glob("[0-9]*.csv"):
    for r in csv.DictReader(open(f,encoding="utf-8-sig")):
        if "飲食店営業" in r["営業の種類"] and r["営業施設名称、屋号又は商号"]: rows[r["都道府県名"]]+=1
A=json.load(open(D/"shops.json")); per=collections.Counter();oh=collections.Counter();on=collections.Counter()
for a in A:
    q=pref(a["lon"],a["lat"])
    if a["src"]=="permit": per[q]+=1; oh[q]+=bool(a["osm"])
    else: on[q]+=1
print("県 許可の行 許可の店 OSMと両方 OSMだけ")
for k,v in rows.most_common(): print(k,v,per[k],oh[k],on[k])
big=[k for k,v in rows.items() if v>=4500]; m=sum(oh[k] for k in big);n=sum(on[k] for k in big)
print("4,500 行以上の県",len(big),"OSM の店のうち一覧にもある",m,"/",m+n,"店の和",sum(per[k]+on[k] for k in big))
L=collections.defaultdict(float)
for l in open(D/"trunk.jsonl"):
    j=json.loads(l);p=j["properties"];rs=p.get("ref","").replace(",",";").split(";")
    for q in("1","4"):
        if q in rs and p["highway"]=="trunk":
            ls=shape(j["geometry"]);c=ls.interpolate(.5,normalized=True); L[q,pref(c.x,c.y)]+=sum(((a[0]-b[0])**2*.66+(a[1]-b[1])**2)**.5 for a,b in zip(ls.coords,ls.coords[1:]))*111*(.5 if p.get("oneway")=="yes" else 1)
for q in("1","4"):
    print("国道",q)
    for (r,k),v in L.items():
        if r==q: print("  ",k,round(v),"km",[a["name"]+"("+a["src"]+")" for a in A if int(q) in a["ref"] and a["d"]<=150 and pref(a["lon"],a["lat"])==k])
