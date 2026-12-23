"""12月26〜29日の4本 (駅から遠い町、新幹線の遠回り、まっすぐな道、上越線の輪) の v5.1 サムネイル。

v5 と同じく本編の計算済みのデータ (tmp/.cache/) から描く。画は 1 つの場所と 1 つの物に絞り、線を太くした。
使い方: python3 scripts/v51_dec26_29.py [farthest|shinkansen|straightest|joetsu ...]
"""

import sys

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
from v5_dec26_29 import SLUGS, load

INK, RED = v51.INK, v51.RED
LINE = (226, 32, 20)
W = 30  # 線の太さ。1920 幅の画で描くので、1280 幅では 20 px
SEA, LAND, HILL, SNOW = "#8fb3ba", "#dfe8d2", "#7f9d77", "#f8f6ec"


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def green(im, midpoint=90):
    """陰影の画を、山の緑から雪の白までの色にする。"""
    return ImageOps.colorize(ImageOps.grayscale(im), "#23483c", SNOW, mid=HILL, midpoint=midpoint)


def coast(im, xy):
    """海を水色に塗る。xy(経度, 緯度) は画の座標。陸の形は駅の回の海岸線を使う。"""
    (F,) = load("farthest-from-station", "common")
    mask = Image.new("L", im.size)
    d = ImageDraw.Draw(mask)
    for ring in F.polys("land")[0]:
        x, y = xy(ring[:, 0], ring[:, 1])
        if x.max() > 0 and y.max() > 0 and x.min() < im.width and y.min() < im.height and np.ptp(x) + np.ptp(y) > 3:
            d.polygon(list(zip(x.tolist(), y.tolist())), fill=255)
    return Image.composite(im, Image.new("RGB", im.size, SEA), mask)


def plate(im):
    """調査記録の図版の範囲 (800x668 と同じ縦横の比) を切り出す。"""
    return im.crop((0, 0, 1293, 1080))


# ---- 12月26日 日本でいちばん駅から遠い町はどこ？ --------------------------
def farthest():
    (C,) = load("farthest-from-station", "common")
    z = C.Z()

    cam = C.Cam(37.9, 137.3, 72, 646, 560)
    im = C.base(cam, rgb(SNOW), rgb(SEA))
    far = z["dist"] >= 10
    im = C.specks(im, cam, z["lon"][far], z["lat"][far], (226, 20, 12), 2, 1.0)
    a = v51.paper("駅が遠い", "町はどこ", plate(im), seal=(545, 118))

    # 島の名前と距離は書かない。
    cam = C.Cam(30.0, 147.2, 33, 1573, 485)
    im = C.base(cam, (96, 132, 112), (22, 52, 74))
    far = C.J()["farthest"][0]
    pts = C.arc(C.J()["station_xy"][far["nearest"]], (far["lon"], far["lat"]))
    d = C.draw(im)
    x, y = C.path(d, cam, pts, (255, 82, 62), 28, dash=(58, 34))
    d.ellipse((x - 78, y - 78, x + 78, y + 78), fill=(255, 82, 62, 255))
    d.text((x, y), "？", "white", C.font(120, "black"), anchor="mm")
    b = v51.observe(im, "東京なのに", "駅が遠い？")

    # 駅の無い市の形だけを塗る。市の名前は書かない。
    city = C.city("武蔵村山市")
    cam = C.Cam(35.735, 139.41, 6200, 960, 700)
    im = C.base(cam, rgb(LAND), rgb(SEA))
    d = C.draw(im)
    C.shape(d, cam, city["rings"], fill=(255, 122, 104), line=LINE, w=12)
    im = C.rails(im, cam, (44, 72, 62), 1.0, 16)
    im = C.stations(im, cam, (255, 255, 255), 13, 1.0)
    c = v51.ask(im, ("東京に", INK), ("駅ゼロ", RED), ("の市", INK))
    return a, b, c


# ---- 12月27日 新幹線は、どれだけ遠回りしているのか？ ----------------------
def shinkansen():
    (C,) = load("shinkansen-detours", "common")

    def ground(name, cam, midpoint):
        im = green(Image.fromarray(C.shot(name, cam)), midpoint)
        return np.array(coast(im, lambda lon, lat: C.xy(cam, np.c_[lon, lat]).T))

    cam = C.fit(135.2, 33.9, 140.1, 36.6, (60, 120, 1233, 1040))
    m = ground("tokai", cam, 58)
    p, e = C.xy(cam, C.between("東海道")), C.xy(cam, C.chord("東海道"))
    C.line(m, e, (34, 31, 26), 17, dash=(44, 30), halo=False)
    C.line(m, p, LINE, W, halo=False)
    for q in (e[0], e[-1]):
        C.dot(m, *q, 30, (34, 31, 26), 0)
    a = v51.paper("新幹線は", "なぜ回る", plate(Image.fromarray(m)), seal=(545, 118))

    # 8 路線を同じ色で引き、どれが 1 位かを示さない。
    cam = C.fit(129.6, 31.0, 141.6, 42.2, (860, 40, 1880, 1050))
    m = ground("japan", cam, 48)
    for n in C.ENDS:
        C.line(m, C.xy(cam, C.between(n, *C.ENDS[n])), (255, 60, 42), 26)
    b = v51.observe(Image.fromarray(m), "新幹線は", "遠回り？")

    cam = C.fit(135.55, 34.72, 137.15, 35.52, (200, 500, 1720, 960))
    m = ground("tokai", cam, 58)
    st = ("東海道", "名古屋", "京都")
    p, e = C.xy(cam, C.between(*st)), C.xy(cam, C.chord(*st))
    C.line(m, e, (255, 255, 255), 17, dash=(44, 30))
    C.line(m, p, LINE, W + 4)
    for q in (e[0], e[-1]):
        C.dot(m, *q, 30, (255, 255, 255))
    c = v51.ask(Image.fromarray(m), ("なぜ", INK), ("関ケ原", RED), ("へ？", INK))
    v51.label(c, e[0][0] / 1.5, e[0][1] / 1.5 + 82, "名古屋", 84)
    v51.label(c, e[-1][0] / 1.5, e[-1][1] / 1.5 + 82, "京都", 84)
    return a, b, c


# ---- 12月28日 日本でいちばんまっすぐな道は、本当に国道12号なのか？ --------
def straightest():
    (C,) = load("straightest-road", "common")

    # 十勝の畑と、測った直線の1つ。道の名前と順位は出さない。
    lat, lon = C.chord_pts("tok30", 21)[14]  # 時期の違う写真の継ぎ目が入らない所
    cam = C.cam(lat, lon, C._layers()["tokachi14"]["k"] * 1.8, 646, 540)
    im = ImageEnhance.Brightness(C.shot("tokachi14", cam)).enhance(1.4)
    C.chord(im, cam, "tok30", LINE, W + 6, halo=6)
    a = v51.paper("この直線", "日本一？", plate(im))

    cam = C.fit(141.05, 42.75, 142.6, 43.9, (1000, 60, 1960, 1020))
    im = coast(green(C.shot("hokkaido", cam), 48), lambda lon, lat: C.xy(cam, lat, lon))
    C.chord(im, cam, "r12", (255, 60, 42), W + 6)
    b = v51.observe(im, "国道12号", "より長い？")

    # 国道12号の直線の途中の空中写真。赤い線は測った直線。
    L = C._layers()["p_r12_1"]
    lat = float(np.degrees(np.arctan(np.sinh(np.radians(L["north"] - L["h"] / L["k"] / 2)))))
    cam = C.cam(lat, L["west"] + L["w"] / L["k"] / 2, L["k"] * 1.52, 960, 540)
    im = ImageEnhance.Brightness(C.shot("p_r12_1", cam)).enhance(1.15)
    C.chord(im, cam, "r12", LINE, 44)
    c = v51.ask(im, ("29.2km", RED), ("直線？", INK))
    return a, b, c


# ---- 12月29日 上越線はなぜ山の中をぐるりと1周するのか？ --------------------
def joetsu():
    C, S = load("joetsu-loop", "common", "scenes")

    def loop(name, col, w, midpoint=66, **view):
        cam = S.loop_cam(name, **view)
        im = green(cam.image(), midpoint)
        C.rail(im, cam, S.LOOPS[name]["near"], col, w, tunnel=False)
        return im

    im = loop("yubiso", LINE, W, az=0, tilt=0, s=0.55, cy=560, cx=646, exag=1)
    a = v51.paper("上越線は", "なぜ一周", plate(im))
    b = v51.observe(loop("yubiso", (255, 60, 42), W, az=180, tilt=55, s=0.62, cy=600, cx=1440, exag=2), "線路が", "1周？")
    im = loop("matsukawa", LINE, W + 4, 42, az=200, tilt=50, s=0.62, cy=790, cx=960, exag=2)
    c = v51.ask(im, ("東京行き", RED), ("だけ1周", INK))
    return a, b, c


def render(root, which=tuple(SLUGS)):
    for key in which:
        v51.save_set(root / SLUGS[key] / "thumbnails/v5.1", globals()[key]())
        print(key, flush=True)


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2026-12", sys.argv[1:] or tuple(SLUGS))
