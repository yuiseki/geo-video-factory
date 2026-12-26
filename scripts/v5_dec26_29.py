"""12月26〜29日の4本 (駅から遠い町、新幹線の遠回り、まっすぐな道、上越線の輪) の v5 サムネイル。

本編の描画部品と計算済みのデータ (tmp/.cache/) から、それぞれ調査記録、異変観測、地理ミステリーの3案を描く。
使い方: python3 scripts/v5_dec26_29.py [farthest|shinkansen|straightest|joetsu ...]
"""

import importlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
from thumbnail_v5 import INK, LANCZOS, RED, ROOT, SANS, SIZE, bright, fade, paper, save_set, stamp, text

EPISODES = ROOT / "projects/2026/12/23"
GLOW = "#ff6452"
RAIL = (226, 52, 36)
SLUGS = {
    "farthest": "2026-12/2026-12-28-farthest-from-station",
    "shinkansen": "2026-12/2026-12-27-shinkansen-detours",
    "straightest": "2026-12/2026-12-29-straightest-road",
    "joetsu": "2026-12/2026-12-31-joetsu-loop",
}


def load(slug, *names):
    """本編の body/ の部品を読む。企画ごとに common.py があるので、前の企画の物を外してから読む。"""
    for name in ("common", "scenes"):
        sys.modules.pop(name, None)
    body = str(EPISODES / slug / "body")
    sys.path.insert(0, body)
    try:
        return [importlib.import_module(n) for n in names]
    finally:
        sys.path.remove(body)


def small(im):
    return im.convert("RGB").resize(SIZE, LANCZOS)


def tint(im, midpoint=74):
    """暗い下絵を、古い地形図の紙の色にする。"""
    return ImageOps.colorize(ImageOps.grayscale(im), "#52635e", "#fff9e7", mid="#d8d4b9", midpoint=midpoint)


def plate(im, frame, label):
    """調査記録の図版。frame は 1920x1080 の画の、横 1333 を切り出した物。"""
    im.paste(frame.resize((774, 627), LANCZOS), (458, 46))
    d = ImageDraw.Draw(im)
    d.rectangle((458, 46, 1231, 672), outline=INK, width=2)
    w = ImageFont.truetype(SANS, 36).getlength(label)
    d.rectangle((458, 46, 458 + w + 34, 108), fill=INK)
    text(im, 475, 58, label, 36, "white", SANS)
    return im


def observe(im, subject, rows):
    """異変観測の文字。rows は (y, 大きさ, 色, 文)。"""
    im = fade(small(im))
    text(im, 51, 49, "地理異変探索室　／　" + subject, 32, "white", SANS)
    for y, size, col, s in rows:
        text(im, 43, y, s, size, col)
    stamp(im, centre=(101, 633), size=95, color=(243, 63, 47))
    return im


def ask(im, subject, words, y=100):
    """地理ミステリーの横1行。words は (文, 大きさ, 色)。"""
    im = bright(small(im), subject)
    d = ImageDraw.Draw(im)
    total = sum(ImageFont.truetype(SANS, s).getlength(w) for w, s, _ in words)
    x, base = (1280 - total) / 2, y + max(s for _, s, _ in words)
    for w, s, col in words:
        f = ImageFont.truetype(SANS, s)
        d.text((x, base), w, col, f, anchor="ls")
        x += f.getlength(w)
    return im


def name(im, x, y, s, size=62):
    """地図の地名。1280x720 の座標。"""
    ImageDraw.Draw(im).text((x, y), s, "white", ImageFont.truetype(SANS, size), anchor="mm", stroke_width=5, stroke_fill=INK)


# ---- 12月26日 日本でいちばん駅から遠い町はどこ？ --------------------------
def farthest():
    (C,) = load("farthest-from-station", "common")
    z = C.Z()

    cam = C.Cam(37.6, 137.4, 66, 667, 560)
    im = C.base(cam, (236, 228, 204), (122, 139, 132))
    far = z["dist"] >= 10
    im = C.specks(im, cam, z["lon"][far], z["lat"][far], (190, 30, 20), 1, 0.95)
    a = plate(paper("日本で一番", "駅が遠い"), im.crop((0, 0, 1333, 1080)), "赤は駅まで10km以上")

    cam = C.Cam(31.0, 146.2, 45, 1470, 560)
    im = C.base(cam, (62, 62, 66), (20, 20, 23))
    im = C.stations(im, cam, (255, 236, 214), 1, 0.9)
    far = C.J()["farthest"][0]
    pts = C.arc(C.J()["station_xy"][far["nearest"]], (far["lon"], far["lat"]))
    d = C.draw(im)
    x, y = C.path(d, cam, pts, (255, 100, 82), 9, dash=(26, 16))
    d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=(255, 100, 82, 255))
    d.text((x, y), "？", "white", C.font(92, "black"), anchor="mm")
    b = observe(im, "全国1万駅", [(150, 104, "white", "東京都なのに"), (282, 104, "white", "駅まで"), (414, 150, GLOW, "何km？")])

    # 東京都だけを塗る。駅の無い市の場所は示さない。
    cam = C.Cam(35.70, 139.42, 1500, 960, 690)
    im = C.base(cam, (238, 233, 218), (150, 170, 176), pref={13: (240, 178, 158)})
    im = C.rails(im, cam, (60, 56, 52), 0.95, 5)
    c = ask(im, "東京の鉄道", [("東京に", 112, INK), ("駅ゼロ", 132, RED), ("の市？", 112, INK)])
    return a, b, c


# ---- 12月27日 新幹線は、どれだけ遠回りしているのか？ ----------------------
def shinkansen():
    (C,) = load("shinkansen-detours", "common")

    cam = C.fit(135.0, 34.2, 140.3, 36.4, (70, 170, 1263, 1000))
    m = np.array(tint(Image.fromarray(C.shot("tokai", cam))))
    p, e = C.xy(cam, C.between("東海道")), C.xy(cam, C.chord("東海道"))
    C.poly(m, np.vstack([p, e[::-1]]), (181, 34, 25), 0.22)
    C.line(m, e, (34, 31, 26), 9, dash=(30, 20), halo=False)
    C.line(m, p, (181, 34, 25), 16, halo=False)
    for q in (e[0], e[-1]):
        C.dot(m, *q, 17, (34, 31, 26), 0)
    a = plate(paper("新幹線は", "なぜ回る"), Image.fromarray(m[:, :1333]), "東京〜新大阪")

    cam = C.fit(129.6, 31.0, 141.6, 42.2, (900, 60, 1860, 1040))
    m = C.shot("japan", cam, 0.9)
    for n in C.ENDS:
        C.detour(m, cam, n, *C.ENDS[n], fill=0, w=11, head=False, col=(255, 100, 82))
    b = observe(Image.fromarray(m), "全国8路線", [(150, 118, "white", "新幹線は"), (290, 112, "white", "合計何km"), (424, 140, GLOW, "遠回り？")])

    cam = C.fit(135.55, 34.72, 137.15, 35.52, (150, 470, 1770, 1010))
    m = np.array(ImageOps.colorize(ImageOps.grayscale(Image.fromarray(C.shot("tokai", cam))), "#4d6f7c", "#f4f3e6", mid="#8fa583", midpoint=62))
    st = ("東海道", "名古屋", "京都")
    p, e = C.xy(cam, C.between(*st)), C.xy(cam, C.chord(*st))
    C.line(m, e, (255, 255, 255), 9, dash=(30, 20))
    C.line(m, p, RAIL, 18)
    for q in (e[0], e[-1]):
        C.dot(m, *q, 18, (255, 255, 255))
    c = ask(Image.fromarray(m), "東海道新幹線", [("なぜ", 112, INK), ("雪の関ケ原", 126, RED), ("へ？", 112, INK)])
    for q, s, dx in ((e[0], "名古屋", 0), (e[-1], "京都", 0)):
        name(c, q[0] / 1.5 + dx, q[1] / 1.5 + 58, s)
    return a, b, c


# ---- 12月28日 日本でいちばんまっすぐな道は、本当に国道12号なのか？ --------
def straightest():
    (C,) = load("straightest-road", "common")

    # 十勝の畑と、測った直線の1つ。道の名前は出さない。
    lat, lon = C.chord_pts("tok30", 21)[9]
    cam = C.cam(lat, lon, C._layers()["tokachi14"]["k"] * 1.4, 667, 540)
    im = ImageEnhance.Brightness(C.shot("tokachi14", cam)).enhance(1.35)
    C.chord(im, cam, "tok30", (181, 34, 25), 17, halo=0)
    a = plate(paper("この直線は", "日本一？"), im.crop((0, 0, 1333, 1080)), "北海道　空中写真")

    cam = C.fit(141.0, 42.2, 144.6, 44.6, (900, 40, 1900, 1060))
    im = C.shot("hokkaido", cam)
    C.chord(im, cam, "r12", (255, 100, 82), 20)
    b = observe(im, "北海道", [(150, 104, "white", "国道12号より"), (282, 104, "white", "長い直線が"), (414, 150, GLOW, "ある？")])
    x, y = C.pt(cam, C.chord_pts("r12", 3)[1])
    name(b, x / 1.5 + 140, y / 1.5, "国道12号", 54)

    # 国道12号の直線の途中の空中写真。赤い線は測った直線。
    L = C._layers()["p_r12_1"]
    lat = float(np.degrees(np.arctan(np.sinh(np.radians(L["north"] - L["h"] / L["k"] / 2)))))
    cam = C.cam(lat, L["west"] + L["w"] / L["k"] / 2, L["k"] * 1.52, 960, 540)
    im = ImageEnhance.Brightness(C.shot("p_r12_1", cam)).enhance(1.15)
    C.chord(im, cam, "r12", RAIL, 30)
    c = ask(im, "北海道の道", [("29.2km", 132, RED), ("曲がらない？", 112, INK)])
    return a, b, c


# ---- 12月29日 上越線はなぜ山の中をぐるりと1周するのか？ --------------------
def joetsu():
    C, S = load("joetsu-loop", "common", "scenes")

    cam = S.loop_cam(az=0, tilt=0, s=0.55, cy=560, cx=667, exag=1)
    im = tint(cam.image(), 60)
    C.rail(im, cam, S.LOOPS["yubiso"]["near"], (181, 34, 25), 17, tunnel=False, halo=0)
    a = plate(paper("上越線は", "なぜ一周"), im.crop((0, 0, 1333, 1080)), "群馬県の山の中")

    cam = S.loop_cam(az=30, tilt=58, s=0.62, cy=600, cx=1330, exag=2)
    im = ImageEnhance.Brightness(cam.image()).enhance(1.25)
    C.rail(im, cam, S.LOOPS["yubiso"]["near"], (255, 100, 82), 15, tunnel=False)
    b = observe(im, "上越線", [(150, 112, "white", "山の中で"), (288, 112, "white", "線路が"), (420, 150, GLOW, "1周？")])

    cam = S.loop_cam("matsukawa", az=200, tilt=50, s=0.62, cy=720, cx=960, exag=2)
    im = ImageEnhance.Brightness(cam.image()).enhance(1.75)
    C.rail(im, cam, S.LOOPS["matsukawa"]["near"], RAIL, 17, tunnel=False)
    c = ask(im, "上越線", [("東京行き", 128, RED), ("だけ1周する？", 108, INK)])
    return a, b, c


def render(root, which=tuple(SLUGS)):
    for key in which:
        save_set(root / SLUGS[key] / "thumbnails/v5", globals()[key]())
        print(key, flush=True)


if __name__ == "__main__":
    render(ROOT / "projects/_release", sys.argv[1:] or tuple(SLUGS))
