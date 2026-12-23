"""代表 4 か所の昔と今の空中写真を並べる。国土地理院の地理院タイル (年代別の写真と最新の写真)。リポジトリの根で実行する。
タイルを取る tiles.py と photo.py は tmp/.cache/vanished-beaches/ に置く (tmp/.cache/garbage-land-tokyo-bay/ の写し)。"""
import sys; from pathlib import Path
R=Path(__file__).resolve().parents[4]; C=R/'tmp/.cache/vanished-beaches'; H=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(C))
from photo import mosaic; from PIL import Image,ImageDraw,ImageFont
F=lambda s: ImageFont.truetype(str(R/'tmp/.cache/fonts/ShipporiAntiqueB1-Regular.ttf'),s)
A={'inage':('稲毛 (千葉市)',(140.052,35.644,140.092,35.614),15,(140.0815,35.6353)),'ohama':('大浜 (堺市)',(135.436,34.593,135.472,34.566),15,(135.458,34.580)),'honmoku':('間門と三溪園 (横浜市)',(139.636,35.427,139.672,35.400),15,(139.655,35.417)),'koshien':('甲子園浜 (西宮市)',(135.332,34.726,135.368,34.699),15,(135.354,34.712))}
for k,(t,b,z,p) in A.items():
    o=mosaic('ort_USA10',z,b[0],b[1],b[2],b[3],'png'); n=mosaic('seamlessphoto',z,b[0],b[1],b[2],b[3],'jpg'); W=940; h=round(W*o.size[1]/o.size[0]); S=Image.new('RGB',(1900,h+130),'#f7f4ec')
    d=ImageDraw.Draw(S); d.text((20,16),t,font=F(46),fill='#222')
    for i,(im,s) in enumerate(((o,'1945 から 1950 年ごろ'),(n,'いま'))):
        S.paste(im.resize((W,h)),(i*960,85)); d.text((i*960+16,95),s,font=F(38),fill='white',stroke_width=4,stroke_fill='black')
        x=i*960+(p[0]-b[0])/(b[2]-b[0])*W; y=85+(b[1]-p[1])/(b[1]-b[3])*h; d.ellipse([x-26,y-26,x+26,y+26],outline='#ffdd00',width=6)
    d.text((20,h+95),'出典: 国土地理院 地理院タイル (年代別の空中写真、全国最新写真)。丸は海水浴場のあった見当。黒と白は写真の無い範囲',font=F(22),fill='#444'); S.save(H/f'trial/out/photo_{k}.jpg',quality=80)
