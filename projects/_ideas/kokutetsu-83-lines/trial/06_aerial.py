"""線路の跡の、昔と今の空中写真を並べる。
再現: リポジトリの根で python3 projects/_ideas/kokutetsu-83-lines/trial/06_aerial.py
タイルは tmp/.cache/kokutetsu-83-lines/tiles/ に置く。1 枚ずつ、間を空けて取る。出典の表示: 国土地理院 (年代別の写真、全国最新写真)
1974〜78 年の写真 (gazo1) が無い所は、1984〜86 年 (gazo3)、1961〜69 年 (ort_old10) の順に探す。
"""
import json, math, sys, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

H = Path(__file__).resolve().parents[1]
C = H.parents[2] / "tmp/.cache/kokutetsu-83-lines"
S = json.load(open(C / "stations.json"))
P = [("志布志線、大隅線 志布志駅のまわり (鹿児島県)", "志布志線", "志布志駅"), ("勝田線 志免駅のまわり (福岡県)", "勝田線", "志免駅"),
     ("佐賀線 筑後若津駅と筑後川の橋 (福岡県、佐賀県)", "佐賀線", "筑後若津駅"), ("広尾線 幸福駅 (北海道)", "広尾線", "幸福駅"),
     ("名寄本線、湧網線 中湧別駅 (北海道)", "名寄本線", "中湧別駅"), ("倉吉線 打吹駅 (鳥取県)", "倉吉線", "打吹駅")]
Z, W, HH = 16, 900, 620
OLD = [("gazo1", "jpg", "1974〜78 年"), ("gazo3", "jpg", "1984〜86 年"), ("ort_old10", "png", "1961〜69 年")]


def tile(l, e, x, y):
    p = C / "tiles" / l / str(Z) / str(x) / f"{y}.{e}"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{Z}/{x}/{y}.{e}", headers={"User-Agent": "geo-research/1.0"}), timeout=30).read()
        except urllib.error.HTTPError as h:
            if h.code != 404:
                raise
            b = b""
        p.write_bytes(b)
        time.sleep(.2)
    return Image.open(p).convert("RGB") if p.stat().st_size else None


def view(l, e, lon, lat):
    n = 2 ** Z * 256
    cx, cy = (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x0, y0 = int(cx - W / 2), int(cy - HH / 2)
    im, miss, tot = Image.new("RGB", (W, HH), (90, 90, 90)), 0, 0
    for x in range(x0 // 256, (x0 + W) // 256 + 1):
        for y in range(y0 // 256, (y0 + HH) // 256 + 1):
            t = tile(l, e, x, y)
            tot += 1
            miss += t is None
            if t:
                im.paste(t, (x * 256 - x0, y * 256 - y0))
    return im, miss / tot


F = lambda s: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", s)
sheet = Image.new("RGB", (W * 2 + 30, (HH + 64) * len(P)), "white")
d = ImageDraw.Draw(sheet)
for i, (title, line, name) in enumerate(P):
    lon, lat = next(c for x, c in S[line] if x.startswith(name))
    y = i * (HH + 64)
    best = min((view(l, e, lon, lat) + (t,) for l, e, t in OLD), key=lambda v: v[1])
    now, _ = view("seamlessphoto", "jpg", lon, lat)
    d.text((8, y + 10), title, font=F(32), fill=(30, 30, 30))
    for k, (im, t) in enumerate(((best[0], best[2]), (now, "いま"))):
        sheet.paste(im, (k * (W + 30), y + 60))
        q = ImageDraw.Draw(sheet)
        q.rectangle((k * (W + 30), y + 60, k * (W + 30) + 210, y + 108), fill=(20, 20, 20))
        q.text((k * (W + 30) + 10, y + 64), t, font=F(30), fill="white")
    print(title, best[2], "欠け", round(best[1], 2))
sheet.resize((1400, sheet.height * 1400 // sheet.width)).save(H / "trial/out/aerial.png")
