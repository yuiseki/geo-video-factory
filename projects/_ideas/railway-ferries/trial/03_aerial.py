"""港の空中写真を 1961〜69 年、1974〜78 年、いまの 3 時期で横に並べる。
使い方: python3 03_aerial.py OUT_DIR
  国土地理院の地理院タイル ort_old10、gazo1、seamlessphoto (ズーム 16) を 1 枚ずつ順に取る。出典の表示「国土地理院 (地理院タイル)」が要る。
  画像は手元に置き、ここには置かない。"""
import math,urllib.request,io,time,sys
from PIL import Image,ImageDraw
out=sys.argv[1]
S=[("Aomori",40.8315,140.7355),("Hakodate",41.7725,140.7225),("Uno",34.4925,133.9525),("Takamatsu",34.3520,134.0480),("Komorie",33.9260,130.9395),("Shimonoseki",33.9535,130.9330)]
Z=16
def get(l,x,y,e):
    for ee in e:
        try:
            r=urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{Z}/{x}/{y}.{ee}",headers={"User-Agent":"Mozilla/5.0"})
            b=urllib.request.urlopen(r,timeout=20).read();time.sleep(.15);return Image.open(io.BytesIO(b)).convert("RGB")
        except Exception: time.sleep(.15)
    return Image.new("RGB",(256,256),(60,60,60))
L=[("ort_old10",["png"]),("gazo1",["jpg"]),("seamlessphoto",["jpg"])]
N=3
for name,la,lo in S:
    n=2**Z;fx=(lo+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    im=Image.new("RGB",(N*256*3+20,N*256))
    x0,y0=round(fx-N/2),round(fy-N/2)
    for i,(l,e) in enumerate(L):
        for a in range(N):
            for b in range(N): im.paste(get(l,x0+a,y0+b,e),(i*(N*256+10)+a*256,b*256))
    im.save(f"{out}/{name}.jpg",quality=88);print(name)
