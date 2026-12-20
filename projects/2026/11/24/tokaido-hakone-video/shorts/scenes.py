from PIL import Image, ImageDraw
from render import txt, bg, white, green, blue
from math import sin, cos, pi
from functools import lru_cache

ink = "#202025"
wood = "#a74d3b"
sky = "#c7e4e1"


@lru_cache(None)
def photo():
    return Image.open("../assets/commons/Tanna_Tunnel_under_construction.jpg").convert(
        "RGB"
    )


def cow(d, x, y):
    for a in (0, 40, 177, 218):
        d.line((x + a, y, x + a - 6, y + 110), ink, 23)
    d.rounded_rectangle((x - 33, y - 120, x + 235, y + 35), 59, white, ink, 7)
    for a, b, r in [(17, -72, 40), (93, -9, 32), (157, -87, 33)]:
        d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), ink)
    d.ellipse((x + 193, y - 108, x + 297, y + 14), white, ink, 6)
    d.ellipse((x + 182, y - 122, x + 232, y - 84), ink)
    d.ellipse((x + 264, y - 122, x + 312, y - 84), ink)
    d.ellipse((x + 206, y - 36, x + 286, y + 13), "#ffb2a7", ink, 4)
    for b in [221, 260]:
        d.ellipse((x + b, y - 72, x + b + 10, y - 59), ink)


def dairy(k, u):
    im = Image.new("RGB", (1080, 1080), sky)
    d = ImageDraw.Draw(im)
    if k == "photo":
        a = photo()
        w, h = a.size
        z = int(45 * u)
        im = Image.new("RGB", (1080, 1080), bg)
        im.paste(a.crop((z, z // 2, w - z, h - z // 2)).resize((1080, 680)), (0, 200))
        txt(ImageDraw.Draw(im), 540, 99, "丹那トンネルの工事風景", 54)
        txt(ImageDraw.Draw(im), 540, 973, "熱海  ━━━  函南", 52, green)
        return im
    d.polygon(
        [(0, 185), (290, 357), (640, 208), (1080, 359), (1080, 1080), (0, 1080)],
        "#729883",
    )
    d.polygon([(0, 302), (430, 421), (1080, 149), (1080, 1080), (0, 1080)], "#447c69")
    d.rectangle((0, 465, 1080, 1080), "#86b379")
    if k == "carton":
        d.rectangle((0, 585, 1080, 1080), "#66483e")
        d.ellipse((493, 556, 1003, 1066), ink, "#ada79e", 37)
        d.rectangle((512, 813, 984, 1080), ink)
        for x in [571, 891]:
            d.line((x, 1080, 747, 826), white, 12)
        d.rectangle((115, 258, 436, 943), white, ink, 6)
        d.polygon([(115, 259), (179, 165), (376, 165), (436, 259)], "#33797a")
        d.rectangle((176, 139, 376, 172), white, ink, 4)
        d.rectangle((117, 360, 432, 605), "#33797a")
        txt(d, 276, 424, "丹 那", 66)
        txt(d, 276, 531, "牛 乳", 66)
        txt(d, 277, 763, "MILK", 70, ink, 0)
        txt(d, 741, 394, "？", int(184 + 14 * sin(u * 10)), green)
    elif k in ("pasture", "field"):
        txt(d, 540, 101, "丹那盆地", 64)
        for x in range(0, 1150, 94):
            d.rectangle((x, 460, x + 18, 604), white)
        d.rectangle((0, 502, 1080, 523), white)
        if k == "field":
            d.rectangle((0, 842, 1080, 1080), "#589fac")
            for x in range(30, 1080, 76):
                for i in [-1, 0, 1]:
                    d.line((x, 996, x + 23 * i, 917), "#275849", 8)
        cow(d, 310 + int(u * 95), 718 + int(4 * sin(12 * u)))
        if k == "pasture":
            cow(d, 60, 932)
            cow(d, 720, 896)
            txt(d, 540, 285, "酪農への転換", 64, green)
    else:
        txt(d, 540, 89, "丹那盆地の地下", 57)
        d.rectangle((0, 466, 1080, 1080), "#61473e")
        d.rectangle((0, 471, 1080, 525), "#916553")
        amount = u if k == "drain" else 1
        for x in range(0, 1080, 4):
            h = 555 + amount * (110 + 174 * (1 - abs(x - 540) / 540))
            d.line((x, h, x, 1060), "#327498", 5)
        d.rectangle((130, 403, 950, 462), "#5f453e" if k == "dry" else "#4194ac")
        for x in range(155, 950, 52):
            for m in [-1, 0, 1]:
                d.line(
                    (x, 439, x + 19 * m, 372),
                    "#78a564" if k == "drain" else "#b18c7c",
                    6,
                )
        d.ellipse((382, 749, 698, 1065), ink, "#c6c1b9", 23)
        d.rectangle((405, 903, 675, 1080), ink)
        for i in range(11):
            x = 440 + i * 20
            y = 870 + ((u * 4 + i * 0.31) % 1) * 170
            d.line((x, y, x, y + 27), blue, 6)
        txt(d, 540, 285, "水田" if k == "drain" else "水が足りない", 57)
        txt(d, 182, 874, "地下水", 46)
        txt(d, 540, 1000, "トンネル", 43)
    return im


def cart(k, u):
    im = Image.new("RGB", (1080, 1080), sky)
    d = ImageDraw.Draw(im)
    d.ellipse((760, 50, 932, 222), "#ff927b")
    d.polygon([(0, 196), (300, 347), (475, 318), (1080, 715), (0, 715)], "#54877b")
    d.rectangle((0, 645, 1080, 886), "#5091a1")
    d.rectangle((0, 886, 1080, 1080), "#554644")
    for i in range(13):
        p = i * 105 - int(910 * u) % 105
        d.line((p, 910, p - 32, 1050), "#987265", 35)
    d.rectangle((0, 873, 1080, 898), ink)
    d.rectangle((0, 876, 1080, 881), white)
    hidden = k == "car" or k == "push" and u < 0.48
    x = int((258 if hidden else 409) + 65 * u)
    if k == "finish":
        x = int(335 + 300 * u)
    y = int(4 * sin(38 * u))
    for ax in (x + 106, x + 418):
        d.ellipse((ax - 74, 728 + y, ax + 74, 876 + y), ink, white, 5)
        for i in range(6):
            angle = 2 * pi * i / 6 + 12 * u
            d.line(
                (ax, 802 + y, ax + 60 * cos(angle), 802 + y + 60 * sin(angle)), white, 5
            )
    d.rectangle((x, 411 + y, x + 514, 749 + y), wood, ink, 9)
    d.rounded_rectangle((x - 29, 371 + y, x + 543, 423 + y), 20, ink)
    for i in range(6):
        a = x + 18 + i * 81
        d.rectangle((a, 441 + y, a + 71, 601 + y), "#d9ebe7", ink, 5)
        d.ellipse((a + 11, 481 + y, a + 60, 538 + y), ink)
        d.rounded_rectangle((a + 9, 540 + y, a + 63, 596 + y), 15, "#38657a")
    txt(d, x + 256, 667 + y, "熱 海 行", 51)
    if not hidden:
        d.line((x - 323, 598, x + 7, 598), ink, 18)
        for i in range(2):
            a = x - 160 * i - 107
            phase = 2 * pi * u * 6 + i * 2.4
            z = round(7 * sin(phase))
            for j in [-1, 1]:
                foot = a - 52 + j * 70 * sin(phase)
                d.line(
                    [
                        (a - 57, 700 + z),
                        (a - 16 + j * 44 * sin(phase), 770),
                        (foot, 866 - max(0, j * 27 * cos(phase))),
                    ],
                    ink,
                    24,
                )
            d.line((a - 59, 703 + z, a - 15, 589 + z), "#32333d", 62)
            d.line([(a - 24, 609 + z), (a + 22, 638), (a + 81, 598)], ink, 23)
            d.ellipse((a - 41, 489 + z, a + 34, 570 + z), ink)
            d.line((a - 45, 517 + z, a + 39, 517 + z), white, 9)
    title = {
        "car": "動力は？",
        "push": "人力！" if not hidden else "馬？",
        "seats": "乗客 ６人",
        "workers": "車夫 ２人の例",
        "finish": f"{25.6 * min(1, u * 1.25):.1f} km",
    }[k]
    txt(d, 524, 165, title, 82)
    return im


def scene(k, u):
    return (
        cart(k, u)
        if k in ("car", "push", "seats", "workers", "finish")
        else dairy(k, u)
    )
