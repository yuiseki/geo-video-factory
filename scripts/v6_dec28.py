"""12月28日「日本でいちばん駅から遠い町はどこ？」の v6 サムネイル。

v6 の決まり: 絵を先に決める。文字を隠して絵だけを見ても「なぜ？」と思える物を、1 つだけ大きく置く。
紙の枠と白い帯は使わず、絵を画面いっぱいに敷く。見出しの色と大きさの決まりは v5.1 と同じ。
使い方: python3 scripts/v6_dec28.py [--fetch]   (--fetch は南鳥島の空中写真を地理院タイルから取る)
"""

import io
import sys
import time
import urllib.request

import numpy as np
import thumbnail_v51 as v51
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from thumbnail_v5 import stamp
from v5_dec26_29 import SLUGS, load

ISLAND = v51.ROOT / "tmp/.cache/farthest-from-station-v6/island.png"
Z, X0, X1, Y0, Y1 = 16, 60796, 60800, 28205, 28209
DEEP = (10, 44, 104)


def fetch():
    im = Image.new("RGB", ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1):
            try:
                url = f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{x}/{y}.jpg"
                tile = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=20).read())).convert("RGB")
                im.paste(tile, ((x - X0) * 256, (y - Y0) * 256))
            except urllib.error.HTTPError as e:  # 海だけの所にはタイルが無い
                if e.code != 404:
                    raise
            time.sleep(0.05)
    ISLAND.parent.mkdir(parents=True, exist_ok=True)
    im.save(ISLAND)


def island(height):
    """南鳥島の空中写真。写真の外 (黒) へ向かって透けていく RGBA。島の形には手を加えない。"""
    im = Image.open(ISLAND).convert("RGB")
    seen = Image.fromarray((np.asarray(im).max(2) > 24).astype("uint8") * 255).filter(ImageFilter.MedianFilter(9))
    mask = seen.filter(ImageFilter.MinFilter(9)).resize((im.width // 4, im.height // 4))
    for _ in range(4):
        mask = mask.filter(ImageFilter.MinFilter(5))
    mask = mask.filter(ImageFilter.GaussianBlur(9)).resize(im.size)
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.18)).enhance(1.25)
    im.putalpha(mask)
    im = im.crop(seen.getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.Resampling.LANCZOS)


def sea(size=(1280, 720)):
    r = np.random.default_rng(6).normal(0, 5, (size[1] // 4, size[0] // 4))
    n = np.asarray(Image.fromarray((r * 6 + 128).clip(0, 255).astype("uint8")).resize(size, Image.Resampling.BICUBIC), "f4") - 128
    return Image.fromarray((np.array(DEEP, "f4") + n[..., None] * [0.12, 0.22, 0.32]).clip(0, 255).astype("uint8"))


def words(im, *lines, x=36, y=34, width=700, gap=34):
    """見出し。(文, 色, 大きさの上限) を上から並べる。"""
    d = ImageDraw.Draw(im)
    for s, col, size in lines:
        if col not in v51.HEADLINE_COLOURS:
            raise ValueError(col)
        size = v51.fit(s, width, size)
        d.text((x, y), s, col, ImageFont.truetype(v51.SANS, size), anchor="lt", stroke_width=14, stroke_fill="#101014")
        y += size + gap
    return im


def here_too():
    """三角形の島。東京都だという言葉と食い違う。島の名前は書かない。"""
    im = sea()
    p = island(770)
    im.paste(p, (1322 - p.width, -24), p)
    words(im, ("ここも", "white", 200), ("東京？", v51.YELLOW, 232), width=700)
    stamp(im, centre=(100, 625), size=125, color=(243, 63, 47))
    return im


def hole():
    """線路の網の中で、1 つの市だけに線路が無い。市の名前は書かない。"""
    (C,) = load("farthest-from-station", "common")
    cam = C.Cam(35.750, 139.388, 7600, 1390, 520)
    im = C.base(cam, (26, 32, 40), (12, 26, 44))
    d = C.draw(im)
    C.shape(d, cam, C.city("武蔵村山市")["rings"], fill=(255, 32, 20), line=(255, 255, 255), w=12)
    im = C.rails(im, cam, (236, 240, 244), 1.0, 20)
    d = C.draw(im)
    for lon, lat in C.Z()["st"][:, :2]:
        x, y = cam.pt((lon, lat))
        if -40 < x < C.W + 40 and -40 < y < C.H + 40:
            d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=(120, 214, 255, 255), outline=(16, 20, 26, 255), width=5)
    im = im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    words(im, ("東京の市", "white", 170), ("駅ゼロ？", v51.YELLOW, 185), width=700)
    stamp(im, centre=(100, 625), size=125, color=(243, 63, 47))
    return im


def far():
    """線路の網から、太平洋の真ん中の島まで。島は円の中に拡大して見せる。"""
    (C,) = load("farthest-from-station", "common")
    cam = C.Cam(35.6, 139.6, 47, 250, 210)
    im = C.base(cam, (92, 150, 104), DEEP)
    im = C.rails(im, cam, (255, 255, 255), 1.0)
    d = C.draw(im)
    j = C.J()["farthest"][0]
    C.path(d, cam, C.arc(C.J()["station_xy"][j["nearest"]], (j["lon"], j["lat"])), (255, 255, 255), 16, dash=(40, 26))
    im = im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    r = 235
    disc = sea((2 * r, 2 * r))
    p = island(2 * r - 16)
    disc.paste(p, ((2 * r - p.width) // 2, 8), p)
    m = Image.new("L", disc.size)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    cx, cy = 1000, 462
    im.paste(disc, (cx - r, cy - r), m)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline="white", width=9)
    x, y = (v / 1.5 for v in cam.pt((j["lon"], j["lat"])))
    u = np.array([x - cx, y - cy])   # 島の位置から、拡大の円へ 2 本の引き出し線 (円に接する)
    turn = np.arccos(r / np.hypot(*u))
    for s in (-turn, turn):
        q = np.arctan2(u[1], u[0]) + s
        d.line((x, y, cx + r * np.cos(q), cy + r * np.sin(q)), fill="white", width=5)
    d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(255, 40, 24), outline="white", width=4)
    words(im, ("ここも東京", v51.YELLOW, 190), x=330, width=930)
    stamp(im, centre=(100, 625), size=125, color=(243, 63, 47))
    return im


def big_city():
    """14 万人が暮らす市が赤く、線路は島の南の端で止まっている。市と島の名前は書かない。"""
    (C,) = load("farthest-from-station", "common")
    cam = C.Cam(26.290, 127.790, 3000, 1500, 640)
    im = C.base(cam, (104, 190, 104), (8, 62, 132))
    d = C.draw(im)
    C.shape(d, cam, C.city("沖縄市")["rings"], fill=(255, 32, 20), line=(255, 255, 255), w=12)
    im = C.rails(im, cam, (255, 255, 255), 1.0, 16)
    d = C.draw(im)
    for lon, lat in C.Z()["st"][:, :2]:
        x, y = cam.pt((lon, lat))
        if 0 < x < C.W and 0 < y < C.H:
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(120, 214, 255, 255), outline=(16, 20, 26, 255), width=4)
    im = im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    words(im, ("14万人の市", "white", 190), ("駅ゼロ？", v51.YELLOW, 200), width=860)
    stamp(im, centre=(100, 625), size=125, color=(243, 63, 47))
    return im


def render(root):
    out = root / SLUGS["farthest"] / "thumbnails/v6"
    out.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1536, 216))
    for i, (name, im) in enumerate((("1-island", here_too()), ("2-hole", hole()), ("3-far", far()), ("4-big-city", big_city()))):
        im.save(out / f"{name}.jpg", quality=94, subsampling=0)
        sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
    sheet.save(out / "preview.png")


if __name__ == "__main__":
    if "--fetch" in sys.argv or not ISLAND.exists():
        fetch()
    render(v51.ROOT / "projects/_release")
