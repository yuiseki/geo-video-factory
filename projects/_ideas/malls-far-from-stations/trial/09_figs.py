"""図を作る。手順: python3 09_figs.py C 都道府県.parquet 字体 (03〜08 の後)。出力: out/*.png"""
import sys,numpy as np,pandas as pd,geopandas as gpd,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
from shapely import Polygon
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).parent));from tiles import crop
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out';FT=sys.argv[3]
fm.fontManager.addfont(FT);plt.rcParams.update({'font.family':fm.FontProperties(fname=FT).get_name(),'font.size':15,'axes.spines.top':False,'axes.spines.right':False})
A=pd.read_csv(O/'malls.csv');A=A[(A.how!='rough')&(A.area>=30000)&(A.era=='N')]
CO=['#2a78d6','#e0a100','#d1431f'];LB=['1 km 以内','1〜2 km','2 km 超'];b=np.digitize(A.d_station,[1000.001,2000.001])
P=gpd.read_parquet(sys.argv[2]).to_crs(4326);P=gpd.GeoDataFrame(geometry=[g for g in P.explode(index_parts=False).geometry.exterior.map(lambda r:Polygon(r).simplify(.005)) if g.area>.002],crs=4326)
f,x=plt.subplots(figsize=(14,12.5));P.plot(ax=x,color='#e9e9e4',edgecolor='#aaa',lw=.5);x.set_xlim(128.5,146);x.set_ylim(30.8,45.7);x.set_aspect(1.25);x.axis('off')
ok=x.inset_axes([.03,.66,.24,.24]);P.plot(ax=ok,color='#e9e9e4',edgecolor='#aaa',lw=.5);ok.set_xlim(126.6,128.4);ok.set_ylim(25.9,27);ok.set_aspect(1.1);ok.set_xticks([]);ok.set_yticks([])
for i in range(3):
    s=A[b==i]
    for q in(x,ok): q.scatter(s.lon,s.lat,s=60,color=CO[i],edgecolor='white',lw=.7,zorder=3+i,label=f'{LB[i]}  {len(s)} 店 ({100*len(s)/len(A):.0f} %)')
x.legend(loc='lower right',title='いちばん近い駅までの直線距離',frameon=False,fontsize=17,title_fontsize=17)
x.set_title(f'2000 年度からの大きな店 (店舗面積 3 万 m² 以上) {len(A)} 店',fontsize=22,loc='left')
f.text(.12,.07,'経済産業省の大店立地法の届出 (2000〜2022 年度)、国土数値情報 鉄道 (2025 年末)、© OpenStreetMap contributors から計算。左上の枠は沖縄島',fontsize=11);f.savefig(O/'map.png',dpi=90,bbox_inches='tight',facecolor='white');plt.close()
E3=[0,300,1000,2000,3000,1e9];L=['300 m 以内','300 m〜1 km','1〜2 km','2〜3 km','3 km 超']
f,ax=plt.subplots(1,2,figsize=(15,7),sharey=True)
for a,(t,g) in zip(ax,(('大都市の 11 都府県',A[A.metro]),('地方の 36 道県',A[~A.metro]))):
    v=pd.cut(g.d_station,E3,labels=L,include_lowest=True).value_counts().reindex(L);p=100*v/len(g);a.bar(L,p,color=[CO[0]]*2+[CO[1]]+[CO[2]]*2,width=.7)
    for i,(q,n) in enumerate(zip(p,v)): a.text(i,q+.8,f'{q:.0f} %\n({n} 店)',ha='center')
    a.set_title(f'{t}  {len(g)} 店\n中央値 {g.d_station.median():,.0f} m',fontsize=19);a.tick_params(axis='x',labelsize=13)
ax[0].set_ylim(0,55);ax[0].set_ylabel('店の割合 (%)');f.suptitle('2000 年度からの大きな店は、駅から何 m にある？ (直線)',fontsize=22);f.tight_layout();f.savefig(O/'distance.png',dpi=90);plt.close()
N=pd.read_csv(O/'counts.csv');f,ax=plt.subplots(2,1,figsize=(14,9),sharex=True)
for a,c,t in zip(ax,('all','over10k'),('新設の届出の全体 (店舗面積 1,000 m² 超)','店舗面積 1 万 m² 超の届出')):
    a.bar(N.fy,N[c],color=['#8a8a85' if y<=2007 else CO[0] for y in N.fy]);a.set_title(t,loc='left');a.axvline(2007.5,color=CO[2],lw=2)
    for y,v in zip(N.fy,N[c]): a.text(y,v,str(v),ha='center',va='bottom',fontsize=12)
ax[0].set_ylim(0,880);ax[1].set_ylim(0,130);ax[1].text(2007.7,112,'2007 年 11 月 30 日\n改正都市計画法の全面施行',color=CO[2]);ax[1].set_xticks(N.fy);ax[1].set_xlabel('届出の年度 (2000 年度は 6 月から)');f.tight_layout();f.savefig(O/'filings.png',dpi=85);plt.close()
S=pd.read_csv(O/'sample.csv').set_index('no');F=ImageFont.truetype(FT,30);G=ImageFont.truetype(FT,20)
W=Image.new('RGB',(1560,1180),'white');d=ImageDraw.Draw(W)
for j,(n,t) in enumerate(((7,'田畑だった場所 (埼玉県羽生市)'),(16,'工場だった場所 (兵庫県伊丹市)'),(12,'埋め立てた場所 (福岡県大牟田市)'))):
    r=S.loc[n];d.text((j*520+5,5),t,font=F.font_variant(size=27),fill='black')
    for k,(l,q) in enumerate((('gazo1','1974〜1978 年'),('seamlessphoto','近年'))):
        im,_=crop(l,r.lon,r.lat,1000,512);y=50+k*545;W.paste(im,(j*520+4,y));d.rectangle([j*520+4,y,j*520+190,y+38],fill='black');d.text((j*520+12,y+5),q,font=G.font_variant(size=24),fill='white')
d.text((5,1142),'出典: 国土地理院「地理院タイル」(国土画像情報 1974〜1978 年、全国最新写真)。1 枚の幅は約 1 km、上が北',font=G,fill='black')
W.save(O/'pairs.jpg',quality=85);W.quantize(96).save(O/'pairs.png',optimize=True);(O/'pairs.jpg').unlink()
