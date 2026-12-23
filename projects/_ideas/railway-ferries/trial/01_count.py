"""国有鉄道 (国鉄、鉄道院、鉄道省、JR) が年間を通して運んだ海の航路を数える。
使い方: python3 01_count.py routes.tsv ETOPO_DIR OUT_DIR
  routes.tsv: 航路の一覧 (始まり、終わり、代わりになった物、実際の距離、両端のおよその位置)。出典は research/findings.md
  ETOPO_DIR: ETOPO 2022 15 秒の切り出し seikan.nc chihaku.nc kanpu.nc (NOAA の ERDDAP の griddap/ETOPO_2022_v1_15s から取った NetCDF 3)
  範囲 (経度 緯度): seikan 140.2-141.3 40.7-42.0 / chihaku 141.4-143.0 45.2-46.8 / kanpu 128.8-131.1 33.8-35.3
囲み: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 ...
水深は両端を結ぶ直線の下。船が通った線ではない。"""
import sys,csv,collections,datetime as D,math
import numpy as np
from scipy.io import netcdf_file
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams['font.family']='Noto Sans CJK JP'
R=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
print('航路',len(R),' いまの日本の中だけ',sum(r['domestic']=='1' for r in R))
c=collections.Counter(r['after'] for r in R)
for k,v in c.most_common():print(' ',k,v,'、'.join(r['name'] for r in R if r['after']==k))
print('  橋かトンネル',sum(v for k,v in c.items() if 'トンネル' in k or '橋' in k))
d=lambda s:D.date.fromisoformat(s) if s else D.date(2026,12,23)
def on(t):return [r['name'] for r in R if d(r['start'])<=t<=d(r['end'])]
# 公式の一覧と突き合わせる (季節の航路と川の航路を除いた数)
for t,off in (('1920-03-31',10-2),('1934-12-15',8-1),('1964-03-31',6),('1971-11-11',5),('1977-03-15',4)):
    n=len(on(d(t)));print(t,n,'公式',off,'一致' if n==off else '不一致');assert n==off
days=[D.date(1906,12,1)+D.timedelta(i) for i in range((D.date(2026,12,23)-D.date(1906,12,1)).days+1)]
N=[len(on(t)) for t in days];m=max(N)
i=0
while i<len(N):
    if N[i]==m:
        j=i
        while j+1<len(N) and N[j+1]==m:j+=1
        print('最多',m,days[i],'から',days[j]);i=j
    i+=1
def hav(a,b,c,e):
    a,b,c,e=map(math.radians,(a,b,c,e));return 12742*math.asin(math.sqrt(math.sin((e-b)/2)**2+math.cos(b)*math.cos(e)*math.sin((c-a)/2)**2))
for r in R:
    s=hav(*[float(r[k]) for k in('a_lon','a_lat','b_lon','b_lat')])
    print(f"  {r['name']} 直線 {s:.1f} km 公式 {r['km'] or '-'}")
def depth(f,p,q,n=2000):
    v=netcdf_file(f'{sys.argv[2]}/{f}.nc','r',mmap=False).variables
    la,lo,z=v['latitude'][:],v['longitude'][:],np.array(v['z'][:])
    t=np.linspace(0,1,n);x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
    s=z[np.abs(la[:,None]-y).argmin(0),np.abs(lo[:,None]-x).argmin(0)];k=s.argmin()
    print(f'  {f} {p}-{q} いちばん深い所 {-s[k]:.0f} m ({x[k]:.2f},{y[k]:.2f})');return
print('水深 (ETOPO 2022)')
B={r['id']:((float(r['a_lon']),float(r['a_lat'])),(float(r['b_lon']),float(r['b_lat']))) for r in R}
depth('seikan',*B['seikan']);depth('chihaku',*B['chihaku']);depth('kanpu',*B['kanpu'])
# 年表の図
C={'鉄道トンネル':'#1f5fa8','鉄道の橋':'#2e8b57','道路の橋':'#7fbf5a','陸の線路':'#8a5a2b','短い航路に集約':'#999999','別の会社の船':'#7a4fb5','定期の船が無い':'#d0453a','JRの船のまま':'#e08a00'}
f,(a,b)=plt.subplots(2,1,figsize=(16,9.6),height_ratios=[3.2,1],sharex=True)
S=sorted(R,key=lambda r:(r['start'],r['end'] or '9'))
for i,r in enumerate(S):
    s,e=[x.year+(x.timetuple().tm_yday-1)/365 for x in(d(r['start']),d(r['end']))]
    a.barh(-i,e-s,left=s,color=C[r['after']],height=.68);a.text(e+.8,-i,r['name'],va='center',fontsize=14)
a.set_yticks([]);a.spines[['top','right','left']].set_visible(False)
h=[plt.Rectangle((0,0),1,1,color=v) for v in C.values()];a.legend(h,C,fontsize=12,loc='lower right',bbox_to_anchor=(1.0,.0),title='いま、何に変わったか',title_fontsize=13)
a.set_title('国有鉄道と JR が年間を通して運んだ海の航路 16 (1906 年 12 月から)',fontsize=19,loc='left')
b.fill_between([x.year+(x.timetuple().tm_yday-1)/365 for x in days],N,step='post',color='#1f5fa8')
b.set_yticks([0,5,10]);b.set_ylabel('同時に動いた数',fontsize=13);b.set_xlim(1905,2040);b.set_xticks(range(1910,2030,10));b.tick_params(labelsize=13);b.spines[['top','right']].set_visible(False)
plt.tight_layout();plt.savefig(sys.argv[3]+'/timeline.png',dpi=110)
