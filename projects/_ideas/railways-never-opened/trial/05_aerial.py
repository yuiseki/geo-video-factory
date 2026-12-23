"""代表の 4 か所の、昔と今の空中写真を並べる。リポジトリの直下で python3 projects/_ideas/railways-never-opened/trial/05_aerial.py
タイルは tmp/.cache/railways-never-opened/tiles/ に置き、1 枚ずつ間を空けて取る。出典の表示: 国土地理院。
場所と黄色い線は OpenStreetMap に未成線として登録された線 (tmp/.cache/railways-never-opened/rail.geojsonl。
osmium で japan-260831.osm.pbf から railway=abandoned、razed を抜き出した物)。線は「いま」の写真だけに重ねる。
"""
import json,math,time,urllib.error,urllib.request
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
H=Path(__file__).parent; C=Path('tmp/.cache/railways-never-opened/tiles'); W,HH=900,700
P=[('gojo','阪本線 (五新線) 吉野川の手前 (奈良県五條市)',135.694,34.3455,16),('karatsu','呼子線 (佐賀県唐津市)',129.9185,33.5357,16),
('soudukyo','岩日北線 (山口県岩国市)',131.9917,34.3185,16),('utanobori','美幸線 (北海道枝幸町)',142.5000,44.8118,15)]
O=[('gazo1','jpg','1974〜78 年'),('gazo2','jpg','1979〜83 年'),('gazo3','jpg','1984〜86 年'),('gazo4','jpg','1987〜90 年')]
def tile(l,e,z,x,y):
    p=C/l/str(z)/str(x)/f'{y}.{e}'
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        try: b=urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}',headers={'User-Agent':'geo-research/1.0'}),timeout=30).read()
        except urllib.error.HTTPError as h:
            if h.code!=404: raise
            b=b''
        p.write_bytes(b); time.sleep(.2)
    return Image.open(p).convert('RGB') if p.stat().st_size else None
def view(l,e,lon,lat,z):
    n=2**z*256; x0=int((lon+180)/360*n-W/2); y0=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-HH/2)
    im=Image.new('RGB',(W,HH),(90,90,90)); m=t=0
    for x in range(x0//256,(x0+W)//256+1):
        for y in range(y0//256,(y0+HH)//256+1):
            i=tile(l,e,z,x,y); t+=1; m+=i is None
            if i: im.paste(i,(x*256-x0,y*256-y0))
    return im,m/t
R=[json.loads(l.strip('\x1e\n')) for l in open(C.parent/'rail.geojsonl')]
R=[f['geometry']['coordinates'] for f in R if f['properties'].get('railway') in ('abandoned','razed')]
def line(im,lon,lat,z):
    q=lambda x,y:((x+180)/360*2**z*256,(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*2**z*256)
    c=q(lon,lat); d=ImageDraw.Draw(im)
    for g in R:
        if abs(g[0][0]-lon)<.3 and abs(g[0][1]-lat)<.3: d.line([(a-c[0]+W/2,b-c[1]+HH/2) for a,b in (q(*v[:2]) for v in g)],fill=(255,225,0),width=5)
    return im
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',s)
for k,t,lon,lat,z in P:
    s=Image.new('RGB',(W*2+20,HH+110),'white'); d=ImageDraw.Draw(s); d.text((10,8),t,font=F(34),fill=(30,30,30))
    v=[(*view(l,e,lon,lat,z),n) for l,e,n in O]; b=min(v,key=lambda q:q[1]); print(k,[(q[2],round(q[1],2)) for q in v],b[2])
    for i,(im,n) in enumerate(((b[0],b[2]),(line(view('seamlessphoto','jpg',lon,lat,z)[0],lon,lat,z),'いま'))):
        s.paste(im,(i*(W+20),64)); d.rectangle((i*(W+20),64,i*(W+20)+230,112),fill=(0,0,0)); d.text((i*(W+20)+10,68),n,font=F(30),fill='white')
    m=156543.03*math.cos(math.radians(lat))/2**z; L=500/m; d.line((W-20-L,HH+44,W-20,HH+44),fill='white',width=6); d.text((W-20-L,HH+2),'500 m',font=F(26),fill='white')
    d.text((10,HH+72),'出典: 国土地理院  黄色い線: © OpenStreetMap contributors',font=F(22),fill=(80,80,80))
    s.resize((1000,445),Image.LANCZOS).save(H/f'out/aerial_{k}.png',optimize=True)
