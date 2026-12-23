"""代表の所の空中写真。左は近く、右は広く (赤 = 狭い区間、青 = ほかの国道)。
使い方: python3 11_places.py runs.parquet PHOTO_CACHE OUT_DIR"""
import sys,importlib,os,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
import pandas as pd
from PIL import Image,ImageDraw,ImageFont
m=importlib.import_module('07_sample_photos')
d=pd.read_parquet(sys.argv[1]);O=sys.argv[3]
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
P=[('r439','国道439号 高知県',133.00882,33.37851),('r425','国道425号 奈良県',135.69999,33.96510),
   ('r480','国道480号 鍋谷峠 (大阪府と和歌山県の境)',135.4725,34.3560)]
for k,t,lo,la in P:
    W=Image.new('RGB',(1640,860),'white')
    for j,(w,z) in enumerate(((5000,14),(5000,14)) if k=='r480' else ((160,18),(900,16))):
        im=m.crop(lo,la,w,800,z);g=ImageDraw.Draw(im);q=800/w
        if j:
            mx=111320*math.cos(math.radians(la));s=d[(abs(d.lon-lo)*mx<w/2)&(abs(d.lat-la)*110950<w/2)]
            for p in s.itertuples():
                x=400+(p.lon-lo)*mx*q;y=400-(p.lat-la)*110950*q;c='#ff2020' if p.keep else '#30a0ff';g.ellipse((x-4,y-4,x+4,y+4),fill=c)
        b=20 if w<200 else (1000 if w>2000 else 200);g.rectangle((20,770,20+b*q,778),fill='white');g.text((20,738),f'{b} m',font=F,fill='white',stroke_width=2,stroke_fill='black')
        W.paste(im,(10+j*820,50))
    g=ImageDraw.Draw(W);g.text((10,8),t+'  出典: 国土地理院 全国最新写真 (シームレス)、© OpenStreetMap contributors',font=F,fill='black');W.save(f'{O}/photo-{k}.png')
    n=d[(abs(d.lon-lo)<.004)&(abs(d.lat-la)<.004)];print(t,n.ref.value_counts().to_dict(),n.keep.mean())
