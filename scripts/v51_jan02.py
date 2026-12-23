"""1月2日 箱根駅伝の回の v5.1 サムネイル 3 案。3D の画の切り抜きと矢印は v5_jan02.py から借りる。"""

import thumbnail_v51 as v51
import v5_jan02 as v5
from PIL import Image, ImageDraw, ImageFilter

SLUG = v5.SLUG
ROUTE, DOWN = "#f0321f", "#57c3e6"  # 登りは朱、下りは青

# 3D の画 (1920x1080) に描いてある 5 区の線をなぞった点。細い線の上に太く描き直す。山の上から下への順。
CLIMB = [(945, 522), (1000, 532), (1011, 575), (983, 577), (997, 617), (1037, 650), (1036, 682), (1012, 702),
         (1065, 705), (1085, 750), (1160, 777), (1265, 852), (1252, 887), (1302, 922), (1280, 942), (1225, 946),
         (1175, 922), (1125, 965), (1050, 990), (1105, 1010), (1057, 1042), (1015, 1020), (1015, 1055)]
WALL = [(916, 425), (928, 444), (960, 451), (982, 461), (1020, 464), (1056, 471), (1042, 477), (1055, 492),
        (1067, 505), (1035, 514), (1011, 520), (1012, 530), (967, 552), (950, 572), (930, 599), (941, 605),
        (934, 621), (945, 634), (967, 645), (1004, 676)]


def place(points, scale, x, y):
    return [(px * scale + x, py * scale + y) for px, py in points]


def archive():
    # 往路の標高の断面。横は距離、縦は標高で、縦を大きく強調している。朱が 5 区。
    art = v5.module(v5.EPISODE / "packaging/thumbs.py").profile_art(
        800, 668, "#dcebe3", "#3d6b58", ROUTE
    )
    return v51.paper("箱根駅伝", "なぜ壁が", art, seal=(533, 104))


def observation():
    view = (0.78, 200, -90)
    im = v5.plate("climb", 35, *view, 1.6)
    # 上の端の細かい折り返しは、矢印の頭で覆う。
    v5.arrow(im, place(CLIMB[4:], *view)[::-1] + [(944, 268)], ROUTE, 24, 92)
    v5.arrow(im, [(1095, 312), (1138, 415), (1238, 490)], DOWN, 30, 62)
    return v51.observe(im, "5区と6区", "何が違う？")


def mystery():
    view = (1.3, -690, -222)
    im = v5.plate("wall", 11.5, *view, 1.9)
    # 遠くの山の青緑を、近くで見た山の緑に寄せる。
    r, g, b = im.split()
    im = Image.merge("RGB", (r.point(lambda v: min(255, v * 1.12)), g, b.point(lambda v: v * 0.8)))
    # 印が緑の山に沈まないように、左下の隅だけ、上の見出しの下地と同じ白へぼかす。
    corner = Image.new("L", im.size, 0)
    ImageDraw.Draw(corner).ellipse((-90, 500, 265, 800), fill=235)
    im.paste("#fbfaf4", (0, 0), corner.filter(ImageFilter.GaussianBlur(38)))
    d = ImageDraw.Draw(im)
    line = place(WALL, *view)
    for width, colour in ((32, "white"), (22, ROUTE)):
        d.line(line, colour, width, joint="curve")
        for x, y in (line[0], line[-1]):
            r = width / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=colour)
    im = v51.ask(im, ("平地なら", v51.INK), ("何km？", v51.RED))
    v51.label(im, 975, 520, "箱根5区", 130)
    return im


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2027-01")
