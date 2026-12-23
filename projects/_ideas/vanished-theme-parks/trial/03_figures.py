"""図 6 枚を out/ に書く。先に 01 と 02 を流す。
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/vanished-theme-parks/trial/03_figures.py
空中写真は国土地理院の地理院タイルを 0.1 秒あけて取り、手元に残して 2 回目からは取らない。
県の形の置き場は環境変数 JP_ADMIN (prefectures.parquet) で渡す。"""
import io,math,os,time,urllib.request
from pathlib import Path
import numpy as np,pandas as pd,geopandas as gpd,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).resolve().parent;O=H/'out';C=H.parents[3]/'tmp/.cache/vanished-theme-parks/tiles'
FP='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; fm.fontManager.addfont(FP); plt.rcParams['font.family']=fm.FontProperties(fname=FP).get_name(); plt.rcParams.update({'font.size':15,'axes.spines.top':False,'axes.spines.right':False})
M=pd.read_csv(O/'measured.csv'); K=['同じ','名前か会社が変わった']; g=lambda s:'残った' if s in K else s
M['g']=M.status.map(g); COL={'残った':'#0072B2','一部だけ残った':'#8E5EA2','閉じた':'#D55E00','休業中 (保留)':'#777777'}; MK={'残った':'o','一部だけ残った':'D','閉じた':'X','休業中 (保留)':'s'}
N=M.g.value_counts()
def save(f,n): f.savefig(O/n,dpi=100,facecolor='white'); plt.close(f)
# 1 全国地図
J=gpd.read_parquet(os.environ['JP_ADMIN']).to_crs(4326); J['geometry']=J.geometry.simplify(.002).buffer(.004)
f=plt.figure(figsize=(16,9)); ax=f.add_axes([.02,.03,.62,.86]); J.plot(ax=ax,color='#E4E4DF',edgecolor='white',lw=.3)
for k in ['残った','閉じた','一部だけ残った','休業中 (保留)']:
    d=M[M.g==k]; ax.scatter(d.lon,d.lat,s=130,c=COL[k],marker=MK[k],edgecolor='white',lw=1.2,zorder=5,label=f'{k} {N[k]}')
ax.set_xlim(128.5,146); ax.set_ylim(30.8,45.7); ax.set_aspect(1/math.cos(math.radians(37))); ax.axis('off'); ax.legend(loc='upper left',fontsize=19,frameon=False)
f.text(.03,.93,'1983 から 1999 年に開いたテーマパーク 61 か所のいま',fontsize=30)
f.text(.66,.70,f'残った 29 / 60 か所\n48 %',fontsize=36,color=COL['残った'],va='center'); f.text(.66,.50,'一部だけ残った 3 か所を足すと 53 %\n休業中の 1 か所は割り算に入れない',fontsize=17,va='center')
f.text(.66,.10,'資料: 各施設の公式サイト、国会会議録、新聞、自治体、\nWikipedia (14 か所は二次資料だけ)\n県の形: 国土数値情報を加工\n2026 年 12 月 24 日の時点',fontsize=13,color='#444'); save(f,'01_map.png')
# 2 人口
f,ax=plt.subplots(figsize=(16,9)); f.subplots_adjust(left=.12,right=.96,top=.80,bottom=.14); rng=np.random.default_rng(3)
for y,k in ((1,'残った'),(0,'閉じた')):
    d=M[M.g==k].sort_values('pop20_50'); v=d.pop20_50/1e4; j=np.tile([-.2,.0,.2,-.1,.1],20)[:len(d)]; ax.scatter(v,y+j,s=150,c=COL[k],marker=MK[k],edgecolor='white',alpha=.9); m=v.median(); ax.plot([m,m],[y-.33,y+.33],c='black',lw=3); ax.text(m,y+.36,f'まん中 {m:.0f} 万人',ha='center',fontsize=18)
    for n,yy,p in zip(d['name'],y+j,v):
        if n in('登別伊達時代村','グリュック王国','ナムコ・ワンダーエッグ','東京ディズニーランド','鎌倉シネマワールド'): ax.annotate(n,(p,yy),xytext=(0,-24),textcoords='offset points',ha='center',fontsize=13)
ax.set_xscale('log'); ax.set_xticks([30,100,300,1000,3000],['30','100','300','1,000','3,000']); ax.minorticks_off(); ax.set_yticks([0,1],['閉じた\n28 か所','残った\n29 か所'],fontsize=20); ax.set_ylim(-.5,1.6); ax.set_xlabel('50 km より近くに住む人 (万人、目盛りは対数)'); ax.grid(axis='x',color='#ddd')
f.text(.03,.92,'まわりの人口は、残ったかどうかとほとんど関係がない',fontsize=30); f.text(.03,.865,'並べ替えの検定で p = 0.79。人が少ない所でも残り、東京のそばでも閉じた',fontsize=17); f.text(.03,.02,'人口: 令和 2 年国勢調査 1 km メッシュ (e-Stat) を加工。一部だけ残った 3 か所と休業中の 1 か所は入れない',fontsize=13,color='#444'); save(f,'02_population.png')
# 3 広さ
d=M[M.area_ha.notna()&M['name'].isin(['ハウステンボス','レオマワールド','東京ディズニーランド','志摩スペイン村','加賀百万石時代村','スペースワールド','長崎オランダ村','倉敷チボリ公園','ネイブルランド','柏崎トルコ文化村','サンリオピューロランド','鎌倉シネマワールド','ウルトラマンランド','日光江戸村'])].sort_values('area_ha',ascending=False)
f=plt.figure(figsize=(16,9)); ax=f.add_axes([.02,.06,.96,.78]); rows=[5,5,4]; y=0; k=0
for c in rows:
    q=d.iloc[k:k+c]; k+=c; top=math.sqrt(q.area_ha.max()*1e4); y-=top; x=0
    for _,r in q.iterrows():
        t=math.sqrt(r.area_ha*1e4); ax.add_patch(plt.Rectangle((x,y),t,t,color=COL[r.g])); ax.text(x,y-30,f"{r['name']}\n{r.area_ha:g} ha",va='top',fontsize=14); x+=max(t,850)+150
    y-=330
ax.set_xlim(-30,6200); ax.set_ylim(y,40); b=0; ax.set_aspect('equal'); ax.axis('off'); ax.plot([5600,6100],[b-20]*2,c='black',lw=4); ax.text(5850,b-60,'500 m',ha='center',va='top',fontsize=16)
f.text(.03,.92,'同じ縮尺で並べた広さ',fontsize=30); f.text(.03,.87,'青は残った、橙は閉じた。形は正方形に直してある',fontsize=17); f.text(.03,.02,'広さ: 各施設の公表値と二次資料。駐車場などを含むかは施設で違う',fontsize=13,color='#444'); save(f,'03_area.png')
# 4 年表
def yr(s,e=False):
    p=[int(q) for q in str(s).split('-')]; return p[0]+((p[1]-.5)/12 if len(p)>1 else .5)
d=M.copy(); d['o']=d.opened.map(yr); d['c']=[yr(c) if isinstance(c,str) else 2026.98 for c in d.closed]; d=d.sort_values('o',ascending=False).reset_index(drop=True)
f,ax=plt.subplots(figsize=(16,15)); f.subplots_adjust(left=.22,right=.97,top=.90,bottom=.05)
for i,r in d.iterrows():
    if r.g=='一部だけ残った': ax.plot([r.c,2026.98],[i,i],c=COL[r.g],lw=3,ls=':')
    ax.barh(i,r.c-r.o,left=r.o,color=COL[r.g],height=.7)
ax.set_yticks(range(len(d)),d['name'],fontsize=12); ax.set_ylim(-.7,len(d)-.3); ax.axvspan(1998,2010,color='#F3E6C8',zorder=0); ax.text(2004,len(d)-.2,'1998 から 2009 年に 22 か所が閉じた',ha='center',fontsize=15); ax.set_xlim(1982,2027.5); ax.xaxis.grid(color='#ddd'); ax.set_axisbelow(True)
f.text(.03,.955,'いつ開いて、いつ閉じたか',fontsize=30); f.text(.03,.925,'青は残った、橙は閉じた、紫は一部だけ残った、灰は休業中。途中の休みは描いていない',fontsize=16); save(f,'04_timeline.png')
# 5 主体とテーマ
f,axs=plt.subplots(1,2,figsize=(16,9)); f.subplots_adjust(left=.13,right=.96,top=.76,bottom=.12,wspace=.45)
for ax,c,o,t in ((axs[0],'maker',['公営','民間','第三セクター'],'だれが造ったか'),(axs[1],'theme',['昔の日本','外国の町や国','作品や遊び','産業や歴史'],'何をテーマにしたか')):
    for i,k in enumerate(o[::-1]):
        x=M[(M[c]==k)&(M.g!='休業中 (保留)')].g.value_counts(); l=0
        for q in ('残った','一部だけ残った','閉じた'):
            n=x.get(q,0)
            if n: ax.barh(i,n,left=l,color=COL[q],edgecolor='white',lw=2,height=.62); ax.text(l+n/2,i,str(n),ha='center',va='center',color='white',fontsize=19); l+=n
    ax.set_yticks(range(len(o)),o[::-1],fontsize=19); ax.set_title(t,fontsize=21,loc='left',pad=14); ax.set_xlabel('か所')
f.text(.03,.92,'残り方の差は、造った人とテーマのほうに出た',fontsize=30); f.text(.03,.865,'青は残った、紫は一部、橙は閉じた。右のテーマの分け方は結果を見た後に作ったので、仮説として扱う',fontsize=17); f.text(.03,.02,'財団などの 2 か所、テーマがその他の 1 か所、休業中の 1 か所は描いていない',fontsize=13,color='#444'); save(f,'05_maker_theme.png')
# 6 空中写真
def tile(l,z,x,y):
    q=C/l/str(z)/str(x)/f'{y}.img'
    if not q.exists():
        time.sleep(.1); q.parent.mkdir(parents=True,exist_ok=True); e='png' if 'nendo' in l else 'jpg'
        q.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}',headers={'User-Agent':'geo-video-factory/1.0'}),timeout=30).read())
    return Image.open(io.BytesIO(q.read_bytes())).convert('RGB')
def patch(l,la,lo,m,px,z=17):
    n=2**z*256; X=(lo+180)/360*n; Y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n; r=m/2/(40075016.7*math.cos(math.radians(la))/n); x0,x1,y0,y1=[int(v//256) for v in(X-r,X+r,Y-r,Y+r)]; I=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
    for x in range(x0,x1+1):
        for y in range(y0,y1+1): I.paste(tile(l,z,x,y),((x-x0)*256,(y-y0)*256))
    return I.crop((int(X-r-x0*256),int(Y-r-y0*256),int(X+r-x0*256),int(Y+r-y0*256))).resize((px,px),Image.LANCZOS)
F=lambda s:ImageFont.truetype(FP,s); px=520; S=[('スペースワールド (北九州市)',33.8728,130.8112,800,[('gazo1',16,'1974-78 年 製鉄所'),('nendophoto2009',17,'2009 年度 営業中'),('seamlessphoto',17,'いま 大きな店')]),('倉敷チボリ公園 (倉敷市)',34.6040,133.7640,650,[('gazo1',16,'1974-78 年 紡績工場'),('nendophoto2007',17,'2007 年度 営業中'),('seamlessphoto',17,'いま 大きな店と公園')]),('山口ニュージーランド村 (美祢市)',34.1168,131.1056,900,[('gazo1',16,'1974-78 年 山と田'),('ort',17,'2007 年より後 閉園の後'),('seamlessphoto',17,'いま 太陽光発電所')])]
for i,(n,la,lo,m,L) in enumerate(S):
    I=Image.new('RGB',(px*3+40,px+110),'white'); q=ImageDraw.Draw(I); q.text((10,6),n,font=F(32),fill='black')
    for j,(l,z,t) in enumerate(L):
        x=10+j*(px+10); I.paste(patch(l,la,lo,m,px,z),(x,56)); q.text((x+10,62),t,font=F(24),fill='white',stroke_width=4,stroke_fill='black')
    b=200/m*px; q.line([(px*3-b,px+36),(px*3,px+36)],fill='white',width=7); q.text((px*3-b/2,px),'200 m',font=F(22),fill='white',stroke_width=4,stroke_fill='black',anchor='mm')
    q.text((10,px+68),'出典: 国土地理院 地理院タイル (国土画像情報、年度別空中写真、全国最新写真) を加工。「いま」は最新の公開写真で、撮った年は場所で違う',font=F(18),fill='#333'); I.convert('P',palette=Image.ADAPTIVE,colors=128).save(O/f'06_aerial_{i+1}.png',optimize=True)
