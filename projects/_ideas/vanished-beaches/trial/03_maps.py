"""東京湾と大阪湾の、1961 年の名簿に載る海水浴場のいまを地図にする。02_beaches.py のあとに、リポジトリの根で実行する。
昔の海 = 国土調査の土地履歴調査 (明治の 5 万分の 1 地形図の読み取り)、いまの海 = OpenStreetMap。"""
from pathlib import Path
import geopandas as gpd, pandas as pd, shapely, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.patheffects
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D; from matplotlib.patches import Patch
R=Path(__file__).resolve().parents[4]; C=R/'tmp/.cache/vanished-beaches'; H=Path(__file__).resolve().parents[1]
ft=R/'tmp/.cache/fonts/ShipporiAntiqueB1-Regular.ttf'; fm.fontManager.addfont(ft); plt.rcParams['font.family']=fm.FontProperties(fname=ft).get_name()
D=pd.read_csv(H/'research/beaches.csv'); COL={'A':'#d7263d','B':'#f08a00','C':'#0b8f4d','不明':'#777777'}
OFF={'木更津':(12,-4),'千葉 (出洲)':(12,-8),'稲毛':(12,2),'船橋':(-6,16),'谷津遊園':(12,6),'姉ヶ崎':(12,-6),'富津':(12,-14),'本牧三溪園':(12,-6),'間門':(-14,14),'磯子':(-14,4),'屏風ヶ浦':(-14,-6),'富岡':(-14,-4),'金沢八景 (乙舳)':(-14,-4),'猿島':(12,2),'大津馬堀':(-14,-10),'走水':(12,-10),'大森 八幡海岸':(-14,4),'羽田 穴守':(12,-10),'扇島':(12,-10),
'浜寺':(14,2),'大浜':(14,2),'高師浜':(14,-2),'助松':(14,-8),'二色浜':(12,-10),'甲子園':(12,-14),'芦屋':(-6,16),'香櫨園':(0,18),'境浜':(8,-16),'天神浜':(-14,-26),'須磨浦':(-14,14),'舞子ヶ浜':(-6,16)}
for b,E,name,bb,extra in (('tokyo',6677,'東京湾',(139.585,35.225,140.165,35.725),True),('osaka',6674,'大阪湾',(134.985,34.37,135.52,34.775),False)):
    B=gpd.GeoSeries([shapely.box(*bb)],crs=4326).to_crs(E); X0,Y0,X1,Y1=B.total_bounds
    sea=gpd.read_file(C/'osm/sea.gpkg',layer=b).to_crs(E); old=gpd.read_file(C/f'out/oldsea_{b}.gpkg')
    now=sea.union_all(); wat=gpd.read_file(C/f'osm/{b}.water.gpkg').geometry.make_valid().union_all(); BB=B.geometry.iloc[0]; now=now.union(wat); filled=old.geometry.iloc[0].intersection(BB).difference(now.buffer(20)).buffer(-15).buffer(15); filled=shapely.union_all([p for p in shapely.get_parts(filled) if p.area>3e4])
    w=16;h=9; f=plt.figure(figsize=(w,h),dpi=120,facecolor='#f3efe6'); a=f.add_axes([0.0,0.0,.72,1]); a.set_facecolor('#e9e3d5')
    gpd.GeoSeries([filled]).plot(ax=a,color='#f3b8a8'); gpd.GeoSeries([wat.intersection(BB)]).plot(ax=a,color='#9cc9e3'); sea.plot(ax=a,color='#9cc9e3')
    P=D[(D.湾==name)&((D.名簿=='1961')|extra)]; G=gpd.GeoDataFrame(P,geometry=gpd.points_from_xy(P.経度,P.緯度),crs=4326).to_crs(E)
    for _,r in G.iterrows():
        x,y=r.geometry.x,r.geometry.y; m='o' if r.名簿=='1961' else 's'
        a.plot(x,y,m,ms=13,mfc=COL[r.分類],mec='white',mew=2,zorder=5); dx,dy=OFF[r.名前]
        a.annotate(r.名前,(x,y),xytext=(dx,dy),textcoords='offset points',ha='left' if dx>0 else 'right' if dx<0 and dx<-8 else 'center',va='center',fontsize=15,zorder=6,path_effects=[matplotlib.patheffects.withStroke(linewidth=4,foreground='white')])
    cy=(Y0+Y1)/2; hh=(Y1-Y0)/2; ww=hh*(w*.72/h); cx=(X0+X1)/2; a.set_xlim(cx-ww,cx+ww); a.set_ylim(cy-hh,cy+hh); a.set_aspect('equal'); a.axis('off')
    a.plot([cx-ww*.95,cx-ww*.95+10000],[cy-hh*.95]*2,'k-',lw=4); a.text(cx-ww*.95,cy-hh*.925,'10 km',fontsize=13)
    N=P[P.名簿=='1961'].分類.value_counts(); n=len(P[P.名簿=='1961'])
    f.text(.735,.90,f'{name}の海水浴場',fontsize=27); f.text(.735,.845,f'1961 年版の名簿に載る {n} か所のいま',fontsize=16)
    hs=[Line2D([],[],marker='o',ls='',ms=14,mfc=COL['A'],mec='w',label=f"場所が陸の中になった  {N.get('A',0)}"),Line2D([],[],marker='o',ls='',ms=14,mfc=COL['B'],mec='w',label=f"浜は残り、海水浴場は終わった  {N.get('B',0)}"),Line2D([],[],marker='o',ls='',ms=14,mfc=COL['C'],mec='w',label=f"いまも開くか、戻った  {N.get('C',0)}")]
    if N.get('不明',0): hs.append(Line2D([],[],marker='o',ls='',ms=14,mfc=COL['不明'],mec='w',label=f"確かめられない  {N['不明']}"))
    if extra: hs.append(Line2D([],[],marker='s',ls='',ms=12,mfc=COL['A'],mec='w',label='名簿の前に終わったか、名簿に無い 3 か所'))
    hs+=[Patch(fc='#f3b8a8',label='明治の海で、いまは陸'),Patch(fc='#9cc9e3',label='いまの海と川と水路')]
    f.legend(handles=hs,loc='upper left',bbox_to_anchor=(.728,.80),fontsize=13,frameon=False,labelspacing=1.0)
    note='名簿: 観光施設便覧 1961 年版\n (日本観光協会、国立国会図書館)\n明治の海: 国土調査 土地履歴調査 (国土交通省)\nいまの海: © OpenStreetMap contributors\n位置は町名や施設からの見当で、数百 m ずれる所がある'
    if extra: note+='\n姉ヶ崎から富津の明治の海は図幅の外'
    f.text(.735,.05,note,fontsize=10.5,linespacing=1.6)
    f.savefig(H/f'trial/out/map_{b}.png'); print(b,N.to_dict(),round(filled.area/1e6,1),'km2 (この図の中)')
