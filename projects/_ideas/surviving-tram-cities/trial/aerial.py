"""消えた街の線路を、地理院の年代別空中写真で時代順に並べる。
再現: リポジトリの根で python3 projects/_ideas/surviving-tram-cities/trial/aerial.py
タイルは tmp/.cache/surviving-tram-cities/tiles/ に置く。1 枚ずつ、間を空けて取る。出典表示: 国土地理院 年代別の写真
"""
import math,time,urllib.request
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
C=Path('tmp/.cache/surviving-tram-cities/tiles');O=Path(__file__).parent/'out'
P={'岐阜 徹明町':(35.4173,136.7594),'金沢 武蔵ヶ辻':(36.5716,136.6559),'仙台 駅前':(38.2607,140.8800),'福岡 天神':(33.5911,130.3988),'呉 本通':(34.2480,132.5665)}
L=[('ort_USA10','png','1945-50年'),('ort_old10','png','1961-69年'),('gazo1','jpg','1974-78年'),('seamlessphoto','jpg','いま')]
def tile(l,e,z,x,y):
    p=C/l/str(z)/str(x)/f'{y}.{e}'
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        try:b=urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}',headers={'User-Agent':'geo-research/1.0'}),timeout=30).read()
        except urllib.error.HTTPError as h:
            if h.code!=404: raise
            b=b''
        p.write_bytes(b);time.sleep(.15)
    return Image.open(p).convert('RGB') if p.stat().st_size else Image.new('RGB',(256,256),(90,90,90))
def patch(l,e,la,lo,z=17,s=460):
    n=2**z*256;cx=(lo+180)/360*n;cy=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n;x0,y0=cx-s/2,cy-s/2
    im=Image.new('RGB',(s,s))
    for X in range(int(x0//256),int((x0+s)//256)+1):
        for Y in range(int(y0//256),int((y0+s)//256)+1): im.paste(tile(l,e,z,X,Y),(round(X*256-x0),round(Y*256-y0)))
    return im
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc',24)
W=Image.new('RGB',(470*4,470*len(P)),'white')
for j,(n,q) in enumerate(P.items()):
    for i,(l,e,t) in enumerate(L):
        im=patch(l,e,*q);d=ImageDraw.Draw(im);d.rectangle((0,0,460,34),fill='black');d.text((6,0),n+' '+t,font=F,fill='white');W.paste(im,(470*i,470*j))
W.save(O/'aerial.png')
