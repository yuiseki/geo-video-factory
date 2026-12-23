"""昔と今の空中写真を並べる。手順: python3 trial/04_photos.py  (地理院タイルを 1 枚ずつ取り、gsi/ に残す)
出典: 国土地理院 地理院タイル (国土画像情報 1974〜1978 年、全国最新写真) を加工。写真から分かるのは建物と駐車場の跡で、店の名前は分からない。
"""
import sys,gsi
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
O=Path(__file__).parent/"out"; F=next(Path("/usr/share/fonts").rglob("NotoSansCJK-Bold.ttc"))
f=lambda s:ImageFont.truetype(str(F),s)
def pair(name,lat,lon,m,title,l,r,old="74-78",z=17,note=""):
    W=Image.new("RGB",(1640,960),"white");d=ImageDraw.Draw(W);d.text((20,12),title,font=f(34),fill="black")
    for k,(y,t) in enumerate([(old,l),("now",r)]):
        im=gsi.crop(y,lat,lon,m,800,z); W.paste(im,(10+k*820,80)); d.rectangle((10+k*820,80,330+k*820,130),fill="white"); d.text((20+k*820,82),t,font=f(32),fill="black")
    d.text((20,890),"出典: 国土地理院 地理院タイル (国土画像情報、全国最新写真) を加工"+note,font=f(24),fill="black")
    W.save(O/f"{name}.jpg",quality=82)
pair("photo-oshamambe",42.4935,140.3603,600,"北海道 長万部町 国道5号ぞい (町の資料の「ドライブイン街」のあたり)","1970年代の後半","最近の写真")
pair("photo-phoenix",31.7692,131.4786,400,"宮崎市 海ぞいの道 フェニックスドライブインから道の駅へ","1970年代の後半","最近の写真")
