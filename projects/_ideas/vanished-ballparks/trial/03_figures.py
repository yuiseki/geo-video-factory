"""確認用の地図とグラフ。01_measure.py を先に実行する。リポジトリの根で動かす。
空中写真は地理院タイル (ズーム 17) を 1 枚ずつ間を空けて取り、tmp/.cache/vanished-ballparks/tiles に置く。
球場の外形は、空中写真の上で目で読んだ点 (画素、中心からのずれ)。誤差は 10 m ほどとみる。
"""
import csv, io, json, math, time, urllib.request
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'); plt.rcParams['font.family']='Noto Sans CJK JP'
ROOT=Path(__file__).resolve().parents[4]; H=Path(__file__).resolve().parents[1]; C=ROOT/'tmp/.cache/vanished-ballparks'; O=H/'trial/out'; O.mkdir(exist_ok=True)
EXT={'ort_riku10':'png','ort_USA10':'png','ort_old10':'png','gazo1':'jpg','gazo4':'jpg','seamlessphoto':'jpg'}; ERA={'ort_riku10':'1936〜42年ごろ','ort_USA10':'1945〜50年','ort_old10':'1961〜69年','gazo1':'1974〜78年','gazo4':'1987〜90年','seamlessphoto':'最新の写真'}
def xy(la,lo,z=17): n=2**z; return (lo+180)/360*n*256,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256
def tile(l,x,y):
    p=C/f'tiles/{l}/17/{x}/{y}.{EXT[l]}'
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        try: b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/17/{x}/{y}.{EXT[l]}',timeout=30).read()
        except Exception: b=b''
        p.write_bytes(b); time.sleep(.1)
    try: return Image.open(p).convert('RGB')
    except Exception: return Image.new('RGB',(256,256),(200,200,200))
def patch(l,la,lo,s=400):
    cx,cy=xy(la,lo); x0,y0=cx-s/2,cy-s/2; im=Image.new('RGB',(s,s))
    for X in range(int(x0//256),int((x0+s)//256)+1):
        for Y in range(int(y0//256),int((y0+s)//256)+1): im.paste(tile(l,X,Y),(round(X*256-x0),round(Y*256-y0)))
    return im
S=[('大阪球場',34.6617,135.5017,'gazo1','前: 専売局の工場','なんばパークス',[(-50,-75),(-25,-100),(5,-108),(45,-95),(75,-60),(98,0),(105,30),(85,70),(50,92),(5,98),(-35,85),(-60,50),(-70,0),(-68,-25)]),
('東京スタジアム',35.7360,139.7920,'gazo1','前: 千住製絨所','スポーツセンターと野球場',[(-90,-30),(-70,-95),(-40,-110),(40,-108),(60,-85),(70,-30),(60,35),(35,62),(0,70),(-50,45),(-85,10)]),
('平和台球場',33.5868,130.3857,'gazo1','前: 福岡城、陸軍の連隊','鴻臚館跡の広場',[(-65,-55),(-30,-85),(20,-103),(60,-95),(92,-60),(110,-5),(105,40),(70,75),(20,82),(-30,65),(-62,25),(-70,-10)]),
('後楽園球場',35.7045,139.7534,'ort_old10','前: 東京砲兵工廠の跡','ホテルと広場',[(-90,10),(-85,-40),(-60,-78),(-20,-92),(25,-68),(80,-2),(80,40),(60,85),(15,112),(-30,105),(-65,75)]),
('広島市民球場',34.3968,132.4552,'gazo4','前: 陸軍の練兵場','ひろしまゲートパーク',[(-115,-20),(-112,-70),(-75,-112),(-20,-122),(35,-105),(55,-70),(50,10),(40,45),(5,60),(-30,50),(-95,15)]),
('西宮球場',34.7437,135.3610,'gazo1','開場後 (この年代の写真は無し)','阪急西宮ガーデンズ',[(-175,-40),(-170,-85),(-140,-120),(-95,-132),(-50,-120),(-10,-95),(15,-50),(15,-10),(-10,25),(-40,55),(-90,68),(-130,50),(-165,10)])]
f,ax=plt.subplots(5,3,figsize=(12,20.7)); areas=[]
for i,(n,la,lo,l,before,now,p) in enumerate(S[:5]):
    m=156543.034*math.cos(math.radians(la))/2**17
    a=abs(sum(p[k][0]*p[(k+1)%len(p)][1]-p[(k+1)%len(p)][0]*p[k][1] for k in range(len(p))))/2*m*m; areas.append((n,round(a,-2)))
    for j,(L,t) in enumerate([('ort_riku10' if n in('大阪球場','東京スタジアム','後楽園球場') else 'ort_USA10',before),(l,n),('seamlessphoto','いま: '+now)]):
        q=ax[i,j]; q.imshow(patch(L,la,lo)); X=[200+u for u,_ in p]+[200+p[0][0]]; Y=[200+v for _,v in p]+[200+p[0][1]]; q.plot(X,Y,color='#ffd400',lw=2.4)
        q.set_title(f'{t}\n{ERA[L]}',fontsize=13); q.axis('off')
        if j==0: q.plot([20,20+100/m],[385,385],color='w',lw=4); q.text(20,378,'100 m',color='w',fontsize=11)
f.text(.5,.004,'出典: 国土地理院「地理院タイル (空中写真)」に球場の外形を加筆',ha='center',fontsize=11); f.tight_layout(rect=(0,.012,1,1)); f.savefig(O/'before-after.png',dpi=75); print(areas)  # 西宮は前の年代の写真が無いので図に入れず、面積だけ下で出す
q=S[5][6]; m=156543.034*math.cos(math.radians(S[5][1]))/2**17; print('西宮球場',round(abs(sum(q[k][0]*q[(k+1)%len(q)][1]-q[(k+1)%len(q)][0]*q[k][1] for k in range(len(q))))/2*m*m,-2))
Y=list(csv.DictReader(open(H/'research/by-year.csv'))); y=[int(r['year']) for r in Y]; g=lambda k:[float(r[k]) for r in Y]
f,(a,b)=plt.subplots(1,2,figsize=(16,8))
for k,c,t in [('mean_km_tokyo','#d1495b','東京圏'),('mean_km_kansai','#00798c','関西'),('mean_km','#444','全国')]: a.plot(y,g(k),color=c,lw=3,label=t); a.text(2027,g(k)[-1],t,color=c,fontsize=14,va='center')
a.set_xlim(1951,2034); a.set_ylim(0,26); a.set_title('球団の本拠地は、街の中心から平均で何 km か',fontsize=15); a.set_ylabel('km (直線、球団ごとの平均)'); a.spines[['top','right']].set_visible(False)
R=list(csv.DictReader(open(H/'research/ballparks.csv'))); box=(135.12,135.85,34.47,34.80); pal={'阪急':'#8a2f3b','阪神':'#e0a100','南海':'#2f8f5b','近畿日本':'#c0392b','近鉄':'#c0392b'}
for l in open(C/'osm/rail.geojsonseq'):
    if '"LineString"' not in l: continue
    j=json.loads(l.strip('\x1e\n ')); c=j['geometry']['coordinates']; p=j['properties']
    if p.get('railway')!='rail' or not(box[0]<c[0][0]<box[1] and box[2]<c[0][1]<box[3]): continue
    o=p.get('operator','')+p.get('name',''); col=next((v for k,v in pal.items() if k in o),'#d5d5d5'); b.plot(*zip(*c),color=col,lw=1.6 if col!='#d5d5d5' else .6,zorder=2 if col!='#d5d5d5' else 1)
for r in R:
    lo,la=float(r['lon']),float(r['lat'])
    if box[0]<lo<box[1] and box[2]<la<box[3] and r['name'] in('大阪球場','日生球場','西宮球場','藤井寺球場','甲子園球場'):
        b.plot(lo,la,'o',ms=13,mfc='w' if r['status']=='消滅' else '#111',mec='#111',mew=3,zorder=5); b.annotate(r['name'],(lo,la),xytext=(10,10 if r['name']!='大阪球場' else -20),textcoords='offset points',fontsize=14,zorder=6,bbox=dict(fc='w',ec='none',alpha=.8,pad=1))
b.set_xlim(box[:2]); b.set_ylim(box[2:]); b.set_aspect(1/math.cos(math.radians(34.65))); b.axis('off'); b.set_title('昭和の関西、私鉄の線と 5 つの球場 (白丸は今は無い)\n線路は 2026 年の形',fontsize=15)
f.text(.99,.01,'© OpenStreetMap contributors。本拠地の年は有馬ほか (2014) と NPB の一覧',ha='right',fontsize=10); f.tight_layout(rect=(0,.03,1,1)); f.savefig(O/'distance-and-kansai.png',dpi=85)
