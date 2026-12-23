"""街の中の、建物の無い広い空白の話。根拠は projects/_ideas/urban-voids/research/ の findings.md と trivia.md。"""

from kit import *

C_HOLE = "国勢調査と地理院タイルの建物から計算"
S_HOLE = "建物の無い範囲　総務省統計局「令和2年国勢調査」250mメッシュ（e-Stat）と、国土地理院 最適化ベクトルタイルの建物から計算"
relief("nihondaira", 138.32, 34.88, 138.60, 35.08, high=420, up=1.6)

WORKS = {
    "nihondaira": dict(
        title="静岡市の日本平は、なぜ街の中でぽっかり空いている？",
        sub="静岡市の日本平 ｜ 建物の無い丘",
        head="なぜ空いている？",
        lines=[
            ("静岡市の日本平は、なぜ、街の中で、空いているのでしょうか？", "静岡市の日本平|なぜ空いている？", f"{C_HOLE} ／ {C_GSI}"),
            ("1933年から、景色を守る地区だからと、考えられます。", "1933年から|景色を守る地区", "静岡市「日本平公園」計画書 ／ 画：模式図"),
            ("建物の無い広さは、調べた111か所の中で、最大級です。", "建物の無い広さは|111か所で最大級", f"{C_HOLE}（九州北部から札幌まで）"),
            ("日本平の丘は、いちばん高い所で、標高およそ300メートルです。", "丘の高さは|標高 約300m", "静岡市「日本平公園」計画書 ／ 国土地理院の標高タイル ／ 画：模式図"),
            ("丘の一部では、建物を、高さ8メートルまでに、おさえています。", "丘の一部では|建物は8mまで", "静岡市「日本平公園」計画書 ／ 画：模式図"),
            ("では、工場や川をのぞく平らな街で、いちばん広い空白は、どこ？", "平らな街で|いちばん広い空白は", "画：模式図"),
        ],
        basis=["全体の上位 1 位", "trivia 日本平 1933 年に風致地区", "全体の上位 16.6 km2。111 か所。2 位の円海山 16.2 km2 は下限なので、1 位と言い切らない", "trivia 日本平 標高約 300 m / voids_terrain.csv zmax 304.3 (起伏 154 m は上位と下位 10% の差)", "trivia 日本平 第1種は高さ 8 m 以下", "平地の空白 1 位は伊丹空港 (別の回で答える)"],
        note="",
        description=f"""家が建て込んだ街に囲まれた、建物の無い広い空白を、九州北部から札幌まで同じ測り方で111か所比べました。測れた範囲でいちばん広かったのは静岡市の日本平のある有度丘陵で、16.6平方キロでした。2番目の横浜市と鎌倉市の円海山は16.2平方キロ以上で、測った範囲の外へも続くため、順位は入れ替わることがあります。まわりに建物の多い所が半分以上ある空白だけを選び、海ぞいの工場や埋立地は除いています。沖縄は調べていません。

有度丘陵の全域は、1933年に都市計画の風致地区になりました。いちばん厳しい第1種の区域では、建物は高さ8mまで、敷地の20%までとされています。坂の多い土地であることも、家が少ない理由と考えられます。

出典・素材
{S_HOLE}
風致地区　静岡市「日本平公園」計画書 https://www.city.shizuoka.lg.jp/documents/59763/honpen2.pdf
標高　{S_GSI}
{S_PREF}""",
    ),
    "itami-green": dict(
        title="大阪の伊丹空港のとなりには、なぜ大きな緑地がある？",
        sub="大阪国際空港 ｜ 空港のまわりの緑地",
        head="なぜ緑地がある？",
        lines=[
            ("大阪の伊丹空港のとなりには、なぜ、大きな緑地が、あるのでしょうか？", "伊丹空港のとなり|なぜ大きな緑地？", "画：模式図"),
            ("騒音で家が移ったあとの空き地を、まとめて、緑地にしたからです。", "家が移った空き地を|緑地にした", "大阪府「大阪国際空港周辺緑地」 ／ 画：模式図"),
            ("1964年に、ジェット機が来て、騒音が問題になりました。", "1964年から|ジェット機が飛ぶ", "大阪府「大阪国際空港周辺緑地」 ／ 画：模式図"),
            ("緑地の広さは50ヘクタールほど、サッカー場なら70面です。", "緑地は約50ha|サッカー場 約70面", "大阪府「大阪国際空港周辺緑地」（1面を0.7haとした）"),
            ("建物の無い広さは、工場や川をのぞく平らな街で、いちばんです。", "平らな街の空白で|いちばん広い", f"{C_HOLE} ／ 画：模式図"),
            ("では、丘もふくめると、もっと広い空白は、どこにあるでしょうか？", "丘もふくめると|もっと広いのはどこ", "画：模式図"),
        ],
        basis=["trivia 伊丹空港", "trivia 伊丹空港 (騒音、移転補償、緑地)", "trivia 伊丹空港 昭和39年のジェット機就航", "trivia 伊丹空港 約 50 ha。サッカー場は 105 x 68 m = 0.714 ha で割った", "平地の空白 (川を除く) 伊丹空港 5.4 km2。製鉄所 7.8 km2 と河川敷は除く", "全体の上位 日本平 16.6 km2 (別の回で答える)"],
        note="",
        description=f"""大阪国際空港（伊丹空港）では、1964年（昭和39年）にジェット機が就航し、1970年に2本目の長い滑走路ができて、騒音が深刻な問題になりました。家が移ったあとの空き地が点々と残り、それをまとめて約50ヘクタールの緑地にしました。人が使える緑地と、騒音をやわらげるための緑地があります。

空港の面積は約3.1平方キロですが、空港と緑地、川などを合わせた建物の無い範囲は5.4平方キロ以上ありました。九州北部から札幌まで、建て込んだ街に囲まれた空白を同じ測り方で比べると、川、丘、工場を除いた平らな土地ではいちばん広い空白です。

出典・素材
緑地　大阪府 https://www.pref.osaka.lg.jp/o020060/kutai/kuusen/riyoryokuchi.html
空港の面積　豊中市「大阪国際空港の概要」
{S_HOLE}
{S_PREF}""",
    ),
    "yokota-zero": dict(
        title="東京の横田基地は、なぜ国勢調査で人口0人になる？",
        sub="東京の横田基地 ｜ 国勢調査の決まり",
        head="なぜ0人になる？",
        lines=[
            ("東京の横田基地は、なぜ、国勢調査で、人口0人になる？", "東京の横田基地|なぜ人口0人？", "国勢調査（2020年）の250mメッシュ"),
            ("外国の軍隊の人と、その家族を、数えない決まりだからです。", "外国の軍隊と家族は|数えない決まり", "総務省統計局「国勢調査の概要」"),
            ("この決まりは、1947年の国勢調査から、続いています。", "1947年の調査から|続く決まり", "総務省統計局の国勢調査の解説"),
            ("基地は、およそ7平方キロ。5つの市と1つの町にまたがります。", "基地は約7km²|5つの市と1つの町", f"東京都「東京の米軍基地」 ／ {C_HOLE}"),
            ("基地のまわり1キロには、およそ12万人が、暮らしています。", "まわり1kmには|約12万人", "国勢調査（2020年）の250mメッシュから計算"),
            ("では、外国の大使館の家族は、国勢調査で、数えるでしょうか？", "外国の大使館の家族|数えるでしょうか？", "画：模式図"),
        ],
        basis=["国勢調査で基地の人口が 0 になる", "trivia 国勢調査で基地が 0 人になる", "trivia 昭和22年 (1947) 以降の調査から", "trivia 横田基地 7,139,452 m2、5 市 1 町", "国勢調査で基地の人口が 0 になる 12.4 万人", "trivia 外交使節団も除く。答えは概要欄"],
        note="",
        description=f"""国勢調査は、日本に住む外国の人も数えます。ただし、外国の軍隊の軍人と軍属、その家族、外国の外交使節団や領事機関の人とその家族は、調査から除く決まりです。そのため、横田基地の中には家族の住宅がありますが、250mのます目で見ると人口0の範囲になります。最後の問いの答えも「数えない」です。

基地の面積は約7.14平方キロで、立川市、昭島市、福生市、武蔵村山市、羽村市、瑞穂町にまたがります。基地のまわり1kmに住む人は約12.4万人でした（2020年）。地図の形は、建物から50m以上離れた範囲で、基地の境の線ではありません。

出典・素材
国勢調査の決まり　総務省統計局 https://www.stat.go.jp/data/kokusei/2025/gaiyou.html https://www.stat.go.jp/data/kokusei/2000/guide/3-01.html
基地の面積　東京都「東京の米軍基地 2022」 https://www.toshiseibi.metro.tokyo.lg.jp/bunyabetsu/kichitaisaku/pdf/tokyo2022/03.pdf
{S_HOLE}
{S_PREF}""",
    ),
}


@lru_cache(None)
def hole(name):
    """建物の無い範囲の、外側の輪。"""
    return np.array(max(json.loads((HERE / "out/data/urban-voids-holes.json").read_text())[name], key=len))


@lru_cache(None)
def dots(name, west, south, east, north, n=2600):
    """範囲の中で、空白の外側に散らした家の印 (画の約束。実際の家の位置ではない)。"""
    rng = np.random.default_rng(7)
    p = rng.uniform((west, south), (east, north), (n, 2))
    h = hole(name).astype(np.float32)
    return np.array([q for q in p if cv2.pointPolygonTest(h.reshape(-1, 1, 2), (float(q[0]), float(q[1])), True) < -0.0005])


def houses(a, cam, name, *b, n=2600, color=GREY, q=1.0):
    for p in xy(cam, dots(name, *b, n=n)):
        if 0 < p[0] < 1080 and 0 < p[1] < 1080:
            s = 7 * q
            cv2.rectangle(a, (int(p[0] - s), int(p[1] - s)), (int(p[0] + s), int(p[1] + s)), rgb(color), -1)


def nihondaira(j, u):
    cam0 = fit(138.405, 34.935, 138.52, 35.022, (40, 160, 940, 960))
    if j == 0:
        cam = drift(cam0, u, 0.06)
        a = ground("nihondaira", cam)
        p = xy(cam, hole("nihondaira"))
        poly(a, p, GREEN, 0.55)
        line(a, p, WHITE, 12, max(seg(u, 0, 0.4), 0.02))
        put(a, 490, 110, "静岡市の日本平", 120, WHITE)
        ask(a, 490, 570, 360, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        a = blank()
        mountain(a, 490, 900, 860, 420, GREEN)
        box(a, 0, 900, 1080, 1080, LAND)
        for i in range(5):
            tree(a, 290 + 100 * i, 890 - (60 if i in (1, 3) else 110 if i == 2 else 0), 0.95 + 0.03 * math.sin(u * 16 + i), "#3c6d50")
        q = seg(u, 0.1, 0.4)
        t = np.linspace(math.pi, 2 * math.pi, 70)
        line(a, np.stack([490 + 450 * np.cos(t), 900 + 560 * np.sin(t)], 1), MINT, 18, q)
        for i in range(2):  # 街の家は輪の外
            house(a, 60 + 880 * i, 1040, 0.9, HIGH, CORAL)
        put(a, 490, 120, "1933年", 170, WHITE)
        put(a, 490, 270, "景色を守る地区", 108, MINT, seg(u, 0.25, 0.4))
        note(a, x=300)
        return a
    if j == 2:
        cam = drift(fit(138.405, 34.93, 138.52, 35.022, (120, 330, 860, 1010)), u, 0.05)
        a = blank()
        houses(a, cam, "nihondaira", 138.37, 34.90, 138.56, 35.05, n=3200, color="#5d5b62")
        p = xy(cam, hole("nihondaira"))
        poly(a, p, GREEN, max(seg(u, 0, 0.3), 0.02))
        line(a, p, WHITE, 9, max(seg(u, 0.05, 0.4), 0.02))
        box(a, 0, 0, 1080, 300, BG)
        number(a, u, 16.6, "km²", 150, 230, MINT, ".1f", unit_size=120)
        put(a, 490, 660, "最大級", 170, WHITE, seg(u, 0.4, 0.52))
        note(a, "家の印は模式図", y=1035)
        return a
    if j == 3:
        a = blank()
        x = np.linspace(0, 1080, 200)
        y = 880 - 440 * np.exp(-(((x - 500) / 210) ** 2)) - 18 * np.sin(x / 37) * np.exp(-(((x - 500) / 260) ** 2))
        poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), GREEN)
        for i in range(3):
            house(a, 70 + 72 * i, 884, 0.5, HIGH, CORAL)
            house(a, 860 + 72 * i, 884, 0.5, HIGH, CORAL)
        for i in range(5):
            tree(a, 370 + 65 * i, float(np.interp(370 + 65 * i, x, y)) + 8, 0.75, "#3c6d50")
        q = seg(u, 0.05, 0.4)
        arrow(a, (760, 880), (760, 880 - 430 * max(q, 0.06)), WHITE, 22)
        line(a, [(520, 442), (800, 442)], WHITE, 7, q, DASH)
        put(a, 490, 170, "約300m", 230, MINT, seg(u, 0.25, 0.42))
        car(a, 200 + 90 * math.sin(u * 5), 985, 0.8, ICE)
        note(a, "模式図。高さを強調")
        return a
    if j == 4:
        a = blank()
        box(a, 0, 900, 1080, 1080, GREEN)
        s = 68  # 1 m が 68 画素
        y8 = 900 - 8 * s
        house(a, 330, 900, 3.0, HIGH, BROWN)
        q = seg(u, 0.15, 0.45)
        h = 200 + 520 * (u if u < 0.5 else 0.5) * 2
        g = seg(u, 0.5, 0.62)
        building(a, 720, 900, 200, min(h, 720) * (1 - g) + 8 * s * g, mix(CORAL, GREY, g), WHITE)
        line(a, [(40, y8), (940, y8)], MINT, 16, max(q, 0.02))
        put(a, 60, y8 - 95, "8m", 190, MINT, q, "l")
        tree(a, 540, 905, 1.6 + 0.04 * math.sin(u * 18))
        put(a, 490, 990, "日本平の丘の一部", 92, WHITE)
        return a
    a = blank()
    quiz(a, u, ("空港", "公園", "田んぼ"), y0=330, step=235, size=140, head="平らな街の空白")
    note(a, "工場と川をのぞく")
    return a


def itami_green(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 720, 1080, 1080, GREEN)
        box(a, 0, 870, 1080, 960, GREY)
        for i in range(7):
            box(a, (i * 170 - 300 * u) % 1190 - 90, 908, (i * 170 - 300 * u) % 1190, 922, WHITE)
        for i in range(6):
            tree(a, 70 + 185 * i, 800, 1.5 + 0.04 * math.sin(u * 16 + i), "#3c6d50")
        plane(a, 170 + 480 * u, 470 - 90 * u, 2.2, 14)
        put(a, 490, 110, "伊丹空港", 150, WHITE)
        ask(a, 850, 560, 300, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        for r_ in range(2):
            for i in range(4):
                x, y = 145 + 235 * i, 690 + 260 * r_
                q = seg(u, 0.1 + 0.05 * (i + 4 * r_), 0.22 + 0.05 * (i + 4 * r_))
                if q < 1:
                    house(a, x, y, 1.25 * (1 - q) + 0.01, HIGH, CORAL)
                g = seg(u, 0.22 + 0.05 * (i + 4 * r_), 0.4 + 0.05 * (i + 4 * r_))
                if g > 0:
                    tree(a, x, y, (1.35 + 0.04 * math.sin(u * 18 + i)) * g)
        plane(a, 940 - 900 * u, 330, 1.7, 0)
        put(a, 490, 130, "空き地が緑地に", 126, WHITE)
        note(a)
        return a
    if j == 2:
        a = blank()
        x = 330 + 160 * u
        for i in range(5):  # 音の輪
            f = (u * 2 + i / 5) % 1
            ring(a, x - 70, 470, 90 + 520 * f, mix(CORAL, BG, f), 14)
        plane(a, x, 470, 3.2, 8)
        box(a, 0, 930, 1080, 1080, LAND)
        for i in range(5):
            house(a, 100 + 200 * i + 3 * math.sin(u * 50 + i), 930, 1.05, HIGH, BROWN)
        put(a, 490, 120, "1964年", 180, WHITE)
        put(a, 700, 720, "騒音", 140, CORAL, seg(u, 0.35, 0.5))
        return a
    if j == 3:
        a = blank()
        n = round(70 * seg(u, 0.05, 0.5))
        for i in range(70):
            x, y = 74 + 92 * (i % 10), 385 + 88 * (i // 10)
            box(a, x - 40, y - 34, x + 40, y + 34, GREEN if i < n else LAND)
            if i < n:
                line(a, [(x, y - 34), (x, y + 34)], WHITE, 4, halo=False)
                ring(a, x, y, 13, WHITE, 4)
        put(a, 490, 150, "約50ha", 220, MINT)
        k = int(u * 40) % 70
        if u > 0.5:
            dot(a, 74 + 92 * (k % 10), 385 + 88 * (k // 10), 13, CORAL)
        note(a, "1つがサッカー場1面", y=1035)
        return a
    if j == 4:
        cam = drift(fit(135.405, 34.752, 135.475, 34.81, (60, 320, 920, 1010)), u, 0.05)
        a = blank()
        houses(a, cam, "itami", 135.37, 34.73, 135.51, 34.835, n=3000, color="#5d5b62")
        p = xy(cam, hole("itami"))
        poly(a, p, MINT, 0.65 * max(seg(u, 0, 0.3), 0.02))
        line(a, p, WHITE, 9, max(seg(u, 0.05, 0.4), 0.02))
        box(a, 0, 0, 1080, 300, BG)
        number(a, u, 5.4, "km²", 150, 230, MINT, ".1f", unit_size=120)
        f = (u * 1.3) % 1
        plane(a, 330 + 320 * f, 800 - 260 * f, 1.0, 40)
        note(a, "5.4km²以上。家の印は模式図", y=1035)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    for i, p in enumerate(((141.35, 43.0), (140.9, 38.25), (139.6, 35.4), (138.45, 34.97), (135.5, 34.75), (132.45, 34.4), (130.45, 33.6))):
        c = xy(cam, p)
        on = int(u * 14) % 7 == i
        ring(a, *c, 30 + 12 * on, MINT if on else WHITE, 9)
    ask(a, 290, 330, 420, WHITE, 1, u)
    return a


def yokota_zero(j, u):
    if j == 0:
        a = blank()
        q = seg(u, 0, 0.3)
        box(a, 60, 640, 920, 1000, LAND)
        box(a, 130, 800, 850, 880, GREY)
        for i in range(6):
            box(a, 160 + 115 * i, 832, 220 + 115 * i, 848, WHITE)
        plane(a, 200 + 470 * u, 770, 1.7, 0)
        line(a, [(60, 640), (920, 640)], GREY, 12, halo=False)
        for i in range(12):
            line(a, [(80 + 75 * i, 640), (80 + 75 * i, 590)], GREY, 9, halo=False)
        put(a, 350, 300, "0人", 330, CORAL, 1)
        ask(a, 830, 320, 300, WHITE, q, u)
        put(a, 490, 945, "横田基地", 110, WHITE)
        return a
    if j == 1:
        a = blank()
        poly(a, [(90, 60), (890, 60), (890, 1020), (90, 1020)], HIGH)
        put(a, 490, 165, "国勢調査", 130, WHITE)
        for y, w, ok, t in ((400, "日本人", 1, 0.05), (580, "外国人", 1, 0.2), (800, "外国の軍隊", 0, 0.38)):
            q = seg(u, t, t + 0.12)
            put(a, 140, y, w, 104 if ok else 100, WHITE, q, "l")
            if ok:
                ring(a, 790, y, 52 * q + 0.1, "#2f8f78", 20)
            else:
                cross(a, 790, y, 50 + 5 * math.sin(u * 24), CORAL, seg(u, 0.48, 0.58), 24)
                put(a, 140, y + 115, "とその家族", 84, WHITE, q, "l")
        return a
    if j == 2:
        a = blank()
        y = 640
        q = seg(u, 0.05, 0.6)
        put(a, 490, 210, "1947年", 240, MINT)
        put(a, 490, 450, "からの決まり", 108, WHITE, seg(u, 0.1, 0.25))
        line(a, [(80, y), (930, y)], GREY, 12, halo=False)
        for i in range(17):  # 5 年ごとの調査の紙
            x = 95 + 51 * i
            if q * 17 > i:
                box(a, x - 18, y + 50 - 8 * math.sin(u * 14 + i), x + 18, y + 104 - 8 * math.sin(u * 14 + i), HIGH)
                dot(a, x, y, 12, MINT)
        put(a, 95, 850, "1947", 92, MINT)
        put(a, 911, 850, "2025", 92, WHITE, seg(u, 0.5, 0.6))
        note(a, "調査は、ほぼ5年に1度")
        return a
    if j in (3, 4):
        cam = drift(fit(139.305, 35.705, 139.40, 35.785, (40, 180, 940, 1000)), u, 0.05)
        a = land(cam)
        for i, n in enumerate(("立川市", "昭島市", "福生市", "武蔵村山市", "羽村市", "瑞穂町")):
            city(a, cam, "東京都", n, (LAND, "#5d5b62")[i % 2], 1, GREY)
        if j == 4:
            houses(a, cam, "yokota", 139.30, 35.69, 139.41, 35.80, n=1500, color=ICE, q=1.0)
        p = xy(cam, hole("yokota"))
        poly(a, p, CORAL, 0.9 if j == 4 else max(seg(u, 0, 0.3), 0.05))
        line(a, p, WHITE, 8, 1 if j == 4 else max(seg(u, 0, 0.35), 0.02), halo=False)
        if j == 3:
            for i, (n, x, y) in enumerate((("羽村市", 150, 480), ("瑞穂町", 330, 260), ("武蔵村山市", 700, 420), ("福生市", 180, 760), ("立川市", 830, 700), ("昭島市", 560, 940))):
                put(a, x, y, n, 84, WHITE, seg(u, 0.3 + 0.05 * i, 0.38 + 0.05 * i))
            put(a, 490, 100, "約7km²", 170, CORAL, 1)
        else:
            m = xy(cam, (139.351, 35.746))
            ring(a, *m, 330 + 60 * seg(u, 0, 0.4) + 6 * math.sin(u * 20), MINT, 10)
            put(a, 490, 110, "約12万人", 190, MINT, seg(u, 0.15, 0.35))
            put(a, m[0], m[1], "0人", 130, WHITE)
            note(a, "家の印は模式図", y=1035)
        return a
    a = blank()
    box(a, 0, 930, 1080, 1080, LAND)
    building(a, 400, 930, 480, 420, HIGH, "#5d5b62")
    line(a, [(400, 510), (400, 230)], GREY, 14, halo=False)
    x = np.linspace(0, 240, 40)
    w = 16 * np.sin(x / 38 - u * 26) * x / 240
    poly(a, np.vstack([np.stack([400 + x, 240 + w], 1), np.stack([400 + x, 390 + w], 1)[::-1]]), CORAL)
    for i in range(3):
        person(a, 720 + 90 * i, 1010 - 7 * abs(math.sin(u * 14 + i)), 1.3 - 0.3 * (i == 1), (ICE, WHITE, MINT)[i])
    put(a, 400, 850, "大使館", 116, WHITE)
    ask(a, 800, 480, 360, WHITE, 1, u)
    put(a, 490, 110, "数える？ 数えない？", 96, WHITE)
    return a
