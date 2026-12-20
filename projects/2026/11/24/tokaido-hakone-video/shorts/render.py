from voices import stories
import maps as g
from maps import green, blue, pink
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import sys
import subprocess
import shutil
from pathlib import Path

bg = "#16161d"
white = "#fffdfa"
base = Path("../../../../../_release/_shorts/tokaido-hakone")
heads = [
    "三島駅はどこへ？",
    "丹那盆地と牛乳",
    "熱海行きの客車",
    "古代の近道",
    "鉄道が選んだ峠",
]
details = "駅名の謎 御殿場経由 かつての駅の位置 熱海経由に変更 新しい三島駅 御殿場線に残る駅 丹那トンネル 丹那盆地の農業 丹那トンネル工事 水の流れ 地上への影響 農業の転換 動力を当てよう 明治の動力 相模湾の海沿い 乗客の人数 車夫の人数 小田原から熱海 古代の東海道 歩行時間の試算 江戸の宿場 古代の駅の位置 距離の試算 足柄峠経由 明治の東海道線 歩行時間の試算 勾配の壁 勾配制限なし 勾配制限あり 最高地点を比較".split()


@lru_cache(80)
def font(s):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", s)


def txt(d, x, y, s, size=48, c=white, stroke=3):
    d.text(
        (x, y),
        s,
        font=font(size),
        fill=c,
        anchor="mm",
        stroke_width=stroke,
        stroke_fill=bg,
    )


def progress(t):
    return min(1, max(0, t))


@lru_cache(50)
def card(slug, j):
    idx = list(stories).index(slug)
    im = Image.new("RGB", (1080, 1920), bg)
    d = ImageDraw.Draw(im)
    txt(d, 520, 111, heads[idx], 70)
    txt(d, 520, 222, details[idx * 6 + j], 42, green)
    words = stories[slug][1][j][1].split("|")
    for i, s in enumerate(words):
        size = 76
        while font(size).getlength(s) > 948:
            size -= 1
        txt(d, 510, 1466 + 105 * i, s, size, white if not i else green)
    note = [
        "路線・駅は概略図",
        "地下は模式図（工事写真を除く）",
        "車両と経路は模式図",
        "現代の地形で試算・駅の位置は推定",
        "計算経路と実際の線路は異なります",
    ][idx]
    txt(d, 517, 1680, note, 32)
    txt(
        d,
        517,
        1745,
        "地理院タイル加工  /  © OpenStreetMap contributors"
        if idx != 1
        else "工事写真  Wikimedia Commons（Public domain）",
        28,
        "#cacacf",
    )
    return im


def mapping(k, u):
    mode = (
        "close"
        if k in ["old", "new", "reveal"]
        else "anc"
        if k in ["ancient", "compare", "result"]
        else "ash"
        if k in ["pass", "time", "switch"]
        else "coast"
        if k == "coast"
        else "all"
    )
    im = g.land(mode).copy()
    d = ImageDraw.Draw(im)

    def path(points, c, r=1, w=11):
        g.route(d, mode, points, c, progress(r), w)

    def pin(point, name, dx=0, dy=-65, color=white):
        x, y = g.project(mode, point)
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=color, outline=bg, width=5)
        txt(d, x + dx, y + dy, name, 45, color, 5)

    t = progress(u * 1.5)
    if mode == "all":
        if k in ("north", "south"):
            path(g.old, green, t if k == "north" else 1)
            if k == "south":
                path(g.new, blue, t)
                pin(g.atami, "熱海", 95, 52, blue)
            pin(g.got, "御殿場", 0, -72, green)
        else:
            if k == "walk":
                path(g.foot, pink, t)
            if k == "limit":
                path(g.free, pink, t)
            if k == "jump":
                path(g.free, "#bcbbbb", 1, 6)
                path(g.cap, white, u * 3)
                if u > 0.42:
                    path(g.old, green, (u - 0.42) * 2.1, 7)
                pin(g.got, "御殿場", -5, -84, green)
                txt(d, 522, 992, "白：計算経路　緑：御殿場線", 40)
            txt(d, 524, 717, "箱根", 46)
        pin(g.old[0], "国府津", -35, -71)
        pin(g.old[-1], "沼津", 25, 61)
    if mode == "close":
        path(g.old, green, 1, 15)
        if k != "old":
            path(g.new, blue, 1, 15)
        pin(
            g.ogi,
            "下土狩駅"
            if k == "reveal" and u > 0.57
            else "旧・三島駅"
            if k != "old"
            else "三島駅",
            -17,
            -99,
            green,
        )
        if k == "reveal" or k == "new" and t > 0.56:
            pin(g.mishi, "今の三島駅", -30, 100, blue)
        txt(
            d,
            530,
            969,
            "御殿場線と東海道本線" if k != "old" else "熱海経由になる前",
            45,
        )
    if mode == "ash":
        path(g.ash, green, t if k == "pass" else 1)
        if k != "pass":
            path(g.box, pink, t)
        pin(g.box[0], "小田原", 42, 68)
        pin(g.box[-1], "三島", 65, 56)
        pin([139.013, 35.32], "足柄峠", 0, -72, green)
        if k == "time":
            txt(d, 357, 385, "10.1時間", 51, green)
            txt(d, 629, 820, "6.3時間", 51, pink)
    if mode == "anc":
        if k != "ancient":
            path(g.via, pink, 1 if k == "result" else t * 2)
        if k != "compare" or u > 0.45:
            path(g.direct, green, (u - 0.45) * 2.5 if k == "compare" else t)
        pin(g.direct[0], "横走", -20, -84)
        pin(g.direct[-1], "坂本", -10, -84)
        txt(d, 516, 244, "足柄峠", 48, green)
        if k != "ancient":
            txt(d, 502, 940, "箱根経由 24 km", 49, pink)
            if k == "result" or u > 0.6:
                txt(d, 492, 492, "17 km", 54, green)
    if mode == "coast":
        path(
            [
                [139.155, 35.25],
                [139.145, 35.23],
                [139.137, 35.20],
                [139.134, 35.18],
                [139.118, 35.154],
                [139.107, 35.144],
                [139.0777, 35.1037],
            ],
            pink,
            t,
        )
        pin([139.155, 35.25], "小田原")
        pin([139.0777, 35.1037], "熱海", 132, 0)
        txt(d, 754, 692, "相模湾", 54)
    return im


def extra(k, u):
    im = Image.new("RGB", (1080, 1080), bg)
    d = ImageDraw.Draw(im)
    if k == "sign":
        d.rounded_rectangle((98, 239, 982, 740), 25, fill=white)
        d.rectangle((98, 586, 982, 658), fill="#26946e")
        txt(d, 540, 410, "三 島", 143, bg, 0)
        txt(d, 540, 535, "みしま", 48, bg, 0)
        txt(d, 540, 876, "現在の駅名は？", 60, green)
    elif k == "slope":
        d.polygon([(0, 930), (1080, 520), (1080, 1080), (0, 1080)], fill="#386558")
        d.line((0, 930, 1080, 520), white, 12)
        x = 225 + 560 * u
        y = 922 - 0.38 * x
        im.paste(train, (int(x - 250), int(y - 350)), train)
        txt(d, 540, 128, "1 km 進んで 25 m 上る", 58)
        txt(d, 540, 236, "25‰（傾きを強調）", 47, green)
    elif k == "height":
        for j, (v, c, n) in enumerate(
            [(854, pink, "旧東海道"), (455, green, "御殿場線")]
        ):
            x = 304 + 445 * j
            h = round(v * progress(u * 2.2))
            d.rectangle((x - 110, 962 - h, x + 110, 962), fill=c)
            txt(d, x, 909 - h, str(h) + " m", 55)
            txt(d, x, 1014, n, 47, c)
    return im


train = (
    Image.open("../assets/irasutoya/steam_locomotive.png")
    .convert("RGBA")
    .transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    .resize((430, 316))
    .rotate(21, expand=True)
)


def frame(slug, i):
    j, f = divmod(i, 150)
    u = f / 149
    k = stories[slug][1][j][2]
    im = card(slug, j).copy()
    if slug in ("tanna-milk", "handcar") and k != "coast":
        from scenes import scene

        pic = scene(k, u)
    elif k in ["sign", "slope", "height"]:
        pic = extra(k, u)
    else:
        pic = mapping(k, u)
    im.paste(pic, (0, 278))
    ImageDraw.Draw(im).rectangle((0, 1358, 1080 * (i + 1) / 900, 1365), fill=green)
    return im


def render(slug):
    p = Path("out") / slug
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        str(p / "mix.mp3"),
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(p / "video.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(900):
            proc.stdin.write(frame(slug, i).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    dest = base / slug
    dest.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(p / "video.mp4", dest / "video.mp4")
    (dest / "title.md").write_text(stories[slug][0] + "\n")
    (dest / "description.txt").write_text(
        Path(slug + ".txt").read_text().strip()
        + "\n\n声　VOICEVOX:雀松朱司\n#東海道 #地理異変探索室 #Shorts\n"
    )
    print(slug, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or stories:
        render(name)
