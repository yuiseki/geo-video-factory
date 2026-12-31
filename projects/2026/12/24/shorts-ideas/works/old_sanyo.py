"""神戸の徳川道、福山と尾道の山陽道、岡山で南へ折れる山陽道。根拠は projects/_ideas/old-sanyo/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from route_curves import smooth
from why_shapes import top

C_ROAD = "道：江戸主要街道データセット（CODH）"
C_MAP = f"{C_ROAD} ／ {C_GSI}"
C_M2 = "道：CODH ／ 地理院タイル"  # 資料の名前と並べるときの短い形
C_KOBE = "神戸市歴史公文書館"
C_BURARI = "神戸特別支援学校「ぶらり神戸」"
C_ONO = "尾道市「港町の発展と北前船」"
C_BINGO = "備陽史探訪の会（2000年）"
C_FUKU = "福山市「歴史・伝統文化」"
C_HATA = "岡山市電子町内会 幡多学区"
C_REKI = "おかやまレキタビ"
C_OKA = "岡山市「岡山歴史のまちしるべ」"
S_CODH = "西国街道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
S_POST = "宿場の位置　江戸宿場データセット（ROIS-DS人文学オープンデータ共同利用センター）、CC BY 4.0 doi:10.20676/00000477"
S_NAME = f"地名の位置　{S_OSM}"
S_DEM = f"標高　{S_GSI}（標高タイル）を加工"
ABOUT = "道の位置は目安"
LOOSE = (34, 46)  # 太い線でも、点線に見える間隔
DOTTED = "点線は模式の線。道の位置は目安"

WORKS = {
    "kobe": dict(
        title="神戸の西国街道は、なぜ六甲山の裏へ付け替えられた？",
        sub="兵庫県神戸市 ｜ 江戸時代の西国街道",
        head="なぜ山の裏へ？",
        lines=[
            ("神戸のサイゴク街道は、なぜ六甲山の裏へ付け替えられた？", "神戸の西国街道|なぜ六甲山の裏へ？", C_MAP),
            ("大名の行列と外国人の、もめごとを避けるためです。", "大名行列と外国人の|もめごとを避ける", f"{C_BURARI} ／ 模式図"),
            ("港が開くと、街道は外国人居留地のそばを通ります。", "港が開くと街道が|居留地のそばに", f"{C_KOBE} ／ {C_M2}"),
            ("山の道は34キロ。海ぞいなら、およそ27キロです。", "山の道は34km|海ぞいは約27km", f"{C_BURARI} ／ {C_M2}"),
            ("でも、すぐに別の道ができ、山の道はあまり使われませんでした。", "すぐに別の道が|山の道はあまり使われず", f"{C_BURARI} ／ {C_KOBE}"),
            ("あなたの町に、町の中をよけて通るバイパスはありますか？", "町の中をよける道|あなたの町にもある？", SKETCH),
        ],
        basis=["1. 神戸",
               "1. 神戸 (ぶらり神戸「参勤交代の大名と外国人のトラブルを避けるために」)",
               "1. 神戸 (神戸市歴史公文書館「当時の西国街道は、外国人居留地を通過するため、外国人との接触の恐れがあった」)",
               "1. 神戸 (ぶらり神戸「34kmの道のり」、海ぞいは trial/01_paths.py で 27.1 km)",
               "1. 神戸 (ぶらり神戸「間もなく樹立した明治新政府により別ルートの道が造られ」、公文書館「利用されることの少なかった徳川道」)",
               "見た人への問い"],
        note="「一度も使われなかった」とは言わない (備前藩の隊が通った記録がある)。神戸事件には台詞で触れない。明治の政府が造った別の道の線は、データが無いので描かない。",
        description=f"""江戸時代の終わりの1867年、幕府は、神戸の西国街道を、六甲山の裏を回る道へ付け替えました。神戸の開港で、街道が外国人居留地のそばを通ることになり、参勤交代の大名の行列と外国人とのもめごとを避けるためでした。

この道は「西国往還付替道」と呼ばれ、のちに「徳川道」という名前で知られるようになりました。いまの神戸市の御影から、明石市の大蔵谷の付近まで、34kmの道のりです。まもなく明治の政府が別の道を造り、あまり使われませんでした。一部はハイキングコースになっています。

海ぞいの約27kmは、石屋川から大蔵谷まで、西国街道の線の形から測った値で、営業キロとは違います。山の道の線は、資料にある地名を結んだ模式の線です。どちらの道も位置は目安で、地形は当時と違う所があります。

出典・素材
神戸市歴史公文書館「神戸事件」 https://kobe-city-archives.jp/modern_history/archive/detail/history_02
兵庫県立神戸特別支援学校「ぶらり神戸 第24号」（2021年9月） https://www.hyogo-c.ed.jp/~kobe-sn/burari24gou.pdf
山の道が通る地名　関西の公共事業・土木遺産探訪「徳川道」 http://ksdobokuisan.stars.ne.jp/10_tokugawamichi/tokugawamichi.html
{S_CODH}
{S_NAME}
{S_DEM}""",
    ),
    "bingo": dict(
        title="福山と尾道の山陽道は、なぜ内陸から海ぞいへ移った？",
        sub="広島県 ｜ 古代と江戸時代の山陽道",
        head="なぜ海ぞいへ？",
        lines=[
            ("福山と尾道の山陽道は、なぜ内陸から海ぞいへ移った？", "福山と尾道の山陽道|なぜ海ぞいへ？", C_MAP),
            ("船で栄えたみなとまちに、道が引き寄せられたからです。", "船で栄えた港町に|道が引き寄せられた", f"{C_BINGO} ／ 模式図"),
            ("奈良時代の山陽道は、カンナベや府中を通る内陸の道でした。", "奈良時代の山陽道|神辺・府中・御調へ", f"{C_FUKU} ／ 地理院タイル"),
            ("御調は、海ぞいの街道から、およそ11キロ離れています。", "御調の町から|海ぞいの道へ約11km", f"{C_M2}から計測"),
            ("江戸時代の山陽道は、みなとまちの尾道を通りました。", "江戸時代の山陽道|港町の尾道を通る", f"{C_ONO} ／ {C_M2}"),
            ("あなたの町の大通りは、港、駅、お城、どこへ向かいますか？", "あなたの町の大通り|港？ 駅？ お城？", SKETCH),
        ],
        basis=["2. 福山と尾道",
               "2. 福山と尾道 (備陽史探訪の会「瀬戸内水運の発展によって鞆・尾道の港町が繁栄し、街道が沿岸部に引き寄せられたため」)",
               "2. 福山と尾道 (福山市「神辺からは，駅家，新市，府中，御調，尾道へと古代山陽道は続いていました」、尾道市「現在の御調町を通っていました」)",
               "2. 福山と尾道 (trial/01_paths.py で 11.2 km)",
               "2. 福山と尾道 (尾道市「瀬戸内海沿岸部の都市の発達にともなって一部を海沿いの道に変更し、再整備されました」)",
               "見た人への問い"],
        note="移った時期は資料で幅がある (鎌倉時代以降、江戸時代の再整備)。台詞では、いつ移ったかを言わない。古代の道が尾道の港町を通ったとは言わない。",
        description=f"""広島県の福山市と尾道市のあたりで、古代の山陽道は、海から離れた内陸を通っていました。神辺から府中、御調へと続く道です。江戸時代の山陽道（西国街道）は、神辺から南へ下り、今津、尾道、三原を通ります。

備陽史探訪の会は、鎌倉時代以降、瀬戸内海の水運の発展で鞆や尾道の港町が栄え、街道が沿岸部に引き寄せられたと説明しています。尾道市の資料も、沿岸部の都市の発達にともなって、一部を海ぞいの道に変え、江戸時代に再整備したと書いています。移った時期には、資料によって幅があります。

古代の道の線は、資料にある地名を結んだ模式の線です。細かい道すじには、別の説もあります。江戸時代の道の位置も目安です。約11kmは、御調の市（いち）から、江戸時代の街道の線のいちばん近い所までを、線の形から測った直線の値で、営業キロとは違います。地形は当時と違う所があります。

出典・素材
尾道市「港町の発展と北前船」 https://www.city.onomichi.hiroshima.jp/uploaded/attachment/4691.pdf
備陽史探訪の会「福山北部の史跡 其の一」（2000年） https://bingo-history.net/archives/14422
福山市「歴史・伝統文化」 https://www.city.fukuyama.hiroshima.jp/uploaded/attachment/190319.pdf
{S_CODH}
{S_POST}
{S_DEM}""",
    ),
    "okayama": dict(
        title="江戸時代の山陽道は、なぜ岡山で南へ折れる？",
        sub="岡山県岡山市 ｜ 江戸時代の山陽道",
        head="なぜ南へ折れる？",
        lines=[
            ("江戸時代の山陽道は、なぜ、岡山で、南へ折れる？", "江戸時代の山陽道|なぜ岡山で南へ？", C_MAP),
            ("地元の町内会の資料によると、宇喜多氏が、城下町に旅人を引き入れて、栄えさせるためです。", "宇喜多氏が旅人を|城下町へ引き入れた", f"{C_HATA} ／ 模式図"),
            ("それまでの山陽道は、岡山の町の、北のほうを通っていたといいます。", "それまでの山陽道は|町の北を通っていた", f"{C_REKI} ／ {C_GSI}"),
            ("藤井から一宮まで、まっすぐなら13キロ。城下を通る山陽道は、17キロあります。", "まっすぐなら約13km|城下を通ると約17km", f"{C_OKA} ／ {C_M2}から計測"),
            ("城下の街道ぞいには、商人が住み、表町商店街の始まりになったといわれています。", "街道ぞいに商人の町|表町商店街の始まり", f"{C_REKI} ／ 模式図"),
            ("あなたの町の商店街も、もとは、昔の街道でしたか？", "あなたの町の商店街|もとは昔の街道？", SKETCH),
        ],
        basis=["3. 岡山", "3. 岡山 (幡多学区「岡山城主の宇喜多秀家が城下を繁栄させるために、二本松から南に折れ山陽道を付け替え旅人を城下に引き入れた」)", "3. 岡山 (レキタビ「それまで岡山市北部を通っていた山陽道を南へ引き込み」)",
               "3. 岡山 (trial/01_paths.py で直線 13.4 km、街道 17.2 km。西側の道すじは岡山市 K30)", "3. 岡山 (レキタビ「秀家が変更した西国街道沿いに商人を住まわせたことが起源といわれています」)", "見た人への問い"],
        note="理由をはっきり書く資料は、町内会と観光サイトだけ。付け替えた人は、父の直家と子の秀家で資料が分かれるので「宇喜多氏」と言う。『岡山市史』で確かめれば強くなる。",
        description=f"""江戸時代の山陽道（西国街道）は、岡山で南へ折れて、岡山城の城下町を通っていました。

岡山市の幡多学区の町内会の資料は、岡山城主の宇喜多氏が、城下を栄えさせるために山陽道を付け替え、旅人を城下に引き入れたと説明しています。岡山市の案内も、宇喜多氏が、もとの山陽道から新しく城下へ道を引き、三門、万成、矢坂を通って、もとの山陽道の一宮へつないだと書いています。付け替えた人は、父の宇喜多直家とする資料と、子の秀家とする資料があります。

付け替える前の道の線は、資料にある地名を結んだ模式の線です。前の道すじは時代によって変わり、藤原の二本松からまっすぐ西へ向かっていたという説明もあります。江戸時代の道の位置も目安です。約13kmと約17kmは、藤井の宿場から一宮までの直線と街道の長さを、線の形から測った値で、営業キロとは違います。

出典・素材
岡山市電子町内会 幡多学区「山陽道」 https://townweb.e-okayamacity.jp/hata-r/rekisi/sanyoudou/sanyoudou.htm
おかやまレキタビ https://rekitabi.jp/story/story-48
岡山市「岡山歴史のまちしるべ 山陽道の矢坂茶屋」 https://www.city.okayama.jp/shisei/0000027636.html
{S_CODH}
{S_POST}
{S_NAME}
{S_DEM}""",
    ),
}

relief("os-kobe", 134.92, 34.55, 135.34, 34.84, zoom=13, high=1000)
relief("os-bingo", 132.86, 34.22, 133.56, 34.74, zoom=12, high=900)
relief("os-okayama", 133.80, 34.56, 134.07, 34.79, zoom=13, high=500)


@lru_cache(1)
def paths():
    return json.loads((HERE / "out/data/os-paths.json").read_text())


@lru_cache(None)
def way(name):
    return np.array(paths()[name], float)


def at(name):
    return np.array(paths()["at"][name], float)


def grow(u, a, b):
    return 0.03 + 0.97 * seg(u, a, b)


def walkers(a, p, u, n=5, gap=0.035, s=0.5, color=WHITE, speed=1.0):
    """道を歩く人の列。先頭から順に、道の上へ現れる。"""
    for i in range(n):
        f = u * speed - gap * i
        if 0.005 < f < 0.995:
            x, y = cut(p, 0, f)[-1]
            person(a, x, y + 5 - 5 * abs(math.sin(u * 30 + i)), s, color)


def dots(a, p, u, n=12, gap=0.02, color=WHITE):
    for i in range(n):
        f = u - gap * i
        if 0 < f < 1:
            dot(a, *cut(p, 0, max(f, 0.002))[-1], 13, color, 3)


# ---- 神戸
def kobe_map(u, near=False):
    cam = drift(fit(135.135, 34.655, 135.262, 34.748, (40, 270, 950, 1010)) if near else fit(134.995, 34.62, 135.262, 34.765, (40, 270, 950, 1000)), u, 0.04)
    return cam, ground("os-kobe", cam), xy(cam, way("kobe-long" if near else "kobe")), xy(cam, smooth(way("tokugawa"), 300))


def kobe(j, u):
    if j in (0, 2, 3):
        cam, a, sea, hill = kobe_map(u, j == 2)
        if j == 0:
            line(a, sea, WHITE, 18)
            line(a, hill, CORAL, 26, grow(u, 0, 0.35), LOOSE)
            run(a, hill, u, WHITE)
            put(a, 700, 925, "西国街道", 96, WHITE)
            put(a, *(xy(cam, (135.165, 34.764))), "六甲山の裏", 96, CORAL)
            top(a, "なぜ山の裏へ？", 160)
        elif j == 2:
            line(a, sea, WHITE, 24)
            g = xy(cam, at("居留地"))
            dot(a, *g, 30, CORAL, 6)
            pulse(a, g, u, CORAL, 74)
            put(a, g[0] + 170, g[1] + 120, "外国人居留地", 100, CORAL, seg(u, 0.1, 0.25))
            ship(a, 890 - 50 * u, 1040 + 5 * math.sin(u * 24), 0.65)
            dots(a, sea, u)
            put(a, *(xy(cam, (135.196, 34.722))), "西国街道", 100, WHITE)
            top(a, "街道のすぐそば", 150, CORAL, seg(u, 0.4, 0.55))
        else:
            line(a, sea, WHITE, 20, grow(u, 0.45, 0.75))
            line(a, hill, CORAL, 28, grow(u, 0.0, 0.4), LOOSE)
            run(a, hill, seg(u, 0.0, 1.0), WHITE)
            number(a, u, 34, "km", 130, 190, CORAL, pre="山の道 ", start=0.0, end=0.35)
            put(a, 750, 795, "海ぞい", 110, WHITE, seg(u, 0.45, 0.6))
            put(a, 750, 915, "約27km", 110, WHITE, seg(u, 0.45, 0.6))
            pin(a, hill[0], "御影", 0, 85, 84, WHITE, 1, 20)
            pin(a, hill[-1], "大蔵谷", 20, -75, 84, WHITE, 1, 20)
        note(a, ABOUT if j == 2 else DOTTED, 60, 1046)
        return a
    a = blank()
    if j == 1:
        box(a, 0, 230, 1080, 850, mix(GREEN, BG, 0.45))
        waves(a, 900, u)
        for x, w, h in ((180, 430, 270), (490, 520, 330), (820, 440, 260)):
            mountain(a, x, 590, w, h, mix(GREEN, BG, 0.1))
        low = np.array([(-20, 760), (1100, 760)], float)
        high_ = smooth([(-20, 760), (90, 700), (190, 400), (490, 330), (800, 400), (900, 700), (1100, 760)], 200)
        line(a, low, GREY, 26, halo=False)
        line(a, high_, CORAL, 26, grow(u, 0.0, 0.35), halo=False)
        for x in (400, 580):
            house(a, x, 740, 0.95, WHITE, MINT)
        for i in range(3):  # 居留地の外国人
            person(a, 430 + 65 * i, 850 + 4 * math.sin(u * 18 + i), 0.72, MINT)
        walkers(a, high_, seg(u, 0.1, 1.0) * 0.98, 7, 0.045, 0.62)
        put(a, 490, 960, "外国人の町", 92, MINT)
        top(a, "出会わないように", 140, CORAL, seg(u, 0.25, 0.4))
    elif j == 4:
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.45))
        for x, w, h in ((230, 620, 380), (780, 700, 440)):
            mountain(a, x, 760, w, h, mix(GREEN, BG, 0.15))
        trail = smooth([(-30, 960), (260, 900), (420, 760), (640, 800), (800, 640), (1100, 600)], 200)
        line(a, trail, BROWN, 40, halo=False)
        for x, y, s in ((110, 860, 1.0), (330, 720, 0.8), (560, 700, 0.8), (900, 830, 1.2), (700, 990, 1.3), (430, 1000, 1.2)):
            tree(a, x + 4 * math.sin(u * 9 + x), y, s)
        x, y = cut(trail, 0, 0.08 + 0.75 * u)[-1]
        person(a, x, y + 4 - 6 * abs(math.sin(u * 34)), 0.85)
        put(a, 490, 300, "のちの名は徳川道", 100, WHITE, seg(u, 0.5, 0.62))
        top(a, "人が少ない山の道", 130)
    else:
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
        for i in range(9):
            house(a, 230 + 65 * i, 700 + 170 * (i % 2), 0.62)
        line(a, [(0, 750), (1080, 750)], GREY, 30, halo=False)
        by = smooth([(-20, 750), (100, 740), (180, 470), (490, 400), (800, 470), (900, 740), (1100, 750)], 200)
        line(a, by, HIGH, 54, halo=False)
        for i in range(4):
            x, y = cut(by, 0, 0.02 + 0.96 * ((u * 0.9 + i / 4) % 1))[-1]
            car(a, x, y + 22, 0.6, (CORAL, MINT, WHITE, ICE)[i])
        ask(a, 490, 580, 200, WHITE, 1, u)
        top(a, "町をよける道", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 福山と尾道
def bingo_map(u):
    cam = drift(fit(132.985, 34.365, 133.435, 34.605, (40, 270, 950, 1000)), u, 0.04)
    return cam, ground("os-bingo", cam), xy(cam, way("bingo")), xy(cam, smooth(way("kodai"), 300))


def bingo(j, u):
    if j in (0, 2, 3, 4):
        cam, a, sea, old = bingo_map(u)
        if j == 0:
            line(a, old, MINT, 22, 1, LOOSE)
            line(a, sea, CORAL, 26, grow(u, 0, 0.35))
            run(a, sea, u, WHITE)
            pin(a, xy(cam, at("尾道")), "尾道", 0, 85, 100, WHITE, 1, 22)
            put(a, *(xy(cam, (133.375, 34.485))), "福山", 100, WHITE)
            top(a, "なぜ海ぞいへ？", 160)
        elif j == 2:
            line(a, old, MINT, 28, grow(u, 0, 0.55), LOOSE)
            run(a, old, u, WHITE)
            for n, dx, dy, t in (("神辺", 0, 95, 0.12), ("府中", 0, -85, 0.3), ("御調", 0, 90, 0.42)):
                p = xy(cam, at("国分寺" if n == "神辺" else n))  # 古代の道は、神辺の町の北側を通る
                pin(a, p, n, dx, dy, 104, WHITE, seg(u, t, t + 0.1), 22)
            put(a, *(xy(cam, (133.30, 34.385))), "瀬戸内海", 96, ICE)
            top(a, "奈良時代は内陸", 150, MINT)
        elif j == 3:
            line(a, old, MINT, 20, 1, LOOSE)
            line(a, sea, CORAL, 20)
            p = xy(cam, at("御調"))
            q = sea[np.argmin(np.hypot(*(sea - p).T))]
            arrow(a, p, q, WHITE, 20, grow(u, 0.05, 0.4))
            pin(a, p, "御調", 0, -80, 104, WHITE, 1, 24)
            pulse(a, q, u, CORAL, 48)
            dots(a, sea, u)
            number(a, u, 11, "km", 130, 210, WHITE, pre="約", start=0.0, end=0.4)
        else:
            line(a, old, GREY, 14, 1, DASH)
            line(a, sea, CORAL, 30, grow(u, 0, 0.5))
            run(a, sea, u, WHITE)
            for n, dx, dy in (("神辺", -40, -45), ("尾道", 0, 90), ("三原", 0, -85)):
                pin(a, xy(cam, at(n)), n, dx, dy, 104, WHITE, 1, 22)
            top(a, "江戸時代は海ぞい", 140, CORAL)
        note(a, DOTTED, 60, 1046)
        return a
    a = blank()
    if j == 1:
        box(a, 0, 230, 1080, 830, mix(GREEN, BG, 0.4))
        for x in (130, 400, 680, 930):
            mountain(a, x, 400, 330, 150, mix(GREEN, BG, 0.1))
        waves(a, 830, u)
        k = seg(u, 0.35, 0.7)
        t = np.linspace(-20, 1100, 160)
        flat = np.stack([t, np.full(160, 480.0)], 1)
        bent = np.stack([t, 480 + 265 * np.exp(-(((t - 490) / 260) ** 4))], 1)
        line(a, flat, GREY, 14, 1, DASH, False)
        line(a, flat * (1 - k) + bent * k, CORAL, 30, halo=False)
        for i in range(7):  # 育つ港町
            q = seg(u, 0.03 + 0.045 * i, 0.12 + 0.045 * i)
            if q > 0:
                house(a, 265 + 75 * i, 822, 0.62 * q)
        for i, x in enumerate((190, 500, 810)):
            ship(a, x + 70 * math.sin(u * 5 + i * 2), 925 + 5 * math.sin(u * 24 + i), 0.72)
        put(a, 490, 600, "港町", 110, WHITE, seg(u, 0.15, 0.3))
        top(a, "港町へ引き寄せ", 145, CORAL, seg(u, 0.4, 0.55))
    else:
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
        c = np.array((490, 900.0))
        for i, (x, word) in enumerate(((180, "港"), (490, "駅"), (800, "お城"))):
            on = int(u * 6) % 3 == i
            line(a, [c, (x, 560)], CORAL if on else GREY, 34, halo=False)
            put(a, x, 330, word, 125, WHITE)
        box(a, 60, 530, 300, 570, WATER)
        ship(a, 180, 540 + 4 * math.sin(u * 20), 0.75)
        building(a, 490, 560, 190, 130, HIGH)
        for k, (w, y) in enumerate(((190, 560), (140, 500), (90, 445))):
            box(a, 800 - w / 2, y - 48, 800 + w / 2, y, WHITE)
            poly(a, [(800 - w * 0.68, y - 46), (800 + w * 0.68, y - 46), (800 + w * 0.3, y - 76), (800 - w * 0.3, y - 76)], MINT)
        f = (u * 6) % 1
        x = (180, 490, 800)[int(u * 6) % 3]
        car(a, *(c + (np.array((x, 600)) - c) * f + (0, 25)), 0.8, WHITE)
        ask(a, 800, 890, 210, WHITE, 1, u)
        top(a, "大通りの行き先は？", 130)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 岡山
def okayama_map(u):
    cam = drift(fit(133.858, 34.635, 134.012, 34.72, (40, 270, 950, 1000)), u, 0.04)
    new, old = way("okayama"), way("kita").copy()
    old[-1], old[0] = new[-1], new[0]
    return cam, ground("os-okayama", cam), xy(cam, new), xy(cam, smooth(old, 300))


def castle(a, x, y, s=1.0):
    for w, d in ((260, 0), (200, 85), (130, 165)):
        box(a, x - w / 2 * s, y - (d + 62) * s, x + w / 2 * s, y - d * s, WHITE)
        poly(a, [(x - w * 0.66 * s, y - (d + 58) * s), (x + w * 0.66 * s, y - (d + 58) * s), (x + w * 0.32 * s, y - (d + 100) * s), (x - w * 0.32 * s, y - (d + 100) * s)], MINT)


def shops(a, u, y, n=5, awning=(CORAL, MINT, ICE)):
    """道ぞいに並ぶ店。u で 1 軒ずつ建つ。"""
    for i in range(n):
        q = seg(u, 0.07 * i, 0.07 * i + 0.1)
        if q <= 0:
            continue
        x, c = 110 + 190 * i, awning[i % len(awning)]
        box(a, x - 82, y - 190 * q, x + 82, y, HIGH)
        box(a, x - 55, y - 100 * q, x + 55, y, BG)
        poly(a, [(x - 96, y - 110 * q), (x + 96, y - 110 * q), (x + 82, y - 160 * q), (x - 82, y - 160 * q)], c)


def okayama(j, u):
    if j in (0, 2, 3):
        cam, a, new, old = okayama_map(u)
        c = xy(cam, at("岡山城"))
        if j == 0:
            line(a, new, CORAL, 28, grow(u, 0, 0.3))
            run(a, new, u, WHITE)
            p = xy(cam, at("二本松"))
            pulse(a, p, u, WHITE, 60)
            put(a, 490, 900, "岡山", 130, WHITE)
            top(a, "なぜ南へ折れる？", 145)
        elif j == 2:
            line(a, new, GREY, 14)
            line(a, old, MINT, 28, grow(u, 0, 0.45), LOOSE)
            run(a, old, u, WHITE)
            dot(a, *c, 24, WHITE, 6)
            put(a, c[0], c[1] + 175, "岡山城", 105, WHITE)
            top(a, "もとは町の北", 165, MINT, seg(u, 0.2, 0.35))
        else:
            line(a, [new[0], new[-1]], WHITE, 14, grow(u, 0, 0.25), DASH, False)
            line(a, new, CORAL, 28, grow(u, 0.4, 0.75))
            run(a, new, seg(u, 0.4, 1.0), WHITE)
            put(a, 490, 330, "まっすぐ 約13km", 105, WHITE, seg(u, 0.05, 0.2))
            if u > 0.36:
                number(a, u, 17, "km", 130, 180, CORAL, pre="街道 約", start=0.36, end=0.5)
            pin(a, new[0], "藤井", 0, 85, 92, WHITE, 1, 22)
            pin(a, new[-1], "一宮", 0, -80, 92, WHITE, 1, 22)
        note(a, DOTTED if j == 2 else "点線はまっすぐ結んだ線。道の位置は目安" if j == 3 else ABOUT, 60, 1046)
        return a
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
    if j == 1:
        t = np.linspace(1100, -20, 160)
        flat = np.stack([t, np.full(160, 340.0)], 1)
        bent = np.stack([t, 340 + 520 * np.exp(-(((t - 490) / 330) ** 6))], 1)
        k = seg(u, 0.05, 0.4)
        line(a, flat, GREY, 14, 1, DASH, False)
        w = flat * (1 - k) + bent * k
        line(a, w, CORAL, 32, halo=False)
        castle(a, 490, 700, 0.9)
        for i in range(5):
            house(a, 290 + 100 * i, 825, 0.55)
        walkers(a, w, 0.1 + 0.85 * u, 7, 0.05, 0.66)
        put(a, 590, 960, "旅人を城下へ", 110, WHITE, seg(u, 0.35, 0.5))
        top(a, "町へ道を曲げた", 145, CORAL, seg(u, 0.15, 0.3))
    elif j == 4:
        shops(a, u + 0.05, 720)
        box(a, 0, 720, 1080, 900, BROWN)
        for i in range(7):
            person(a, -40 + 1160 * ((u * 0.5 + i / 7) % 1), 830 + 45 * (i % 2) - 5 * abs(math.sin(u * 28 + i)), 0.85, (WHITE, ICE)[i % 2])
        put(a, 490, 380, "表町商店街", 140, WHITE, seg(u, 0.4, 0.55))
        put(a, 490, 975, "山陽道", 100, CORAL)
        top(a, "街道に商人の町", 145)
    else:
        shops(a, 1, 640, 5)
        box(a, 0, 640, 1080, 800, GREY)
        line(a, [(0, 720), (1080, 720)], WHITE, 8, 1, DASH, False)
        for i in range(5):
            person(a, 1120 - 1160 * ((u * 0.5 + i / 5) % 1), 770 - 5 * abs(math.sin(u * 28 + i)), 0.85, (WHITE, MINT)[i % 2])
        ask(a, 490, 920, 230, WHITE, 1, u)
        top(a, "もとは昔の街道？", 140)
    note(a, SKETCH, 60, 1046)
    return a
