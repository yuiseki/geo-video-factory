"""PNG を 4 枚描く。02_analyse.py のあとに、リポジトリの一番上で実行する。
使い方: python3 .../trial/03_figures.py <都道府県か陸地の GeoJSON>
出典: OpenStreetMap contributors (ODbL)、アドレス・ベース・レジストリと国勢調査の小地域 (vanished-ski-resorts の trial/pref.py が作る県の形、CC BY 4.0)、環境省、国立国会図書館の雑誌『温泉』、各市町村の統計"""
import json,sys,math,pathlib,re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, geopandas as gpd
from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")
plt.rcParams["font.family"]="Noto Sans CJK JP"; plt.rcParams["font.weight"]="bold"
H=pathlib.Path(__file__).parent; O=H/"out"; C=pathlib.Path("tmp/.cache/hot-spring-town-ranking")
R=json.load(open(C/"result.json")); cen=json.load(open(C/"osm/centers.json")); cen["yamanouchi"]=(36.735,138.423)
OLD,NEW,UP="#9aa5b1","#1f5fa8","#d9480f"; short=lambda n:{"熱海・伊豆山":"熱海","湯田中・渋ほか (山ノ内)":"湯田中・渋","勝浦・湯川":"勝浦"}.get(n,n)
# 1 全国の地図
b=gpd.read_file(sys.argv[1]).set_crs(4326,allow_override=True).to_crs(6677); b["geometry"]=b.simplify(800)
pts=gpd.GeoSeries(gpd.points_from_xy([cen[r["key"]][1] for r in R],[cen[r["key"]][0] for r in R]),crs=4326).to_crs(6677)
fig,axs=plt.subplots(1,2,figsize=(16,9),dpi=100)
for ax,k,t,c in((axs[0],"old_k","昭和 (1973〜74年度)",OLD),(axs[1],"new_k","いま (2024年)",NEW)):
    b.plot(ax=ax,color="#eeece6",edgecolor="none",linewidth=0)
    top=sorted(R,key=lambda r:-float(r[k]))[:5]
    for r,p in zip(R,pts):
        v=float(r[k]); ax.scatter(p.x,p.y,s=v*.45,color=UP if(r["key"]=="kusatsu" and k=="new_k") else c,alpha=.6,edgecolor="white")
    L={"beppu":(-60e3,230e3),"hakone":(60e3,-130e3),"atami":(60e3,-215e3),"ito":(60e3,-300e3),"ibusuki":(70e3,-50e3),"kusatsu":(-220e3,190e3)}
    for i,r in enumerate(top):
        p=pts[R.index(r)]; dx,dy=L[r["key"]]
        ax.annotate(f"{i+1}位 {short(r['name'])} {float(r[k])/10:.0f}万人",(p.x,p.y),(p.x+dx,p.y+dy),fontsize=16,ha="left" if r["key"] in("hakone","atami","ito","ibusuki") else "center",va="center",arrowprops=dict(arrowstyle="-",color="#555",relpos=(0,.5) if r["key"] in("hakone","atami","ito","ibusuki") else (.5,.5)))
    ax.set_xlim(-1000e3,330e3); ax.set_ylim(-560e3,640e3); ax.set_axis_off(); ax.set_title(t,fontsize=24,fontweight="bold")
fig.text(.5,.02,"温泉地ごとの1年の宿泊客。昭和に多かった13か所だけを比べた。今の数は市町村や県の統計で、数え方は場所ごとに違う。県の形はアドレス・ベース・レジストリと国勢調査の小地域を加工",ha="center",fontsize=11)
fig.tight_layout(rect=(0,.04,1,1)); fig.savefig(O/"01_map_then_now.png"); plt.close()
# 2 順位の入れ替わり
o=sorted(R,key=lambda r:-float(r["old_k"])); n=sorted(R,key=lambda r:-float(r["new_k"]))
fig,ax=plt.subplots(figsize=(12,9),dpi=100)
for r in R:
    a,z=o.index(r)+1,n.index(r)+1; c=UP if z<a-1 else ("#1f5fa8" if z>a+1 else "#8a8f98")
    ax.plot([0,1],[a,z],color=c,lw=5,marker="o",ms=11,solid_capstyle="round")
    ax.text(-.04,a,f"{a}位 {short(r['name'])} {float(r['old_k'])/10:.0f}万人",ha="right",va="center",fontsize=16)
    ax.text(1.04,z,f"{z}位 {short(r['name'])} {float(r['new_k'])/10:.0f}万人",ha="left",va="center",fontsize=16)
ax.set_xlim(-.75,1.75); ax.set_ylim(14,.0); ax.set_axis_off()
ax.text(0,.25,"昭和 (1973〜74年度)",ha="center",fontsize=18); ax.text(1,.25,"いま (2024年)",ha="center",fontsize=18)
fig.text(.5,.02,"昭和に多かった13か所の中の順位。赤は2つ以上上がった所、青は2つ以上下がった所",ha="center",fontsize=12)
fig.tight_layout(rect=(0,.03,1,1)); fig.savefig(O/"02_rank_change.png"); plt.close()
# 3 同じ縮尺の 4 つの温泉街
def km(a,b): return math.hypot((a[0]-b[0])*111,(a[1]-b[1])*111.32*math.cos(math.radians(a[0])))
fig,axs=plt.subplots(2,2,figsize=(12,12.6),dpi=100); S=1000
off={"beppu":(33.2810,131.5030),"atami":(35.0960,139.0745),"kinugawa":(36.8290,139.7150),"kusatsu":(36.6228,138.5965)}
for ax,(k,nm) in zip(axs.flat,[("kinugawa","鬼怒川 川の谷"),("atami","熱海 海辺の斜面"),("beppu","別府 海辺の平地"),("kusatsu","草津 山の湯畑")]):
    g=gpd.read_file(C/f"osm/{k}.geojson"); la,lo=off[k]
    crs=f"+proj=aeqd +lat_0={la} +lon_0={lo} +units=m"; g=g.to_crs(crs); P=g.geom_type.isin(["Polygon","MultiPolygon"]); col=lambda c:g[c] if c in g else gpd.pd.Series(None,index=g.index)
    ax.set_facecolor("#f4f2ec")
    g[P&(col("natural").eq("water")|col("waterway").eq("riverbank"))].plot(ax=ax,color="#a9d3ee")
    coast=g[col("natural").eq("coastline")]
    if len(coast):
        from shapely.ops import polygonize,unary_union; from shapely.geometry import box,Point
        bx=box(-S*1.7,-S*1.7,S*1.7,S*1.7); ps=list(polygonize(unary_union([bx.boundary]+[c.intersection(bx) for c in coast.geometry])))
        sea=[p for p in ps if p.contains(Point(S*1.6,-S*.2)) ]
        gpd.GeoSeries(sea,crs=crs).plot(ax=ax,color="#a9d3ee")
    g[col("highway").isin(["primary","secondary","tertiary","trunk","residential","unclassified"])&~P].plot(ax=ax,color="#ddd7c9",lw=.8)
    bd=g[P&col("building").notna()]; area=bd.area; big=bd[area>=1000]
    hot=g[P&col("tourism").isin(["hotel","guest_house","hostel"])]; hs=big[big.index.isin(hot.index)]
    hp=g[col("tourism").isin(["hotel","guest_house"])&g.geom_type.eq("Point")]
    j=gpd.sjoin(big,hp[["geometry"]],predicate="contains").index if len(hp) else []
    ho=big[big.index.isin(hs.index)|big.index.isin(j)]
    bd[area<1000].plot(ax=ax,color="#c3bcae"); big.plot(ax=ax,color="#8d8576"); ho.plot(ax=ax,color=UP)
    ax.set_xlim(-S,S); ax.set_ylim(-S,S); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(nm,fontsize=20)
    cx=ho.cx[-S:S,-S:S]; print(nm,"2km四方 建物",len(bd.cx[-S:S,-S:S]),"1000m2以上",len(big.cx[-S:S,-S:S]),"うち宿の印",len(cx),"面積の中央値 %.0f"%(cx.area.median() if len(cx) else 0))
    ax.plot([-900,-400],[-900,-900],color="#222",lw=4); ax.text(-650,-860,"500 m",ha="center",fontsize=13)
fig.text(.5,.012,"どの枠も2 km四方。赤は、建坪1,000m²以上で、地図に宿の印がある建物。営業しているかどうかは示していない。 © OpenStreetMap contributors (2026年8月末)",ha="center",fontsize=10.5)
fig.tight_layout(rect=(0,.025,1,1)); fig.savefig(O/"03_four_towns_same_scale.png"); plt.close()
# 4 湯の量と客の数の順位
rows=[]
for l in open(C/"env/e1.txt"):
    t=l.split()
    if t and re.fullmatch(r"(北海道|東京都|京都府|大阪府|.{2,3}県)",t[0]):
        v=[int(x.replace(",","")) if re.fullmatch(r"[\d,]+",x) else 0 for x in t[1:]]; rows.append((t[0],v[12],v[17]))
fig,axs=plt.subplots(1,2,figsize=(14,8),dpi=100); hi={"大分県":UP,"鹿児島県":UP,"青森県":UP,"静岡県":NEW,"神奈川県":NEW}
for ax,i,t,u in((axs[0],1,"湧き出す湯の量","万L/分"),(axs[1],2,"温泉地の宿泊客","万人")):
    s=sorted(rows,key=lambda r:-r[i]); keep=[(j+1,r) for j,r in enumerate(s) if j<8 or r[0] in hi]
    for y,(rk,r) in enumerate(keep):
        ax.barh(y,r[i]/1e4,color=hi.get(r[0],"#c9c5ba")); ax.text(r[i]/1e4,y,f" {r[i]/1e4:,.1f}" if i==1 else f" {r[i]/1e4:,.0f}",va="center",fontsize=14)
    ax.set_yticks(range(len(keep)),[f"{rk}位 {r[0]}" for rk,r in keep],fontsize=15); ax.invert_yaxis(); ax.set_xticks([]); ax.set_title(f"{t} ({u})",fontsize=19); ax.margins(x=.18)
    for sp in ax.spines.values(): sp.set_visible(False)
fig.text(.5,.02,"環境省 令和6年度温泉利用状況。9位より下は、色の付いた県だけを載せた",ha="center",fontsize=12)
fig.tight_layout(rect=(0,.04,1,1)); fig.savefig(O/"04_water_vs_guests.png")
