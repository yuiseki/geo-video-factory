"""県庁の引っ越し: 前橋、三重、福島。根拠は projects/_ideas/capital-not-largest/research/findings.md。"""

from kit import *

GUNMA = "埼玉県立文書館の資料"
MIE = "レファレンス協同データベース（三重県史、四日市市史）"
FUKU = "福島県議会年表"
S_25 = "2025年の人口　総務省統計局「令和7年国勢調査」人口等基本集計"

WORKS = {
    "maebashi-silk": dict(
        probe="H",
        title="群馬県の県庁は、なぜ高崎市ではなく前橋市にある？",
        sub="群馬県 ｜ 明治時代の県庁",
        head="なぜ前橋に県庁？",
        lines=[
            ("群馬県の県庁は、なぜ、高崎ではなく、前橋にある？", "群馬県の県庁|なぜ前橋にある？", C_PREF),
            ("前橋の、生糸の商人たちが、県庁を呼びこんだからです。", "生糸の商人が|県庁を呼んだ", GUNMA),
            ("はじめの県庁は高崎。でもお城は、陸軍の物でした。", "はじめは高崎|でも城は陸軍の物", GUNMA),
            ("役所は、お寺などに分かれて、仕事をしていました。", "役所はお寺などに|分かれていた", GUNMA),
            ("前橋には、しばらくのはずが、1881年に本決まり。", "しばらくのはずが|前橋で本決まり", GUNMA),
            ("もし高崎城が使えていたら、県庁は、どちらの街だったでしょうか？", "高崎城が使えたら|県庁はどっち？", C_PREF),
        ],
        basis=[
            "県庁が移った県 / 群馬県",
            "群馬県 (前橋の生糸商人たちが誘致し、1876 年 9 月 21 日に前橋を仮の県庁とした)",
            "群馬県 (1876 年 8 月 21 日に県庁は高崎。高崎城は陸軍省の管轄)",
            "群馬県 (役所は寺などに分かれた)。雑学 5 章 (安国寺)",
            "群馬県 (地租改正が終わるまでの一時の移転と説明、1881 年 2 月 16 日に確定)",
            "問いかけ (推測。答えは言わない)",
        ],
        note="",
        description=f"""1876年（明治9年）8月21日に、いまの群馬県ができたとき、県庁は高崎に置かれました。けれども高崎城は陸軍省の管轄で、役所は寺などに分かれていました。前橋の生糸商人たちが県庁を誘致し、1か月後の9月21日に、前橋が仮の県庁になります。

県令の楫取素彦は、地租改正が終わるまでの一時の移転だと説明しましたが、1881年2月に前橋で確定しました。同じ年の8月には、高崎の側の千人あまりが、県庁へ向かっています。建物や机の絵は模式図です。

出典・素材
県庁の移転　埼玉県立文書館 https://monjo.spec.ed.jp/wysiwyg/file/download/1/1589
『新編高崎市史 資料編9』目次 https://lib.city.takasaki.gunma.jp/viewer/info.html?id=72&idSubTop=0
{S_PREF}""",
    ),
    "mie-name": dict(
        probe="H",
        title="県庁は津市にあるのに、なぜ「津県」ではなく三重県？",
        sub="三重県 ｜ 県の名前の由来",
        head="なぜ三重県？",
        lines=[
            ("県庁は津市にあるのに、なぜ、津県ではなく、三重県？", "県庁は津市|なぜ三重県？", C_PREF),
            ("県庁が一度、四日市へ移ったからです。そこが、三重郡でした。", "県庁が四日市へ|そこが三重郡", f"{MIE} ／ 県の形：国勢調査"),
            ("1872年、県庁の引っ越しで、県の名前も変わりました。", "1872年に|県の名前も変わった", MIE),
            ("次の年に県庁は津へ戻ります。でも名前は、三重県のまま。", "県庁は津へ戻る|名前はそのまま", f"{MIE} ／ 県の形：国勢調査"),
            ("石川県も、県庁が一度移った、石川郡の名前が残りました。", "石川県も同じ|石川郡の名前", "石川県の統計資料 ／ 石川ルーツ交流館"),
            ("あなたの県の名前は、もともと、どの場所の名前でしょうか？", "あなたの県の名前|もとはどこ？", C_PREF),
        ],
        basis=[
            "県庁が移った県 / 三重県",
            "三重県 (1872 年に津から四日市へ移り、四日市のある三重郡から三重県と改称)",
            "三重県 (同上)",
            "三重県 (1873 年 12 月 10 日に津へ戻った)",
            "石川県 (1872 年に美川へ移り、石川郡から石川県と改称。1873 年に金沢へ戻った)",
            "問いかけ",
        ],
        note="",
        description=f"""三重県の県庁は津市にあります。1872年（明治5年）に、県庁は津から四日市へ移り、四日市のある三重郡から名前をとって、三重県になりました。1873年12月10日に県庁は津へ戻りますが、県の名前は変わりませんでした。戻った理由には、四日市の陣屋が手狭だったこと、職員の住まいが足りなかったことなどが挙げられています。

石川県も、1872年に県庁が金沢から美川へ移ったときに、石川郡から名前をとりました。県庁は翌年に金沢へ戻っています。地図は、いまの県と市の形です。

出典・素材
三重県の県庁　レファレンス協同データベース（『三重県史』『四日市市史』による） https://crd.ndl.go.jp/reference/detail?page=ref_view&id=1000259068
石川県の県庁　石川県の統計資料、石川ルーツ交流館
{S_PREF}""",
    ),
    "fukushima-vote": dict(
        probe="H",
        title="福島県の県庁は、なぜ郡山市へ移らなかった？",
        sub="福島県 ｜ 明治18年の議会",
        head="なぜ移らなかった？",
        lines=[
            ("福島県の県庁は、なぜ、郡山へ移らなかった？", "福島県の県庁|なぜ移らなかった？", C_PREF),
            ("県の議会は、移すと決めました。でも国が、認めなかったからです。", "議会は決めた|国が認めなかった", FUKU),
            ("議会が郡山への引っ越しを決めたのは、1885年です。", "1885年3月|議会が決めた", FUKU),
            ("国の内務省が、だめだと答えたのは、次の年の5月でした。", "次の年の5月|内務省が却下", FUKU),
            ("県庁を福島に置いた理由は、県の歴史の本でも、不明です。", "なぜ福島に置いた？|県史にも不明", "福島県史 第4巻（レファレンス協同データベース）"),
            ("人口の1位は郡山、福島は3位。県庁は、どこに置く？", "あなたなら|県庁をどこに置く？", f"2025年国勢調査 ／ 県の形：国勢調査"),
        ],
        basis=[
            "ほかの市が県庁を求めた県 / 福島県",
            "福島県 (1885 年 3 月に県会が移転を決議し、1886 年 5 月に内務省が却下)",
            "同上",
            "同上",
            "福島県 (『福島県史』第 4 巻「詳かにしえない」)",
            "計算 1 (郡山 312,873、いわき 306,165、福島 265,537)",
        ],
        note="人口の順位は2025年国勢調査。",
        description=f"""福島県では、1885年（明治18年）3月に県会が県庁を郡山へ移すことを決議しましたが、1886年5月に内務省が却下しました。県庁が福島に置かれた理由について、『福島県史』第4巻は、いくつかの候補を挙げたうえで、確実な根拠は無いとしています。

2025年の国勢調査の人口は、郡山市31万2873人、いわき市30万6165人、福島市26万5537人です。議場や書類の絵は模式図です。

出典・素材
移転の決議と却下　福島県議会年表 https://wwwcms.pref.fukushima.jp/uploaded/attachment/717117.pdf
福島県史の記述　レファレンス協同データベース https://crd.ndl.go.jp/reference/detail?page=ref_view&id=1000179371
{S_25}
{S_PREF}""",
    ),
}

TAKASAKI, MAEBASHI = (139.003, 36.322), (139.0608, 36.3911)
TSU, YOKKAICHI = (136.5086, 34.7303), (136.6244, 34.9650)
FUKUSHIMA, KORIYAMA, IWAKI = (140.4675, 37.7500), (140.3597, 37.4004), (140.8877, 37.0505)


def office(a, x, y, s=1.0, color=WHITE):
    """柱の並ぶ役所。"""
    poly(a, [(x - 150 * s, y - 150 * s), (x + 150 * s, y - 150 * s), (x, y - 235 * s)], color)
    box(a, x - 140 * s, y - 152 * s, x + 140 * s, y - 122 * s, color)
    for i in range(5):
        box(a, x + (-125 + 55 * i) * s, y - 122 * s, x + (-95 + 55 * i) * s, y - 22 * s, color)
    box(a, x - 155 * s, y - 24 * s, x + 155 * s, y, color)


def castle(a, x, y, s=1.0, color=WHITE, roof=GREY):
    poly(a, [(x - 210 * s, y), (x + 210 * s, y), (x + 165 * s, y - 120 * s), (x - 165 * s, y - 120 * s)], mix(GREY, BG, 0.4))
    for i, w in enumerate((140, 105, 70)):
        y0 = y - (120 + 105 * i) * s
        box(a, x - w * s, y0 - 70 * s, x + w * s, y0, color)
        for k in (-0.5, 0, 0.5):
            box(a, x + (k * w * 1.2 - 9) * s, y0 - 50 * s, x + (k * w * 1.2 + 9) * s, y0 - 20 * s, BG)
        poly(a, [(x - (w + 45) * s, y0 - 66 * s), (x + (w + 45) * s, y0 - 66 * s), (x + (w - 35) * s, y0 - 110 * s), (x - (w - 35) * s, y0 - 110 * s)], roof)


def temple(a, x, y, s=1.0, q=1.0):
    if q <= 0:
        return
    y += 60 * (1 - q)
    poly(a, [(x - 150 * s, y - 95 * s), (x + 150 * s, y - 95 * s), (x + 60 * s, y - 185 * s), (x - 60 * s, y - 185 * s)], GREEN)
    for i in range(4):
        box(a, x + (-105 + 63 * i) * s, y - 96 * s, x + (-85 + 63 * i) * s, y, HIGH)
    box(a, x - 125 * s, y - 14 * s, x + 125 * s, y, HIGH)


def cocoon(a, x, y, s, color=WHITE, deg=0):
    cv2.ellipse(a, (int(x), int(y)), (int(48 * s), int(30 * s)), deg, 0, 360, rgb(color), -1, cv2.LINE_AA)
    for k in (-1, 0, 1):
        cv2.ellipse(a, (int(x + k * 14 * s), int(y)), (int(8 * s), int(24 * s)), deg, 0, 360, rgb(GREY), 2, cv2.LINE_AA)


def maebashi_silk(j, u):
    if j in (0, 5):
        cam = drift(look("群馬県", area=(60, 260, 930, 1010)), u, 0.07)
        a = land(cam, {"群馬県": GREY})
        city(a, cam, "群馬県", "高崎市", CORAL)
        city(a, cam, "群馬県", "前橋市", MINT)
        t, m = xy(cam, TAKASAKI), xy(cam, MAEBASHI)
        if j == 0:
            put(a, t[0] - 90, t[1] + 100, "高崎", 116, WHITE)
            put(a, m[0] + 150, m[1] - 90, "前橋", 116, WHITE)
            pulse(a, m, u, WHITE)
            put(a, 60, 130, "群馬県の県庁", 130, WHITE, 1, "l")
            ask(a, 190, 420, 300, WHITE, seg(u, 0.3, 0.45), u)
        else:
            f = 0.5 + 0.5 * math.sin(u * 13)
            p = t + (m - t) * f
            office(a, p[0], p[1] - 10, 0.75)
            put(a, t[0] - 90, t[1] + 110, "高崎", 116, WHITE)
            put(a, m[0] + 180, m[1] - 160, "前橋", 116, WHITE)
            put(a, 490, 130, "どっちの街？", 150, WHITE)
        return a
    a = blank()
    if j == 1:
        line(a, [(30, 940), (950, 940)], GREY, 10, halo=False)
        q = seg(u, 0.1, 0.5)
        x = 1200 - 480 * q
        office(a, x, 935, 1.15, MINT)
        line(a, [(330, 850), (x - 165, 850)], WHITE, 9)
        for i in range(3):
            person(a, 110 + 105 * i, 935 - 8 * abs(math.sin(u * 20 + i)), 1.15, HIGH)
        for i in range(9):
            k = seg(u, 0.03 * i, 0.03 * i + 0.1)
            if k > 0:
                cocoon(a, 110 + 95 * i, 400 + 26 * math.sin(i * 2 + u * 9), 1.0 * k, WHITE, 20 * (-1) ** i)
        put(a, 490, 150, "生糸の商人", 170, WHITE)
        put(a, 490, 560, "県庁を前橋へ", 116, MINT, seg(u, 0.4, 0.55))
    elif j == 2:
        line(a, [(30, 950), (950, 950)], GREY, 10, halo=False)
        castle(a, 490, 946, 1.35)
        q = seg(u, 0.35, 0.5)
        if q > 0:  # 門の前の柵
            for i in range(9):
                box(a, 70 + 100 * i, 946 - 150 * q, 92 + 100 * i, 946, CORAL)
            box(a, 60, 946 - 105 * q, 910, 946 - 80 * q, CORAL)
        put(a, 490, 110, "高崎城", 170, WHITE)
        put(a, 490, 660, "陸軍の物", 170, CORAL, seg(u, 0.45, 0.6))
        x = 80 + 820 * ((u * 1.0) % 1)
        person(a, x, 1040, 0.75, GREY)
    elif j == 3:
        spots = [(210, 560), (720, 500), (270, 900), (760, 880)]
        c = (490, 690)
        for i, p in enumerate(spots):
            q = seg(u, 0.05 + 0.1 * i, 0.18 + 0.1 * i)
            line(a, [c, (p[0], p[1] - 60)], GREY, 8, max(q, 0.01), DASH)
            temple(a, *p, 1.05, q)
        for i, p in enumerate(spots):  # 書類を持って走る人
            f = (u * 2 + i / 4) % 1
            x, y = c[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f
            if u > 0.4:
                box(a, x - 20, y - 26, x + 20, y + 26, WHITE)
        put(a, 490, 130, "役所はお寺に", 150, WHITE)
        note(a)
    else:
        put(a, 490, 130, "前橋の県庁", 150, WHITE)
        line(a, [(30, 940), (950, 940)], GREY, 10, halo=False)
        office(a, 490, 935, 1.7, MINT)
        q = seg(u, 0.45, 0.6)
        if u < 0.5:
            box(a, 250, 330, 730, 480, HIGH)
            put(a, 490, 405, "しばらく", 112, WHITE)
        put(a, 490, 405, "1881年 決定", 150, MINT, q)
        for i in range(5):  # 高崎から人が向かう
            person(a, 40 + 62 * i + 60 * u, 1040 - 6 * abs(math.sin(u * 26 + i)), 0.7, CORAL)
    return a


def sign(a, x, y, msg, color, w=560, q=1.0):
    """県の名前の看板。"""
    box(a, x - 16, y, x + 16, y + 330, BROWN)
    box(a, x - w / 2, y - 130, x + w / 2, y + 130, HIGH)
    box(a, x - w / 2 + 16, y - 114, x + w / 2 - 16, y + 114, BG)
    put(a, x, y, msg, 170, color, q)


def mie_name(j, u):
    near = fit(136.15, 34.5, 136.95, 35.15, (30, 60, 950, 1010))
    if j == 0:
        cam = drift(look("三重県", area=(330, 210, 950, 1010)), u, 0.06)
        a = land(cam, {"三重県": GREY})
        city(a, cam, "三重県", "津市", MINT)
        water(a, cam)
        x = xy(cam, TSU)
        pulse(a, x, u, WHITE)
        put(a, 60, 130, "県庁は津市", 160, WHITE, 1, "l")
        put(a, 60, 560, "津県？", 170, MINT, seg(u, 0.25, 0.4), "l")
        cross(a, 290, 560, 120, CORAL, seg(u, 0.5, 0.62), 26)
        return a
    if j in (1, 3):
        cam = drift(near, u, 0.05)
        a = land(cam, {"三重県": GREY})
        city(a, cam, "三重県", "津市", MINT if j == 3 else mix(MINT, GREY, 0.45))
        city(a, cam, "三重県", "四日市市", CORAL)
        t, y = xy(cam, TSU), xy(cam, YOKKAICHI)
        p0, p1 = (t, y) if j == 1 else (y, t)
        q = seg(u, 0.12, 0.45)
        p = p0 + (p1 - p0) * q
        line(a, [p0, p1], WHITE, 9, 1, DASH)
        put(a, y[0] - 30, y[1] + 90, "四日市", 116, WHITE)
        put(a, t[0] - 210, t[1] + 80, "津", 150, WHITE)
        office(a, p[0], p[1] + 20 + 5 * math.sin(u * 20), 0.75)
        if j == 1:
            put(a, 60, 130, "三重郡", 190, CORAL, seg(u, 0.5, 0.65), "l")
        else:
            put(a, 60, 130, "1873年", 170, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        put(a, 490, 130, "1872年", 190, WHITE)
        line(a, [(30, 960), (950, 960)], GREY, 10, halo=False)
        w = abs(math.cos(math.pi * seg(u, 0.25, 0.5)))  # 看板が裏返る
        new = u > 0.375
        sign(a, 490, 560, "三重県" if new else "前の名", MINT if new else WHITE, max(620 * w, 30), 1 if w > 0.97 else 0)
        dot(a, 160 + 600 * u, 935, 22, GREY)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "石川県も同じ", 140, WHITE)
        line(a, [(230, 640), (750, 640)], GREY, 12, 1, DASH)
        q = seg(u, 0.05, 0.35) - seg(u, 0.5, 0.8)
        put(a, 230, 790, "金沢", 130, WHITE)
        put(a, 750, 790, "美川", 130, WHITE)
        dot(a, 230, 640, 24, MINT)
        dot(a, 750, 640, 24, CORAL)
        office(a, 230 + 520 * q, 625, 0.95)
        put(a, 750, 320, "石川郡", 130, CORAL, seg(u, 0.3, 0.42))
        put(a, 490, 960, "名前が残った", 130, MINT, seg(u, 0.72, 0.85))
        return a
    cam = drift(JAPAN, u, 0.06)
    a = land(cam)
    names = list(shapes("prefs"))
    for i in range(3):
        pref(a, cam, names[(int(u * 14) * 7 + i * 16) % 47], MINT)
    water(a, cam)
    put(a, 60, 150, "あなたの", 130, WHITE, 1, "l")
    put(a, 60, 310, "県の名前", 130, WHITE, 1, "l")
    ask(a, 760, 830, 360, WHITE, 1, u)
    return a


def fukushima_vote(j, u):
    if j in (0, 5):
        cam = drift(look("福島県", area=(40, 260, 950, 1010)), u, 0.06)
        a = land(cam, {"福島県": GREY})
        f, k, w = (xy(cam, p) for p in (FUKUSHIMA, KORIYAMA, IWAKI))
        city(a, cam, "福島県", "福島市", MINT)
        city(a, cam, "福島県", "郡山市", CORAL)
        if j == 5:
            city(a, cam, "福島県", "いわき市", ICE)
        water(a, cam)
        if j == 0:
            put(a, 490, 130, "福島県の県庁", 150, WHITE)
            office(a, *f, 0.8)
            put(a, f[0] + 270, f[1] - 30, "福島", 116, WHITE)
            put(a, k[0], k[1] + 80, "郡山", 116, WHITE)
            arrow(a, f + [0, 25], k - [0, 20], WHITE, 18, seg(u, 0.2, 0.4))
            m = (f + k) / 2
            cross(a, m[0], m[1] + 5, 60, WHITE, seg(u, 0.5, 0.62), 22)
        else:
            put(a, 490, 130, "どこに置く？", 150, WHITE)
            p = [f, k, w][int(u * 9) % 3]
            put(a, f[0], f[1] - 60, "福島 3位", 92, WHITE)
            put(a, k[0] - 40, k[1] + 20, "郡山 1位", 92, WHITE)
            put(a, w[0], w[1] + 30, "いわき 2位", 92, WHITE)
            pulse(a, p, u, WHITE, 120)
        return a
    a = blank()
    if j == 1:
        for i, (who, what, c) in enumerate((("議会", "移す", MINT), ("国", "だめ", CORAL))):
            y = 270 + 470 * i
            q = seg(u, 0.05 + 0.3 * i, 0.2 + 0.3 * i)
            box(a, 60, y - 190, 910, y + 190, LAND)
            put(a, 100, y, who, 150, WHITE, 1, "l")
            if q > 0:
                put(a, 870, y, what, 170, c, seg(u, 0.12 + 0.3 * i, 0.27 + 0.3 * i), "r")
        ring(a, 700, 740, 170 + 10 * math.sin(u * 20), CORAL if u > 0.5 else BG, 12)
    elif j == 2:
        put(a, 490, 120, "1885年3月", 170, WHITE)
        for r_ in range(3):  # 議席が順に立つ
            for i in range(7 + 2 * r_):
                t = math.pi * (0.08 + 0.84 * i / (6 + 2 * r_))
                x, y = 490 - (190 + 115 * r_) * math.cos(t), 900 - (150 + 105 * r_) * math.sin(t)
                q = seg(u, 0.02 * (i + 7 * r_), 0.02 * (i + 7 * r_) + 0.08)
                person(a, x, y + 45 - 25 * q, 0.55, MINT if q > 0.5 else GREY)
        box(a, 400, 870, 580, 960, BROWN)
        put(a, 490, 990, "郡山へ移す", 110, MINT, seg(u, 0.5, 0.65))
        f = (u * 3) % 1
        ring(a, 490, 870, 30 + 120 * f, mix(WHITE, BG, f), 7)
    elif j == 3:
        put(a, 490, 120, "1886年5月", 170, WHITE)
        box(a, 210, 240, 770, 1000, HIGH)
        for i in range(7):
            line(a, [(280, 330 + 85 * i), (280 + (420 - 60 * (i % 3)) * seg(u, 0.03 * i, 0.03 * i + 0.12), 330 + 85 * i)], GREY, 18, halo=False)
        q = seg(u, 0.35, 0.48)
        if q > 0:
            s = 2 - q
            ring(a, 490, 640, 215 * s, CORAL, 24)
            put(a, 490, 640, "却下", 180, CORAL, q)
        if u > 0.5:
            ring(a, 490, 640, 215 + 160 * ((u * 3) % 1), mix(CORAL, HIGH, (u * 3) % 1), 6)
    else:
        q = seg(u, 0.05, 0.4)  # 本が開く
        poly(a, [(490, 330), (490 - 400 * q, 280), (490 - 400 * q, 900), (490, 950)], HIGH)
        poly(a, [(490, 330), (490 + 400 * q, 280), (490 + 400 * q, 900), (490, 950)], WHITE)
        line(a, [(490, 330), (490, 950)], BROWN, 14, halo=False)
        for i in range(6):
            y = 400 + 80 * i
            if q > 0.9:
                line(a, [(140, y - 38), (430, y)], GREY, 12, seg(u, 0.35 + 0.04 * i, 0.45 + 0.04 * i), halo=False)
        put(a, 490, 130, "福島県史", 170, WHITE)
        put(a, 690, 620, "不明", 170, CORAL, seg(u, 0.5, 0.65))
        x = 140 + 290 * ((u * 2) % 1)
        if q > 0.9:
            ring(a, x, 560, 60, CORAL, 12)
            line(a, [(x + 42, 602), (x + 95, 655)], CORAL, 18)
    return a
