"""残った街と消えた街を同じ条件で比べる。
再現: リポジトリの根で
  python3 projects/_ideas/surviving-tram-cities/trial/compare.py [N02の駅.geojson] [地価公示.parquet]
入力 cities.csv。母集団は 1960 年末に軌道の電車が走っていた街。人口は 1965 年国勢調査 (当時の市域)。
分類 stay=市内の網が残る / partial=市電の網は消え、一部の線か別会社の線が残る / gone=全部消えた。
"""
import csv,sys,math,random,statistics as st
from pathlib import Path
from math import comb
H=Path(__file__).parent; R=list(csv.DictReader(open(H/'cities.csv')))
for r in R: r['pop']=int(r['pop1965']); r['k']=float(r['km']) if r['km'] else None
def fisher(a,b,c,d):
    n=a+b+c+d;r=a+b;k=a+c;p=lambda x:comb(k,x)*comb(n-k,r-x)/comb(n,r)
    p0=p(a);return sum(p(x) for x in range(max(0,r+k-n),min(r,k)+1) if p(x)<=p0*1.0000001)
def perm(x,y,n=20000):
    random.seed(0);d=abs(st.median(x)-st.median(y));z=x+y;c=0
    for _ in range(n):
        random.shuffle(z);c+=abs(st.median(z[:len(x)])-st.median(z[len(x):]))>=d-1e-12
    return c/n
g=lambda k:[r for r in R if r['group']==k]
print('街の数',len(R),{k:len(g(k)) for k in('stay','partial','gone')})
sub=[r for r in R if r['subway']]; non=[r for r in R if not r['subway']]
print('地下鉄を造った街',len(sub),'うち市電の網が残った',sum(r['group']=='stay' for r in sub),[r['city']+r['group'] for r in sub])
S=[r for r in non if r['group']=='stay'];G=[r for r in non if r['group']=='gone']
print('地下鉄なし 残',len(S),'消',len(G),'Fisher(地下鉄有無)',round(fisher(0,len(sub),len(S),len(G)),4))
for lo,hi in((0,2e5),(2e5,3e5),(3e5,5.5e5),(5.5e5,9e9)):
    a=[r['city'] for r in S if lo<=r['pop']<hi];b=[r['city'] for r in G if lo<=r['pop']<hi]
    print(f'人口 {lo/1e4:.0f}-{hi/1e4:.0f}万 残 {len(a)} {a} 消 {len(b)} {b}')
print('人口の中央値 残',st.median(r['pop'] for r in S),'消',st.median(r['pop'] for r in G),'並べ替え p',perm([r['pop'] for r in S],[r['pop'] for r in G]))
x=[r['k'] for r in S if r['k']];y=[r['k'] for r in G if r['k']]
print('路線長 分かる街 残',len(x),st.median(x),'消',len(y),st.median(y),'p',perm(x,y))
for n,f in(('戦災復興115の指定',lambda r:r['war115']=='1'),('公営',lambda r:r['operator']=='公営')):
    a=sum(map(f,S));b=sum(map(f,G));print(n,f'残 {a}/{len(S)} 消 {b}/{len(G)} p {fisher(a,len(S)-a,b,len(G)-b):.3f}')
print('軌道に車を入れた記録',[(r['city'],r['group'],r['car_in_track'],r['car_note']) for r in R if r['car_in_track']])
print('資料で未確認',sum(not r['car_in_track'] for r in R))
e=sorted(int(r['end']) for r in R if r['group']=='gone');print('全部消えた年',e,'1961-75',sum(q<=1975 for q in e),'1976-80',sum(1976<=q<=1980 for q in e),'1981以後',sum(q>1980 for q in e))
if len(sys.argv)>3:
    import json,duckdb,geopandas,glob
    F=json.load(open(sys.argv[1]))['features']
    def km(a,b,c,d): return 111.2*math.hypot(a-c,(b-d)*math.cos(math.radians(a)))
    P19=duckdb.sql(f"select lat,lon,price_yen,address from '{sys.argv[2]}' where price_yen is not null").fetchall()
    P83=[]
    for f in glob.glob(sys.argv[3]+'/*/*.shp'):
        d=geopandas.read_file(f,encoding='cp932'); P83+=[(q.y,q.x,int(v),a) for q,v,a in zip(d.geometry,d.L01_006,d.L01_019)]
    P26=duckdb.sql(f"select lat,lon,price_yen,address from '{sys.argv[2].replace('2019','2026')}' where price_yen is not null").fetchall()
    for y,P in(('1983',P83),('2019',P19),('2026',P26)):
        for r in R:
            la,lo=float(r['lat']),float(r['lon'])
            c=[f['geometry']['coordinates'] for f in F if f['properties']['N02_005']==r['station'] and '旅客鉄道' in f['properties']['N02_004']]
            c=[(sum(q[1] for q in k)/len(k),sum(q[0] for q in k)/len(k)) for k in c];s=min(c,key=lambda k:km(la,lo,*k)); assert km(la,lo,*s)<3,r
            t=max((p for p in P if km(*s,p[0],p[1])<3),key=lambda p:p[2]); r['d'+y]=km(*s,t[0],t[1]); r['t'+y]=t[3].split('　')[-1]
        a=[r['d'+y] for r in S];b=[r['d'+y] for r in G]
        print(y,'駅から最高地価の点まで km 中央値 残',round(st.median(a),2),'消',round(st.median(b),2),'p',perm(a,b),'1km以上 残',sum(q>=1 for q in a),len(a),'消',sum(q>=1 for q in b),len(b))
    for y in('2019','2026'):
        q=lambda X:(sum(r['d1983']>=1 and r['d'+y]>=1 for r in X),sum(r['d1983']>=1 for r in X))
        a,b=q(S),q(G);print('1983年に1km以上だった街のうち',y,'も1km以上 残',a,'消',b,'Fisher',round(fisher(a[0],a[1]-a[0],b[0],b[1]-b[0]),4))
    w=csv.writer(open(H/'out/center_distance.csv','w'));w.writerow(['city','group','km1983','point1983','km2019','point2019','km2026','point2026'])
    for r in sorted(R,key=lambda r:(r['group'],-r['d1983'])):
        w.writerow([r['city'],r['group'],round(r['d1983'],2),r['t1983'],round(r['d2019'],2),r['t2019'],round(r['d2026'],2),r['t2026']])
