"""滋賀県の海、海の無い府県の数、消えていた奈良県。根拠は projects/_ideas/landlocked-nara/research/findings.md。"""

from kit import *

C_MOVE = "滋賀県立公文書館の資料 ／ 昔の範囲は、いまの市町村を束ねた目安"
WAKASA = [("福井県", n) for n in ("敦賀市", "美浜町", "若狭町", "小浜市", "おおい町", "高浜町")]

C_COUNT = "「府県の変遷」の表から数えた ／ 昔の範囲は、いまの市町村を束ねた目安"
C_NARA = "奈良県立図書情報館の資料 ／ 昔の範囲は、いまの市町村を束ねた目安"

WORKS = {
    "shiga-sea": dict(
        probe="H1",
        title="海の無い滋賀県に、なぜ4年半だけ海があった？",
        sub="滋賀県と若狭湾 ｜ 明治時代",
        head="なぜ海があった？",
        lines=[
            ("海の無い滋賀県に、なぜ、4年半だけ、海があったのでしょうか？", "海の無い滋賀県|なぜ海があった？", C_PREF),
            ("1876年に、となりの若狭と敦賀を、受け取ったからです。", "1876年に|若狭と敦賀を得た", C_MOVE),
            ("滋賀県は、琵琶湖から、日本海の若狭湾まで、つながりました。", "琵琶湖から|若狭湾まで滋賀県", "滋賀県立公文書館の資料"),
            ("1881年に福井県ができて、海は、そちらへ移りました。", "1881年に福井県|海はそちらへ", C_MOVE),
            ("滋賀県の県令は、7つの理由を挙げて反対しましたが、戻りません。", "7つの理由で反対|でも戻らない", "滋賀県立公文書館の資料"),
            ("では、明治のはじめ、海の無い府県は、いくつあったでしょうか？", "明治のはじめ|海の無い府県は？", "2026年の8県：国勢調査の境界データから計算"),
        ],
        basis=["前提の確認", "滋賀県の海", "滋賀県の海", "滋賀県の海 / 府県の数の移り変わり", "滋賀県の海", "府県の数 (18。別の回で答える)"],
        note="",
        description=f"""海の無い滋賀県に、海があった時代の話です。1876年（明治9年）8月21日に、若狭と越前の敦賀郡が滋賀県へ移り、若狭湾に面した県になりました。1881年（明治14年）2月7日に福井県ができて、海は滋賀県から離れます。4年5か月半のことでした。当時の県令は、籠手田安定です。

昔の県の範囲は、いまの市町村を束ねて描いた目安です。

出典・素材
滋賀県の移り変わりと反対の建議　滋賀県立公文書館の展示資料 https://archives.pref.shiga.lg.jp/images/exhibition/PDF/kindaitonotaiwa1.pdf
{S_PREF}""",
    ),
    "landlocked-count": dict(
        title="明治のはじめ、海の無い府県はいくつあった？",
        sub="日本地図 ｜ 明治のはじめ",
        head="海の無い府県はいくつ？",
        lines=[
            ("明治のはじめ、海の無い府県は、いくつあったでしょうか？", "明治のはじめ|海の無い府県は？", C_PREF),
            ("昔の府県の表で数えると、18。いまの8つより10多い数です。", "表から数えると18|いまより10多い", C_COUNT),
            ("1876年の夏の、大きな合併のあとは、6つまで減りました。", "1876年の合併で|6つまで減った", C_COUNT),
            ("京都府、福島県、山形県などが、このとき海に面したからです。", "京都や福島や山形が|海に面した", C_COUNT),
            ("そのあと、滋賀県と奈良県が加わって、いまの8つになりました。", "滋賀県と奈良県が加わり|いまの8つに", C_COUNT),
            ("では、奈良県は、なぜ、11年半も、地図から消えていた？", "奈良県はなぜ|地図から消えていた？", "奈良県立図書情報館の資料"),
        ],
        basis=["海の無い府県の数の移り変わり", "同じ (1872 年初め 18) / history.json", "同じ (1876 年 8 月 21 日 6)", "同じ (京都府、福島県と若松県、山形県と置賜県が海に面した)",
               "同じ (1881 年 2 月 7 日 7、1887 年 11 月 4 日 8)", "奈良県が消えて戻るまで (もう 1 本で答える)"],
        note="18、15、6 は、個人のサイト「府県の変遷」の表から数えた数で、公的な資料に同じ集計は見つけていない。手元の記録で照らせたのは、北条県、入間県、熊谷県、置賜県、若松県、筑摩県が無くなった日（内務省『地方沿革略譜』1882年、former-prefectural-capitals の towns.csv）と、滋賀県と奈良県の動き。どの府県が海に面したかは、公開の前に県史などで照らす。",
        description=f"""1872年（明治5年）のはじめ、海に面していない府県は、この動画の数え方で18ありました。京都府、奈良県、大津県、長浜県、岐阜県、筑摩県、長野県、山梨県、群馬県、入間県、埼玉県、栃木県、宇都宮県、福島県、若松県、山形県、置賜県、北条県です。1876年8月の合併で6つまで減り、1881年に滋賀県、1887年に奈良県が加わって8つになりました。北海道と沖縄は数えていません。

府県の範囲と日付は、個人のサイト「府県の変遷」の表をもとにし、海に面するかどうかを1つずつ見て数えました。公的な資料に載っている数ではありません。

昔の府県の範囲は、いまの市町村を束ねて描いた目安です。

出典・素材
府県の移り変わり　「府県の変遷」 http://www.tt.rim.or.jp/~ishato/tiri/huken/huken.htm をもとに集計
{S_PREF}""",
    ),
    "nara-disappeared": dict(
        title="奈良県は、なぜ11年半も日本地図から消えていた？",
        sub="奈良県 ｜ 1876年から1887年",
        head="なぜ消えていた？",
        lines=[
            ("奈良県は、なぜ、11年半も、日本地図から消えていたのでしょう？", "奈良県はなぜ|地図から消えていた？", C_PREF),
            ("1876年に、となりの堺県と、1つにまとめられたからです。", "1876年に|堺県へまとめられた", C_NARA),
            ("府県を大きくして、足りないお金を、おぎなうためでした。", "府県を大きくして|お金の不足を補う", "奈良県立図書情報館の資料"),
            ("1881年には、堺県ごと、大阪府に入りました。", "1881年には|堺県ごと大阪府へ", C_NARA),
            ("奈良の人たちは、税の使い道に不満を持ち、県を取り戻しました。", "税の使い道に不満|1887年に県が復活", "奈良県立図書情報館の資料"),
            ("あなたの県にも、名前が消えていた時代が、あるでしょうか？", "あなたの県にも|消えた時代がある？", "模式図"),
        ],
        basis=["奈良県が消えて戻るまで (11 年 6 か月半)", "同じ (1876 年 4 月 18 日に堺県へ合併)", "同じ (府県の財政難をなくすために規模を大きくする政策)", "同じ (1881 年に堺県ごと大阪府へ)",
               "同じ (地方税の支出が偏ることに不満。1887 年 11 月 4 日に再設置)", "問いだけ。府県の数の移り変わり"],
        note="",
        description=f"""奈良県は1876年（明治9年）4月18日に堺県へ合併され、1881年に堺県ごと大阪府に入りました。背景には、府県のお金の苦しさをなくすために、府県を大きくする政策がありました。大和では、地方税の使い道がほかの地域へ偏ることに不満が広がり、今村勤三たちが県を戻す運動を続けました。1887年（明治20年）11月4日に、奈良県が戻りました。

堺県の範囲は、いまの市町村を束ねて描いた目安です。

出典・素材
奈良県の移り変わり　奈良県立図書情報館 https://www.library.pref.nara.jp/sites/default/files/002_s.pdf
{S_PREF}""",
    ),
}


def shiga_sea(j, u):
    near = look("滋賀県", area=(150, 330, 850, 1000))
    wide = fit(135.3, 34.75, 136.5, 35.85, (50, 170, 940, 1010))
    if j == 0:
        cam = drift(near, u, 0.05)
        a = land(cam, {"滋賀県": MINT})
        put(a, 490, 120, "海が無い滋賀県", 116, WHITE)
        ask(a, 490, 650, 380, WHITE, seg(u, 0.25, 0.4), u)
        return a
    if j == 2:  # 海から湖までの断面の模式図。地図を続けない
        a = blank()
        q = seg(u, 0.05, 0.45)
        waves(a, 640, u)
        poly(a, [(250, 1080), (330, 600), (470, 470), (600, 560), (1080, 560), (1080, 1080)], MINT)
        poly(a, [(640, 556), (910, 556), (860, 660), (690, 660)], WATER)
        x = np.linspace(650, 900, 40)
        line(a, np.stack([x, 562 + 6 * np.sin(x / 24 + u * 30)], 1), ICE, 9, halo=False)
        arrow(a, (775, 400), (775 - 600 * q, 400), WHITE, 22, 1 if q > 0.05 else 0)
        put(a, 150, 540, "若狭湾", 92, ICE)
        put(a, 775, 480, "琵琶湖", 92, ICE)
        put(a, 640, 800, "滋賀県", 170, WHITE)
        put(a, 490, 150, "海の有る滋賀県", 124, WHITE, seg(u, 0.35, 0.5))
        note(a)
        return a
    if j in (1, 3):
        cam = drift(move(near, wide, seg(u, 0, 0.3)) if j == 1 else wide, u, 0.05)
        a = land(cam, {"滋賀県": MINT})
        q = seg(u, 0.35, 0.6) if j == 1 else 1 - seg(u, 0.35, 0.6)
        for p, n in WAKASA:
            city(a, cam, p, n, MINT if j < 3 else mix(CORAL, MINT, q), 1 if j == 3 else q)
        water(a, cam)
        if j == 3 and q < 0.5:
            pref(a, cam, "福井県", CORAL, 1 - 2 * q)
        w, s = xy(cam, (135.78, 35.53)), xy(cam, (136.2, 34.98))
        if j == 1:
            put(a, 60, 110, "1876年", 170, WHITE, 1, "l")
            put(a, *w, "若狭と敦賀", 92, WHITE, seg(u, 0.5, 0.65))
        else:
            put(a, 60, 110, "1881年", 170, WHITE, 1, "l")
            put(a, *w, "福井県", 110, WHITE, seg(u, 0.55, 0.7))
        put(a, *s, "滋賀県", 110, WHITE)
        return a
    if j == 4:
        a = blank()
        box(a, 150, 80, 830, 1000, HIGH)
        put(a, 490, 200, "反対の理由", 104, WHITE)
        for i in range(7):
            q = seg(u, 0.02 + 0.055 * i, 0.1 + 0.055 * i)
            y = 325 + 86 * i
            dot(a, 235, y, 26 * max(q, 0.01), "#2f8f78", 0)
            line(a, [(300, y), (300 + (430 + 40 * (i % 3)) * max(q, 0.01), y)], GREY, 20, halo=False)
        k = int(u * 14) % 7  # 1 つずつ読み上げるように明るくする
        dot(a, 235, 325 + 86 * k, 34 if u > 0.45 else 1, MINT, 0)
        put(a, 490, 920, "戻らない", 150, CORAL, seg(u, 0.6, 0.72))
        return a
    a = blank()
    put(a, 60, 110, "明治のはじめ", 96, WHITE, 1, "l")
    ask(a, 860, 220, 250, WHITE, seg(u, 0.35, 0.5), u)
    put(a, 60, 290, "2026年は8つ", 92, MINT, 1, "l")
    on = int(u * 24) % 8
    for i, p in enumerate(NOW8):
        x, y = 265 + 450 * (i % 2), 455 + 165 * (i // 2)
        q = seg(u, 0.03 + 0.04 * i, 0.1 + 0.04 * i)
        box(a, x - 205, y - 70, x + 205, y + 70, mix(LAND, mix(MINT, BG, 0.35 if on == i else 0.55), q))
        put(a, x, y, p, 104, WHITE)
    return a


NOW8 = ("栃木県", "群馬県", "埼玉県", "山梨県", "長野県", "岐阜県", "滋賀県", "奈良県")
KYOTO = "京都市 宇治市 亀岡市 城陽市 向日市 長岡京市 八幡市 京田辺市 南丹市 木津川市 綾部市 大山崎町 久御山町 井手町 宇治田原町 笠置町 和束町 精華町 南山城村 京丹波町"
MIMASAKA = "津山市 真庭市 美作市 勝央町 奈義町 西粟倉村 久米南町 美咲町 鏡野町 新庄村"
AIZU = "会津若松市 喜多方市 下郷町 檜枝岐村 只見町 南会津町 北塩原村 西会津町 磐梯町 猪苗代町 会津坂下町 湯川村 柳津町 三島町 金山町 昭和村 会津美里町"
NAKA = "福島市 伊達市 桑折町 国見町 川俣町 二本松市 本宮市 大玉村 郡山市 須賀川市 鏡石町 天栄村 白河市 西郷村 泉崎村 中島村 矢吹町"
YAMAGATA = "山形市 米沢市 新庄市 寒河江市 上山市 村山市 長井市 天童市 東根市 尾花沢市 南陽市 山辺町 中山町 河北町 西川町 朝日町 大江町 大石田町 金山町 最上町 舟形町 真室川町 大蔵村 鮭川村 戸沢村 高畠町 川西町 小国町 白鷹町 飯豊町"
OLD = [("京都府", KYOTO), ("岡山県", MIMASAKA), ("福島県", AIZU), ("福島県", NAKA), ("山形県", YAMAGATA), ("新潟県", "阿賀町")]
SAKAI = "堺市 岸和田市 泉大津市 貝塚市 泉佐野市 和泉市 高石市 泉南市 阪南市 忠岡町 熊取町 田尻町 岬町 東大阪市 八尾市 柏原市 松原市 羽曳野市 藤井寺市 富田林市 河内長野市 大阪狭山市 枚方市 寝屋川市 門真市 守口市 大東市 四條畷市 交野市 太子町 河南町 千早赤阪村"
CENTRAL = fit(132.6, 33.2, 141.6, 39.6, (30, 150, 950, 1010))


def old_ones(a, cam, q=1.0, color=MINT):
    """明治のはじめに海が無く、いまは海の有る府県に入っている所。"""
    if q > 0:
        for p, names in OLD:
            for n in names.split():
                city(a, cam, p, n, color, q)


def tiles(a, u, gone, y0=250, names=("京都府", "大阪府", "滋賀県", "奈良県", "三重県", "兵庫県")):
    """府県の名札。gone(名前) は、消えた割合。"""
    for i, n in enumerate(names):
        x, y = 265 + 450 * (i % 2), y0 + 100 + 225 * (i // 2)
        g = gone(i, n)
        box(a, x - 205, y - 92, x + 205, y + 92, mix(LAND, BG, g))
        if g < 0.95:
            put(a, x, y, n, 116, WHITE, 1 - g)


def landlocked_count(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        k = int(u * 30)
        for i, p in enumerate(sorted(shapes("prefs"))):
            if (i * 7 + k) % 11 == 0:
                pref(a, cam, p, WATER)
        put(a, 60, 130, "海の無い府県", 124, WHITE, 1, "l")
        ask(a, 330, 400, 380, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        cam = drift(CENTRAL, u, 0.05)
        a = land(cam)
        for i, p in enumerate(NOW8):
            pref(a, cam, p, MINT, seg(u, 0.03 * i, 0.12 + 0.03 * i))
        old_ones(a, cam, seg(u, 0.25, 0.45))
        water(a, cam)
        number(a, u, 18, "", y=290, size=380, x=270, end=0.45)
        return a
    if j == 2:
        a = blank()
        rows = [(1872, 18), (1873, 15), (1876, 6)]
        for i, (y_, n) in enumerate(rows):
            g = seg(u, 0.02 + 0.14 * i, 0.14 + 0.14 * i)
            x = 175 + 325 * i
            for k in range(n):
                if (k + 1) / n <= g + 0.001:
                    b = 4 * math.sin(u * 20 + k)
                    box(a, x - 100, 850 - 34 * k + (b if i == 2 else 0), x + 100, 850 - 34 * k + 26 + (b if i == 2 else 0), CORAL if i == 2 else MINT)
            put(a, x, 820 - 34 * n, str(n), 170 if i == 2 else 130, CORAL if i == 2 else WHITE, seg(g, 0.7, 1))
            put(a, x, 960, f"{y_}年", 84, WHITE)
        return a
    if j == 3:
        a = blank()
        waves(a, 800, u)
        for i, n in enumerate(("京都府", "福島県", "山形県")):
            q = seg(u, 0.03 + 0.15 * i, 0.2 + 0.15 * i)
            y = 330 + 215 * i
            x1 = 420 + 330 * q
            box(a, 60, y - 85, x1, y + 85, mix(LAND, MINT, q))
            put(a, 90, y, n, 130, WHITE, 1, "l")
            if q > 0.9:
                put(a, 940, y, "海", 150, ICE, 1, "r")
        put(a, 490, 120, "海に面した", 140, WHITE)
        note(a)
        return a
    if j == 4:
        cam = drift(CENTRAL, u, 0.05)
        a = land(cam)
        for p in NOW8[:6]:
            pref(a, cam, p, MINT)
        for i, p in enumerate(NOW8[6:]):
            pref(a, cam, p, CORAL, seg(u, 0.12 + 0.2 * i, 0.28 + 0.2 * i))
        water(a, cam)
        q1, q2 = u > 0.28, u > 0.48
        put(a, 270, 290, str(6 + q1 + q2), 380, MINT)
        s, n = xy(cam, centre("滋賀県")), xy(cam, centre("奈良県"))
        put(a, 940, 800, "滋賀 1881年", 92, CORAL, seg(u, 0.2, 0.3), "r")
        put(a, 940, 920, "奈良 1887年", 92, CORAL, seg(u, 0.4, 0.5), "r")
        pulse(a, n if q2 else s, u, WHITE, 40)
        return a
    a = blank()
    put(a, 490, 120, "消えた奈良県", 150, WHITE)
    tiles(a, u, lambda i, n: (seg(u, 0.1, 0.3) * (0.9 + 0.1 * math.sin(u * 30)) if n == "奈良県" else 0))
    ask(a, 715, 575, 210, MINT, seg(u, 0.35, 0.5), u)
    box(a, 60, 975, 60 + 860 * u, 991, MINT)
    return a


def nara_disappeared(j, u):
    near = look("奈良県", "大阪府", area=(80, 230, 900, 1010))
    if j in (0, 1, 3):
        cam = drift(move(CENTRAL, near, seg(u, 0, 0.3)) if j == 0 else near, u, 0.05)
        a = land(cam)
        if j == 0:
            pref(a, cam, "奈良県", MINT, 1 - seg(u, 0.4, 0.55) if u < 0.6 else 0.25 + 0.25 * math.sin(u * 30))
            put(a, 60, 120, "奈良県", 170, WHITE, 1, "l")
            ask(a, *xy(cam, centre("奈良県")), 380, WHITE, seg(u, 0.5, 0.65), u)
            return a
        q = seg(u, 0.2, 0.45)
        if j == 1:
            pref(a, cam, "奈良県", mix(MINT, CORAL, q))
            for n in SAKAI.split():
                city(a, cam, "大阪府", n, CORAL)
            put(a, 60, 120, "1876年", 180, WHITE, 1, "l")
            put(a, *xy(cam, (135.87, 34.33)), "奈良県", 110, WHITE, 1 - q)
            put(a, *xy(cam, (135.72, 34.42)), "堺県", 190, WHITE, q)
        else:
            pref(a, cam, "奈良県", mix(CORAL, ICE, q))
            pref(a, cam, "大阪府", ICE)
            for n in SAKAI.split():
                city(a, cam, "大阪府", n, mix(CORAL, ICE, q))
            put(a, 60, 120, "1881年", 180, WHITE, 1, "l")
            put(a, *xy(cam, (135.72, 34.42)), "堺県", 190, WHITE, 1 - q)
            put(a, *xy(cam, (135.72, 34.42)), "大阪府", 190, WHITE, q)
        b = 0.5 + 0.5 * math.sin(u * 18)
        rings_on(a, cam, town_edge(), None, 1, mix(WHITE, CORAL if j == 1 else ICE, b), 7)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.1, 0.45)
        put(a, 490, 130, "小さな県をまとめる", 100, WHITE)
        for i, (x, s, c) in enumerate(((230 + 190 * q, 1, MINT), (750 - 190 * q, 1, CORAL))):
            building(a, x, 840, 260, 330, mix(c, BG, 0.15))
        box(a, 60, 840, 920, 870, GREY)
        n = int(3 + 9 * q)
        for i in range(n):  # 集まるお金
            y = 455 - 92 * (i // 4) + 5 * math.sin(u * 20 + i)
            dot(a, 340 + 100 * (i % 4), y, 44, GREEN)
            put(a, 340 + 100 * (i % 4), y, "円", 56, WHITE)
        put(a, 490, 960, "お金の不足を補う", 110, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 4:
        a = blank()
        put(a, 490, 150, "1887年", 240, WHITE)
        box(a, 0, 940, 1080, 1080, LAND)
        for i in range(6):
            person(a, 120 + 145 * i, 945 - 14 * abs(math.sin(u * 16 + i)), 1.35)
        q = seg(u, 0.2, 0.45)
        for x in (150, 830):
            box(a, x - 9, 420, x + 9, 800, BROWN)
        x = np.linspace(150, 830, 50)
        d = 10 * np.sin(x / 70 + u * 22)
        poly(a, np.vstack([np.stack([x, 400 + d], 1), np.stack([x, 640 + d], 1)[::-1]]), mix(LAND, MINT, q))
        put(a, 490, 520, "奈良県 復活", 116, WHITE, q)
        return a
    a = blank()
    put(a, 490, 120, "あなたの県は？", 124, WHITE)
    tiles(a, u, lambda i, n: max(0.0, math.sin(u * 14 + i * 2.1)) * 0.85, names=("？県",) * 6)
    ask(a, 490, 985, 170, MINT, seg(u, 0.2, 0.35), u)
    return a


def town_edge():
    return shapes("prefs-fine")["奈良県"][:1]
