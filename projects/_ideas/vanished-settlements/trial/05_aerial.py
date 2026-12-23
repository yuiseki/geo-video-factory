"""代表の場所 (山形県小国町の滝。1970 年に 36 戸が移った) の昔と今の空中写真を並べる。地理院タイル。1 枚ずつ取り、間を空ける。
使い方: python3 05_aerial.py CACHE OUT.png FONT  (昔は ort_USA10 / ort_old10 / gazo1 のうち、写っているもの)"""
import sys,os,time,math,io,urllib.request
from PIL import Image,ImageDraw,ImageFont
C,OUT,FONT=sys.argv[1:4];LAT,LON=37.9451,139.7793;Z,N=15,4
S=[('ort_USA10','png','1945〜50 年ごろ'),('ort_old10','png','1961〜69 年ごろ'),('gazo1','jpg','1974〜78 年ごろ'),('seamlessphoto','jpg','最新の写真')]
n=2**Z;x=(LON+180)/360*n;y=(1-math.asinh(math.tan(math.radians(LAT)))/math.pi)/2*n;x0,y0=int(round(x))-N//2,int(round(y))-N//2
def tile(s,e,i,j):
    p=f'{C}/{s}/{Z}/{i}/{j}.{e}'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        try:b=urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{s}/{Z}/{i}/{j}.{e}',headers={'User-Agent':'geo-research-client'}),timeout=30).read()
        except urllib.error.HTTPError as h:
            if h.code!=404:raise
            b=b''
        open(p,'wb').write(b);time.sleep(.3)
    b=open(p,'rb').read();return Image.open(io.BytesIO(b)).convert('RGBA') if b else None
P=[]
for s,e,l in S:
    im=Image.new('RGB',(256*N,256*N),(60,60,60));k=0
    for i in range(N):
        for j in range(N):
            t=tile(s,e,x0+i,y0+j)
            if t:im.paste(t,(i*256,j*256),t);k+=1
    print(s,k,'/',N*N)
    if k>N*N*.7:P.append((im,l,s))
P=[P[0],P[-1]] if len(P)>2 else P;w=760;f=ImageFont.truetype(FONT,34);g=ImageFont.truetype(FONT,20);o=Image.new('RGB',(w*2+20,w+130),'white');d=ImageDraw.Draw(o)
km=256*N*156543.03*math.cos(math.radians(LAT))/n/1000
for q,(im,l,s) in enumerate(P):o.paste(im.resize((w,w),Image.LANCZOS),(q*(w+20),60));d.text((q*(w+20)+10,8),l,fill='black',font=f)
d.text((10,w+72),f'山形県小国町の滝集落のあたり、{km:.1f} km 四方。出典: 国土地理院 地理院タイル ('+'、'.join(p[2] for p in P)+') をもとに作成',fill='black',font=g);o.quantize(128).save(OUT,optimize=True);print(o.size,os.path.getsize(OUT))
