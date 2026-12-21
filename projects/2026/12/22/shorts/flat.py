from design import BG, MINT, ICE, CORAL, WHITE, label, ease, blank, circle
from PIL import ImageDraw
from render import detail, drawline
import math


def train(d, x, y, c, u, engine=True):
    d.rounded_rectangle((x - 98, y - 85, x + 98, y - 17), 9, c)
    if engine:
        d.rectangle((x - 94, y - 145, x - 17, y - 76), c)
        d.rectangle((x - 83, y - 134, x - 34, y - 92), BG)
        d.rectangle((x + 42, y - 137, x + 72, y - 81), c)
        d.rectangle((x + 34, y - 142, x + 81, y - 124), c)
        for n in range(4):
            a = (u * 3 + n / 4) % 1
            circle(
                d,
                x + 58 - 112 * a,
                y - 155 - 111 * a,
                9 + 18 * a,
                ("#ccced3" if a < 0.5 else "#7a7c87"),
            )
    else:
        for z in range(5):
            d.rectangle((x - 83 + z * 35, y - 73, x - 58 + z * 35, y - 41), BG)
    for h in (-61, 0, 61):
        circle(d, x + h, y - 17, 23, BG)
        circle(d, x + h, y - 17, 17, c)
        d.line(
            (
                x + h,
                y - 17,
                x + h + 16 * math.cos(38 * u),
                y - 17 + 16 * math.sin(38 * u),
            ),
            BG,
            6,
        )


def scene(k, j, u):
    im = blank()
    d = ImageDraw.Draw(im)
    t = ease(u * 1.2)
    if k == "edo-teahouse":
        x, y, w = [
            (0.505, 0.514, 0.657),
            (0.514, 0.436, 0.61),
            (0.331, 0.55, 0.321),
            (0.60, 0.585, 0.46),
            (0.68, 0.459, 0.27),
            (0.784, 0.214, 0.227),
        ][j]
        return detail("NDL1303433", x, y, w * (1 - 0.121 * t))
    if k == "two-sunsets":
        if j in (0, 1, 5):
            im = detail(
                "Diamond_Fuji",
                0.5,
                0.51,
                [0.525, 0.38, 0.53, 0.53, 0.53, 0.52][j] * (1 - 0.21 * t),
            )
            d = ImageDraw.Draw(im)
            if j == 1:
                label(d, 520, 920, "１年に２回？", 72)
            if j == 5:
                label(d, 520, 920, "11月　／　１月", 74)
            return im
        label(d, 521, 124, "西の空を見たとき", 56)
        d.line((70, 802, 993, 802), "#676779", 6)
        for x, msg in [(161, "南寄り"), (887, "北寄り")]:
            label(d, x, 891, msg, 42)
        d.polygon(
            [(40, 794), (230, 750), (431, 563), (500, 563), (692, 732), (1009, 794)],
            "#466576",
        )
        d.polygon(
            [
                (340, 649),
                (431, 563),
                (500, 563),
                (593, 645),
                (495, 617),
                (454, 645),
                (412, 614),
            ],
            WHITE,
        )
        x = [
            0,
            0,
            880 - 640 * t,
            230 + 650 * (2 * u - 1) ** 2,
            230 + 650 * (2 * u - 1) ** 2,
        ][j]
        if j == 4:
            for xx in range(465, 900, 28):
                d.line((xx, 358, xx + 15, 358), ICE, 4)
            d.line((465, 360, 465, 555), WHITE, 4)
        circle(d, x, 504, 59, CORAL)
        label(
            d,
            520,
            244,
            ["", "", "季節で移動", "冬至で折り返す", "11月" if u < 0.5 else "１月"][j],
            71,
            MINT,
        )
    elif k == "tsubame":
        label(
            d,
            515,
            115,
            [
                "後ろの機関車に注目",
                "御殿場経由",
                "急勾配",
                "山北駅",
                "２両の力で登る",
                "御殿場付近",
            ][j],
            61,
        )
        slope = 0.193 if j in (2, 4) else 0

        def ground(x):
            return 700 - (x - 540) * slope

        for x in range(-20, 1120, 46):
            a = x - (u * 230) % 46
            d.line((a, ground(a), a + 3, ground(a) + 27), "#838193", 13)
        d.line((0, ground(0), 1080, ground(1080)), WHITE, 8)
        offset = (u - 0.5) * 96
        for i in range(3):
            x = 871 - i * 211 + offset
            train(d, x, ground(x) - 8, MINT if i == 0 else ICE, u, i == 0)
        if j in (0, 3, 4, 5):
            x = 238 + offset - 254 * ([t, 0, 0, 1 - t, 0, t][j])
            train(d, x, ground(x) - 8, CORAL, u)
        label(
            d,
            510,
            916,
            [
                "切り離し",
                "超特急「燕」",
                "25 ‰",
                "補助機関車",
                "押す　→　　引く　→",
                "ここからは先頭だけ",
            ][j],
            58,
            CORAL,
        )
    elif k == "ginza-section":
        label(d, 226, 171, "表参道", 58, ICE)
        label(d, 839, 171, "渋谷", 58, MINT)
        y = 750 if j != 3 else 344 + 406 * t
        ground = [(0, 344), (251, 344), (702, y), (1080, y)]
        d.polygon(ground + [(1080, 1080), (0, 1080)], "#333443")
        d.line(ground, ICE, 10)
        if j != 3:
            for x in (727, 867, 1007):
                d.rectangle((x, 572, x + 19, 742), "#a7acb9")
            d.line((0, 501, 1080, 573), BG, 37)
            d.line((0, 501, 1080, 573), CORAL, 11)
            x = 130 + int(788 * ([0.96, 0.06 * t, t, 0, t, t][j]))
            y = 493 + x // 15
            d.rounded_rectangle((x - 113, y - 90, x + 113, y), 14, WHITE)
            for i in range(5):
                d.rectangle((x - 99 + 42 * i, y - 75, x - 69 + 42 * i, y - 35), BG)
            d.rectangle((x - 112, y - 28, x + 112, y - 12), CORAL)
        label(
            d,
            510,
            944,
            [
                "地下から３階へ",
                "地下 約８m",
                "地面と線路",
                "高低差 約20m",
                "線路の傾きに注目",
                "谷の上を通る",
            ][j],
            62,
        )
    elif k == "tanna-water":
        label(
            d,
            530,
            115,
            [
                "本坑の長さ",
                "２種類の穴",
                "本坑を掘る",
                "湧き出す地下水",
                "排水用の坑道",
                "合計の長さを比較",
            ][j],
            62,
        )
        if j in (0, 1, 5):
            for i, (s, c, n) in enumerate(
                [("列車が走る本坑", MINT, 7.8), ("水抜き坑道の合計", ICE, 14)]
            ):
                if j == 0 and i:
                    continue
                y = 256 + i * 379
                label(d, 523, y, s, 49)
                q = t if (j == 0 or i) else 1
                if i and j == 1:
                    label(d, 519, y + 171, "？ km", 92, c)
                else:
                    d.rounded_rectangle((90, y + 82, 101 + 59 * n * q, y + 160), 16, c)
                    label(d, 520, y + 241, ("14 km 超" if i else "7.8 km"), 73, c)
            if j == 0:
                train(d, 167 + 570 * u, 882, ICE, u)
                d.line((0, 882, 1080, 882), WHITE, 8)
        else:
            label(d, 160, 338, "熱海", 57)
            label(d, 891, 338, "函南", 57)
            d.rounded_rectangle((52, 447, 1024, 614), 52, "#484c59")
            a = 75 + 473 * (t if j == 2 else 1)
            d.line((76, 530, a, 530), MINT, 73)
            if j >= 3:
                for i in range(26):
                    x = 536 + 133 * math.sin(i * 6.72)
                    y = 203 + (i * 67 + u * 620) % 339
                    circle(d, x, y, 10, ICE)
                if j == 4:
                    drawline(d, [(540, 534), (540, 772), (88, 772)], t, ICE, 32)
            label(
                d,
                531,
                951,
                ["", "", "掘削中", "地下水が流れ込む", "水を外へ逃がす"][j],
                57,
                ICE,
            )
    return im
