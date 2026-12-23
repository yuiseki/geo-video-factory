"""確認用の図を 3 枚作る (trial/out/)。画面に出せる資料だけを使う。

再現の手順 (リポジトリの根で実行。01 と 03 の手順のあと)
1. maps/rapid.tif は 02_check_sheets.py の説明にある迅速測図 (CC BY)。
2. air/{15,16}_{x}_{y}.jpg は、国土地理院の全国最新写真 (シームレス) のタイルを 1 枚ずつ順番に取ったもの。
3. python3 projects/_ideas/yamanote-stations-in-fields/trial/04_maps.py
"""
import csv, importlib, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
C = importlib.import_module("02_check_sheets"); L = C.L
F = lambda s: ImageFont.truetype(C.FONT, s)
COL = {"田": "#4f9bd9", "畑": "#d9a24a", "林": "#3f8f4f", "草": "#a9b94a", "町": "#c8404a", "水": "#1f3f6f", "崖": "#8a8a8a"}
NAME = {"畑": "畑", "田": "田", "林": "林", "草": "草地", "町": "町と村", "水": "海、川、池", "崖": "土手と崖"}
BG, INK = "#14181d", "#f4f1ea"
SRC = "土地: 農研機構の明治初期土地利用データ (CC BY 4.0、1880年ごろ)"


def air(cx, cy, h, px, z):
    n = 2 ** z; W = 2 * math.pi * C.R
    x0, x1 = ((v + W / 2) / W * n * 256 for v in (cx - h, cx + h))
    y0, y1 = ((W / 2 - v) / W * n * 256 for v in (cy + h, cy - h))
    a, c = int(x0 // 256), int(y0 // 256)
    im = Image.new("RGB", ((int(x1 // 256) - a + 1) * 256, (int(y1 // 256) - c + 1) * 256), "#333333")
    for x in range(a, int(x1 // 256) + 1):
        for y in range(c, int(y1 // 256) + 1):
            im.paste(Image.open(L.CACHE / f"air/{z}_{x}_{y}.jpg").convert("RGB"), ((x - a) * 256, (y - c) * 256))
    return im.crop((int(x0 - a * 256), int(y0 - c * 256), int(x1 - a * 256), int(y1 - c * 256))).resize((px, px), 3)


def land(pts, lon, lat, half, px):
    im = Image.new("RGB", (px, px), BG); d = ImageDraw.Draw(im); s = 52 / half / 2 * px
    for x, y, c in pts:
        a, b = (x - lon) * L.KX, (y - lat) * L.KY
        if abs(a) < half + 60 and abs(b) < half + 60:
            u, v = (a + half) / 2 / half * px, (half - b) / 2 / half * px
            d.rectangle((u - s, v - s, u + s, v + s), fill=COL[L.GROUP[c]])
    return im


def ring(im, half, r=500, w=3):
    p = im.width / 2; q = r / half * p
    d = ImageDraw.Draw(im); d.ellipse((p - q, p - q, p + q, p + q), outline="white", width=w)
    d.ellipse((p - 5, p - 5, p + 5, p + 5), fill="white", outline="black")


def legend(d, x, y, size):
    for k, n in NAME.items():
        d.rectangle((x, y + 4, x + size, y + 4 + size), fill=COL[k]); d.text((x + size + 8, y), n, fill=INK, font=F(size))
        x += size * (len(n) + 2) + 14


def main():
    pts, pos = L.load_points(), L.load_stations()
    judge = {r["駅"]: r["判定"] for r in csv.DictReader(open(L.OUT / "opening.csv"))}
    # 1. 30 駅の一覧
    c, g, top = 340, 28, 150
    S = Image.new("RGB", (g + 10 * (c + g), top + 3 * (2 * c + 92) + 60), BG); d = ImageDraw.Draw(S)
    d.text((g, 20), "山手線30駅のまわり、半径500m。上は1880年ごろの土地、下はいま", fill=INK, font=F(52)); legend(d, g, 94, 34)
    for i, (n, y) in enumerate(L.STATIONS):
        x, t = g + i % 10 * (c + g), top + i // 10 * (2 * c + 92)
        cx, cy = C.merc(*pos[n]); h = 560 * C.KS
        a, b = land(pts, *pos[n], 560, c), air(cx, cy, h, c, 15)
        ring(a, 560); ring(b, 560)
        d.text((x, t), f"{n}", fill=INK, font=F(36 if len(n) < 6 else 28)); w = d.textlength(n, F(36 if len(n) < 6 else 28))
        d.text((x + w + 10, t + 8), f"{y}年", fill="#c9c4b8", font=F(26)); S.paste(a, (x, t + 50)); S.paste(b, (x, t + 54 + c))
    d.text((g, S.height - 50), SRC + "。空中写真: 国土地理院。駅の位置: OpenStreetMap contributors。年は駅が開いた年", fill="#c9c4b8", font=F(28))
    S = S.resize((S.width * 2 // 3, S.height * 2 // 3), 1)
    S.save(L.OUT / "01_30stations.png")
    # 2. 代表 6 駅
    c = 600; S = Image.new("RGB", (g + 6 * (c + g), 2 * c + 230), BG); d = ImageDraw.Draw(S)
    d.text((g, 16), "上は明治のはじめ (1880年ごろ) の地図、下はいま。駅から500mの円", fill=INK, font=F(56))
    for i, n in enumerate(("目黒", "渋谷", "新宿", "代々木", "大崎", "池袋")):
        x = g + i * (c + g); cx, cy = C.merc(*pos[n]); h = 560 * C.KS
        a, b = C.rapid(cx, cy, h, c), air(cx, cy, h, c, 16)
        for im in (a, b):
            q = ImageDraw.Draw(im); r = 500 / 560 * c / 2
            q.ellipse((c / 2 - r, c / 2 - r, c / 2 + r, c / 2 + r), outline="#e0207a", width=6); q.ellipse((c / 2 - 9, c / 2 - 9, c / 2 + 9, c / 2 + 9), fill="#e0207a", outline="white", width=2)
        d.text((x, 96), f"{n}  {dict(L.STATIONS)[n]}年開業", fill=INK, font=F(44)); S.paste(a, (x, 160)); S.paste(b, (x, 166 + c))
    d.text((g, S.height - 48), "地図: 迅速測図、農研機構 歴史的農業環境閲覧システム (CC BY)。空中写真: 国土地理院。円はいまの駅の位置", fill="#c9c4b8", font=F(30))
    S = S.resize((S.width * 2 // 3, S.height * 2 // 3), 1)
    S.save(L.OUT / "02_six_stations.png")
    # 3. 輪の判定図
    W, H = 1920, 1080; lon, lat = 139.7300, 35.6795; half = 7300
    S = Image.new("RGB", (W, H), BG); m = land(pts, lon, lat, half, H); S.paste(Image.blend(m, Image.new("RGB", m.size, BG), .35), (0, 0)); d = ImageDraw.Draw(S)
    q = lambda n: ((((pos[n][0] - lon) * L.KX + half) / 2 / half * H), ((half - (pos[n][1] - lat) * L.KY) / 2 / half * H))
    names = [n for n, _ in L.STATIONS]; d.line([q(n) for n in names + names[:1]], fill="white", width=5)
    ST = {"町の外": "#ffd23f", "境目": "#f08a24", "町": "#ffffff"}
    for n in names:
        x, y = q(n); k = judge.get(n, "町"); r = 15 if k == "町の外" else 11
        d.ellipse((x - r, y - r, x + r, y + r), fill=ST[k], outline="black", width=3)
        if k != "町":
            w = d.textlength(n, F(34)); d.text((x - w - 24 if n not in ("田端", "駒込", "巣鴨") else x - w / 2, y - 24 if n not in ("田端", "駒込", "巣鴨") else y - (-20 if n == "巣鴨" else 64)), n, fill=ST[k], font=F(34), stroke_width=5, stroke_fill="black")
    X = 1130
    for t, y, s, f in (("駅ができた時、まわりは", 60, 50, INK), ("まだ町の外だった", 124, 50, INK), ("10駅", 215, 120, ST["町の外"]), ("境目の4駅を入れると14駅", 375, 46, ST["境目"]),
                       ("1880年ごろの地図だけで数えると16駅", 450, 38, INK), ("駅から500mの円の5割以上が", 560, 38, INK), ("畑、田、林、草地なら「町の外」", 610, 38, INK), ("3割から5割は「境目」", 660, 38, INK)):
        d.text((X, y), t, fill=f, font=F(s))
    x, y = X, 760
    for i, (k, n) in enumerate(NAME.items()):
        d.rectangle((X + i % 3 * 220, y + i // 3 * 60, X + i % 3 * 220 + 34, y + i // 3 * 60 + 34), fill=COL[k]); d.text((X + i % 3 * 220 + 44, y + i // 3 * 60 - 6), n, fill=INK, font=F(32))
    d.text((X, 960), "土地: 農研機構の明治初期土地利用データ\n(CC BY 4.0)。駅: OpenStreetMap contributors", fill="#c9c4b8", font=F(28))
    S.save(L.OUT / "03_ring.png")


if __name__ == "__main__":
    main()
