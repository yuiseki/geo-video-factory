from voices import stories
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import cv2
import numpy as np
import json
import subprocess
import sys
from functools import lru_cache

cv2.setNumThreads(1)
base = Path("../../../../../_release/_shorts/mt-fuji-disappear")
assets = Path("../assets/commons")
files = dict(
    skyline="Shibuya_and*",
    pilgrim="Fuji_Pilgrim*",
    climb="冨*諸人*",
    shin="Shinagawa*",
    descent="不二詣*",
    lake="Fuji_Kawaguchi*",
    print="100_views_edo_084*",
    meguro="100_views_edo_024*",
    jujo="十条富士塚*",
    toyota="Toyota*13.jpg",
    nip="Nippori*01.jpg",
    hinashi="Hinashi*",
    tea="NDL130*",
)
photos = {k: next(assets.glob(v)) for k, v in files.items()}
credits = json.loads(Path("../cowrite/credits-commons.json").read_text())
labels = dict(
    skyline="六本木ヒルズからの眺め",
    pilgrim="富士山の巡礼者 ｜ 1880年ごろ",
    climb="葛飾北斎「諸人登山」",
    shin="東京・品川神社",
    descent="三代歌川広重「不二詣諸品下山之図」",
    lake="河口湖からの富士山",
    print="歌川広重「目黒爺々が茶屋」",
    meguro="歌川広重「目黒新富士」",
    jujo="東京・十条富士塚",
    toyota="東京・豊田神社",
    nip="東京・日暮里富士見坂",
    hinashi="日無坂と富士見坂",
    tea="歌川広重「雑司かや不二見茶や」",
    block="日暮里富士見坂 ｜ 3D計算図",
    reverse="日暮里 ｜ 建物を戻すシミュレーション",
    terrain="武蔵野台地 ｜ 高さを強調",
    hill="台地と谷 ｜ 高さを強調",
    tele="日暮里 ｜ 地形だけの望遠図",
    dots="坂の周囲250m以内 ｜ 地形のみ",
)
meta = {
    "twice": (
        "消えた二つの富士山",
        "日暮里富士見坂から見えなくなった富士山と、江戸で親しまれた富士講。景色と記憶を重ねた「二度消えた」という比喩です。信仰の消滅を意味するものではありません。",
        "#日暮里 #富士講",
    ),
    "fujiko": (
        "江戸っ子と富士講",
        "旅費を仲間で出し合い、富士山に登ってお参りする。遠い山と江戸の人々を結んだ富士講を、北斎の浮世絵や明治期の資料でたどります。「八百八講」は盛んだったことを表す言い回しです。",
        "#富士講 #江戸",
    ),
    "fujizuka": (
        "町に作った富士山",
        "江戸の町に築かれた小さな富士山、富士塚。品川神社の階段から、広重が描いた目黒の富士塚、今の東京に残る十条や豊田神社の富士塚までをたどります。",
        "#富士塚 #品川神社",
    ),
    "earth-curvature": (
        "地球の丸みと富士山",
        "日暮里富士見坂から富士山まで約102.8km。地球の丸みと大気の屈折（k=0.13）を考慮すると、山頂は平面の場合より約722m低く見える計算です。途中の丹沢の稜線をかすめる視線と比べます。建物や雲を除いた地形の計算です。",
        "#地球の丸み #丹沢",
    ),
    "fujimi-names": (
        "地名に残った眺め",
        "日暮里では富士山の姿が隠れても富士見坂の名前が残りました。東京の坂と武蔵野台地の縁に注目します。富士見坂の数は旧称や別名の扱いで変わります。",
        "#富士見坂 #武蔵野台地",
    ),
    "no-buildings": (
        "建物のない東京",
        "渋谷の宮益坂と目黒駅近くで、建物の有無を比較。映像では建物を薄く透かし、見通しの計算では建物を除外しています。調べた19の坂の概略位置から各250m以内に、建物がなければ富士山の山頂の一点を見通せる地点がありました。坂の全域から見えるという意味ではありません。現代の地形で地球の丸みと大気の屈折を考慮しました。",
        "#宮益坂 #目黒",
    ),
}


def info(slug):
    title, rows = stories[slug]
    head, desc, tags = meta[slug]
    p = base / slug
    p.mkdir(exist_ok=True)
    (p / "title.md").write_text(title + "\n")
    sources = []
    for key in dict.fromkeys(r[2] for r in rows):
        if key in photos:
            name = photos[key].name
            entry = next((x for x in credits if x["file"].endswith("/" + name)), None)
            credit = (
                entry["credit_text"]
                if entry
                else {
                    "skyline": "Syced（CC0）",
                    "hinashi": "Asanagi（CC0）",
                    "nip": "Higa4（CC0）",
                    "meguro": "歌川広重（Public domain）",
                    "print": "歌川広重（Public domain）",
                }[key]
            )
            sources.append(
                labels[key]
                + "　"
                + credit
                + "\nhttps://commons.wikimedia.org/wiki/File:"
                + name
            )
    if slug not in ["fujiko", "fujizuka"]:
        sources.append("国土地理院 地理院タイル（標高・空中写真等）を加工")
        if slug != "earth-curvature":
            sources.append(
                "国土交通省 PLATEAU（東京都 2025）、© OpenStreetMap contributors https://www.openstreetmap.org/copyright\n建物の高さと形には推定を含み、木や電柱は除外しています。"
            )
    (p / "description.txt").write_text(
        desc
        + "\n\n出典・素材（写真と絵は一部を拡大・切り抜き）\n"
        + "\n".join(sources)
        + "\n声　VOICEVOX:雀松朱司\n\n"
        + tags
        + " #富士山 #Shorts\n"
    )


@lru_cache(16)
def load(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im.thumbnail((3000, 3000))
    return np.array(im)


@lru_cache(None)
def font(size, serif):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto"
        + ("Serif" if serif else "Sans")
        + "CJK-Black.ttc",
        size,
    )


def label(im, x, y, s, size, color="white", serif=False):
    d = ImageDraw.Draw(im)
    while d.textlength(s, font=font(size, serif)) > 970:
        size -= 1
    d.text(
        (x, y),
        s,
        font=font(size, serif),
        fill=color,
        anchor="mm",
        stroke_width=2,
        stroke_fill="#16161d",
    )


def crop(a, u, key):
    h, w = a.shape[:2]
    side = int(min(w, h) * (0.99 - 0.12 * u))
    cx = {
        "skyline": 0.47,
        "climb": 0.31,
        "shin": 0.45,
        "descent": 0.35 + 0.28 * u,
        "tea": 0.5,
    }.get(key, 0.5)
    x = max(0, min(w - side, int(w * cx - side / 2)))
    y = int((h - side) * (0.48 if key != "meguro" else 0.28))
    return cv2.resize(a[y : y + side, x : x + side], (1080, 1080))


@lru_cache(12)
def card(slug, j):
    header = meta[slug][0]
    _, cap, key = stories[slug][1][j]
    accent = ["#9feadd", "#ff9786", "#ffc2bc", "#9bddff", "#cbbafa", "#70f5cb"][
        list(stories).index(slug)
    ]
    im = Image.new("RGB", (1080, 1920), "#16161d")
    label(im, 520, 110, header, 64, accent, slug in ("twice", "fujiko", "fujizuka"))
    label(
        im,
        520,
        213,
        labels.get(
            key,
            "日暮里 → 富士山 ｜ 高さを強調"
            if slug == "earth-curvature"
            else "東京 ｜ 3Dシミュレーション",
        ),
        39,
    )
    for n, s in enumerate(cap.split("|")):
        label(
            im,
            516,
            1465 + 104 * n + (52 if "|" not in cap else 0),
            s,
            79,
            accent if n else "white",
        )
    label(
        im,
        516,
        1688,
        "地理異変探索室   /   "
        + (
            "写真・絵の出典は概要欄へ"
            if key in photos
            else "地理院タイルを加工"
            + (
                ""
                if slug == "earth-curvature"
                else "・PLATEAU・© OpenStreetMap contributors"
            )
        ),
        28,
        "#d5d3d8",
    )
    return np.array(im)


def frame(slug, i):
    j, part = divmod(i, 150)
    u = part / 149
    k = stories[slug][1][j][2]
    a = card(slug, j).copy()
    if k in photos:
        img = crop(load(photos[k]), u if j % 2 == 0 else 1 - u, k)
    elif k in ("block", "reverse"):
        n = (
            1700
            if k == "block"
            else int(
                np.interp(u, [0, 0.13, 0.75, 0.89, 1], [2405, 2405, 1925, 1800, 1740])
            )
        )
        if 1800 < n < 1925:
            n = 1800
        img = cv2.resize(
            load(f"../out/ch01/frames/{n:05}.jpg")[165:985, 550:1370], (1080, 1080)
        )
    elif k in ("hill", "terrain"):
        n = round((460 if k == "hill" else 210) + u * 60)
        im = Image.new("RGB", (1080, 1080), "#16161d")
        pic = load(f"../out/ch05/frames/{n:05}.jpg")[78:990, 125:1795]
        im.paste(Image.fromarray(cv2.resize(pic, (1080, 590))), (0, 245))
        label(
            im,
            520,
            123,
            "東京の西側" if k == "terrain" else "日暮里の高低差",
            62,
            "#cbbafa",
        )
        label(
            im,
            520,
            947,
            "台地と低地の境に注目" if k == "terrain" else "坂は台地と谷をつなぐ",
            52,
        )
        img = np.asarray(im)
    elif k == "tele":
        img = crop(load("../work/ch02-profile/tele-dem.png"), u, k)
    elif k in ("flat", "ridge", "bend", "ray"):
        if "../cowrite" not in sys.path:
            sys.path.insert(0, "../cowrite")
        import ch02_profile as profile

        progress = u if k == "bend" else float(k == "ray")
        h = profile.HGT - progress * profile.DROP
        x = 75 + 925 * profile.DIST / profile.D
        y = 805 - h * 0.157
        canvas = Image.new("RGB", (1080, 1080), "#16161d")
        pen = ImageDraw.Draw(canvas)
        pen.polygon([(75, 960), *zip(x, y), (1000, 960)], fill="#417566")
        pen.line(list(zip(x, y)), fill="#9ee8c7", width=4)
        y0 = 805 - profile.EYE * 0.157
        stop = 0.61 * u if k == "flat" else (0.61 + 0.39 * u if k == "ridge" else 1)
        end = 805 - profile.sightline(h)[-1] * 0.157
        pen.line(
            (75, y0, 75 + 925 * stop, y0 + (end - y0) * stop), fill="#fffafa", width=5
        )
        label(
            canvas,
            520,
            76,
            "山頂まで 約103km"
            if j == 1
            else "丹沢まで 約62km"
            if j == 2
            else "丸みと屈折による低下",
            55,
            "#9bddff",
        )
        label(canvas, 178, 884, "日暮里", 46)
        label(canvas, 618, y[profile.I_TANZ] - 80, "丹沢", 48)
        label(canvas, 882, y[-1] - 66, "富士山", 48)
        if j >= 3:
            label(
                canvas,
                263,
                315,
                f"−{round(progress * profile.DROP[-1])} m",
                71,
                "#9bddff",
            )
            pen.line((1000, 215, 1000, y[-1]), fill="#9bddff", width=6)
        label(canvas, 520, 1010, "白線は丹沢の稜線をかすめる視線", 39)
        img = np.asarray(canvas)
    elif k == "dots":
        sheet = Image.new("RGB", (1080, 1080), "#16161d")
        rows = json.loads(Path("../work/slope-views-summary.json").read_text())
        assert len(rows) == 19 and all(r["without"]["visible_share"] > 0 for r in rows)
        count = min(19, 1 + int(u * 26))
        for r in rows:
            idx = r["i"]
            x, y = 275 + 510 * (idx // 10), 105 + 88 * (idx % 10)
            label(
                sheet,
                x,
                y,
                ("● " if idx < count else "○ ")
                + r["name"].replace("富士見坂 (", "").replace(")", ""),
                37,
                "#70f5cb" if idx < count else "#aaaabb",
            )
        label(sheet, 780, 910, f"{count} / 19", 58)
        img = np.asarray(sheet)
    else:
        name = "meguro" if k.startswith("meg") else "miyamasu"

        def eye(which):
            return crop(
                load("../work/ch03/img/eye-" + name + "-" + which + ".jpg"), 0, k
            )

        img = eye("with" if k.endswith("with") else "clear")
        if k.endswith("wipe"):
            cut = int(1080 * min(1, max(0, (u - 0.18) / 0.72)))
            img[:, cut:] = eye("with")[:, cut:]
            img[:, cut : cut + 5] = [112, 245, 203]
    a[279:1359] = img
    a[1359:1366, : int(1080 * (i + 1) / 900)] = [112, 245, 203]
    return a


def render(slug):
    info(slug)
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
            proc.stdin.write(frame(slug, i))
        proc.stdin.close()
        assert proc.wait() == 0
    import shutil

    shutil.copyfile(p / "video.mp4", base / slug / "video.mp4")
    print(slug, flush=True)


if __name__ == "__main__":
    for slug in sys.argv[1:] or list(stories):
        render(slug)
