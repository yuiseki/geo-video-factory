"""christmas-timezone のサムネイル 6 案 (Packaging) と、公開枠の v5 の 3 枚。

    python3 packaging/thumbs.py            # thumbnails/candidates/ に 6 案と _small.png、_phone.png
    python3 packaging/thumbs.py --release  # 公開枠の thumbnails/v5/ に 3 枚と preview.png も書く

様式は 12-23、12-24 の v5 (scripts/v5_christmas.py の生成りの紙、深緑の夜、明るい地図) にそろえる。
雪の結晶と木の描き方はそこからの写し。主役は日めくりの札で、色は本編と同じ意味だけに使う:
青 = 12 月 24 日、赤 = 12 月 25 日、緑 = 12 月 26 日。
札の日付と時刻は research/result.txt の 2026-12-25 19:00 JST の行 (パゴパゴ 24 日 23:00、東京 25 日 19:00、
キリティマティ島 26 日 00:00)。F 案の時刻は東京 26 日 07:00 = パゴパゴ 25 日 11:00 (協定世界時 +9 と -11)。
地図は NASA Blue Marble (roads-to-the-moon の assets) から陸と海を分けた模式図。
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "scripts"))
from thumbnail_v5 import INK, LANCZOS, SANS, SERIF, SIZE, paper, save_set, stamp, text  # noqa: E402

EARTH = ROOT / "projects/2026/12/16/roads-to-the-moon/opening/assets/earth_bluemarble_4096.jpg"
CANDIDATES = PROJ / "thumbnails/candidates"
RELEASE = ROOT / "projects/_release/2026-12/2026-12-25-christmas-timezone/thumbnails/v5"

D24 = "#0055ff"  # 12 月 24 日 (本編の DATA_BLUE)
D25 = "#d9141e"  # 12 月 25 日 (本編の ANOMALY_RED)
D26 = "#1c8a5c"  # 12 月 26 日 (本編の PINE_GREEN)
DAY = {24: D24, 25: D25, 26: D26}
MILK = "#fff9e9"
ICE = "#c8ebe3"
SHEET = "#fffdf6"
SOFT25 = "#ff7665"  # 深緑の夜の上で読める赤 (12-24 の v5 と同じ)

# 2026-12-25 19:00 JST の 3 地点 (緯度、経度)
TOKYO = (35.68, 139.69)
KIRITIMATI = (1.87, -157.43)
PAGO = (-14.28, -170.70)


def font(path, size):
    return ImageFont.truetype(path, size)


def page(day, w, month=True):
    """日めくりの札 1 枚 (RGBA)。帯と数字の色が日付を表す。"""
    h = int(w * 1.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    edge = max(3, w // 55)
    band = int(h * 0.25)
    r = w // 11
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=SHEET, outline=INK, width=edge)
    d.rounded_rectangle((0, 0, w - 1, band + r), radius=r, fill=DAY[day], outline=INK, width=edge)
    d.rectangle((edge, band, w - 1 - edge, band + r + 2), fill=SHEET)
    d.line((0, band, w, band), fill=INK, width=edge)
    if month:
        d.text((w / 2, band / 2 + edge / 2), "12月", fill="#ffffff", font=font(SANS, int(band * 0.66)), anchor="mm")
    big, small = font(SANS, int(w * 0.6)), font(SANS, int(w * 0.25))
    wd, ws = big.getlength(str(day)), small.getlength("日")
    x = (w - wd - ws) / 2 - w * 0.01
    base = band + (h - band) * 0.5 + w * 0.22
    d.text((x, base), str(day), fill=DAY[day], font=big, anchor="ls")
    d.text((x + wd + w * 0.01, base), "日", fill=INK, font=small, anchor="ls")
    return im


def put(im, card, cx, cy, angle=0.0, shadow=(8, 10)):
    if angle:
        card = card.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    x, y = int(cx - card.width / 2), int(cy - card.height / 2)
    if shadow:
        dark = Image.new("RGBA", card.size, (0, 0, 0, 0))
        dark.paste((0, 0, 0, 95), (0, 0), card.getchannel("A"))
        im.paste(dark, (x + shadow[0], y + shadow[1]), dark.filter(ImageFilter.GaussianBlur(4)))
    im.paste(card, (x, y), card)


def label(im, cx, y, s, size, fill=INK, bg=None, path=SANS):
    f = font(path, size)
    d = ImageDraw.Draw(im)
    if bg:
        w = f.getlength(s)
        d.rounded_rectangle((cx - w / 2 - 16, y - 8, cx + w / 2 + 16, y + size * 1.18 + 6), radius=10, fill=bg)
    d.text((cx, y), s, fill=fill, font=f, anchor="mt")


def flake(d, x, y, r, color, width=3):
    for i in range(6):
        t = i * math.pi / 3
        u, v = math.sin(t), math.cos(t)
        d.line((x, y, x + r * u, y + r * v), fill=color, width=width)
        for sign in (-1, 1):
            d.line(
                (x + 0.55 * r * u, y + 0.55 * r * v, x + r * (0.78 * u + sign * 0.24 * v), y + r * (0.78 * v - sign * 0.24 * u)),
                fill=color,
                width=width,
            )


def tree(d, x, y, h):
    d.rectangle((x - h * 0.03, y - h * 0.24, x + h * 0.03, y), fill="#533933")
    for j in range(5):
        top = y - h * (1 - 0.135 * j)
        bottom = top + h * (0.28 + 0.03 * j)
        r = h * (0.115 + j * 0.053)
        d.polygon(
            [(x, top), (x - r, bottom), (x, bottom - 0.03 * h), (x + r, bottom)],
            fill=["#137761", "#0d604d", "#0b5344", "#09483c", "#073d33"][j],
        )
        d.line(
            [(x - r, bottom), (x - r * 0.56, bottom - 0.03 * h), (x, bottom - 0.045 * h), (x + r * 0.56, bottom - 0.03 * h), (x + r, bottom)],
            fill=ICE,
            width=max(2, int(h * 0.012)),
        )


# ---- 生成りの紙 (A、B) ------------------------------------------------------


def panel(title):
    card = Image.new("RGB", (778, 626), "#f8f4e6")
    d = ImageDraw.Draw(card)
    for k in range(0, 778, 52):
        d.line((k, 0, k, 626), fill="#e6dfcb")
        d.line((0, k, 778, k), fill="#e6dfcb")
    d.rectangle((0, 0, 20 + font(SANS, 37).getlength(title) + 22, 61), fill=INK)
    text(card, 18, 13, title, 37, MILK, SANS)
    return card, d


def ribbon(im):
    d = ImageDraw.Draw(im)
    for k in range(0, 1280, 48):
        for y in (5, 705):
            d.polygon([(k, y), (k + 16, y), (k + 7, y + 10), (k - 9, y + 10)], fill=INK if k % 96 else "#8d8672")


def paper_dates():
    """A: 地球はいま何日？ 3 枚の日めくり。"""
    im = paper("地球はいま", "何日？")
    ribbon(im)
    card, d = panel("12月25日 夜7時の地球")
    for day, cx, who, when in [(24, 137, "パゴパゴ", "夜11時"), (25, 389, "東京", "夜7時"), (26, 641, "キリティマティ島", "午前0時")]:
        put(card, page(day, 226), cx, 290)
        label(card, cx, 468, who, 30 if len(who) > 5 else 38)
        label(card, cx, 524, when, 40, DAY[day])
    d.rectangle((1, 1, 776, 624), outline=INK, width=3)
    im.paste(card, (455, 46))
    return im


def paper_hours():
    """B: クリスマス何時間？ 24 時間の物差しからはみ出す 12 月 25 日。"""
    im = paper("クリスマス", "何時間？")
    ribbon(im)
    card, d = panel("地球のどこかが12月25日である時間")
    put(card, page(25, 200), 130, 235, angle=5)
    d.rectangle((262, 150, 562, 208), fill="#8d8672", outline=INK, width=3)
    for k in range(1, 6):
        d.line((262 + k * 50, 150, 262 + k * 50, 166), fill=INK, width=3)
    label(card, 412, 156, "1日は24時間", 38, "#ffffff")
    d.polygon([(262, 262), (700, 262), (756, 304), (700, 346), (262, 346)], fill=D25, outline=INK)
    label(card, 470, 276, "地球の12月25日", 46, "#ffffff")
    d.line((562, 214, 562, 258), fill=INK, width=4)
    d.line((562, 350, 562, 392), fill=INK, width=4)
    label(card, 562, 398, "24時間", 34)
    label(card, 389, 446, "24時間では", 72, INK, path=SERIF)
    d.text((389, 530), "終わらない", fill=D25, font=font(SERIF, 72), anchor="mt")
    d.rectangle((1, 1, 776, 624), outline=INK, width=3)
    im.paste(card, (455, 46))
    return im


# ---- 深緑の夜 (C、D) --------------------------------------------------------


def night_sky(moon=(1008, 215, 160)):
    rng = np.random.default_rng(25)
    sky = Image.new("RGB", SIZE)
    d = ImageDraw.Draw(sky)
    for y in range(720):
        c = np.array([4, 35, 35]) + np.array([54, 103, 90]) * (y / 720) ** 2
        d.line((0, y, 1280, y), fill=tuple(c.astype(int)))
    mx, my, mr = moon
    d.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill="#fff3d5")
    for _ in range(420):
        x, y = rng.integers([0, 0], [1280, 708])
        if x < 690 and y < 596:
            continue
        q = int(rng.choice([1, 2, 3, 5]))
        d.ellipse((x - q, y - q, x + q, y + q), fill=ICE)
    d.ellipse((-100, 592, 1790, 1045), fill="#a6d3cb")
    for x in range(180, 1300, 38):
        tree(d, x, 674, int(rng.integers(65, 150)))
    d.ellipse((-200, 650, 1510, 940), fill="#e5f5ee")
    return sky, d


def night_dates():
    """C: いま、日付は3つ。月の前にひもで吊った 3 枚。"""
    sky, d = night_sky(moon=(928, 235, 185))
    text(sky, 47, 46, "地理異変探索室　／　12月25日 夜7時の地球", 30, MILK, SANS)
    for x, y, r in [(660, 110, 22), (1236, 420, 26), (640, 540, 20)]:
        flake(d, x, y, r, MILK)
    for day, cx, cy, a in [(24, 720, 400, 4), (25, 928, 400, 0), (26, 1136, 400, -4)]:
        put(sky, page(day, 190), cx, cy, angle=a)
    text(sky, 39, 119, "いま、", 118, MILK)
    text(sky, 39, 256, "日付は", 150, MILK)
    text(sky, 39, 420, "3つ", 170, MILK)
    stamp(sky, centre=(470, 520), size=118, color=(255, 83, 72))
    return sky


def night_hours():
    """D: クリスマスは何時間？ 大きな 25 日の札の後ろに 24 日と 26 日。"""
    sky, d = night_sky(moon=(968, 250, 200))
    text(sky, 47, 46, "地理異変探索室　／　地球の12月25日", 30, MILK, SANS)
    for x, y, r in [(700, 96, 22), (1232, 470, 26), (716, 560, 20)]:
        flake(d, x, y, r, MILK)
    put(sky, page(24, 150), 748, 345, angle=6)
    put(sky, page(26, 150), 1188, 345, angle=-6)
    put(sky, page(25, 284), 968, 372)
    text(sky, 39, 122, "クリスマス", 124, SOFT25)
    text(sky, 39, 262, "は全部で", 118, MILK)
    text(sky, 39, 404, "何時間？", 158, MILK)
    stamp(sky, centre=(102, 632), size=104, color=(255, 83, 72))
    return sky


# ---- 明るい地図 (E、F) ------------------------------------------------------

LON0, LON1, LAT0, LAT1 = 90.0, 267.8, 80.0, -20.0  # 縦横とも 1 度 7.2 px


def xy(place):
    lat, lon = place
    return ((lon % 360 - LON0) / (LON1 - LON0) * 1280, (LAT0 - lat) / (LAT0 - LAT1) * 720)


def pacific(subject):
    """太平洋を真ん中にした模式の地図。陸は灰、海は淡い水色 (日付の色とぶつけない)。"""
    raw = np.asarray(Image.open(EARTH).convert("RGB"), dtype=np.float32)
    eh, ew = raw.shape[:2]
    r, g, b = raw[..., 0], raw[..., 1], raw[..., 2]
    land = (~((b > 1.2 * g) & (b > 1.2 * r))).astype(np.float32)  # 海は青が勝つ
    land = np.concatenate([land, land], axis=1)  # 経度 -180..540
    x0, x1 = int((LON0 + 180) / 360 * ew), int((LON1 + 180) / 360 * ew)
    y0, y1 = int((90 - LAT0) / 180 * eh), int((90 - LAT1) / 180 * eh)
    mask = Image.fromarray((land[y0:y1, x0:x1] * 255).astype("uint8")).resize(SIZE, LANCZOS)
    mask = mask.filter(ImageFilter.MedianFilter(5)).point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.GaussianBlur(1.0))
    im = Image.new("RGB", SIZE, "#cfe6e6")
    d = ImageDraw.Draw(im)
    for lon in range(105, 267, 15):
        x = (lon - LON0) / (LON1 - LON0) * 1280
        d.line((x, 0, x, 720), fill="#b9d6d6", width=2)
    for lat in range(-15, 76, 15):
        y = (LAT0 - lat) / (LAT0 - LAT1) * 720
        d.line((0, y, 1280, y), fill="#b9d6d6", width=2)
    im.paste("#8d9792", (0, 0), mask)
    veil = Image.new("L", SIZE)
    vd = ImageDraw.Draw(veil)
    for y in range(285):
        vd.line((0, y, 1280, y), fill=int(255 * min(1, (285 - y) / 60)))
    im.paste(MILK, (0, 0), veil)
    stamp(im, centre=(72, 52), size=73)
    text(im, 129, 37, "地理異変探索室　／　" + subject, 31, INK, SANS)
    return im, ImageDraw.Draw(im)


def pin(im, d, place, day, card_xy, who, w=150, below=True):
    x, y = xy(place)
    cx, cy = card_xy
    d.line((x, y, cx, cy), fill=INK, width=6)
    d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=DAY[day], outline="#ffffff", width=5)
    put(im, page(day, w), cx, cy)
    ly = cy + w * 0.65 + 10 if below else cy - w * 0.65 - 62
    label(im, cx, ly, who, 40, "#ffffff", bg=INK)


def bright_dates():
    """E: 同じ瞬間に日付が3つ？ 太平洋の 3 地点に日めくり。"""
    im, d = pacific("12月25日 夜7時")
    text(im, 40, 112, "同じ瞬間に", 112, INK, SANS)
    text(im, 620, 112, "日付が3つ？", 112, INK, SANS)
    pin(im, d, TOKYO, 25, (190, 470), "東京")
    pin(im, d, PAGO, 24, (520, 470), "パゴパゴ")
    pin(im, d, KIRITIMATI, 26, (1060, 400), "キリティマティ島")
    return im


def bright_after():
    """F: クリスマスはまだ終わらない？ 東京が 26 日の朝でも 25 日の島。"""
    im, d = pacific("日本の12月26日の朝")
    text(im, 40, 112, "クリスマス", 104, D25, SANS)
    text(im, 562, 112, "はまだ続く？", 104, INK, SANS)
    pin(im, d, TOKYO, 26, (190, 470), "東京 朝7時", w=180)
    pin(im, d, PAGO, 25, (985, 440), "パゴパゴ 午前11時", w=180)
    return im


CASES = [
    ("A-paper-three-dates", paper_dates),
    ("B-paper-how-long", paper_hours),
    ("C-night-three-dates", night_dates),
    ("D-night-how-long", night_hours),
    ("E-map-three-dates", bright_dates),
    ("F-map-after-japan", bright_after),
]
# 公開枠の 3 枚: 1-archive、2-observation、3-mystery の順
PICKED = ("A-paper-three-dates", "D-night-how-long", "E-map-three-dates")


def sheet(images, tile, cols=3):
    w, h = tile
    out = Image.new("RGB", (w * cols, h * math.ceil(len(images) / cols)), "#ffffff")
    for i, im in enumerate(images):
        out.paste(im.resize(tile, LANCZOS), ((i % cols) * w, (i // cols) * h))
    return out


def render(candidates=CANDIDATES, release=None):
    candidates.mkdir(parents=True, exist_ok=True)
    made = {}
    for name, fn in CASES:
        path = candidates / (name + ".jpg")
        fn().save(path, quality=94, subsampling=0)
        made[name] = Image.open(path).convert("RGB")
    sheet(list(made.values()), (640, 360)).save(candidates / "_small.png")
    # スマートフォンの一覧に近い幅 320 px と、関連動画の欄に近い幅 168 px
    phone = Image.new("RGB", (960, 360 + 190), "#ffffff")
    phone.paste(sheet(list(made.values()), (320, 180)), (0, 0))
    for i, im in enumerate(made.values()):
        phone.paste(im.resize((160, 90), LANCZOS), (i * 160, 410))
    phone.save(candidates / "_phone.png")
    if release:
        save_set(release, tuple(made[n] for n in PICKED))
    return made


if __name__ == "__main__":
    render(release=RELEASE if "--release" in sys.argv else None)
