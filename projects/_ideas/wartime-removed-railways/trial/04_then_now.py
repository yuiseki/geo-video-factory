"""昔と今の空中写真を並べる。地理院タイル (ort_USA10 = 1945〜50 年、ort_old10 = 1961〜69 年、gazo1 = 1974〜78 年、seamlessphoto = いま)。
使い方: python3 trial/04_then_now.py 経度 緯度 ズーム 1辺の画素 層1,層2 出力.jpg
タイルは tmp/.cache/gsi に残し、2 回目は取りに行かない。1 枚ずつ、0.15 秒あける。
"""
import io, math, os, sys, time, urllib.request
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); GSI = os.path.join(HERE, "../../../../tmp/.cache/gsi")
def tile(l, z, x, y):
    e = "jpg" if l == "seamlessphoto" else "png"; p = f"{GSI}/{l}/{z}/{x}/{y}.{e}"
    if not os.path.exists(p):
        try: b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{e}", timeout=30).read()
        except Exception: b = b""
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(b); time.sleep(0.15)
    b = open(p, "rb").read()
    try: return Image.open(io.BytesIO(b)).convert("RGB")
    except Exception: return None
def view(l, lon, lat, z, px):
    """中心 (lon, lat) の px 四方。昔の層は最大 17 なので、足りない分は引き伸ばす"""
    mz = min(z, 17 if l != "seamlessphoto" else 18); w = px / 2**(z-mz)
    N = 2**mz*256; cx = (lon+180)/360*N; cy = (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*N
    x0, y0 = cx-w/2, cy-w/2; im = Image.new("RGB", (int(w), int(w)), (60, 60, 60)); ok = 0
    for i in range(int(x0//256), int((x0+w)//256)+1):
        for j in range(int(y0//256), int((y0+w)//256)+1):
            t = tile(l, mz, i, j)
            if t: im.paste(t, (int(i*256-x0), int(j*256-y0))); ok += 1
    return im.resize((px, px), Image.LANCZOS), ok
if __name__ == "__main__":
    lon, lat, z, px = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); ls = sys.argv[5].split(",")
    im = Image.new("RGB", (px*len(ls)+10*(len(ls)-1), px), "white")
    for k, l in enumerate(ls):
        v, ok = view(l, lon, lat, z, px); im.paste(v, (k*(px+10), 0)); print(l, ok)
    im.save(sys.argv[6], quality=85)
