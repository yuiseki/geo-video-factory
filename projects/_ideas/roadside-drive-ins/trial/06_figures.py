"""確認用の図 4 枚。手順: python3 trial/06_figures.py <データ置き場> <N06 の geojson> <municipalities.parquet>  (03 のあと、同じ上限を付けて)"""
import sys,re,json,collections,pathlib
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, geopandas as gpd, pyproj
from shapely.geometry import shape
from shapely.ops import linemerge
matplotlib.rcParams["font.family"]="Noto Sans CJK JP"; matplotlib.rcParams["font.size"]=15
D=pathlib.Path(sys.argv[1]); O=pathlib.Path(__file__).parent/"out"; G=pyproj.Geod(ellps="GRS80")
A=json.load(open(D/"shops.json")); H=json.load(open(sys.argv[2]))["features"]
line=lambda g:[g] if g.geom_type=="LineString" else list(g.geoms)
# 1 いまの店と高速道路
g=gpd.read_parquet(sys.argv[3]).to_crs(4326); g["geometry"]=g.geometry.simplify(.01)
fig,ax=plt.subplots(figsize=(12,12)); g.plot(ax=ax,color="#e9e9e4",edgecolor="none")
for f in H:
    for l in line(shape(f["geometry"])): ax.plot(*l.xy,color="#3b78b5",lw=1)
R=collections.defaultdict(list)
for l in open(D/"trunk.jsonl"):
    j=json.loads(l);p=j["properties"];rs=p.get("ref","").replace(",",";").split(";")
    for q in("1","4"):
        if q in rs: R[q].append(shape(j["geometry"]))
for q in R:
    for s in R[q]: ax.plot(*s.xy,color="#222",lw=2.2)
ax.scatter([a["lon"] for a in A],[a["lat"] for a in A],s=34,c="#d9480f",ec="white",lw=.6,zorder=5)
ax.set_xlim(128,146.2);ax.set_ylim(30.8,45.7);ax.set_aspect(1.25);ax.axis("off")
ax.text(128.4,45.1,"いま名前に「ドライブイン」と付く店\n一覧で場所を確かめられた 247 か所 (実際はもっと多い)",fontsize=19,va="top",weight="bold")
ax.text(128.4,43.6,"橙の点: 店   青い線: 高速道路   黒い線: 国道1号と4号\n1968年の警察庁の調べ: 国道1号に 197、国道4号に 272\n(1968年の店の場所は記録が見つからず、点にできない)",fontsize=15,va="top")
ax.text(128.4,31.0,"出典: 食品衛生申請等システム (厚生労働省、2026年11月末)、国土数値情報 高速道路 (2025年末の姿)、\n© OpenStreetMap contributors (2026年8月) を加工。沖縄県と離島の一部は枠の外。\n青森、秋田、宮城、福島、愛知など、許可の一覧がほとんど載っていない県がある。",fontsize=11.5,va="bottom")
fig.savefig(O/"map-now.png",dpi=80,bbox_inches="tight"); plt.close(fig)
# 2 時期を重ねる
# 高速の延長は国総研資料 776 号の表 (道路統計年報 2012)。国土数値情報の開通の年は、時系列での利用が非商用に限られるので使わない
Y=[];E=[]
for l in open(D/"docs/ks0776.txt",encoding="utf-8"):
    m=re.match(r"\s{3,}(19\d\d|20[01]\d)(?:\(初\))?\s+[SH]\d+(?:\(初\))?\s+([\d,]+)\s",l)
    if m and int(m[1]) not in Y: Y.append(int(m[1])); E.append(int(m[2].replace(",","")))
o=sorted((y,e) for y,e in zip(Y,E) if y>=1960); Y=[x[0] for x in o];E=[x[1] for x in o]; print("高速 km",o)
cars={1966:229,1968:409,1970:727,1975:1604,1980:2275,1985:2704,1990:3294,1995:4296,2000:5122,2005:5629,2010:5790,2015:6052,2020:6181}
mi={1993:122,1995:233,1998:470,2000:610,2005:830,2010:970,2015:1079,2020:1187,2025:1231}
fig,ax=plt.subplots(3,1,figsize=(13,10),sharex=True)
for a,x,y,c,t in((ax[0],list(cars),list(cars.values()),"#444","乗用車 (万台)"),(ax[1],Y,E,"#3b78b5","高速自動車国道 (km)"),(ax[2],[1992]+list(mi),[0]+list(mi.values()),"#2b8a3e","道の駅 (駅)")):
    a.plot(x,y,color=c,lw=3); a.set_title(t,loc="left",fontsize=17,color=c,weight="bold"); a.spines[["top","right"]].set_visible(False); a.set_ylim(0,max(y)*1.35); a.grid(axis="y",alpha=.3)
    for v in(1968,1970,1983,1993): a.axvline(v,color="#d9480f" if v==1968 else "#999",lw=2 if v==1968 else 1,ls="-" if v==1968 else ":")
ax[0].text(1967.6,8000,"1968 ドライブイン\n2,726軒 (警察庁)",ha="right",va="top",color="#d9480f",fontsize=14,weight="bold")
ax[0].text(1970.3,8000,"1970 すかいらーく\n1号店 (府中市)",va="top",fontsize=13); ax[0].text(1983.3,8000,"1983 コンビニ\n約6,300店",va="top",fontsize=13); ax[0].text(1993.3,8000,"1993 道の駅\nはじまる",va="top",fontsize=13)
ax[2].set_xlim(1958,2027)
fig.text(.02,.005,"ドライブインの全国の数は、1968年のほかに公的な数が見つかっていないので、折れ線にしない。\n出典: 自動車検査登録情報協会、国総研資料776号 (道路統計年報2012、高速は2011年まで)、国土交通省 道の駅の登録数、\n国会会議録、すかいらーく、日本フランチャイズチェーン協会 (報道による)",fontsize=11)
fig.tight_layout(rect=(0,.07,1,1)); fig.savefig(O/"timeline.png",dpi=80); plt.close(fig)
# 3 国道4号の沿線
T=pyproj.Transformer.from_crs(4326,32654,always_xy=True).transform
P=np.array([T(*c) for s in R["4"] for c in s.coords]); 
way=[(139.774,35.684,"東京"),(139.883,36.555,"宇都宮"),(140.474,37.75,"福島"),(140.88,38.26,"仙台"),(141.15,39.70,"盛岡"),(140.74,40.82,"青森")]
W=np.array([T(a,b) for a,b,_ in way]); seg=np.r_[0,np.cumsum(np.hypot(*np.diff(W,axis=0).T))]
def pos(q):
    best=(1e18,0)
    for i in range(len(W)-1):
        d=W[i+1]-W[i];t=np.clip(((q-W[i])@d)/(d@d),0,1);r=np.hypot(*(W[i]+t*d-q))
        if r<best[0]:best=(r,seg[i]+t*np.hypot(*d))
    return best[1]/seg[-1]*742.8
now=sorted(pos(np.array(T(a["lon"],a["lat"]))) for a in A if 4 in a["ref"] and a["d"]<=150); print("4号",len(now),[round(x) for x in now])
fig,ax=plt.subplots(figsize=(15,6.2))
ax.vlines(np.linspace(0,742.8,272),1.05,1.45,color="#8a5a2b",lw=1.4); ax.scatter(now,[.3]*len(now),s=170,c="#d9480f",zorder=4); ax.hlines([1.0,.3],0,742.8,color="#222",lw=3)
for s,(_,_,n) in zip(seg,way): ax.text(s/seg[-1]*742.8,.02,n,ha="center",fontsize=16); ax.vlines(s/seg[-1]*742.8,.13,.3,color="#222",lw=1)
ax.text(0,1.55,"1968年 警察庁の調べで 272軒 (約2.7kmに1軒)。線は数だけを等しい間隔で並べた物で、場所ではない",fontsize=16,weight="bold",color="#8a5a2b")
ax.text(0,.5,f"いま 名前に「ドライブイン」と付き、一覧で場所を確かめられた店 {len(now)}軒 (青森、宮城、福島、埼玉はもれが多い)",fontsize=16,weight="bold",color="#d9480f")
ax.set_ylim(-.35,1.75);ax.set_xlim(-15,760);ax.axis("off"); ax.text(0,-.28,"国道4号 東京から青森まで 742.8km。出典: 国会会議録 1968-04-25、食品衛生申請等システム (厚生労働省)、© OpenStreetMap contributors を加工",fontsize=12)
fig.savefig(O/"route4.png",dpi=80,bbox_inches="tight"); plt.close(fig)
# 4 国道の車の数
S=[("国道4号 宮城と福島の県境\n(12時間)",["1965","1988","2015"],[3700,7200,8700],[0,13400,22900]),("国道18号 碓氷峠のあたり\n(12時間)",["1990","1997","2005","2015"],[12700,9800,9300,7500],[0,12700,14600,18000]),("国道5号 八雲と国縫の間\n(1日)",["2005","2010"],[11609,9204],[0,2925])]
fig,ax=plt.subplots(1,3,figsize=(15,6),gridspec_kw=dict(width_ratios=(3,4,2.4)))
for a,(t,x,n,h) in zip(ax,S):
    i=np.arange(len(x));a.bar(i-.2,n,.4,color="#555",label="国道");a.bar(i+.2,h,.4,color="#3b78b5",label="並行する高速道路");a.set_xticks(i,x);a.set_title(t,fontsize=16);a.spines[["top","right"]].set_visible(False)
    for k in i:
        a.text(k-.2,n[k],f"{n[k]:,}",ha="center",va="bottom",fontsize=12)
        a.text(k+.2,h[k],f"{h[k]:,}" if h[k] else "開通前",ha="center",va="bottom",fontsize=12,color="#3b78b5")
ax[0].legend(fontsize=13,frameon=False,loc="upper left")
fig.text(.02,.01,"車の台数。出典: 道路交通センサスによる NEXCO東日本の資料 (東北道 30周年、上信越道 20周年、道央道の事後評価) から作図。場所ごとに時間の長さが違うので、高さを場所どうしで比べない",fontsize=11.5)
fig.tight_layout(rect=(0,.04,1,1)); fig.savefig(O/"traffic.png",dpi=80)
