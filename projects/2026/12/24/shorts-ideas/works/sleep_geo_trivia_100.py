"""地理の雑学から選んだ話。根拠は projects/_ideas/sleep-geo-trivia-100/research/ の selected.md と findings.md。"""

from kit import *

EAST_J = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 山梨県".split()
WEST_J = "大阪府 京都府 兵庫県 奈良県 和歌山県 滋賀県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県 富山県 石川県 福井県".split()
FUJI_EAST = "富士市 富士宮市 沼津市 三島市 御殿場市 裾野市 伊豆市 伊豆の国市 熱海市 伊東市 下田市 函南町 清水町 長泉町 小山町 東伊豆町 河津町 南伊豆町 松崎町 西伊豆町".split()
SKY_IN, SKY_OUT = 77.8, 30.9  # 東京の夏至と冬至の南中高度

WORKS = {
    "denki-50-60": dict(
        title="コンセントの電気は、なぜ東日本と西日本で違う？",
        sub="日本の電気 ｜ 50ヘルツと60ヘルツ",
        head="なぜ違う？",
        lines=[
            ("コンセントの電気は、なぜ、東日本と西日本で、違うのでしょうか？", "コンセントの電気|なぜ東と西で違う？", "画：模式図"),
            ("明治に、東京はドイツ、大阪はアメリカの発電機を使ったからです。", "東京はドイツ製|大阪はアメリカ製", "川崎市の資料（電気の周波数の話） ／ 画：模式図"),
            ("電気の波の数は、1秒に、東で50回、西で60回です。", "1秒に波の数が|東50回、西60回", "川崎市の資料 ／ 画：模式図"),
            ("ドイツの発電機は、1895年、東京の浅草に入りました。", "ドイツの発電機は|1895年に浅草へ", "川崎市の資料 ／ 画：模式図"),
            ("境目は、静岡の富士川と、新潟の糸魚川の、あたりです。", "境目は富士川と|糸魚川のあたり", "川崎市の資料 ／ 県の形：国勢調査"),
            ("あなたの家の電気は、50回と、60回の、どちらでしょうか？", "あなたの家は|50回？ 60回？", "画：模式図"),
        ],
        basis=["selected.md 電気の周波数", "selected.md 電気の周波数", "selected.md 50 Hz と 60 Hz", "selected.md 1895 年 浅草火力発電所", "selected.md 境目", "問いかけ"],
        note="",
        description=f"""日本の電気は、東日本が50ヘルツ、西日本が60ヘルツです。1秒間にくり返す波の数を表します。明治のころ、東京の電気会社がドイツの50ヘルツの発電機を、大阪の電気会社がアメリカの60ヘルツの発電機を入れたことが始まりとされています。東京の発電機は1895年に浅草の発電所へ入りました。

境目は、おおよそ静岡県の富士川と新潟県の糸魚川を結ぶあたりです。地図は県と市町を単位にした大まかな塗り分けで、境の近くには、もう片方の電気が使われている地域もあります。

出典・素材
川崎市の資料 https://www.city.kawasaki.jp/kawasaki/cmsfiles/contents/0000026/26446/06haraguchi.pdf
{S_PREF}""",
    ),
    "donbei": dict(
        title="どん兵衛のつゆは、なぜ東日本と西日本で味が違う？",
        sub="カップうどん ｜ 東の味と西の味",
        head="なぜ味が違う？",
        lines=[
            ("ドンベエのつゆは、なぜ、東日本と西日本で、味が違うのでしょうか？", "どん兵衛のつゆは|なぜ東西で違う？", "画：模式図"),
            ("1976年の発売のとき、東と西で好みが違ったからです。", "1976年の発売時に|好みが分かれていた", "日清食品の発表資料 ／ 画：模式図"),
            ("東は、カツオのだしの濃い色、西は、昆布のだしの薄い色です。", "東はかつおで濃い色|西は昆布で薄い色", "日清食品の発表資料 ／ 画：模式図"),
            ("会社は、好みの境目を、関ケ原のあたりと、考えました。", "味の境目は|関ケ原のあたり", "日清食品の発表資料 ／ 県の形：国勢調査"),
            ("岐阜と愛知と三重県は東の味、富山と石川と福井は西の味です。", "岐阜愛知三重は東|富山石川福井は西", "日清食品の発表資料 ／ 県の形：国勢調査"),
            ("では、お雑煮のおもちの四角と丸は、どこで、分かれるでしょうか？", "お雑煮のおもちは|どこで分かれる？", "画：模式図"),
        ],
        basis=["selected.md どん兵衛", "selected.md どん兵衛 1976 年", "selected.md どん兵衛 東と西のつゆ", "selected.md どん兵衛 関ケ原", "findings.md 販売の区分", "答えは概要欄 (関ケ原のあたり)"],
        note="",
        description=f"""日清食品のカップうどん「どん兵衛」は、1976年の発売のときから、東日本と西日本でつゆの味を変えています。東はかつおだしをきかせた濃い色のつゆ、西は昆布だしをきかせた薄い色のつゆです。会社は全国の好みを調べ、関ケ原のあたりを味の境目と考えました。

売り分けでは、岐阜、愛知、三重が東の味、富山、石川、福井が西の味に入ります。地図は、本州、四国、九州だけを塗りました。最後の問いの答えも、おおよそ関ケ原のあたりで、東は四角、西は丸のおもちが多いとされています。画のうどんは、商品の写真ではなく模式図です。

出典・素材
日清食品の発表資料 https://cdn.nissin.com/gr-documents/versions/2013/news/2699_u_pdf_2.pdf https://www.nissin.com/jp/news/13956
お雑煮のおもち　農林水産省 https://www.maff.go.jp/j/pr/aff/2001/spe2_02.html
{S_PREF}""",
    ),
    "skytree-634": dict(
        title="東京スカイツリーの高さは、なぜ634メートル？",
        sub="東京スカイツリー ｜ 高さの理由",
        head="なぜ634m？",
        lines=[
            ("東京スカイツリーの高さは、なぜ、634メートルなのでしょうか？", "東京スカイツリー|なぜ634m？", "画：模式図"),
            ("6、3、4を、昔の国の名の、むさしと読めるからです。", "6・3・4で|「むさし」と読める", "東京スカイツリー公式サイト"),
            ("東京や埼玉のあたりは、昔、むさしの国と、呼ばれていました。", "東京や埼玉は昔|武蔵の国だった", "東京スカイツリー公式サイト ／ 県の形：国勢調査"),
            ("はじめの計画では、高さは、およそ610メートルでした。", "はじめの計画は|約610m", "AV Watch（2009年10月の記事） ／ 画：模式図"),
            ("2009年に、いまの634メートルに、決まりました。", "2009年に|634mに決まる", "AV Watch（2009年10月の記事） ／ 画：模式図"),
            ("あなたの街にある塔やビルの高さにも、何か意味が、あるでしょうか？", "あなたの街の塔は|高さに意味がある？", "画：模式図"),
        ],
        basis=["selected.md 86", "selected.md 86 むさしと読める", "selected.md 86 武蔵の国", "selected.md 86 初めは約 610 m", "selected.md 86 2009 年に決定", "問いかけ"],
        note="",
        description=f"""東京スカイツリーの高さは634mです。はじめは約610mの塔として計画が発表され、2009年に634mに決まりました。6、3、4と並べると「むさし」と読めます。武蔵の国は、いまの東京都と埼玉県、神奈川県の一部にあたる昔の国の名前です。

地図では、東京都と埼玉県だけに色を付けました。武蔵の国の境と、いまの都県の境は同じではありません。塔の画は模式図です。

出典・素材
東京スカイツリー公式サイト https://www.tokyo-skytree.jp/about/history/
AV Watch https://av.watch.impress.co.jp/docs/news/322201.html
{S_PREF}""",
    ),
    "summer-sun": dict(
        title="夏至の東京で、太陽は何度の高さまで昇る？",
        sub="東京の空 ｜ 夏至と冬至のお昼",
        head="何度まで昇る？",
        lines=[
            ("昼が最も長い夏至の日、東京の太陽は、何度まで昇るでしょうか？", "夏至の東京で|太陽は何度まで昇る？", "画：模式図"),
            ("太陽は、78度ほどまで昇り、真上の90度には、届きません。", "約78度まで昇る|真上には届かない", "国立天文台「各地の南中時」 ／ 画：模式図"),
            ("東京では、太陽が頭の真上に来る日は、1年に1日もありません。", "東京では真上に|来る日が無い", "国立天文台の値から計算 ／ 画：模式図"),
            ("昼がいちばん短い冬至の日は、およそ31度までしか、昇りません。", "冬至の日は|約31度まで", "国立天文台「各地の南中時」 ／ 画：模式図"),
            ("冬至のお昼の影は、夏至のお昼の影より、7倍以上も長くなります。", "冬至の昼の影は|夏至の7倍以上", "太陽の高さから計算（約7.7倍）"),
            ("では、日本で、太陽が真上まで昇る所は、どこにあるでしょうか？", "日本で太陽が|真上に来る所は？", "画：模式図"),
        ],
        basis=["selected.md 99", "selected.md 99 およそ 78 度", "selected.md 99", "国立天文台 冬至の南中高度", "1/tan30.9 ÷ 1/tan77.8 = 7.7", "答えは概要欄 (沖ノ鳥島)"],
        note="",
        description="""夏至の日、東京の太陽は、お昼の少し前に南の空でいちばん高くなり、その高さは約78度です。冬至の日は約31度です。まっすぐ立てた棒の影を正午ごろに比べると、冬至の影は夏至の影の約7.7倍になります。

太陽が真上まで昇るのは、北緯およそ23.4度より南の場所だけです。日本では、東京都の沖ノ鳥島がその範囲に入ります。夏至の前後に2回、太陽がほぼ真上を通ります。

出典・素材
国立天文台 暦計算室 https://eco.mtk.nao.ac.jp/koyomi/dni/2026/s1306.html https://eco.mtk.nao.ac.jp/koyomi/dni/2026/s1312.html
影の長さと真上に来る範囲は、太陽の高さから計算しました""",
    ),
}


def outlet(a, x, y, s=1.0):
    box(a, x - 150 * s, y - 190 * s, x + 150 * s, y + 190 * s, HIGH)
    box(a, x - 95 * s, y - 130 * s, x + 95 * s, y + 130 * s, WHITE)
    for d in (-38, 38):
        box(a, x + (d - 11) * s, y - 62 * s, x + (d + 11) * s, y + 48 * s, BG)


def wave(a, n, y, color, u, h=110, x0=60, x1=930):
    """1 本の線に n 回の波。"""
    x = np.linspace(x0, x1, 900)
    line(a, np.stack([x, y - h * np.sin((x - x0) / (x1 - x0) * n * 2 * math.pi - u * 40)], 1), color, 13, halo=False)


def dynamo(a, x, y, s, color, turn):
    """発電機の模式図。"""
    box(a, x - 170 * s, y + 90 * s, x + 170 * s, y + 140 * s, "#5d5b62")
    dot(a, x, y, 140 * s, color, 0)
    dot(a, x, y, 96 * s, BG, 0)
    for i in range(6):
        t = turn + i * math.pi / 3
        line(a, [(x, y), (x + 88 * s * math.cos(t), y + 88 * s * math.sin(t))], WHITE, max(4, round(15 * s)), halo=False)
    dot(a, x, y, 26 * s, color, 0)


def halves(a, cam):
    """50 回と 60 回の、大まかな塗り分け。"""
    for n in EAST_J:
        pref(a, cam, n, MINT, 0.75, EDGE)
    for n in WEST_J + "長野県 岐阜県 愛知県 三重県 静岡県".split():
        pref(a, cam, n, CORAL, 0.75, EDGE)
    for n in FUJI_EAST:
        city(a, cam, "静岡県", n, mix(LAND, MINT, 0.75))


def denki_50_60(j, u):
    if j == 0:
        a = blank()
        outlet(a, 490, 560, 1.5)
        f = 0.5 + 0.5 * math.sin(u * 40)
        for i in range(8):
            t = i * math.pi / 4 + 0.2
            c, s = math.cos(t), math.sin(t)
            line(a, [(490 + 330 * c, 560 + 360 * s), (490 + (370 + 40 * f) * c, 560 + (400 + 40 * f) * s)], MINT if i in (0, 1, 7) else CORAL if i in (3, 4, 5) else WHITE, 14, halo=False)
        ask(a, 490, 560, 380, WHITE, seg(u, 0.15, 0.3), u)
        put(a, 170, 120, "西", 160, CORAL)
        put(a, 810, 120, "東", 160, MINT)
        return a
    if j == 1:
        a = blank()
        for x, c, n, w, t, v in ((250, CORAL, "大阪", "アメリカ", 0.25, 12), (730, MINT, "東京", "ドイツ", 0.05, 10)):
            q = seg(u, t, t + 0.2)
            dynamo(a, x, 560, 1.15, c, u * v)
            put(a, x, 270, w, 112, c, q)
            put(a, x, 860, n, 150, WHITE)
            arrow(a, (x, 335), (x, 395), WHITE, 16, q)
        put(a, 490, 110, "発電機の生まれ", 116, WHITE)
        note(a)
        return a
    if j == 2:
        a = blank()
        for y, n, c, w in ((330, 5, MINT, "東"), (760, 6, CORAL, "西")):
            wave(a, n, y, c, u)
            put(a, 60, y - 200, w, 130, c, 1, "l")
            put(a, 940, y - 200, f"{round(n * 10 * seg(u, 0.05, 0.4))}回", 170, c, 1, "r")
        note(a, "波は10分の1秒ぶんの模式図")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        box(a, 180, 560, 880, 900, "#5d5b62")
        for x in (270, 430):
            poly(a, [(x - 45, 560), (x + 45, 560), (x + 28, 290), (x - 28, 290)], GREY)
            for i in range(4):
                f = (u * 1.2 + i / 4) % 1
                dot(a, x + 130 * f, 270 - 60 * f, 22 + 34 * f, mix(GREY, BG, f), 0)
        dynamo(a, 690, 720, 0.95, MINT, u * 14)
        for i in range(3):
            box(a, 230 + 110 * i, 660, 300 + 110 * i, 760, HIGH if math.sin(u * 20 + i) > -0.7 else ICE)
        put(a, 700, 130, "1895年", 170, WHITE)
        put(a, 700, 460, "ドイツ製", 116, MINT, seg(u, 0.15, 0.3))
        put(a, 490, 985, "東京の浅草", 110, WHITE)
        return a
    if j == 4:
        cam = drift(move(JAPAN, fit(136.3, 34.3, 140.3, 37.7, (40, 60, 940, 1000)), seg(u, 0.05, 0.5)), u, 0.03)
        a = land(cam)
        halves(a, cam)
        water(a, cam)
        q = seg(u, 0.45, 0.6)
        i_, f_ = xy(cam, (137.86, 37.04)), xy(cam, (138.63, 35.12))
        if q > 0:
            pin(a, i_, "糸魚川", 30, -85, 100, WHITE, q)
            pin(a, f_, "富士川", 0, 100, 100, WHITE, q)
        put(a, 940, 480, "50", 170, WHITE, seg(u, 0.3, 0.45), "r")
        put(a, 60, 700, "60", 170, WHITE, seg(u, 0.3, 0.45), "l")
        note(a, "大まかな塗り分け", y=1035)
        return a
    a = blank()
    box(a, 0, 880, 1080, 1080, LAND)
    house(a, 490, 880, 4.2, HIGH, BROWN)
    f = int(u * 8) % 2
    put(a, 190, 330, "60回？", 130, CORAL if f else GREY)
    put(a, 790, 330, "50回？", 130, GREY if f else MINT)
    ask(a, 490, 650, 330, WHITE, 1, u)
    wave(a, 12 if f else 10, 985, CORAL if f else MINT, u, 34)
    return a


def bowl(a, x, y, s, soup, u=0.0):
    """上から見たうどん。"""
    dot(a, x, y, 200 * s, HIGH, 0)
    dot(a, x, y, 170 * s, soup, 0)
    for i in range(6):
        t = np.linspace(-1, 1, 50)
        yy = (i - 2.5) * 36 * s
        w = math.sqrt(max(0, 150**2 - ((i - 2.5) * 36) ** 2)) * s
        line(a, np.stack([x + w * t, y + yy + 12 * s * np.sin(t * 9 + i + u * 14)], 1), WHITE, max(5, round(13 * s)), halo=False)
    p = np.array([(-80, -55), (50, -85), (90, 20), (-45, 55)]) * s
    poly(a, p + (x, y - 10 * s), "#d8b28c")  # おあげ
    for i in range(5):
        dot(a, x + (40 + 22 * i) * s, y + (95 - 14 * i) * s, 12 * s, GREEN, 0)


SOUP_E, SOUP_W = "#6b4a3c", "#c9a27a"


def donbei(j, u):
    ea = [n for n in EAST_J if n != "北海道"] + "長野県 静岡県 岐阜県 愛知県 三重県".split()
    if j == 0:
        a = blank()
        for x, w, c, s in ((250, "西", ICE, SOUP_W), (735, "東", CORAL, SOUP_E)):
            bowl(a, x, 620, 1.12, s, u)
            put(a, x, 280, w, 190, c)
            for i in range(3):
                y = 420 - 60 * ((u * 1.5 + i / 3) % 1)
                dot(a, x - 60 + 60 * i, y, 10, GREY, 0)
        ask(a, 490, 620, 340, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 490, 940, "つゆの味が違う？", 112, WHITE)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 130, "1976年", 200, WHITE)
        for k, (x0, c, w) in enumerate(((60, ICE, "薄い色"), (530, CORAL, "濃い色"))):
            for i in range(8):
                q = seg(u, 0.05 + 0.03 * i, 0.15 + 0.03 * i)
                person(a, x0 + 60 + 95 * (i % 4), 640 + 190 * (i // 4) - 10 * q * abs(math.sin(u * 14 + i)), 1.15, mix(GREY, c, q))
            put(a, x0 + 200, 380, w, 112, c, seg(u, 0.2, 0.35))
            put(a, x0 + 200, 950, ("西", "東")[k], 110, WHITE)
        line(a, [(495, 300), (495, 980)], GREY, 9, 1, DASH, False)
        return a
    if j == 2:
        a = blank()
        for x, w, d, c, s, t in ((735, "東", "かつお", CORAL, SOUP_E, 0.0), (250, "西", "昆布", ICE, SOUP_W, 0.2)):
            q = seg(u, t, t + 0.2)
            bowl(a, x, 560, 1.12, mix(WHITE, s, q), u)
            put(a, x, 180, w, 190, c)
            put(a, x, 890, d, 140, WHITE, q)
        for i in range(3):  # 昆布とかつおぶしがただよう
            y = 770 + 10 * math.sin(u * 14 + i)
            box(a, 130 + 90 * i, y, 200 + 90 * i, y + 26, "#3c6d50")
            poly(a, [(620 + 90 * i, y), (680 + 90 * i, y + 8), (640 + 90 * i, y + 32)], BROWN)
        note(a)
        return a
    if j in (3, 4):
        wide = fit(129.8, 31.2, 141.9, 41.2, (30, 40, 950, 1040))
        near = fit(135.0, 33.7, 139.0, 37.7, (30, 60, 950, 1020))
        cam = drift(move(wide, near, seg(u, 0.05, 0.5)) if j == 3 else near, u, 0.03)
        a = land(cam)
        q = 0.75 if j == 4 else 0.75 * max(0.2, seg(u, 0, 0.2))
        for n in ea:
            pref(a, cam, n, CORAL, q, EDGE)
        for n in WEST_J:
            pref(a, cam, n, ICE, q, EDGE)
        water(a, cam)
        if j == 3:
            p = xy(cam, (136.47, 35.36))
            pulse(a, p, u, WHITE, 60)
            pin(a, p, "関ケ原", 0, -110, 130, WHITE, seg(u, 0.25, 0.4))
            put(a, 130, 250, "西の味", 104, ICE, 1, "l")
            put(a, 940, 940, "東の味", 104, CORAL, 1, "r")
        else:
            for i, (n, p) in enumerate((("岐阜", (137.3, 35.85)), ("愛知", (137.3, 34.98)), ("三重", (136.4, 34.5)), ("富山", (137.2, 36.62)), ("石川", (136.72, 37.05)), ("福井", (136.05, 35.8)))):
                put(a, *xy(cam, p), n, 92, WHITE, seg(u, 0.05 + 0.08 * i, 0.13 + 0.08 * i))
            f = 0.5 + 0.5 * math.sin(u * 16)
            for n in ("岐阜県", "愛知県", "三重県"):
                rings_on(a, cam, shapes()[n], CORAL, 0.0, mix(CORAL, WHITE, f), 7)
        return a
    a = blank()
    bowl_ = lambda x, s: (dot(a, x, 600, 210, HIGH, 0), dot(a, x, 600, 180, s, 0))  # noqa: E731
    bowl_(250, SOUP_W)
    bowl_(735, SOUP_W)
    d = 8 * math.sin(u * 14)
    dot(a, 250, 600 + d, 88, WHITE)
    box(a, 735 - 80, 520 - d, 735 + 80, 680 - d, WHITE)
    put(a, 250, 300, "丸", 180, MINT)
    put(a, 735, 300, "四角", 160, MINT)
    ask(a, 490, 600, 330, WHITE, 1, u)
    put(a, 490, 930, "境目はどこ？", 140, WHITE)
    return a


def skytree(a, x, y, h, color=ICE, top=1.0):
    """足もとが y、高さ h の塔。"""
    p = lambda f, w: [(x - w * h, y - f * h), (x + w * h, y - f * h)]  # noqa: E731
    body = [(0, 0.075), (0.25, 0.045), (0.55, 0.03), (0.74, 0.024)]
    l_ = [p(*b)[0] for b in body]
    r_ = [p(*b)[1] for b in body]
    poly(a, l_ + r_[::-1], mix(color, BG, 0.35))
    for i in range(12):
        f0, f1 = 0.74 * i / 12, 0.74 * (i + 1) / 12
        w0, w1 = np.interp([f0, f1], [b[0] for b in body], [b[1] for b in body])
        line(a, [p(f0, w0)[0], p(f1, w1)[1]], color, 5, halo=False)
        line(a, [p(f0, w0)[1], p(f1, w1)[0]], color, 5, halo=False)
    for f, w in ((0.55, 0.055), (0.70, 0.043)):
        box(a, x - w * h, y - (f + 0.035) * h, x + w * h, y - f * h, WHITE)
    box(a, x - 0.012 * h, y - top * h, x + 0.012 * h, y - 0.74 * h, WHITE)


def skytree_634(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 960, 1080, 1080, LAND)
        for i in range(9):
            building(a, 60 + 120 * i, 960, 90, 90 + 50 * ((i * 5) % 4), GREY, ICE)
        q = seg(u, 0, 0.35)
        skytree(a, 270, 960, 300 + 600 * q)
        put(a, 940, 330, "634m", 200, MINT, 1, "r")
        ask(a, 720, 640, 330, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        a = blank()
        for i, (n, w) in enumerate((("6", "む"), ("3", "さ"), ("4", "し"))):
            x = 190 + 300 * i
            q = seg(u, 0.08 + 0.12 * i, 0.2 + 0.12 * i)
            put(a, x, 280 + 6 * math.sin(u * 14 + i), n, 330, WHITE)
            arrow(a, (x, 480), (x, 590), GREY, 20, q)
            put(a, x, 760, w, 270, MINT, q)
        return a
    if j == 2:
        cam = drift(look("東京都", "埼玉県", "神奈川県", "千葉県", area=(60, 180, 940, 1000)), u, 0.05)
        q = seg(u, 0.05, 0.3)
        a = land(cam, {"東京都": mix(LAND, MINT, 0.7 * q), "埼玉県": mix(LAND, MINT, 0.7 * q)})
        put(a, *xy(cam, (139.35, 36.02)), "埼玉", 120, WHITE, q)
        put(a, *xy(cam, (139.42, 35.69)), "東京", 120, WHITE, q)
        p = xy(cam, (139.8107, 35.7101))
        pulse(a, p, u, CORAL, 46)
        dot(a, *p, 18, CORAL)
        put(a, 490, 110, "昔の武蔵の国", 130, MINT, seg(u, 0.2, 0.35))
        note(a, "昔の境は、いまの県境と違う", y=1035)
        return a
    if j in (3, 4):
        a = blank()
        box(a, 0, 980, 1080, 1080, LAND)
        k = 1.25
        q = seg(u, 0.05, 0.4)
        m = 610 * (0.4 + 0.6 * q) if j == 3 else 610 + 24 * seg(u, 0.15, 0.45)
        skytree(a, 250, 980, m * k)
        y = 980 - m * k
        for v in range(0, 700, 100):
            line(a, [(440, 980 - v * k), (470 + 20 * (v % 500 == 0), 980 - v * k)], GREY, 6, halo=False)
        line(a, [(440, 980), (440, 980 - 634 * k)], GREY, 6, halo=False)
        line(a, [(200, y), (425, y)], MINT, 10, halo=False)
        for i in range(2):
            person(a, 540 + (220 * i + 300 * u) % 420, 1050 - 6 * abs(math.sin(u * 18 + i)), 0.8, (WHITE, ICE)[i])
        put(a, 940, 330, f"{'約' if j == 3 else ''}{m:.0f}m", 120, MINT, 1, "r")
        put(a, 940, 600, "はじめ" if j == 3 else "2009年", 120, WHITE, 1, "r")
        note(a)
        return a
    a = blank()
    box(a, 0, 960, 1080, 1080, LAND)
    k = int(u * 6) % 3
    c = lambda i: MINT if i == k else GREY  # noqa: E731
    skytree(a, 170, 960, 560, c(0))
    building(a, 480, 960, 180, 430, c(1), BG)
    poly(a, [(720, 960), (900, 960), (825, 380), (795, 380)], c(2))
    box(a, 740, 560, 880, 620, WHITE)
    ask(a, 490, 270, 340, WHITE, 1, u)
    put(a, 490, 1010, "高さに意味は？", 100, WHITE)
    return a


def sky(a, el, u, color=CORAL, cx=360, cy=880, r_=640, size=62, ray=True):
    """観測者から見た太陽。el は地平からの高さ (度)。"""
    t = math.radians(el)
    p = np.array([cx + r_ * math.cos(t), cy - r_ * math.sin(t)])
    if ray:
        line(a, [(cx, cy), p], color, 9, 1, DASH, False)
    for i in range(12):
        g = i * math.pi / 6 + u * 3
        line(a, [p + np.array([math.cos(g), math.sin(g)]) * size * 1.25, p + np.array([math.cos(g), math.sin(g)]) * size * 1.6], color, 9, halo=False)
    dot(a, *p, size, color, 0)
    return p


def arc(a, cx, cy, r_, e0, e1, color, w=10):
    t = np.radians(np.linspace(e0, max(e1, e0 + 0.5), 60))
    line(a, np.stack([cx + r_ * np.cos(t), cy - r_ * np.sin(t)], 1), color, w, halo=False)


def summer_sun(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#3c6d50")
        sky(a, 12 + 40 * seg(u, 0, 0.6), u, cx=300, r_=560)
        person(a, 300, 890, 1.5, WHITE)
        ask(a, 330, 420, 400, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 490, 110, "夏至の東京", 140, WHITE)
        put(a, 540, 985, "太陽は何度まで？", 104, WHITE)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#3c6d50")
        q = seg(u, 0, 0.42)
        e = 10 + (SKY_IN - 10) * q
        line(a, [(360, 880), (360, 170)], GREY, 9, 1, DASH, False)
        sky(a, e, u, r_=600)
        arc(a, 360, 880, 210, 0, e, MINT, 14)
        person(a, 360, 890, 1.3, WHITE)
        put(a, 745, 660, f"約{e:.0f}度", 135, MINT)
        put(a, 180, 130, "真上", 110, WHITE)
        note(a)
        return a
    if j == 2:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#3c6d50")
        line(a, [(490, 880), (490, 190)], GREY, 9, 1, DASH, False)
        s = 0.5 - 0.5 * math.cos(u * 4 * math.pi)  # 1 年で高くなり、低くなる
        e = SKY_OUT + (SKY_IN - SKY_OUT) * s
        arc(a, 490, 880, 440, SKY_OUT, SKY_IN, mix(CORAL, BG, 0.5), 26)
        sky(a, e, u, cx=490, r_=440, size=50, ray=False)
        person(a, 490, 890, 1.5, WHITE)
        put(a, 490, 110, "真上", 140, WHITE)
        cross(a, 490, 270, 56, CORAL, seg(u, 0.1, 0.25))
        put(a, 230, 560, "0日", 210, MINT, seg(u, 0.2, 0.35))
        note(a, "太陽が動く範囲は模式図")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#5d5b62")
        q = seg(u, 0, 0.4)
        e = 4 + (SKY_OUT - 4) * q
        sky(a, SKY_IN, u, GREY, 240, 880, 560, 40, False)
        sky(a, e, u, CORAL, 240, 880, 640)
        arc(a, 240, 880, 250, 0, e, MINT, 14)
        person(a, 240, 890, 1.3, WHITE)
        put(a, 700, 190, f"約{e:.0f}度", 180, MINT)
        put(a, 540, 985, "冬至の東京", 116, WHITE)
        put(a, 180, 200, "夏至", 100, GREY)
        return a
    if j == 4:
        a = blank()
        h = 90
        for y, e, w, c, t in ((420, SKY_IN, "夏至", MINT, 0.0), (860, SKY_OUT, "冬至", CORAL, 0.15)):
            box(a, 0, y, 1080, y + 60, LAND)
            L = h * 3.9 / math.tan(math.radians(e)) * seg(u, t, t + 0.35)
            box(a, 300, y + 12, 300 + L, y + 46, c)
            box(a, 285, y - h * 3.9 * 0.8, 309, y + 12, WHITE)
            put(a, 50, y - 190, w, 100, c, 1, "l")
        n = 1 + 6.7 * seg(u, 0.15, 0.5)
        put(a, 700, 690, f"約{n:.1f}倍", 170, CORAL)
        put(a, 640, 160, "お昼の影の長さ", 88, WHITE)
        for i in range(7):  # 夏至の影をいくつ並べたか
            q = seg(u, 0.5 + 0.03 * i, 0.55 + 0.03 * i)
            w = h * 3.9 / math.tan(math.radians(SKY_IN))
            if q > 0:
                box(a, 302 + w * i, 935 + 4 * math.sin(u * 20 + i), 296 + w * (i + 1), 965 + 4 * math.sin(u * 20 + i), MINT)
        return a
    a = blank()
    waves(a, 860, u, WATER, 16)
    poly(a, [(300, 880), (680, 880), (600, 800), (380, 800)], GREEN)
    person(a, 490, 805, 1.4, WHITE)
    line(a, [(490, 640), (490, 330)], CORAL, 9, 1, DASH, False)
    sky(a, 90, u, CORAL, 490, 860, 660, 66, False)
    ask(a, 800, 560, 380, WHITE, 1, u)
    put(a, 200, 560, "真上", 150, WHITE)
    put(a, 490, 980, "日本のどこ？", 130, WHITE)
    return a
