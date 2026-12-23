"""確認用の図を作る。01_along_line.py のあとに、リポジトリの根で実行する。

out/map.png       園の位置と、起点からの線路の距離
out/closing.png   閉園の年と、子どもの数・乗用車の台数・東京ディズニーランドの開園
out/aerial.png    6 か所の年代別の空中写真 (同じ縮尺)
空中写真は国土地理院の地理院タイル (年代別の写真、全国最新写真)。1 枚ずつ 0.1 秒あけて取り、手元に残して二度取らない。
海岸線は地理院タイルの淡色地図でなく、点だけで見る確認用。本編の地図は作り直す。
"""
import csv, json, math, time, urllib.request, io
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
R=Path(__file__).resolve().parents[4]; H=Path(__file__).resolve().parent; C=R/'tmp/.cache/railway-amusement-parks'
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'); plt.rcParams['font.family']='Noto Sans CJK JP'
P=list(csv.DictReader(open(H/'out/along_line.csv')))
# 1 地図
def tile(layer,z,x,y,ext):
    f=C/'tiles'/layer/str(z)/str(x)/f'{y}.{ext}'
    if not f.exists():
        f.parent.mkdir(parents=True,exist_ok=True); time.sleep(.1)
        try: b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}',timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code!=404: raise
            b=b''
        f.write_bytes(b)
    b=f.read_bytes(); return Image.open(io.BytesIO(b)).convert('RGBA') if b else None
def px(lat,lon,z):
    n=256*2**z; s=math.sin(math.radians(lat)); return (lon+180)/360*n,(.5-math.log((1+s)/(1-s))/(4*math.pi))*n
def patch(layers,lat,lon,z,w,h):
    cx,cy=px(lat,lon,z); x0,y0=int(cx-w/2),int(cy-h/2); im=Image.new('RGB',(w,h),(225,225,225))
    for layer,ext in layers:
        for tx in range(x0//256,(x0+w)//256+1):
            for ty in range(y0//256,(y0+h)//256+1):
                t=tile(layer,z,tx,ty,ext)
                if t: im.paste(t,(tx*256-x0,ty*256-y0),t)
    return im
COL={'消えた':'#c0392b','形を変えた':'#d68910','残る':'#1e8449'}
fig,ax=plt.subplots(1,3,figsize=(21,8.5))
for a,(t,lat,lon,z,w,h) in zip(ax,[('全国',35.0,135.4,7,1500,900),('関西',34.67,135.50,10,760,900),('東京のまわり',35.72,139.72,10,760,900)]):
    im=patch([('pale','png')],lat,lon,z,w,h).convert('L'); x0,y0=px(lat,lon,z); a.imshow(im,cmap='gray',alpha=.45,vmin=0,vmax=255)
    for o in P:
        if not o['lat']: continue
        x,y=px(float(o['lat']),float(o['lon']),z); x+=w/2-x0; y+=h/2-y0
        if not(0<x<w and 0<y<h): continue
        a.scatter(x,y,s=90,c=COL[o['status']],edgecolors='white',zorder=3)
        if t!='全国' or not(134.6<float(o['lon'])<136.2 or 139<float(o['lon'])<140.4):
            n=o['name'].split('→')[0].split(' (')[0]; a.annotate(n+(f" {float(o['km']):.0f}km" if o['km'] else ''),(x,y),(5,5),textcoords='offset points',fontsize=8.5,zorder=4)
    a.set_title(t,fontsize=18); a.axis('off')
fig.suptitle('私鉄が開いた・経営した遊園地 (確かめた 40 園のうち位置を置いた 37 園)  赤 消えた  橙 形を変えて残る  緑 いまも遊園地   数字は起点の駅からの線路の距離\n地理院タイル (淡色地図) を加工',fontsize=14)
fig.tight_layout(rect=(0,0,1,.95)); fig.savefig(H/'out/map.png',dpi=90); plt.close()
# 2 閉園の年
cl=sorted(int(o['close']) for o in P if o['close']); print('閉園の年',cl)
for a,b in[(1910,1919),(1940,1950),(1951,1982),(1983,1989),(1990,1999),(2000,2004),(2005,2026)]: print(a,b,sum(a<=x<=b for x in cl))
car={}
import re
for l in open(C/'stat/car.txt'):
    m=re.search(r'（(\d{4})年）\s+([\d,]+)',l)
    if m: car[int(m[1])]=int(m[2].replace(',',''))/1e4
fig,(a,b)=plt.subplots(2,1,figsize=(13,8),sharex=True); n={}
for y in cl: n[y]=n.get(y,0)+1; a.scatter(y,n[y],s=130,c='#c0392b')
a.axvline(1983.3,c='#2471a3',ls='--'); a.text(1983.8,3.5,'1983年4月 東京ディズニーランド',color='#2471a3',fontsize=12)
a.set_ylim(0,4); a.set_yticks([1,2,3]); a.set_ylabel('その年に閉じた園の数'); a.set_title('私鉄の遊園地が閉じた年 (閉園の年がわかる 27 園)',fontsize=16)
b.plot(list(car),list(car.values()),c='#555'); b.set_ylabel('乗用車の台数 (万台)'); b.axvline(1983.3,c='#2471a3',ls='--'); b.axvline(1982,c='#1e8449',ls=':'); b.text(1981.5,5200,'1982年から\n子どもの数が減り続ける',ha='right',color='#1e8449',fontsize=12)
b.set_xlabel('自動車検査登録情報協会「自動車保有台数の推移」(3月末、軽自動車を含む)、総務省統計局「我が国のこどもの数」')
fig.tight_layout(); fig.savefig(H/'out/closing.png',dpi=90); plt.close()
# 3 空中写真
SITE=[('宝塚 (2003年閉園)',34.8078,135.3440),('あやめ池 (2004年閉園)',34.6995,135.7600),('谷津 (1982年閉園)',35.6815,140.0065),('向ヶ丘 (2002年閉園)',35.6100,139.5725),('二子玉川 (1985年閉園)',35.6110,139.6295),('千里山 (1950年ごろ閉園)',34.7712,135.5072)]
ER=[('1945〜50年ごろ',[('ort_riku10','png'),('ort_old10','png'),('ort_USA10','png')]),('1974〜78年ごろ',[('gazo1','jpg')]),('いま',[('seamlessphoto','jpg')])]
fig,ax=plt.subplots(3,6,figsize=(24,13))
for i,(nm,la,lo) in enumerate(SITE):
    for j,(e,L) in enumerate(ER):
        z=16; m=1000/(156543.03*math.cos(math.radians(la))/2**z); s=int(m)
        a=ax[j][i]; a.imshow(patch(L,la,lo,z,s,s)); a.set_xticks([]); a.set_yticks([])
        if j==0: a.set_title(nm,fontsize=17)
        if i==0: a.set_ylabel(e,fontsize=16)
        a.plot([s*.05,s*.25],[s*.95]*2,c='yellow',lw=4); a.text(s*.05,s*.92,'200m',color='yellow',fontsize=11)
fig.suptitle('私鉄の遊園地の跡 (どれも 1 辺 1 km、上が北)   国土地理院の年代別の空中写真を加工   上の段の撮影の抜けは 1936〜42 年か 1961〜69 年の写真で補った',fontsize=15)
fig.tight_layout(); fig.savefig(H/'out/aerial.png',dpi=75)
