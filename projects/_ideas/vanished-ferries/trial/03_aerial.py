"""フェリー乗り場の跡の空中写真を、昔 2 時期といまで横に並べる。
使い方: python3 03_aerial.py 出力フォルダ
地理院タイル (ort_old10 = 1961〜69年、gazo1 = 1974〜78年、seamlessphoto = いま) を 1 枚ずつ順に取る。
画像の下に「出典: 国土地理院 (地理院タイル)」を焼き込む。写真は手元のデータ置き場に置き、選んだ物だけ trial/out へ入れる。"""
import io, math, sys, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
S = [("higashikobe", "神戸市東灘区青木 (東神戸フェリーセンターの跡)", 34.7142, 135.2840, 17),
     ("horie", "松山市堀江町 (呉へのフェリーの乗り場の跡)", 33.9087, 132.7473, 17),
     ("akashi", "明石港 (淡路島の岩屋へのフェリーの乗り場の跡)", 34.6440, 134.9880, 17),
     ("tadotsu", "多度津港 (福山へのフェリーの乗り場の跡)", 34.2780, 133.7520, 17)]
L = [("ort_old10", "png", "1961〜69年"), ("gazo1", "jpg", "1974〜78年"), ("seamlessphoto", "jpg", "いま")]
N = 3
def get(l, z, x, y, e):
    try:
        r = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}", headers={"User-Agent": "Mozilla/5.0"})
        return Image.open(io.BytesIO(urllib.request.urlopen(r, timeout=20).read())).convert("RGB")
    except Exception:
        return Image.new("RGB", (256, 256), (60, 60, 60))
    finally:
        time.sleep(.15)
want = sys.argv[2:]
for key, title, la, lo, z in S:
    if want and key not in want: continue
    n = 2**z; fx = (lo+180)/360*n; fy = (1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    W = N*256; im = Image.new("RGB", (W*3+20, W+110), "white"); d = ImageDraw.Draw(im)
    x0, y0 = round(fx-N/2), round(fy-N/2)
    d.text((10, 4), title, font=ImageFont.truetype(FONT, 34), fill="black")
    for i, (l, e, lab) in enumerate(L):
        for a in range(N):
            for b in range(N): im.paste(get(l, z, x0+a, y0+b, e), (i*(W+10)+a*256, 56+b*256))
        d.rectangle((i*(W+10), 56, i*(W+10)+250, 110), fill="black"); d.text((i*(W+10)+10, 58), lab, font=ImageFont.truetype(FONT, 34), fill="white")
    d.text((10, W+64), "出典: 国土地理院 (地理院タイル) の空中写真を並べて作成", font=ImageFont.truetype(FONT, 28), fill="black")
    im.save(OUT/f"{key}.jpg", quality=85); print(key)
