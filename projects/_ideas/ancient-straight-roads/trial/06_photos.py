"""昔と今の空中写真を並べて trial/out/ に出す。昔の写真には何も重ねない (跡を自分の目で見られるように)。
  python3 projects/_ideas/ancient-straight-roads/trial/06_photos.py <jp-admin-2026-09 の municipalities.parquet> [名前 ...] [--try 出力フォルダ]
地理院タイルを 1 枚ずつ 0.15 秒空けて取り、tmp/.cache/ancient-straight-roads/tiles/ に置く
"""
import sys, time, math, pathlib, urllib.request, urllib.error, io
from PIL import Image, ImageDraw, ImageFont
T = pathlib.Path("tmp/.cache/ancient-straight-roads/tiles"); O = pathlib.Path("projects/_ideas/ancient-straight-roads/trial/out"); F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
EXT = {"ort_USA10": ("png", "1945〜50年"), "ort_old10": ("png", "1961〜69年"), "gazo1": ("jpg", "1974〜78年"), "seamlessphoto": ("jpg", "いま"), "std": ("png", "標準地図"), "slopemap": ("png", "傾斜")}
def tile(l, z, x, y):
    p = T / f"{l}-{z}-{x}-{y}"
    if not p.exists():
        time.sleep(.15)
        try: p.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{EXT[l][0]}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            p.write_bytes(b"")
    b = p.read_bytes(); return Image.open(io.BytesIO(b)).convert("RGBA") if b else Image.new("RGBA", (256, 256), "#ddd")
def px(lon, lat, z): n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def photo(l, z, lon, lat, w, h):
    X, Y = px(lon, lat, z); x0, y0 = int(X - w / 2), int(Y - h / 2); im = Image.new("RGB", (w, h), "#ddd")
    for tx in range(x0 // 256, (x0 + w) // 256 + 1):
        for ty in range(y0 // 256, (y0 + h) // 256 + 1): t = tile(l, z, tx, ty); im.paste(t, (tx * 256 - x0, ty * 256 - y0), t)
    return im
# 名前: (経度, 緯度, z, 昔の写真, 題, 境を描くか)
S = {"tokorozawa": (139.44882, 35.8353, 16, "ort_old10", "埼玉県所沢市: 市の境が、細い帯で北へ飛び出している", "border"),
     "tosu": (130.5420, 33.3830, 15, "ort_old10", "佐賀県鳥栖市と福岡県小郡市: 田んぼの中のまっすぐな県境", "border"),
     "shogun": (140.0440, 36.6943, 15, "ort_old10", "栃木県さくら市と那須烏山市: 山の中のまっすぐな市境 (将軍道)", "border"),
     "musashi": (139.4700, 35.6985, 17, "ort_old10", "東京都国分寺市泉町"), "naniwa": (135.5270, 34.5835, 15, "ort_old10", "大阪府堺市と松原市: まっすぐ南北にのびる市境 (難波大道)", "border")}
def borders(im, lon, lat, z, w, h, ox, oy):
    import geopandas as gpd, shapely
    global M
    if "M" not in globals(): M = gpd.read_parquet(ADMIN)
    X, Y = px(lon, lat, z); dl = 360 / (256 * 2 ** z); box = shapely.box(lon - w * dl, lat - h * dl, lon + w * dl, lat + h * dl); d = ImageDraw.Draw(im)
    for g in M[M.intersects(box)].geometry:
        g = [shapely.Polygon(q.exterior) for q in shapely.get_parts(g) if not q.buffer(-1.5e-4).is_empty]  # 細い切れ端の面と穴は描かない
        for p in shapely.get_parts(shapely.intersection([q.boundary for q in g], box)):
          for p in shapely.get_parts(p):
            c = [px(*q, z) for q in shapely.get_coordinates(p)]; c = [(x - X + w / 2 + ox, y - Y + h / 2 + oy) for x, y in c]; d.line(c, fill="#ffd400", width=4)
def pair(k, out, W=760, H=900):
    lon, lat, z, old, title = S[k][:5]; im = Image.new("RGB", (W * 2 + 20, H + 110), "white"); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(F, s)
    for i, l in enumerate((old, "seamlessphoto")): im.paste(photo(l, z, lon, lat, W, H), (i * (W + 20), 60)); d.rectangle((i * (W + 20), 60, i * (W + 20) + 175, 104), fill="white"); d.text((i * (W + 20) + 8, 63), EXT[l][1], font=f(28), fill="black")
    if "border" in S[k]: r = Image.new("RGB", (W, H)); r.paste(im.crop((W + 20, 60, 2 * W + 20, 60 + H))); borders(r, lon, lat, z, W, H, 0, 0); im.paste(r, (W + 20, 60)); d.rectangle((W + 20, 60, W + 330, 104), fill="white"); d.text((W + 28, 63), "いま (黄色は市の境)", font=f(28), fill="black")
    d.text((4, 6), title, font=f(34), fill="black"); m = 156543.03 * math.cos(math.radians(lat)) / 2 ** z; b = 500 / m; d.line((W - 30 - b, H + 40, W - 30, H + 40), fill="white", width=8); d.text((W - 30 - b, H - 2), "500 m", font=f(26), fill="white", stroke_width=2, stroke_fill="black")
    d.text((4, H + 70), "出典: 国土地理院 地理院タイル (空中写真 " + EXT[old][1] + "、全国最新写真)" + (" 市の境: jp-admin-2026-09 (CC BY 4.0)" if "border" in S[k] else ""), font=f(22), fill="#333"); im.save(out / f"{k}.jpg", quality=86)
if __name__ == "__main__":
    ADMIN = sys.argv[1]; a = sys.argv[2:]; out = O
    if "--try" in a: i = a.index("--try"); out = pathlib.Path(a[i + 1]); out.mkdir(exist_ok=True); del a[i:i + 2]
    for k in a or S: pair(k, out)
