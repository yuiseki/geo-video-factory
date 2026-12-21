from voices import stories
from design import BG, WHITE, ICE, CORAL, MINT, label, ease, circle
from PIL import Image, ImageDraw
from functools import lru_cache
import numpy as np
import math
from pathlib import Path
import sys
import shutil
import subprocess
import terrain as g

base = Path("../../../../_release/_shorts")
meta = {
    "eruption-802": (
        "平安時代の東海道",
        "802年の通行止め",
        "『日本紀略』の802年・803年の記録に基づく。足柄の線は現在の地形に基づく徒歩経路の試算です。箱根側の正確な経路と復帰の理由は未詳。",
    ),
    "two-sunsets": (
        "夕日が重なる日",
        "東京・練馬区",
        "練馬区役所展望ロビーでの観望時期の例。日付は年や場所で変わり、天候にも左右されます。図は方角の変化を示す模式図。写真は現象の例です。\n写真 Tatsuya0530（トリミング）https://commons.wikimedia.org/wiki/File:Diamond_Fuji_20140129.jpg CC BY 4.0 https://creativecommons.org/licenses/by/4.0/",
    ),
    "tsubame": (
        "昭和の超特急「燕」",
        "1930年の東海道線",
        "山北から御殿場にかけての補助機関車の運用を模式図で紹介。編成・勾配は説明用に簡略化しています。",
    ),
    "lake-dam": (
        "湖を作ったのは？",
        "箱根・芦ノ湖",
        "約3,000年前の神山の山体崩壊と早川のせき止め。現在の地形の上で位置関係を説明しています。岩の動きは模式表現です。",
    ),
    "edo-teahouse": (
        "江戸の茶屋の名物",
        "江戸時代・雑司が谷",
        "歌川広重「雑司かや不二見茶や」の細部を拡大。国立国会図書館所蔵、パブリックドメイン。https://dl.ndl.go.jp/pid/1303433",
    ),
    "limit": (
        "箱根に線路を引く",
        "国府津から沼津へ",
        "現地形上で勾配無制限の経路と上限35‰の経路を比較。後者は100m平滑化した標高を使用。実際の線形や工事費を再現する計算ではありません。",
    ),
    "meguro-two": (
        "江戸の２つの富士",
        "江戸時代・目黒",
        "目黒で富士を眺めた文化と富士塚の信仰。地形図は現在の地形から見た概略位置です。\n歌川広重「目黒新富士」「目黒元不二」 Wikimedia Commons（パブリックドメイン）https://commons.wikimedia.org/wiki/File:100_views_edo_024.jpg https://commons.wikimedia.org/wiki/File:100_views_edo_025.jpg",
    ),
    "ginza-section": (
        "地下鉄が空に出る",
        "東京・渋谷駅",
        "表参道側から渋谷へ下る地面と銀座線の高さを断面の模式図で比較。水平距離、線路の傾きや深さは説明のため簡略化しています。",
    ),
    "tanna-water": (
        "昭和の丹那トンネル",
        "1934年開通・東海道線",
        "熱海〜函南間の本坑約7.8kmと水抜き坑道の合計延長を比較。坑道の配置と本数は模式表現です。",
    ),
    "foreground": (
        "富士のすそ野は？",
        "東京・日暮里から西へ",
        "日暮里付近と富士山の間にある丹沢山地に注目。線は方角を示す概略図。実際の見え方には観測地点、地球の曲率や大気の影響もあります。",
    ),
}


def name(slug):
    return slug.split("/")[1]


def bits(slug):
    return stories[slug][1][0][2]


@lru_cache(5)
def art(k):
    return Image.open(
        next(Path("../../11/mt-fuji-disappear/assets/commons").glob(k + "*"))
    ).convert("RGB")


def detail(k, x, y, w):
    a = art(k)
    side = min(a.width * w, a.height)
    left = min(max(0, a.width * x - side / 2), a.width - side)
    t = min(max(0, a.height * y - side / 2), a.height - side)
    return a.transform(
        (1080, 1080),
        Image.Transform.EXTENT,
        (left, t, left + side, t + side),
        Image.Resampling.BILINEAR,
    )


def drawline(d, pts, t, c=MINT, width=12):
    pts = np.asarray(pts)
    ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = ds[-1] * t
    tip = tuple(np.interp(s, ds, col) for col in pts.T)
    path = [tuple(p) for p in pts[ds < s]] + [tip]
    if len(path) > 1:
        d.line(path, BG, width + 8)
        d.line(path, c, width)
    circle(d, *tip, 15, WHITE)


def pin(d, p, s, c=MINT, off=68):
    x, y = p
    circle(d, x, y, 20, BG)
    circle(d, x, y, 12, c)
    label(d, min(905, max(166, x)), y + off, s, 47, c, 320)


def relief(k, j, u):
    im, xy = g.land(k)
    im = im.copy()
    d = ImageDraw.Draw(im)
    t = ease(u * 1.25)
    if k == "eruption-802":
        a = xy(g.ash)
        f = xy(g.fuji)
        peak = a[np.argmin(a[:, 1])]
        drawline(d, a, t if j in (1, 5) else 1, MINT if j in (0, 1, 5) else "#a5a4af")
        pin(d, f, "富士山", WHITE, -66)
        pin(d, peak, "足柄峠", MINT, -68)
        if j in (0, 2):
            for n in range(4):
                r = 15 + 99 * ((u * 2 + n / 4) % 1)
                d.ellipse(
                    (f[0] - r, f[1] - r, f[0] + r, f[1] + r), outline=CORAL, width=5
                )
        if j in (2, 3, 4):
            x, y = peak
            for z in [-1, 1]:
                d.line((x - 38, y + z * 38, x + 38, y - z * 38), CORAL, 16)
        if j in (3, 4):
            x, y = xy(g.kami)
            r = 100 + 29 * math.sin(u * 7)
            d.ellipse((x - r, y - r, x + r, y + r), outline=ICE, width=9)
            label(d, x, y, "箱根", 56, ICE)
            label(d, 514, 931, "詳しい道筋は不明", 48)
        else:
            label(
                d,
                530,
                929,
                ["富士山と足柄", "峠を越える道", "通行不能", "", "", "803年５月"][j],
                65,
            )
    elif k == "limit":
        free, cap = xy(g.free), xy(g.cap)
        if j != 1:
            drawline(d, free, t if j in (0, 2) else 1, CORAL)
        if j in (4, 5):
            drawline(d, cap, t if j == 4 else 1)
        pin(d, free[0], "国府津", WHITE, -60)
        pin(d, free[-1], "沼津", WHITE)
        if j == 1:
            drawline(d, [free[0], free[-1]], t, ICE, 4)
        if j >= 4:
            pin(d, xy([138.935, 35.3]), "御殿場", MINT, -73)
        label(
            d,
            510,
            960,
            [
                "どこを通す？",
                "２地点を結ぶ",
                "勾配制限なし",
                "急な登り坂",
                "上限 35‰",
                "北へルートが移る",
            ][j],
            58,
        )
    elif k == "lake-dam":
        a, b = xy(g.kami), xy(g.lake)
        pin(d, a, "神山", WHITE, -68)
        pin(d, b, "芦ノ湖", ICE, 96)
        if j in (2, 3, 4):
            for i in range(27):
                p = ease((u * 1.6 - i * 0.019) if j == 3 else u * 0.32 if j == 2 else 1)
                pos = (
                    a
                    + (np.array([371, 350]) - a) * p
                    + [math.sin(i * 41) * 35, math.cos(i * 13) * 34]
                )
                circle(d, *pos, 12, BG)
                circle(d, *pos, 9, CORAL)
        if j in (0, 1, 5):
            r = 56 + 82 * u
            x, y = b if j == 0 else a if j == 1 else [371, 350]
            d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=5)
        label(
            d,
            500,
            952,
            [
                "湖の北に注目",
                "山と湖の距離",
                "山体崩壊",
                "谷を下る岩",
                "天然のダム",
                "早川をせき止めた",
            ][j],
            57,
        )
    else:
        m = k == "meguro-two"
        if m and j >= 2:
            return detail(
                "100_views_edo_0" + ("24" if j in (2, 4) else "25"),
                [0, 0, 0.31, 0.38, 0.58, 0.52][j],
                0.35 + 0.08 * u,
                0.78 + 0.17 * t,
            )
        a, b = xy(g.meguro if m else g.tokyo), xy(g.fuji)
        drawline(
            d,
            xy(np.linspace(g.meguro if m else g.tokyo, g.fuji, 520)),
            1 if j in (0, 4, 5) else t,
        )
        pin(d, b, "富士山", WHITE, -77)
        pin(d, a, "目黒" if m else "日暮里", WHITE)
        if not m and j >= 2:
            pos = xy([139.175, 35.515])
            pin(d, pos, "丹沢山地", CORAL, 77)
            r = 91 + 32 * math.sin(6 * u)
            d.ellipse((*list(pos - r), *list(pos + r)), outline=CORAL, width=6)
        if j == 1 and not m:
            for i in range(15):
                x = 730 + 20 * i
                y = 772 + i % 4 * 32
                d.rectangle(
                    (x, y - (1 - t) * (250 + i * 19), x + 18, y), fill="#d6dde0"
                )
        label(d, 514, 910, "目黒から西へ" if m else "日暮里  →  富士山", 57)
    return im


@lru_cache(10)
def card(slug, j):
    k = name(slug)
    title, sub, _ = meta[k]
    im = Image.new("RGB", (1080, 1920), BG)
    d = ImageDraw.Draw(im)
    label(d, 505, 106, sub, 45, MINT, 880)
    label(d, 510, 216, title, 81, WHITE, 930)
    for i, line in enumerate(stories[slug][1][j][1].split("|")):
        label(d, 500, 1465 + 109 * i, line, 75, WHITE if i == 0 else MINT, 894)
    credit = (
        "国土地理院 標高タイル加工  /  高さ強調" if bits(slug)[2] == "1" else "模式図"
    )
    if k == "meguro-two" and j >= 2:
        credit = "歌川広重  /  名所江戸百景"
    if k == "edo-teahouse":
        credit = "歌川広重  /  国立国会図書館"
    if k == "two-sunsets":
        credit = (
            "写真 Tatsuya0530  /  CC BY 4.0"
            if j in (0, 1, 5)
            else "夕日の方角  /  模式図"
        )
    label(d, 503, 1692, credit, 32, "#ceced5")
    label(d, 504, 1767, "地 理 動 画 工 場", 28, ICE)
    return im


def frame(slug, n):
    k = name(slug)
    j, f = divmod(n, 75)
    u = f / 74
    im = card(slug, j).copy()
    if k in g.settings:
        pic = relief(k, j, u)
        if not (k == "meguro-two" and j >= 2):
            z = 1 + 0.052 * ease(u if j % 2 == 0 else 1 - u)
            pic = Image.fromarray(
                g.cv2.warpAffine(
                    np.asarray(pic),
                    np.array([[z, 0, 540 * (1 - z)], [0, z, 540 * (1 - z)]]),
                    (1080, 1080),
                )
            )
    else:
        from flat import scene

        pic = scene(k, j, u)
    im.paste(pic, (0, 296))
    ImageDraw.Draw(im).rectangle((0, 1376, 1080 * (n + 1) / 450, 1383), MINT)
    return im


def render(slug):
    p = Path("out") / slug
    target = base / slug
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-filter_threads",
        "2",
        "-f",
        "rawvideo",
        "-s",
        "1080x1920",
        "-pix_fmt",
        "rgb24",
        "-r",
        "15",
        "-i",
        "-",
        "-i",
        str(p / "mix.mp3"),
        "-vf",
        "fps=30,format=yuv420p",
        "-c:v",
        "h264_nvenc",
        "-preset",
        "p4",
        "-cq",
        "18",
        "-b:v",
        "0",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(p / "video.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(450):
            proc.stdin.write(frame(slug, n).tobytes())
        proc.stdin.close()
        assert proc.wait() == 0
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p / "video.mp4", target / "video.mp4")
    (target / "title.md").write_text(stories[slug][0] + "\n")
    desc = meta[name(slug)][2]
    if bits(slug)[2] == "1":
        desc += "\n地形　国土地理院 標高タイルを加工（高さを強調） https://maps.gsi.go.jp/development/ichiran.html"
    (target / "description.txt").write_text(
        desc + "\n声　VOICEVOX:雀松朱司\n#地理 #Shorts\n"
    )
    print(slug, flush=True)


if __name__ == "__main__":
    for slug in stories:
        if not sys.argv[1:] or name(slug) in sys.argv[1:]:
            render(slug)
