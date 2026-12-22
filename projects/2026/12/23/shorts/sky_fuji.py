"""場面の絵。scene(作品, 台詞の番号 0〜5, 台詞の中の進み 0〜1) が (1080x1080 の RGB, 建物の 3D を使ったか) を返す。"""

from functools import lru_cache
import importlib.util
import json
import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from design import BG, CORAL, ICE, MINT, WHITE, blank, circle, ease, font, label

cv2.setNumThreads(1)
DEC = Path(__file__).resolve().parents[2]
SKY = DEC / "16/skytree-shadow"
FUJI = DEC / "11/mt-fuji-disappear"
PHOTOS = DEC.parents[2] / "tmp/.cache/skytree-shadow/photos"
GROUND, GREY, PAPER = "#3e3c40", "#a7a5b0", (246, 241, 236)

PLATEAU = """国土交通省 PLATEAU（3D都市モデル）を加工
© OpenStreetMap contributors https://www.openstreetmap.org/copyright
国土地理院 地理院タイル（標高・空中写真）を加工
建物の高さと形には推定を含みます。"""
C3D = "PLATEAU・© OpenStreetMap contributors・地理院タイルを加工"
C_BURJ = "高さ：CTBUH ／ 影：冬至の正午の計算値"
C_ZUE = "『江戸名所図会』長谷川雪旦 画／国立国会図書館（PD）"
C_MIYA = "写真：Rs1421／Wikimedia Commons（CC BY 3.0）"
C_MAP = "模式図 ／ 坂の位置：© OpenStreetMap contributors"

META = {
    "shadow-day": dict(
        sub="12月22日 ｜ 冬至の計算図",
        head="影が動く向きは？",
        credits=[C3D] * 6,
        description="冬至（2026年12月22日）のスカイツリーの影を、街の3Dモデルの上で計算しました。白い点線は、高さ634mの塔の影が平らな地面に落ちるとした計算上の位置です。正午ごろの長さは約1,060m。11時40分ごろ、太陽が真南に来て、影は真北を向きます。実際の影の先は、太陽に幅があるためぼやけます。映像の時刻は早送りです。\n\n出典・素材\n"
        + PLATEAU
        + "\nスカイツリー　公開資料の寸法から作成した模型\n太陽の位置　NOAA の式で計算",
    ),
    "burj-shadow": dict(
        sub="ブルジュ・ハリファとスカイツリー",
        head="影が長いのは？",
        credits=["写真：Tim Reckmann／Wikimedia Commons（CC BY 2.0）"]
        + [C_BURJ] * 3
        + ["太陽の高さ：冬至の南中高度の計算値", "模式図 ／ 影の長さは計算値"],
        description="高さ828mのブルジュ・ハリファ（ドバイ）と、634mの東京スカイツリー。冬至の正午（太陽が真南に来るとき）の影の長さを比べると、約940mと約1,060mで逆転します。南中高度はドバイ約41.4度、東京約30.9度。どちらも平らな地面に落ちるとした計算値です。塔の形は簡略化した図です。\n\n出典・素材\n写真　Dubai Skyline mit Burj Khalifa　Tim Reckmann（CC BY 2.0、切り抜き）\nhttps://commons.wikimedia.org/wiki/File:Dubai_Skyline_mit_Burj_Khalifa_(18241030269).jpg\nhttps://creativecommons.org/licenses/by/2.0/\nブルジュ・ハリファの高さ　CTBUH\n太陽の位置　NOAA の式で計算",
    ),
    "miyamasu-name": dict(
        sub="東京・渋谷 ｜ 坂の名前",
        head="宮益坂の昔の名は？",
        credits=[C_MIYA, C_MIYA, C_ZUE, C_ZUE, "『江戸名所図会』の本文 ／ 下は模式図", C_MAP],
        description="渋谷の宮益坂は、江戸時代に富士見坂と呼ばれていました。『江戸名所図会』には「冨士見坂一本松」の絵があり、本文は名前の由来を「斜めに芙蓉の峰にむかふ故に名とす」と伝えます。芙蓉の峰は富士山のこと。最後の図は、坂の向きと富士山の方角を示す模式図で、坂は直線に簡略化し、富士山までの距離は縮めています。\n\n出典・素材（写真と絵は一部を拡大・切り抜き）\n今の宮益坂（2013年）　Rs1421（CC BY 3.0）\nhttps://commons.wikimedia.org/wiki/File:Miyamasu-Zaka-Shibuya-01.jpg\nhttps://creativecommons.org/licenses/by/3.0/\n『江戸名所図会』「冨士見坂一本松」　斎藤幸雄ほか（文）、長谷川雪旦（画）、国立国会図書館（Public domain）\nhttps://commons.wikimedia.org/wiki/File:NDL994937_江戸名所図会_八.pdf\n本文の読み　日本語版 Wikipedia「宮益坂」の引用による\n坂の位置　© OpenStreetMap contributors https://www.openstreetmap.org/copyright",
    ),
    "meguro-frame": dict(
        sub="目黒駅の近く ｜ 3D計算図",
        head="富士山は見える？",
        credits=[C3D] * 6,
        description="目黒駅の近くの富士見坂から富士山の方角を、望遠鏡でのぞくように拡大した3Dの計算図です。ビルのすき間に、富士山の一部が見えます。日暮里の富士見坂の計算図と比べました。日暮里の点線は、建物の裏にある富士山のおおよその輪郭です。計算には木や電柱を含まないので、実際の見え方とは違うことがあります。\n\n出典・素材\n"
        + PLATEAU
        + "\n地球の丸みと大気の屈折（k=0.13）を考慮しています。",
    ),
}


# ---- 部品
@lru_cache(12)
def load(path, width=None):
    im = Image.open(path).convert("RGB")
    if width:
        im = im.resize((width, im.height * width // im.width), Image.Resampling.LANCZOS)
    return np.array(im)


def crop(a, x, y, w, size=(1080, 1080)):
    """元の画の (x, y) を左上に、幅 w の範囲を size に引き伸ばす。小数の位置で動かせる。"""
    s = w / size[0]
    assert x >= 0 and y >= 0 and x + w <= a.shape[1] + 1, (x, y, w)
    assert y + s * size[1] <= a.shape[0] + 1, (x, y, w)
    m = np.float32([[s, 0, x], [0, s, y]])
    flags = cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP
    b = cv2.warpAffine(a, m, size, flags=flags, borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(b)


def mix(a, b, t):
    return a + (b - a) * t


def ramp(u, a, b):
    return ease((u - a) / (b - a))


def dashes(d, pts, t, color, width=6, dash=20, gap=13):
    """折れ線を、全長の t まで点線で描く。"""
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    end, pos = sum(seg) * t, 0
    for p, q, n in zip(pts, pts[1:], seg):
        s = -(pos % (dash + gap))
        while s < n:
            a, b = max(s, 0), min(s + dash, n, end - pos)
            if b > a:
                xy = [(mix(p[0], q[0], k / n), mix(p[1], q[1], k / n)) for k in (a, b)]
                d.line(xy, BG, width + 6)
                d.line(xy, color, width)
            s += dash + gap
        pos += n


def arrow(d, p, q, color, width=10, head=30):
    a = math.atan2(q[1] - p[1], q[0] - p[0])
    d.line((*p, q[0] - head * math.cos(a), q[1] - head * math.sin(a)), color, width)
    wing = [
        (q[0] - head * 1.4 * math.cos(a + z), q[1] - head * 1.4 * math.sin(a + z))
        for z in (0.5, -0.5)
    ]
    d.polygon([q, *wing], color)


def plate(d, x, y, msg, size=48, color=WHITE):
    w = font(size).getlength(msg) / 2 + 24
    d.rounded_rectangle((x - w, y - size * 0.72, x + w, y + size * 0.72), 14, BG)
    label(d, x, y - size * 0.06, msg, size, color, stroke=0)


# ---- スカイツリーの影 (建物の 3D)
@lru_cache(1)
def day():
    path = SKY / "opening/compose.py"
    spec = importlib.util.spec_from_file_location("skytree_compose", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = json.loads((SKY / "trial/out/winter_minutes.json").read_text())
    rows = [r for r in rows if 490 <= r["jst_min"] <= 950]
    out = SKY / "opening/out"
    layers = m.Layers3D(out / "sun3d_day", out / "work/sun_day.json")
    tips = []
    for r in rows:
        a = math.radians(r["bearing"])
        tips.append(cam(r["flat_634"] * math.sin(a), r["flat_634"] * math.cos(a)))
    return layers, [r["jst_min"] for r in rows], np.array(tips)


@lru_cache(None)
def toned(i):
    """10 分おきの i 枚目を色づけした絵。色づけは 1 枚に数秒かかるので取っておく。"""
    layers = day()[0]
    return np.asarray(layers.at(layers.mins[i]))


def city(now):
    """その時刻の街。隣り合う 2 枚を混ぜて、影を滑らかに動かす。"""
    m = day()[0].mins
    z = float(np.interp(now, m, np.arange(len(m))))
    i = min(int(z), len(m) - 2)
    return cv2.addWeighted(toned(i), 1 - z + i, toned(i + 1), z - i, 0)


def cam(e, n):
    """塔から東へ e、北へ n (m) の地面を、sun3d_day の画素へ。16 日の body/ch01/render.py の cam_px と同じ式。"""
    a, b = math.radians(170), math.radians(60)
    back = [math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)]
    f = -np.array(back)
    r = np.array([f[1], -f[0], 0])
    r = r / np.linalg.norm(r)
    v = np.array([e, n - 450, 0]) + f * 3000
    k = 35 / 36 * 1920 / (v @ f)
    return 960 + k * (v @ r), 540 - k * (v @ np.cross(r, f))


def shadow_day(j, u):
    _, mins, tips = day()
    t = ease(u)
    a, b = [(545, 565), (540, 590), (590, 690), (690, 712), (720, 850), (555, 825)][j]
    now = mix(a, b, t)
    x, y, w = [
        (300 + 30 * t, 0, 1080 - 70 * t),
        (270 + 40 * t, 0, 1060 - 40 * t),
        (330 + 60 * t, 20 * t, 1020 - 60 * t),
        (390 + 70 * t, 30 + 70 * t, 960 - 110 * t),
        (420 + 280 * t, 0, 1040),
        (480, 0, 1080),
    ][j]
    im = crop(city(now), x, y, w)
    d = ImageDraw.Draw(im)

    def px(p):
        return (p[0] - x) * 1080 / w, (p[1] - y) * 1080 / w

    def tip(m):
        return px([np.interp(m, mins, tips[:, k]) for k in (0, 1)])

    foot, end = px(cam(0, 0)), tip(now)
    if j == 5:
        trace = [tip(m) for m in np.arange(a, now + 1, 3)]
        if len(trace) > 1:
            d.line(trace, BG, 13, "curve")
            d.line(trace, MINT, 7, "curve")
        for h in (10, 11, 12, 13):
            if now >= h * 60:
                p = tip(h * 60)
                circle(d, *p, 12, MINT)
                label(d, p[0], p[1] - 46, f"{h}時", 46, MINT)
    dashes(d, [foot, end], ramp(u, 0.1, 0.4) if j == 3 else 1, WHITE)
    circle(d, *end, 13, BG)
    circle(d, *end, 9, WHITE)
    if j == 0:
        label(d, end[0] + 58, end[1] - 6, "？", int(92 + 9 * math.sin(u * 19)))
    if j == 3 and u > 0.3:
        mx, my = (foot[0] + end[0]) / 2, (foot[1] + end[1]) / 2
        label(d, mx + 212, my - 70, "影の長さ", 50)
        label(d, mx + 212, my + 6, "1,060 m", 76)
    plate(d, 205, 984, f"{int(now) // 60}:{int(now) % 60:02}", 88)
    # 画面の中の北 (カメラは真南から少しずれている)
    v = np.array(cam(0, 900)) - np.array(cam(0, 0))
    v = v / np.linalg.norm(v)
    d.rounded_rectangle((770, 880, 930, 1047), 14, BG)
    arrow(d, (810, 1025), tuple(np.array([810, 1025]) + v * 122), WHITE, 9, 24)
    label(d, 886, 975, "北", 48, stroke=0)
    return im


# ---- ブルジュ・ハリファとスカイツリーの影 (平たい図)
BURJ = [(0, 66), (130, 62), (131, 54), (260, 51), (261, 43), (390, 40), (391, 32)]
BURJ += [(500, 29), (501, 21), (585, 18), (586, 10), (690, 7), (691, 4), (828, 1)]
TREE = [(0, 34), (100, 25), (300, 17), (338, 17), (350, 31), (376, 31), (384, 14)]
TREE += [(440, 13), (446, 22), (458, 22), (466, 7), (560, 6), (561, 3), (634, 1)]


def tower(d, x, y, k, kind, grow=1.0):
    """x: 中心、y: 地面、k: 1 m あたりの px。kind は burj か sky。幅は見やすく広げた略図。"""
    prof, c = (BURJ, ICE) if kind == "burj" else (TREE, MINT)
    k2 = k * grow
    left = [(x - w * k, y - h * k2) for h, w in prof]
    d.polygon(left + [(2 * x - p, q) for p, q in left[::-1]], c)
    if kind == "burj":
        for h in range(40, 580, 40):
            d.line((x - 60 * k, y - h * k2, x + 60 * k, y - h * k2), BG, 2)
    else:
        hs, ws = zip(*prof)
        for h in range(0, 330, 33):
            a, b = np.interp((h, h + 33), hs, ws) * k
            for s in (-1, 1):
                d.line((x - s * a, y - h * k2, x + s * b, y - (h + 33) * k2), BG, 2)


def section(d, x, y, k, kind, t):
    """塔と、地面に伸びる影と、塔の先をかすめる日ざし。影の先の x を返す。"""
    h, length = (828, 940) if kind == "burj" else (634, 1060)
    tip = x + length * k * t
    d.rectangle((0, y, 1080, y + 16), GROUND)
    d.rectangle((x, y, tip, y + 26), GREY)
    tower(d, x, y, k, kind)
    if t > 0:
        dashes(d, [(x, y - h * k), (x + length * k, y)], t, CORAL, 5)
    return tip


def sun(d, x, y, r, u):
    for w in range(12):
        e = w * math.pi / 6 + u * 3
        d.line((x, y, x + 1.5 * r * math.cos(e), y + 1.5 * r * math.sin(e)), CORAL, 7)
    circle(d, x, y, r, CORAL)


def burj_shadow(j, u):
    t = ease(u * 1.15)
    if j == 0:
        w, y, at = mix(1420, 980, t), mix(40, 200, t), mix(0.55, 0.5, t)
        photo = load(PHOTOS / "burj_khalifa_dubai_skyline_reckmann.jpg", 2400)
        im = crop(photo, 1325 - w * at, y, w)
        d = ImageDraw.Draw(im)
        # 2,400 px 幅に縮めた写真の中の塔の先は (1325, 325)
        cx, top = 1080 * at, (325 - y) * 1080 / w
        q = ramp(u, -0.1, 0.4)
        d.line((cx + 14, top, cx + 14 + 70 * q, top), WHITE, 7)
        label(d, cx + 270, top + 10, f"{int(828 * q)} m", 104)
        label(d, cx + 270, top + 100, "世界一の高さ", 50)
        return im
    im = blank()
    d = ImageDraw.Draw(im)
    if j == 1:
        k, y = 0.86, 930
        for h in range(0, 801, 200):
            d.line((150, y - h * k, 960, y - h * k), GROUND, 4)
            label(d, 80, y - h * k, f"{h}", 44, GREY)
        g = ramp(u, 0, 0.42)
        tower(d, 360, y, k, "burj", g)
        tower(d, 690, y, k, "sky", g)
        d.line((150, y, 960, y), WHITE, 6)
        label(d, 360, 1000, "ドバイ", 56, ICE)
        label(d, 700, 1000, "スカイツリー", 56, MINT)
        label(d, 360, y - 828 * k * g - 46, f"{int(828 * g)} m", 68, ICE)
        a, b = y - 828 * k, y - 634 * k
        q = ramp(u, 0.48, 0.7)
        if g > 0.2:
            label(d, 850, y - 634 * k * g + 50, f"{int(634 * g)} m", 68, MINT)
        if q:
            dashes(d, [(372, a), (690, a)], q, WHITE, 5)
            arrow(d, (690, b - 6), (690, mix(b - 40, a + 4, q)), WHITE, 9, 26)
            label(d, 868, (a + b) / 2, f"＋{int(194 * q)} m", 66)
    elif j == 2:
        q = ramp(u, 0.08, 0.72)
        k, y, x = 0.8, 800, 120
        for m in range(200, 1001, 200):
            d.line((x + m * k, y, x + m * k, y + 44), GREY, 4)
        tip = section(d, x, y, k, "burj", q)
        circle(d, tip, y + 13, 15, WHITE)
        label(d, 600, 140, "ドバイ ｜ 冬至の正午", 56, ICE)
        label(d, 640, 226, "ビルの高さ 828 m", 56, ICE)
        label(d, 505, 930, f"影 {int(940 * q)} m", 108)
        # 日ざしの粒が、塔の先から影の先へ下りる
        for n in range(3):
            z = (u * 2 + n / 3) % 1
            if z < q:
                circle(d, x + 940 * k * z, y - 828 * k * (1 - z), 11, CORAL)
        label(d, 740, 420, "太陽の光", 50, CORAL)
    elif j == 3:
        k, x = 0.5, 120
        q = ramp(u, 0.08, 0.62)
        a = section(d, x, 470, k, "burj", 1)
        b = section(d, x, 940, k, "sky", q)
        label(d, 460, 80, "ドバイ 828 m", 54, ICE)
        label(d, 320, 560, "スカイツリー 634 m", 50, MINT)
        label(d, 800, 410, "940 m", 84)
        label(d, 815, 880, f"{int(1060 * q):,} m", 84)
        d.line((a, 496, a, 966), GREY, 4)
        circle(d, b, 953, 13, WHITE)
        r = ramp(u, 0.64, 0.8)
        if r:
            d.rectangle((a, 940, mix(a, b, r), 966), WHITE)
            label(d, 660, 1022, "120 m 長い", 58)
    elif j == 4:
        x, y, r = 130, 880, 690
        d.rectangle((0, y, 1080, y + 16), GROUND)
        label(d, 500, 90, "冬至の正午、太陽の高さ", 60)
        for n, (city, alt, c) in enumerate([("ドバイ", 41.4, ICE), ("東京", 30.9, MINT)]):
            now = alt * ramp(u, 0.02 + 0.1 * n, 0.55)
            z = math.radians(now)
            arc = 300 - 90 * n
            d.arc((x - arc, y - arc, x + arc, y + arc), -now, 0, c, 13)
            sx, sy = x + r * math.cos(z), y - r * math.sin(z)
            d.line((x, y, sx, sy), c, 8)
            sun(d, sx, sy, 40, u)
            label(d, 330, 230 + 115 * n, f"{city} {now:.1f}°", 78, c)
        circle(d, x, y, 15, WHITE)
        if u > 0.55:
            label(d, 500, 985, "ドバイの太陽は 約10° 高い", 60, CORAL)
    else:
        alt = 45 + 17 * math.cos(u * 2 * math.pi)
        z = math.radians(alt)
        x, y, h = 390, 830, 330
        d.rectangle((0, y, 1080, y + 16), GROUND)
        tip = x + h / math.tan(z)
        d.rectangle((x, y, tip, y + 26), GREY)
        d.polygon([(x - 26, y), (x - 7, y - h), (x + 7, y - h), (x + 26, y)], WHITE)
        sx, sy = x - 300 * math.cos(z), y - h - 300 * math.sin(z)
        d.line((sx, sy, tip, y), CORAL, 6)
        sun(d, sx, sy, 58, u)
        circle(d, tip, y + 13, 14, WHITE)
        high = alt > 45
        label(d, 700, 200, "太陽が高い" if high else "太陽が低い", 78, CORAL)
        label(d, 700, 310, "影は短い" if high else "影は長い", 78)
        label(d, 500, 960, "塔の高さは同じ", 62)
    return im


# ---- 宮益坂の昔の名 (写真、絵、平面の模式図)
def fuji_icon(d, x, y, s):
    def p(*v):
        return [(x + a * s, y + b * s) for a, b in v]

    d.polygon(p((-1, 0.5), (-0.24, -0.5), (0.24, -0.5), (1, 0.5)), ICE)
    snow = [(-0.47, -0.2), (-0.24, -0.5), (0.24, -0.5), (0.47, -0.2)]
    d.polygon(p(*snow, (0.22, -0.3), (0.06, -0.08), (-0.12, -0.28)), WHITE)


@lru_cache(1)
def zue():
    a = load(FUJI / "assets/commons/NDL994937_江戸名所図会_八_page35.jpg")
    return (a.astype(np.float32) / 255 * (np.array(PAPER) - 22) + 22).astype(np.uint8)


def slope(d, top, size, t, view):
    """坂 (方位 243 度へ下る) と、坂の上から見た富士山の方角 (249.4 度)。上が北の平面図。"""
    s, f = math.radians(243), math.radians(249.4)
    end = top[0] + 0.5 * size * math.sin(s), top[1] - 0.5 * size * math.cos(s)
    far = top[0] + size * math.sin(f), top[1] - size * math.cos(f)
    d.line((*top, *end), GROUND, 58)
    circle(d, *top, 29, GROUND)
    circle(d, *end, 29, GROUND)
    q = max(t, 0.15)
    arrow(d, top, (mix(top[0], end[0], q), mix(top[1], end[1], q)), MINT, 17, 36)
    if view > 0:
        dashes(d, [top, far], view, CORAL, 7)
    return end, far


def miyamasu_name(j, u):
    t = ease(u)
    photo = FUJI / "assets/commons/Miyamasu-Zaka-Shibuya-01.jpg"
    if j == 0:
        im = crop(load(photo), mix(3, 100, t), mix(530, 420, t), mix(1060, 700, t))
        d = ImageDraw.Draw(im)
        plate(d, 250, 90, "今の宮益坂", 64)
        if u > 0.45:
            q = "？" * min(4, 1 + int((u - 0.45) * 12))
            plate(d, 480, 960, "江戸時代の名前 ＝ " + q, 64, MINT)
        return im
    if j == 1:
        im = crop(load(photo), mix(120, 40, t), mix(420, 250, t), mix(760, 960, t))
        im = Image.blend(im, blank(), 0.62)
        d = ImageDraw.Draw(im)
        label(d, 500, 130, "宮益坂 の昔の名前", 62)
        for i, c in enumerate("富士見坂"):
            q = ramp(u, 0.06 + 0.09 * i, 0.16 + 0.09 * i)
            if q:
                label(d, 155 + 230 * i, 400 + 70 * (1 - q), c, 214, MINT, stroke=9)
        parts = [(50, 490, "富士山", 0.5), (510, 720, "見る", 0.6), (740, 950, "坂", 0.7)]
        for a, b, msg, start in parts:
            q = ramp(u, start, start + 0.1)
            if q:
                d.line((a, 570, mix(a, b, q), 570), WHITE, 9)
                label(d, (a + b) / 2, 660 + 30 * (1 - q), msg, 78)
        if u > 0.8:
            label(d, 500, 850, "富士山を 見る 坂", int(92 * ramp(u, 0.7, 0.87)))
        return im
    if j == 2:
        # 全体から、右上の題「冨士見坂一本松」(1375〜1675, 310〜355) へ寄る
        q = ramp(u, 0.22, 0.85)
        w = mix(1080, 440, q)
        x, y = mix(700, 1300, q), mix(255, 262, q)
        im = crop(zue(), x, y, w)
        d = ImageDraw.Draw(im)
        if u > 0.6:
            s = 1080 / w
            box = ((1368 - x) * s, (302 - y) * s, (1692 - x) * s, (362 - y) * s)
            d.rounded_rectangle(box, 20, outline=CORAL, width=10)
        if u > 0.75:
            plate(d, 500, 640, "右から「冨士見坂一本松」", 64)
        elif u < 0.5:
            plate(d, 480, 960, "江戸時代の名所の案内書", 60)
        return im
    if j == 3:
        # 丸い虫めがねを、遠くの山並みと野と道の上で動かして探す
        near = crop(zue(), 140 + 130 * t, 254, 1080)
        im = Image.blend(near, blank(), 0.5)
        d = ImageDraw.Draw(im)
        path = [(225, 215), (690, 200), (800, 420), (330, 560), (620, 640)]
        z = min(u / 0.86, 0.999) * 4
        i = int(z)
        cx, cy = (mix(path[i][n], path[i + 1][n], ease(z - i)) for n in (0, 1))
        r = 185
        h = r / 1.6
        zoom = near.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h)))
        zoom = zoom.resize((2 * r, 2 * r), Image.Resampling.LANCZOS)
        mask = Image.new("L", zoom.size, 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
        im.paste(zoom, (int(cx - r), int(cy - r)), mask)
        d.line((cx + 130, cy + 130, cx + 215, cy + 215), WHITE, 34)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=14)
        found = "富士山は、どこ？" if u < 0.86 else "富士山は描かれていない"
        plate(d, 480, 1000, found, 64)
        return im
    im = blank()
    d = ImageDraw.Draw(im)
    if j == 4:
        shown = 1 + int(16 * min(1, u / 0.38))
        for k, c in enumerate("斜めに芙蓉の峰にむかふ故に名とす"[:shown]):
            hot = 3 <= k <= 6 and u > 0.45
            label(d, 150 + 100 * (k % 8), 115 + 125 * (k // 8), c, 92, CORAL if hot else WHITE)
        if u > 0.45:
            label(d, 500, 385, "芙蓉の峰 ＝ 富士山", int(70 * ramp(u, 0.36, 0.52)), CORAL)
        d.line((60, 470, 60 + 880 * ramp(u, 0, 0.3), 470), GROUND, 6)
        end, far = slope(d, (850, 640), 660, ramp(u, 0.45, 0.8), ramp(u, 0.6, 0.95))
        label(d, 730, 790, "宮益坂", 60, MINT)
        if u > 0.75:
            fuji_icon(d, far[0] - 30, far[1] + 10, 105 * ramp(u, 0.7, 0.88))
            label(d, 260, 1000, "富士山の方角", 54, CORAL)
        return im
    top = (850, 330)
    end, far = slope(d, top, 730, 1, ramp(u, 0.05, 0.5))
    fuji_icon(d, far[0], far[1] + 5, 125)
    label(d, far[0], far[1] + 125, "富士山", 66, CORAL)
    label(d, 850, 250, "坂の上", 54)
    label(d, end[0] + 70, end[1] + 100, "渋谷駅の側", 54)
    label(d, 800, 480, "宮益坂", 66, MINT)
    # 坂を下る人と、その人から見た富士山の方角
    x, y = mix(top[0], end[0], u), mix(top[1], end[1], u)
    f = math.radians(249.4)
    a = math.degrees(math.atan2(-math.cos(f), math.sin(f)))
    for n in range(3):
        r = 60 + ((u * 3 + n / 3) % 1) * 110
        d.arc((x - r, y - r, x + r, y + r), a - 17, a + 17, CORAL, 8)
    circle(d, x, y, 23, WHITE)
    arrow(d, (130, 230), (130, 100), WHITE, 11, 30)
    label(d, 210, 150, "北", 54)
    if u > 0.45:
        label(d, 500, 860, "坂の向きは、ほぼ富士山の方角", int(70 * ramp(u, 0.36, 0.6)))
    label(d, 500, 985, "富士山までの距離は縮めています", 48, GREY)
    return im


# ---- 目黒と日暮里 (建物の 3D)
MEGURO = FUJI / "work/ch03/img/eye-meguro-with.jpg"
# 日暮里の計算図の中の、建物の裏にある富士山の輪郭 (建物を外した ch01 の 2405 コマ目から読んだ点)
RIDGE = [(643, 558), (750, 512), (857, 484), (912, 455)]
RIDGE += [(993, 455), (1094, 510), (1180, 556), (1297, 598)]


@lru_cache(1)
def nippori():
    """建物が立ったままの日暮里と、富士山を隠す建物を赤くした日暮里。元の画の札は混ぜない。"""
    frames = FUJI / "out/ch01/frames"
    a, b = load(frames / "01705.jpg"), load(frames / "01880.jpg")
    red = (b[..., 0] > 200) & (b[..., 1] < 90) & (b[..., 2] < 90)
    red[:170] = False
    return a, np.where(red[..., None], b, a)


def meguro_frame(j, u):
    t = ease(u)
    if j in (0, 1, 2, 4):
        if j == 0:
            x, y, w = mix(330, 420, t), mix(0, 60, t), mix(968, 880, t)
        elif j == 1:
            # 左のビル、右のビル、下の順に見る
            q, r = ramp(u, 0.05, 0.5), ramp(u, 0.6, 0.95)
            x, y, w = mix(mix(20, 1130, q), 620, r), mix(120, 220, r), 750
        elif j == 2:
            x, y, w = mix(520, 700, t), mix(110, 368, t), mix(800, 400, t)
        else:
            x, y, w = mix(700, 560, t), mix(330, 150, t), mix(460, 760, t)
        im = crop(load(MEGURO), x, y, w)
        d = ImageDraw.Draw(im)

        def px(a, b):
            return (a - x) * 1080 / w, (b - y) * 1080 / w

        if j == 1:
            if u < 0.28:
                plate(d, 480, 150, "左にビル", 66)
            elif 0.4 < u < 0.64:
                plate(d, 480, 150, "右にもビル", 66)
        if j == 2 and u > 0.5:
            p = px(890, 455)
            label(d, p[0] + 170, p[1] - 125, "富士山", 82)
            arrow(d, (p[0] + 100, p[1] - 70), (p[0] + 20, p[1] - 8), WHITE, 10, 30)
        if j == 4:
            a, b = px(775, 425), px(1070, 590)
            pts = [a, (b[0], a[1]), b, (a[0], b[1]), a]
            dashes(d, pts, ramp(u, 0.15, 0.6), WHITE, 11, 5000, 0)
            if u > 0.55:
                plate(d, 480, 965, "ビルが富士山の額縁に", 66)
        return im
    plain, red = nippori()
    if j == 3:
        pulse = ramp(u, 0.12, 0.3) * (0.72 + 0.28 * math.cos((u - 0.3) * 22))
        a = cv2.addWeighted(plain, 1 - pulse, red, pulse, 0)
        x, y, w = mix(470, 560, t), mix(170, 200, t), mix(880, 790, t)
        im = crop(a, x, y, w)
        d = ImageDraw.Draw(im)
        pts = [((p - x) * 1080 / w, (q - y) * 1080 / w) for p, q in RIDGE]
        dashes(d, pts, ramp(u, 0.4, 0.75), WHITE, 9)
        if u > 0.65:
            plate(d, 480, 965, "富士山は、この裏", 66)
        return im
    # 上下に並べて比べる
    im = blank()
    x, w = 560 + 50 * t, 760 - 90 * t
    im.paste(crop(red, 560 - 80 * t, 185, 860 + 80 * t, (1080, 530)), (0, 0))
    im.paste(crop(load(MEGURO), x, 330, w, (1080, 530)), (0, 550))
    d = ImageDraw.Draw(im)
    plate(d, 270, 70, "日暮里 ｜ 隠す", 60)
    plate(d, 240, 1005, "目黒 ｜ 囲む", 60)
    if u > 0.3:
        p = (890 - x) * 1080 / w, 550 + (455 - 330) * 1080 / w
        label(d, p[0] + 230, p[1] - 85, "富士山", 60)
        arrow(d, (p[0] + 130, p[1] - 70), (p[0] + 22, p[1] - 8), WHITE, 9, 26)
    return im


def scene(k, j, u):
    draw, used = {
        "shadow-day": (shadow_day, True),
        "burj-shadow": (burj_shadow, False),
        "miyamasu-name": (miyamasu_name, False),
        "meguro-frame": (meguro_frame, True),
    }[k]
    return draw(j, u), used
