"""場面の絵。scene(作品, 台詞の番号 0〜5, 台詞の中の進み 0〜1) が (1080x1080 の RGB, 建物の 3D を使ったか) を返す。"""

from functools import lru_cache
import math
from pathlib import Path
from PIL import Image, ImageDraw
from design import BG, CORAL, ICE, MINT, WHITE, circle, ease, label

DEC = Path("../..")
SHIBUYA = DEC / "12/shibuya-complex-valley/trial/out/opening-v1/frames"
SINK = DEC / "16/tokyo-flat-or-tall/opening/out/sink/frames"
PHOTO = DEC / "12/shibuya-complex-valley/trial/assets/photos"
ICON = Path("../../../../../tmp/.cache/irasutoya")
SOIL = "#3b3a40"
GRAY = "#8f8d99"

CITY = "建物：国土交通省 PLATEAU　空中写真・標高：国土地理院"
RAIN = "模式図　資料：東急・UR都市機構、東京都、国土交通省"
EDO = "資料：東京都都市整備局「江戸の土地利用」"
CITY_TEXT = """建物：国土交通省 PLATEAU の3D都市モデルを加工して表示
地図データ：© OpenStreetMap contributors (ODbL)
空中写真と標高：国土地理院 (地理院タイル) を加工
建物の高さと形には推定を含みます。"""

META = {
    "valley-reveal": dict(
        sub="渋谷駅と東西の坂",
        head="ビルを沈めたら？",
        credits=["写真：Rs1421 (CC BY 3.0)", CITY, CITY]
        + [CITY + "　高さ3倍"] * 3,
        description=f"""渋谷駅のまわりのビルを透明にして地面に沈め、標高方向を3倍に強調して、谷の形を見せます。ビルを沈める動きと生やす動きは演出です。
{CITY_TEXT}
地形：東京都デジタルツイン実現プロジェクトの3D点群、国土地理院の標高タイルを加工
宮益坂の写真：Rs1421、CC BY 3.0、切り抜き
https://commons.wikimedia.org/wiki/File:Miyamasu-Zaka-Shibuya-01.jpg
https://creativecommons.org/licenses/by/3.0/""",
    ),
    "rain-store": dict(
        sub="渋谷駅の地下の水対策",
        head="雨をためる理由は？",
        credits=[CITY, "写真：Syced (CC0)　断面は模式図", RAIN, RAIN]
        + ["写真：Syced (CC0)　" + RAIN, RAIN],
        description=f"""1999年8月の大雨では、半蔵門線の渋谷駅に水が流れ込みました。西口の雨水貯留管は約4,000立方メートル (2006年度)、東口の雨水貯留槽は地下約25メートル、約4,000立方メートル (2020年) です。
断面図は模式図で、位置、大きさ、深さ、水の量は実際と異なります。渋谷川の写真は台風のときのもので、1999年の大雨の写真ではありません。
{CITY_TEXT}
貯留施設：東急・UR都市機構 (2020-08-19) https://www.ur-net.go.jp/toshisaisei/press/lrmhph000001i6l5-att/lrmhph000001i6m1.pdf
広報東京都 2020年10月号 https://www.koho.metro.tokyo.lg.jp/2020/10/08.html
1999年の浸水：国土交通省 https://www.mlit.go.jp/river/bousai/main/saigai/jouhou/jieisuibou/bousai-gensai-suibou01-kako.html
写真 (2枚)：Syced、CC0、切り抜き
https://commons.wikimedia.org/wiki/File:Shibuya_River_at_high_level_during_typhoon.jpg
https://commons.wikimedia.org/wiki/File:Views_from_Shibuya_Stream_2.jpg""",
    ),
    "low-tokyo": dict(
        sub="東京23区の建物の高さ",
        head="平均は何階建て？",
        credits=["イラスト：いらすとや", CITY]
        + [CITY + "　棟数と割合は計算"] * 2
        + [CITY, CITY + "　階数：東京都"],
        description=f"""東京23区の建物は、東京都の土地利用現況調査で平均2.6階建てです。20階建て以上の918棟と、その床の割合 (約9%) は、国土交通省 PLATEAU の建物データ (2025年度) から計算しました。
映像は西新宿です。建物を平屋の高さまで沈める動きは思考実験の演出で、遠くの建物などは沈めていません。最初の図は模式図です。
{CITY_TEXT}
平均の階数：東京都 土地利用現況調査 (令和3年 区部)
イラスト：いらすとや""",
    ),
    "edo-density": dict(
        sub="今の東京と江戸の町人地",
        head="どちらが過密？",
        credits=[CITY, EDO, EDO, EDO]
        + ["資料：東京都都市整備局、国勢調査から計算"]
        + ["資料：東京都、国勢調査　イラスト：いらすとや"],
        description=f"""江戸の町人地 (約8.9平方キロメートル、約60万人) の平均の人口密度と、今の東京23区で最も人の多い1キロメートル四方の人口を比べました。江戸の土地と人口は推計で、武家地と寺社地は町人地の密度に含みません。人の図の並び方と土地の割合の図は模式図で、実際の配置ではありません。
{CITY_TEXT}
江戸の土地と人口：東京都都市整備局「江戸の土地利用」
https://www.toshiseibi.metro.tokyo.lg.jp/keikaku_chousa_singikai/pdf/tokyotoshizukuri/0_04.pdf
今の人口：国勢調査 2020 (総務省統計局)、地域メッシュから計算
イラスト：いらすとや""",
    ),
}


def mix(a, b, t):
    return a + (b - a) * t


@lru_cache(8)
def source(folder, n):
    return Image.open(folder / f"{n:05d}.jpg").convert("RGB")


def film(folder, t, a, b, q):
    """コマ t (小数は隣と混ぜる) を、窓 a から b へ動かして切る。窓は (左, 上, 一辺)。"""
    n = int(t)
    im = source(folder, n)
    if t - n > 0.02:
        im = Image.blend(im, source(folder, n + 1), t - n)
    x, y, w = (mix(p, r, q) for p, r in zip(a, b))
    assert x >= 0 and y >= 0 and x + w <= 1920 and y + w <= 1062
    im = im.resize((1080, 1080), Image.Resampling.BICUBIC, (x, y, x + w, y + w))
    return im, lambda px, py: ((px - x) * 1080 / w, (py - y) * 1080 / w)


@lru_cache(8)
def photo(name):
    return Image.open(PHOTO / name).convert("RGB")


def crop(name, x, y, w, size):
    h = w * size[1] / size[0]
    return photo(name).resize(size, Image.Resampling.BICUBIC, (x, y, x + w, y + h))


@lru_cache(20)
def icon(name, h):
    im = Image.open(ICON / name).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.Resampling.LANCZOS)


def stand(im, name, h, x, foot):
    pic = icon(name, h)
    im.paste(pic, (round(x - pic.width / 2), round(foot - h)), pic)


def badge(d, x, y, msg, size=52, color=WHITE, pad=22):
    from design import font

    w = font(size).getlength(msg) / 2 + pad
    d.rounded_rectangle((x - w, y - size * 0.72, x + w, y + size * 0.72), 16, BG)
    label(d, x, y, msg, size, color)


class Sheet:
    """2 倍で描いて縮める図の台紙。view = (中心 x, 中心 y, 倍率)。"""

    def __init__(self, view=(540, 540, 1)):
        self.im = Image.new("RGB", (2160, 2160), BG)
        self.d = ImageDraw.Draw(self.im)
        self.cx, self.cy, self.s = view

    def at(self, x, y):
        return (x - self.cx) * self.s + 540, (y - self.cy) * self.s + 540

    def pts(self, ps):
        return [tuple(2 * v for v in self.at(*p)) for p in ps]

    def poly(self, ps, c):
        self.d.polygon(self.pts(ps), c)

    def line(self, ps, c, w):
        self.d.line(self.pts(ps), c, round(2 * w * self.s), joint="curve")

    def box(self, x0, y0, x1, y1, c, r=0, edge=None, w=0):
        (a, b), (e, f) = self.pts([(x0, y0), (x1, y1)])
        if e > a and f > b:
            k = 2 * self.s
            self.d.rounded_rectangle((a, b, e, f), r * k, c, edge, round(w * k))

    def dot(self, x, y, r, c):
        self.box(x - r, y - r, x + r, y + r, c, r)

    def person(self, x, y, h, c):
        self.dot(x, y - h * 0.82, h * 0.18, c)
        self.box(x - h * 0.2, y - h * 0.6, x + h * 0.2, y, c, h * 0.16)

    def done(self):
        im = self.im.resize((1080, 1080), Image.Resampling.BOX)
        return im, ImageDraw.Draw(im)


# ---------------------------------------------------------------- 渋谷: 谷を見せる
def slopes(u):
    """宮益坂の写真へ寄りながら、東西の上り坂を問う。"""
    t = ease(u)
    im = crop("Miyamasu-Zaka-Shibuya-01.jpg", 60 * t, 500 - 40 * t, 1067 - 190 * t, (1080, 1080))
    d = ImageDraw.Draw(im)
    badge(d, 160, 75, "宮益坂", 60)
    move = 14 * math.sin(u * 22)
    badge(d, 235 - move, 960, "← 西 上り坂", 58)
    badge(d, 725 + move, 960, "東 上り坂 →", 58)
    badge(d, 480, 800, "なぜ？", round(118 + 8 * math.sin(u * 20)), CORAL, 34)
    return im


def valley(j, u):
    t = ease(u)
    wide = (354, 6, 1050)
    near = (378, 70, 950)
    if j == 0:
        return slopes(u), False
    if j == 1:
        im, _ = film(SHIBUYA, 17 * u, (120, 4, 1050), (520, 110, 860), t)
        return im, True
    if j == 2:
        im, _ = film(SHIBUYA, 130 + 170 * u, (420, 6, 1050), wide, t)
        return im, True
    if j == 3:
        n = 300 + 75 * u if u < 0.4 else 330 + 220 * (u - 0.4)
        im, _ = film(SHIBUYA, n, wide, wide, 0)
        d = ImageDraw.Draw(im)
    elif j == 4:
        n = 462 + 83 * u
        im, at = film(SHIBUYA, n, wide, near, t)
        d = ImageDraw.Draw(im)
        x, y = at(864, 564)
        for k in range(2):
            r = 30 + 150 * ((u * 3 + k / 2) % 1)
            d.ellipse((x - r, y - r, x + r, y + r), outline=CORAL, width=9)
        circle(d, x, y, 17, CORAL)
        badge(d, x + 148, y, "渋谷駅", 64)
    else:
        n = 545 + 110 * u
        im, _ = film(SHIBUYA, n, near, wide, t)
        d = ImageDraw.Draw(im)
    if n >= 330:
        badge(d, 290, 52, "標高方向を3倍に強調", 44)
    return im, True


# ---------------------------------------------------------------- 渋谷: 雨をためる
FLOOR = 520


def surface(x):
    return FLOOR - 250 * ease((abs(x - 520) - 270) / 300)


def streaks(d, u, bottom, count=120):
    for i in range(count):
        x = (i * 397) % 1080
        y = (i * 211 + u * 2600) % 1080
        if y < bottom(x):
            d.line((x, y, x - 7, y + 36), ICE, 4)


def section(j, u):
    """谷の断面。水は水色、水をためる施設は緑、駅は白。"""
    t = ease(u)
    view = {
        1: (540, 540, 1.0),
        2: (mix(540, 525, t), mix(560, 590, t), mix(1.2, 1.75, t)),
        3: (mix(525, 390, t), mix(600, 650, t), mix(1.1, 1.45, t)),
        4: (mix(560, 620, t), mix(620, 660, t), mix(1.1, 1.25, t)),
        5: (540, mix(600, 555, t), mix(1.15, 1.0, t)),
    }[j]
    g = Sheet(view)
    top = [(x, surface(x)) for x in range(-300, 1401, 10)]
    pool = {1: 26 * t, 2: 26}.get(j, 10 * (1 - t))
    g.box(180, FLOOR - pool, 860, FLOOR, ICE)
    g.poly(top + [(1400, 1500), (-300, 1500)], SOIL)
    for k in range(1, 6):
        g.line([(x, y + 105 * k) for x, y in top], "#4a484f", 3)
    g.line(top, WHITE, 6)
    for i in range(16):
        a = (u * 1.7 + i / 16) % 1
        for side in (-1, 1):
            x = 520 + side * mix(560, 255, a)
            g.dot(x, surface(x) - 9, 8, ICE)
    # 地上の駅と地下の駅
    g.box(445, 440, 595, 516, WHITE, 10)
    for i in range(4):
        g.box(459 + 33 * i, 455, 483 + 33 * i, 480, BG, 3)
    g.box(415, 600, 625, 700, BG, 6)
    flood = {2: 58 * t}.get(j, 0)
    g.box(445, 632, 595, 688, GRAY, 8)
    for i in range(4):
        g.box(458 + 34 * i, 643, 482 + 34 * i, 663, BG, 3)
    g.poly([(392, 523), (428, 523), (470, 603), (434, 603)], BG)
    if j == 2:
        g.box(418, 697 - flood, 622, 697, ICE)
        for i in range(12):
            a = (u * 5 + i / 12) % 1
            g.dot(mix(410, 452, a), mix(522, 603, a), 9, ICE)
            g.dot(452, mix(603, 694 - flood, a), 8, ICE)
    g.box(415, 600, 625, 700, None, 6, WHITE, 6)
    # 西口の貯留管、東口の貯留槽
    west = {3: t, 4: 1, 5: 1}.get(j)
    east = {4: t, 5: 1}.get(j)
    if west is not None:
        g.box(305, 523, 325, 760, BG)
        g.dot(315, 800, 84, MINT)
        g.dot(315, 800, 72, BG)
        level = 72 - 126 * west + (3 * math.sin(u * 30))
        arc = [
            (315 + 72 * math.cos(math.radians(a)), 800 + 72 * math.sin(math.radians(a)))
            for a in range(0, 361, 5)
        ]
        g.poly([(x, max(y, 800 + level)) for x, y in arc], ICE)
        falling(g, 315, 523, 800 + level, u)
    if east is not None:
        g.box(707, 523, 727, 720, BG)
        g.box(642, 715, 792, 880, BG, 8, MINT, 12)
        level = 866 - 128 * east + 3 * math.sin(u * 30)
        g.box(655, level, 779, 867, ICE)
        falling(g, 717, 523, level, u)
    if j == 4:
        g.line([(850, 523), (850, 523 + 195 * ease(u * 2))], WHITE, 6)
        g.line([(832, 523), (868, 523)], WHITE, 6)
        g.line([(832, 523 + 195 * ease(u * 2)), (868, 523 + 195 * ease(u * 2))], WHITE, 6)
    im, d = g.done()
    streaks(d, u, lambda x: g.at(0, surface((x - 540) / g.s + g.cx))[1] - 40)

    def tag(x, y, msg, size=50, color=WHITE):
        label(d, *g.at(x, y), msg, size, color)

    if j == 1:
        tag(520, 405, "渋谷駅", 60)
        tag(150, 200, "台地", 54)
        tag(890, 200, "台地", 54)
        tag(520, 790, "谷の底へ雨が集まる", 60, ICE)
    elif j == 2:
        tag(520, 740, "地下鉄の駅", 62)
        tag(320, 565, "水", 62, ICE)
    elif j == 3:
        tag(315, 935, "雨水貯留管", 60, MINT)
        tag(530, 800, "2006年度", 56)
        tag(520, 405, "渋谷駅", 54)
    elif j == 4:
        tag(717, 925, "雨水貯留槽", 60, MINT)
        tag(945, 600, "地下", 54)
        tag(945, 655, "約25m", 56)
        tag(520, 405, "渋谷駅", 54)
    else:
        tag(520, 405, "渋谷駅", 60)
        tag(315, 945, "西口の管", 58, MINT)
        tag(717, 945, "東口の水槽", 58, MINT)
        tag(520, 800, "＋", 90)
    return im


def falling(g, x, y0, y1, u):
    for i in range(6):
        a = (u * 5 + i / 6) % 1
        g.dot(x, mix(y0, y1, a), 7, ICE)


def rain(j, u):
    t = ease(u)
    if j == 0:
        im, at = film(SHIBUYA, 17 * u, (365, 6, 1050), (490, 180, 790), t)
        d = ImageDraw.Draw(im)
        streaks(d, u, lambda x: 1080, 46)
        x, y = at(880, 560)
        bob = 16 * math.sin(u * 25)
        d.line((x, y - 210 + bob, x, y - 50 + bob), BG, 50)
        d.line((x, y - 205 + bob, x, y - 50 + bob), CORAL, 32)
        d.polygon([(x - 56, y - 65 + bob), (x + 56, y - 65 + bob), (x, y + 10 + bob)], CORAL)
        badge(d, x, y + 72, "この地下", 72)
        return im, True
    if j == 1 and u < 0.36:
        q = u / 0.36
        im = crop("Shibuya_River_at_high_level_during_typhoon.jpg", 40 * q, 470 - 160 * q, 1446 - 130 * q, (1080, 1080))
        badge(ImageDraw.Draw(im), 380, 985, "台風のときの渋谷川", 58)
        return im, False
    if j == 4 and u < 0.3:
        q = u / 0.3
        im = crop("Views_from_Shibuya_Stream_2.jpg", 60 + 200 * q, 0, 1446 - 60 * q, (1080, 1080))
        badge(ImageDraw.Draw(im), 380, 985, "工事中の渋谷駅東口", 58)
        return im, False
    if j in (1, 4):
        cut = 0.36 if j == 1 else 0.3
        u = (u - cut) / (1 - cut)
    return section(j, u), False


# ---------------------------------------------------------------- 東京: 何階建て
def low(j, u):
    t = ease(u)
    if j == 0:
        g = Sheet()
        for y in range(120, 900, 65):
            g.line([(0, y), (1080, y)], "#2b2a30", 3)
        g.box(0, 900, 1080, 1080, SOIL)
        g.line([(0, 900), (1080, 900)], WHITE, 6)
        im, d = g.done()
        for i, (f, h, x) in enumerate(
            [
                ("house_2f.png", 160, 110),
                ("building_mansion2.png", 330, 350),
                ("building_high2.png", 760, 730),
            ]
        ):
            q = ease(u * 5 - i * 0.15 + 0.85)
            if q > 0.05:
                stand(im, f, max(8, round(h * q)), x, 900)
        y = 520 - 330 * math.sin(u * 2 * math.pi * 1.25)
        for x in range(0, 1080, 48):
            d.line((x, y, x + 30, y), BG, 18)
            d.line((x, y, x + 30, y), CORAL, 10)
        badge(d, 250, y - 62 if y > 160 else y + 62, "平均はどこ？", 60, CORAL)
        label(d, 500, 990, "低い家も、高いビルもある", 58)
        return im, False
    if j == 4:
        im, _ = film(SINK, 170 + 228 * u, (230, 40, 1000), (330, 100, 900), t)
        return im, True
    if j == 5:
        im, _ = film(SINK, 398 - 238 * ease(u * 2.2), (330, 100, 900), (230, 40, 1000), t)
        d = ImageDraw.Draw(im)
        q = ease(u * 5 - 0.8)
        if q > 0:
            badge(d, 500, 890, "平均 2.6階", round(mix(60, 130, q)), MINT, 36)
        return im, True
    a, b = [
        ((180, 40, 1000), (190, 190, 720)),
        ((120, 170, 800), (560, 130, 800)),
        ((560, 130, 800), (230, 40, 1000)),
    ][j - 1]
    im, _ = film(SINK, 55 * (j - 1 + u), a, b, t)
    d = ImageDraw.Draw(im)
    if j == 1:
        badge(d, 170, 70, "西新宿", 64)
    elif j == 2:
        badge(d, 500, 905, f"{round(918 * ease(u * 1.8))}棟", 130, CORAL, 36)
    else:
        d.rounded_rectangle((40, 770, 960, 1040), 22, BG)
        label(d, 500, 822, "23区の床の広さ", 54)
        d.rounded_rectangle((80, 870, 920, 940), 8, GRAY)
        w = 840 * 0.09 * ease(u * 2.2)
        if w > 2:
            d.rectangle((80, 870, 80 + w, 940), CORAL)
        label(d, 330, 990, "20階建て以上 9％", 52, CORAL)
        label(d, 790, 990, "ほか 91％", 52)
    return im, True


# ---------------------------------------------------------------- 江戸の密度
def crowd(g, n, cols, x0, y0, w, h, size, c, u, q):
    """n 人を cols 列に並べる。q は現れた割合。足元は小さく揺れる。"""
    rows = math.ceil(n / cols)
    for i in range(n):
        p = ease((q * 1.25 - i / n) * 8)
        if p <= 0:
            continue
        x = x0 + w * (i % cols + 0.5) / cols
        y = y0 + h * (i // cols + 0.5) / rows + size / 2
        g.person(x, y - 4 * math.sin(u * 26 + i * 1.7), size * p, c)


def block(g, i, k, c, grow, box=(60, 90, 88)):
    x0, y0, s = box
    x, y, r = x0 + s * (i + 0.5), y0 + s * (k + 0.5), (s / 2 - 4) * grow
    g.box(x - r, y - r, x + r, y + r, c, 8)


def edo(j, u):
    t = ease(u)
    if j == 0:
        im, _ = film(SINK, 150 * u, (130, 40, 1000), (250, 130, 820), t)
        d = ImageDraw.Draw(im)
        badge(d, 210, 70, "今の東京", 64)
        return im, True
    g = Sheet()
    if j == 1:
        for k in range(10):
            for i in range(10):
                kind = 0 if i < 6 or k < 2 else (1 if k < 6 else 2)
                q = ease(u * 6 - (i + k) / 18 + 0.75)
                if kind == 2:
                    q *= 1 + 0.07 * math.sin(u * 28)
                block(g, i, k, (GRAY, MINT, CORAL)[kind], q)
        im, d = g.done()
        q = u > 0.16
        if q:
            label(d, 320, 480, "武家地", 76)
            label(d, 320, 580, "68％", 96)
            label(d, 764, 400, "寺社地", 62)
            label(d, 764, 482, "16％", 76)
            label(d, 764, 750, "町人地", 76)
            label(d, 764, 850, "16％", 96)
        label(d, 500, 1030, "江戸の土地の割合", 50)
    elif j == 2:
        z = 1 + 0.035 * t
        g = Sheet((500 + 40 / z, 515 + 25 / z, z))
        q = ease(u * 8)
        x, y, s = mix(588, 60, q), mix(618, 130, q), mix(88, 220, q)
        g.box(x, y, x + 4 * s, y + 3.5 * s, SOIL, 10, CORAL, 8)
        p = 0.06 + u / 0.62
        crowd(g, 60, 10, x + s * 0.07, y + s * 0.07, s * 3.86, s * 3.36, s * 0.445, CORAL, u, p)
        im, d = g.done()
        label(d, 500, 62, "町人地に住む人", 60)
        label(d, 260, 985, "人の絵1つ＝1万人", 46)
        label(d, 730, 985, f"{min(60, round(60 * p))}万人", 92, CORAL)
    elif j in (3, 4):
        q = ease(u * 3) if j == 4 else 0
        w = mix(860, 440, q)
        x, y = mix(70, 30, q), mix(90, 260, q)
        g.box(x, y, x + w, y + w, SOIL, 8, CORAL, 8)
        n = 0.06 + u / 0.62 if j == 3 else 1
        crowd(g, 67, 9, x + 10, y + 8, w - 20, w - 16, w * 0.095, CORAL, u, n)
        if q > 0.6:
            g.box(510, 260, 950, 700, SOIL, 8, ICE, 8)
            crowd(g, 31, 9, 520, 268, 420, 212, 42, ICE, u, (u - 0.25) * 2.4)
        im, d = g.done()
        if j == 3:
            label(d, 500, 45, "江戸の町人地　1km四方", 54)
            label(d, 270, 1012, "人の絵1つ＝1,000人", 48)
            label(d, 740, 1012, f"{min(67, round(67 * n))},000人", 78, CORAL)
        else:
            if q > 0.6:
                label(d, 250, 200, "江戸の町人地", 56, CORAL)
                label(d, 250, 780, "67,000人", 82, CORAL)
                label(d, 500, 930, "どちらも1km四方", 56)
                label(d, 500, 1010, "人の絵1つ＝1,000人", 48)
                label(d, 730, 200, "今の23区の最多", 56, ICE)
                label(d, 730, 780, "31,000人", 82, ICE)
    else:
        a, b = ease(u * 2.6), ease(u * 2.6 - 0.4)
        e = ease(u * 3.2 - 1.6)
        g.line([(40, 790), (970, 790)], WHITE, 6)
        g.box(130, 790 - 67 * 9 * a, 390, 787, CORAL, 6)
        g.box(600, 790 - 31 * 9 * b, 860, 787, ICE, 6)
        if e > 0:
            g.box(600, 505 - 31 * 9 * e, 860, 505, None, 6, ICE, 7)
        im, d = g.done()
        lift = 7 * abs(math.sin(u * 14))
        stand(im, "building_nagaya.png", 150, 260, 965 - lift)
        stand(im, "building_high2.png", 165, 730, 965 - lift)
        label(d, 260, 125, f"{round(67 * a)},000人" if a > 0.02 else "", 80, CORAL)
        label(d, 730, 650, f"{round(31 * b)},000人" if b > 0.02 else "", 58)
        if e > 0.5:
            label(d, 730, 365, "2つ分", 80, ICE)
        label(d, 260, 1022, "江戸の町人地", 54)
        label(d, 730, 1022, "今の23区の最多", 54)
    return im, False


def scene(k, j, u):
    draw = {
        "valley-reveal": valley,
        "rain-store": rain,
        "low-tokyo": low,
        "edo-density": edo,
    }
    return draw[k](j, u)
