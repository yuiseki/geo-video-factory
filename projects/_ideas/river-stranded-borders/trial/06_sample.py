"""標本の片を 1 枚に並べた確認用の画像を作る (空中写真、昔の川の跡、片の縁)。

再現の手順 (04 の後): python3 -I 06_sample.py <キャッシュ> <out のフォルダ>
  赤紫 = 片の縁、水色 = 地形分類の旧河道と旧水部。番号は sample.json の順。個人の家が分かる大きさにはしない。
"""
import gzip, io, json, math, pathlib, sys, time, urllib.error, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import shapely

C, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
S = json.load(open(C / "sample.json"))
G = {}
for l in open(C / "classified.jsonl", encoding="utf8"):
    r = json.loads(l)
    G[(r["code"], r["rid"], r["ha"])] = shapely.from_wkt(r["wkt"])
FT = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 15)
N = 400


def px(c, z):
    n = 256 * 2 ** z
    return np.column_stack([(c[:, 0] + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(c[:, 1]))) / math.pi) / 2 * n])


def tile(z, x, y):
    f = C / "tiles/seamlessphoto" / f"{z}_{x}_{y}.jpg"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", timeout=40).read()
        except urllib.error.HTTPError:
            b = b""
        f.write_bytes(b)
        time.sleep(.1)
    return f.read_bytes()


def polys(g):
    return [q for q in shapely.get_parts(shapely.get_parts(g)) if q.area > 0]


def cell(k, r):
    g = G[(r["code"], r["rid"], r["ha"])]
    b = np.array(g.bounds).reshape(2, 2)
    z = 17
    while z > 12 and np.abs(np.diff(px(b, z), axis=0)).max() > N * .75:
        z -= 1
    o = px(b, z).mean(0) - N / 2
    im = Image.new("RGB", (N, N))
    for tx in range(int(o[0] // 256), int((o[0] + N) // 256) + 1):
        for ty in range(int(o[1] // 256), int((o[1] + N) // 256) + 1):
            t = tile(z, tx, ty)
            if t:
                im.paste(Image.open(io.BytesIO(t)).convert("RGB"), (int(tx * 256 - o[0]), int(ty * 256 - o[1])))
    ov = Image.new("RGBA", (N, N))
    d = ImageDraw.Draw(ov)
    f = 2 ** (z - 14) * 256
    for tx in range(int(o[0] // f), int((o[0] + N) // f) + 1):
        for ty in range(int(o[1] // f), int((o[1] + N) // f) + 1):
            p = C / "lf/t" / f"{tx}_{ty}.json.gz"
            t = gzip.decompress(p.read_bytes()) if p.exists() else b""
            for ft in json.loads(t)["features"] if t else []:
                if str(ft["properties"].get("code")) in ("3040201", "3040202", "3040301", "5010301"):
                    for q in polys(shapely.from_geojson(json.dumps(ft["geometry"]))):
                        d.polygon([tuple(v) for v in px(shapely.get_coordinates(q.exterior), z) - o], fill=(40, 215, 255, 120))
    for q in polys(g):
        c = [tuple(v) for v in px(shapely.get_coordinates(q.exterior), z) - o]
        d.line(c + c[:1], fill=(255, 40, 160, 255), width=3)
    im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, N, 22), fill=(22, 22, 29))
    d.text((4, 1), f"{k} {r['name']} {r['river']} {r['ha']:.0f}ha {r['kind']} {r['trace']}", font=FT, fill="white")
    return im


for s in range(0, len(S), 12):
    W = Image.new("RGB", (N * 4, N * 3))
    for i, r in enumerate(S[s:s + 12]):
        W.paste(cell(s + i, r), (i % 4 * N, i // 4 * N))
    W.save(C / f"sample_{s // 12}.png")
    print(s, flush=True)
