"""無作為の 40 店 (3 万 m2 以上、2000 年度からの新しい店、種 20261224) の、昔と今の空中写真を並べる。目で前の土地を分けるため。
手順: python3 07_sample.py C。出力: C/sample_*.jpg (上が 1974〜78 年、下が今)、out/sample.csv (分けた結果は research/former-land.csv)
出典: 国土地理院の地理院タイル (gazo1、seamlessphoto)"""
import sys,pandas as pd
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).parent));from tiles import crop
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out'
F=ImageFont.truetype(sys.argv[2],20)
M=pd.read_csv(O/'land.csv');M=M[M.area>=30000].sample(40,random_state=20261224).reset_index(drop=True)
M['no']=M.index+1;M[['no','idx','name','osm_name','pref_now','muni_now','area','how','d_station','l97','l76','lon','lat']].to_csv(O/'sample.csv',index=False)
for p in range(4):
    S=Image.new('RGB',(5*400,2*830),'white');d=ImageDraw.Draw(S)
    for j in range(10):
        r=M.loc[p*10+j];x=(j%5)*400;y=(j//5)*830
        for k,l in enumerate(('gazo1','seamlessphoto')):
            im,got=crop(l,r.lon,r.lat,900,395)
            if l=='gazo1' and got<3:
                for alt in('gazo2','gazo3','gazo4','ort_old10'):
                    im,got=crop(alt,r.lon,r.lat,900,395);l=alt
                    if got>=3: break
            S.paste(im,(x,y+k*400+28));d.ellipse([x+187,y+k*400+28+187,x+207,y+k*400+28+207],outline='red',width=3)
            if k==0: d.text((x+2,y+2),f"{r.no} {r.muni_now} {str(r.osm_name)[:12]} {l}",font=F,fill='black')
    S.save(C/f'sample_{p}.jpg',quality=82)
