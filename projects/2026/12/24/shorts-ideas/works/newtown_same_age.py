"""ニュータウンの年齢と広さ。根拠は projects/_ideas/newtown-same-age/research/findings.md。"""

from kit import *

relief("tama", 139.1, 35.45, 139.75, 35.9, high=900)

C_DAN = "国土交通省「全国の住宅団地リスト」と国勢調査から計算"
C_NT = "国土交通省「全国のニュータウンリスト」"
S_DAN = "団地　国土交通省「全国の住宅団地リスト」https://www.mlit.go.jp/jutakukentiku/house/jutakukentiku_house_mn5_000016.html\n年齢　令和7年国勢調査など 小地域集計（総務省統計局、e-Stat）を加工"
S_NT = "ニュータウン　国土交通省「全国のニュータウンリスト」https://www.mlit.go.jp/totikensangyo/totikensangyo_tk2_000065.html"

WORKS = {
    "aging-together": dict(
        title="ニュータウンは、なぜ街ごといっせいに年をとる？",
        sub="全国の団地 ｜ 国勢調査で測る",
        head="なぜいっせいに？",
        lines=[
            ("ニュータウンは、なぜ、街ごと、いっせいに年をとるのでしょうか？", "ニュータウンは|なぜ一斉に年をとる", f"{C_DAN} ／ {C_GSI}"),
            ("同じころに、同じくらいの年の人たちが、引っ越して来るからです。", "同じころに|同じ年ごろが入居", "福津市の計画など ／ 模式図"),
            ("7割の団地で、目立つのは、入居の時20歳から40歳ごろの人です。", "7割の団地では|入居時20〜40歳ごろ", C_DAN + "（1,049団地）"),
            ("65歳以上がいちばん速く増えるのは、街ができて30年をすぎたころです。", "30年をすぎると|高齢化が速い", C_DAN + "（貸家5%以下の団地）"),
            ("けれども、残りの3割の団地は、この形に、あてはまりません。", "でも3割の団地は|あてはまらない", C_DAN + "（1,049団地）"),
            ("同じころにできたのに、若いままの街には、何が多いのでしょうか？", "若いままの街に|多い物は何？", "模式図"),
        ],
        basis=["前提 / 福津市の記述", "福津市「住民の年齢層が近い」", "計算 1049団地の69%で入居時22〜42歳", "計算 急に上がる時期 30年目から9.0ポイント", "計算 例外は31%", "(次の作品 young-newtown で答える)"],
        note="22〜42歳を「20代から40歳ごろ」と丸めて言っている",
        description=f"""国の住宅団地のリストと国勢調査から、入居が始まって5年から55年の1,049の団地を調べました。全国と比べて目立って多い年代をさかのぼると、69%の団地で、入居が始まった時に22歳から42歳だった人たちでした。残りの31%は、この形にあてはまりません。

高齢化の速さは、民間の貸家が5%以下の団地で、5年ごとの65歳以上の割合の増え方の中央値を比べたものです。30年目から35年目の5年で9.0ポイント増え、いちばん大きくなりました。時代の違う団地を並べた値です。

出典・素材
{S_DAN}
最初の地図　東京都の団地のうち、4回の国勢調査の値がそろう48か所から、画面に入るもの。65歳以上の割合は2010年から2025年。町と丁目の形は総務省統計局「令和2年国勢調査」境界データ（e-Stat）を加工
標高　{S_GSI}
年齢が近いこと　福津市 https://www.city.fukutsu.lg.jp/material/files/group/18/2-senryaku_zinkou.pdf""",
    ),
    "young-newtown": dict(
        title="同じころにできたニュータウンなのに、なぜ若いままの街がある？",
        sub="全国の団地 ｜ 65歳以上の割合",
        head="なぜ若いまま？",
        lines=[
            ("同じころにできたニュータウンなのに、なぜ、若いままの街があるのでしょう？", "同じころの街でも|なぜ若いまま？", "模式図"),
            ("貸す家が多い街では、住む人が、入れかわるからかもしれません。", "貸す家が多いと|人が入れかわる", "相関からの推測 ／ 模式図"),
            ("貸す家が多い団地では、65歳以上は、100人のうち27人。", "貸す家が多い団地|65歳以上27人", C_DAN + "（1960〜84年入居の216団地の中央値）"),
            ("貸す家が少ない団地では、同じ100人のうち、45人になります。", "貸す家が少ない団地|65歳以上45人", C_DAN + "（1960〜84年入居の256団地の中央値）"),
            ("建て替えたひばりが丘団地では、65歳以上が40から27％に。", "ひばりが丘団地は|建て替え後に若返り", "国勢調査から計算（2010年と2025年） ／ UR"),
            ("あなたの街で、いちばん多いのは、何歳くらいの人でしょうか？", "あなたの街は|何歳が多い？", "模式図"),
        ],
        basis=["計算 同じ市の団地でない地区との比較", "弱い所 因果は示せない (推測として言う)", "計算 20%より多い216団地は26.6%", "計算 5%以下の256団地は44.6%", "計算 建て替え ひばりが丘 40.0から27.3%", "(問いだけ)"],
        note="貸家の割合と若さは相関。原因とは言い切っていない",
        description=f"""1960年から1984年に入居が始まった団地を、民間の貸家の割合で分けました。貸家が20%より多い216の団地では、65歳以上の割合の中央値は26.6%、5%以下の256の団地では44.6%です（2025年）。

貸家が多いことと、65歳以上が少ないことは、いっしょに見られる特徴です。貸家が原因だと確かめたわけではなく、若い街だから貸家が建った、という逆の向きもありえます。ひばりが丘団地は1959年に入居が始まり、1999年に建て替えが始まりました。空いた敷地には民間の住宅も建ち、65歳以上の割合は2010年の40.0%から2025年は27.3%になりました。

出典・素材
{S_DAN}
ひばりが丘団地　UR都市機構 https://www.ur-net.go.jp/chintai_portal/rebuild/hibarigaoka/index.html""",
    ),
    "all-newtowns": dict(
        title="もしも日本のニュータウンを全部集めたら、どの府県と同じ広さ？",
        sub="全国のニュータウン ｜ 2,022か所",
        head="どの府県と同じ？",
        lines=[
            ("もしも、日本のニュータウンを全部集めたら、どの府県と同じ広さでしょうか？", "ニュータウン全部|どの府県と同じ？", C_PREF),
            ("大阪府と、ほとんど同じ広さです。18万9千ヘクタールあります。", "大阪府と|ほとんど同じ", C_NT + " ／ 県の形：国勢調査の境界データ"),
            ("全国に2022か所。どれも、昭和30年度から後の街です。", "全国に2022か所|昭和30年度から後", C_NT),
            ("いちばん増えたのは、昭和45年からの5年間。530か所です。", "昭和45年から5年で|530か所", C_NT),
            ("大阪府の千里ニュータウンには、2025年に、10万人が住んでいます。", "千里ニュータウン|10万人の街", "令和7年国勢調査から計算 ／ " + "県の形：国勢調査の境界データ"),
            ("あなたの近くのニュータウンは、昭和と平成、どちらの生まれでしょう？", "近くの街は|昭和？平成？", "模式図"),
        ],
        basis=["前提", "国土交通省 18.9万haと大阪府19.0万ha", "国土交通省 2022地区、昭和30年度以降に着手", "国土交通省 昭和45〜49年度の530地区", "計算 千里 102,059人", "(問いだけ)"],
        note="",
        description=f"""国土交通省のリストに載る全国のニュータウンは2,022地区、合わせて約18.9万haです。大阪府の面積は約19.0万haなので、ほとんど同じ広さになります。

このリストの「ニュータウン」は、昭和30年度以降に始まった、1000戸か3000人以上、16ha以上の計画の街です。そこから外れる小さな住宅地は入っていません。530地区は、昭和45年度から49年度に事業が始まった数です。千里ニュータウンの人口は、2025年の国勢調査を町ごとに足した102,059人です。

出典・素材
{S_NT}
人口　令和7年国勢調査 小地域集計（総務省統計局、e-Stat）を加工
{S_PREF}""",
    ),
}
OLD = "#c9c7d2"


def townrow(a, y, u, s=1.0, n=5, x0=110, step=190, roof=CORAL, hair=0.0):
    """家と、その前に立つ人。hair が 1 に近いほど髪が白い。"""
    for i in range(n):
        x = x0 + step * i
        house(a, x, y, s, HIGH, roof)
        px = x + 70 * s
        b = 4 * math.sin(u * 16 + i)
        person(a, px, y + 95 * s + b, 0.85 * s, MINT)
        dot(a, px, y + 95 * s + b - 0.85 * 124 * s, 0.85 * 25 * s, mix(BROWN, WHITE, hair), 0)


@lru_cache(1)
def opening():
    """最初の場面の地図。openings_data.py が作る。"""
    return json.loads((HERE / "out/data/opening-danchi.json").read_text())


def aging_together(j, u):
    if j == 0:
        cam = drift(fit(139.33, 35.60, 139.56, 35.745, (10, 330, 970, 960)), u, 0.05)
        a = ground("tama", cam)
        f = min(3 * seg(u, 0.08, 0.75), 2.999)
        for d in opening()["danchi"]:
            k = int(f)
            v = d["rate"][k] + (d["rate"][k + 1] - d["rate"][k]) * (f - k)
            c = mix(MINT, CORAL, min(max((v - 20) / 20, 0), 1))
            rings_on(a, cam, [np.array(g) for g in d["shape"]], c, 0.6)
            dot(a, *xy(cam, np.vstack([np.array(g) for g in d["shape"]]).mean(0)), 34, c)
        put(a, 60, 110, "東京の団地", 120, WHITE, 1, "l")
        put(a, 60, 260, f"{2010 + 5 * f:.0f}年", 150, WHITE, 1, "l")
        put(a, 60, 975, "赤いほど65歳以上が多い", 66, WHITE, 1, "l")
        return a
    if j == 1:
        a = blank()
        box(a, 0, 610, 1080, 1080, mix(BG, GREEN, 0.5))
        for i in range(5):
            q = seg(u, 0.05 + 0.07 * i, 0.12 + 0.07 * i)
            house(a, 110 + 190 * i, 620, 1.1, HIGH if q > 0.5 else LAND, CORAL if q > 0.5 else GREY)
        for i in range(4):
            x = -170 + 330 * i + 330 * u
            y = 860 + 5 * math.sin(u * 40 + i)
            box(a, x - 120, y - 130, x + 40, y - 20, HIGH)
            box(a, x + 40, y - 95, x + 105, y - 20, MINT)
            for d in (-75, 65):
                dot(a, x + d, y - 14, 24, WHITE, 6)
        for i in range(8):
            person(a, 90 + 118 * i, 1040 + 5 * math.sin(u * 18 + i), 0.95, MINT if i % 2 else ICE)
        put(a, 490, 170, "みんな30歳前後", 124, WHITE)
        put(a, 490, 340, "同じころに引っ越し", 92, WHITE, seg(u, 0.2, 0.32))
        return a
    if j in (2, 4):
        a = blank()
        n = 69 if j == 2 else 31
        number(a, u, n, "%", y=140, size=215, color=MINT if j == 2 else CORAL, x=215, start=0.02, end=0.45)
        put(a, 930, 120, "入居の時に" if j == 2 else "あてはまらない", 70, WHITE, 1, "r")
        put(a, 930, 220, "20〜40歳ごろ" if j == 2 else "団地もある", 68, WHITE, 1, "r")
        q = seg(u, 0.05, 0.5)
        k = int(u * 26) % 100
        for i in range(100):
            x, y = 80 + 90 * (i % 10), 375 + 70 * (i // 10)
            on = i < 69 * q if j == 2 else i < 69
            c = (MINT if on else LAND) if j == 2 else (CORAL if not on and (i - 69) < 31 * q else mix(LAND, MINT, 0.25))
            box(a, x - 22, y - 10, x + 22, y + 22, c)
            poly(a, [(x - 32, y - 10), (x + 32, y - 10), (x, y - 34)], c)
            if i == k:
                box(a, x - 7, y, x + 7, y + 22, WHITE)
        note(a, "家1つが団地の1%", 60, 1040)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 105, "5年で増えた割合", 100, WHITE, 1, "l")
        rows = [("20", 5.0), ("25", 7.5), ("30", 9.0), ("35", 7.4), ("40", 4.4), ("45", 1.1)]
        vbars(a, u, [(f"{n}年", v, f"{v:.0f}" if n == "x" else f"{v}", CORAL if n == "30" else GREY) for n, v in rows], base=870, top=390, size=72, word=60, width=104, end=0.5)
        if u > 0.5:
            pulse(a, (415, 390 - 50), u, CORAL, 78)
            put(a, 415, 215, "いちばん速い", 92, CORAL, seg(u, 0.5, 0.6))
        note(a, "街ができてからの年と、増えたポイント", 60, 1020)
        return a
    a = blank()
    line(a, [(490, 230), (490, 1050)], GREY, 8, halo=False)
    for k, (x, h, t) in enumerate(((250, 1.0, "年をとる街"), (730, 0.0, "若いままの街"))):
        put(a, x, 290, t, 76, WHITE)
        for i in range(4):
            y = 540 + 270 * (i // 2)
            house(a, x - 110 + 215 * (i % 2), y, 1.05, HIGH, CORAL if k == 0 else "#2f8f78")
            b = 5 * math.sin(u * 16 + i)
            person(a, x - 110 + 215 * (i % 2), y + 125 + b, 0.95, MINT)
            dot(a, x - 110 + 215 * (i % 2), y + 125 + b - 117, 24, mix(BROWN, WHITE, h), 0)
    put(a, 490, 120, "ちがいは何？", 150, WHITE)
    ring(a, 730, 665, 225 + 8 * math.sin(u * 20), MINT, 9)
    return a


def hundred(a, u, n, color, q, base=0):
    """100 人のうち n 人。base 人までは MINT で、比べる相手の数を示す。"""
    k = int(u * 26) % 100
    for i in range(100):
        x, y = 48 + 47 * (i % 20), 545 + 122 * (i // 20)
        person(a, x, y + (-10 if i == k else 0), 0.68, (MINT if i < base else color) if i < n * q else LAND)


def young_newtown(j, u):
    if j == 0:
        a = blank()
        put(a, 60, 115, "生まれた年は同じ", 104, WHITE, 1, "l")
        townrow(a, 420, u, 1.15, 4, 130, 220, CORAL, seg(u, 0.05, 0.5))
        townrow(a, 800, u, 1.15, 4, 130, 220, "#2f8f78", 0)
        put(a, 60, 985, "若いまま", 130, MINT, seg(u, 0.3, 0.42), "l")
        ask(a, 760, 985, 160, WHITE, seg(u, 0.4, 0.5), u)
        return a
    if j == 1:
        a = blank()
        building(a, 490, 830, 460, 560, GREY, HIGH)
        box(a, 430, 710, 550, 830, BG)
        box(a, 0, 828, 1080, 850, LAND)
        for i in range(4):
            f = (u * 1.3 + i / 4) % 1
            person(a, -40 + 500 * f, 990 - 130 * f, 1.35, MINT)
            person(a, 530 + 500 * f, 860 + 130 * f, 1.35, ICE)
        put(a, 490, 130, "住む人が入れかわる", 100, WHITE)
        put(a, 120, 640, "来る", 100, MINT)
        put(a, 860, 640, "出る", 100, ICE)
        note(a)
        return a
    if j in (2, 3):
        a = blank()
        n = 27 if j == 2 else 45
        put(a, 60, 95, "貸す家が多い" if j == 2 else "貸す家が少ない", 92, WHITE, 1, "l")
        number(a, u, n, "人", y=255, size=230, color=MINT if j == 2 else CORAL, x=230, start=0.05, end=0.45)
        put(a, 930, 290, "65歳以上", 100, WHITE, 1, "r")
        hundred(a, u, n, MINT if j == 2 else CORAL, seg(u, 0.05, 0.45), 27 if j == 3 else 0)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.48)
        box(a, 0, 990, 1080, 1080, LAND)
        for i in range(3):
            if q < 0.6:
                building(a, 200 + 290 * i, 990, 240, 220 * (1 - seg(q, 0.1, 0.6)) + 10, GREY, HIGH)
        for i in range(3):
            if q > 0.45:
                building(a, 200 + 290 * i, 990, 170, (430, 560, 480)[i] * seg(q, 0.45, 1) + 5, "#2f8f78", HIGH if int(u * 10 + i) % 3 else MINT)
        put(a, 60, 145, f"{40 - 13 * q:.0f}%", 250, MINT if q > 0.5 else CORAL, 1, "l")
        put(a, 60, 330, "65歳以上", 92, WHITE, 1, "l")
        put(a, 930, 330, "2025年" if q > 0.5 else "2010年", 92, WHITE, 1, "r")
        return a
    a = blank()
    put(a, 60, 125, "何歳が多い？", 140, WHITE, 1, "l")
    names = ("80", "60", "40", "20", "0")
    for i, t in enumerate(names):
        y = 330 + 150 * i
        w = 330 * (0.62 + 0.36 * math.sin(i * 2.1 + u * 8))
        c = MINT if int(u * 10) % 5 == i else HIGH
        box(a, 260, y - 52, 260 + 1.9 * w, y + 52, c)
        put(a, 215, y, t + "代" if t != "0" else "子ども", 72 if t != "0" else 60, WHITE, 1, "r")
    note(a, x=930, y=1025, anchor="r")
    return a


def all_newtowns(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        pts = [(141.4, 43.1), (140.9, 38.3), (140.1, 35.8), (139.5, 35.5), (138.4, 34.95), (137.1, 35.2), (136.65, 36.55), (135.5, 34.8), (135.1, 34.75), (133.9, 34.7), (132.5, 34.4), (130.5, 33.6), (130.7, 32.8), (139.0, 37.8), (140.4, 37.4)]
        q = seg(u, 0.15, 0.6)
        g = np.array([235, 330])
        for i, p in enumerate(xy(cam, np.array(pts))):
            t = p + (g + [(i % 5) * 62 - 124, (i // 5) * 62 - 62] - p) * q
            house(a, t[0], t[1] + 20, 0.42)
        put(a, 60, 120, "全部集めたら", 116, WHITE, 1, "l")
        put(a, 930, 960, "どの府県？", 140, MINT, seg(u, 0.4, 0.52), "r")
        return a
    if j == 1:
        cam = drift(look("大阪府", area=(40, 90, 620, 1010)), u, 0.05)
        a = blank()
        rings_on(a, cam, shapes("prefs")["大阪府"], mix(LAND, MINT, 0.35), 1, EDGE, 4)
        m = np.zeros((1080, 1080), np.uint8)
        cv2.fillPoly(m, [np.round(xy(cam, shapes("prefs")["大阪府"][0])).astype(np.int32)], 1)
        q, k = seg(u, 0.02, 0.45), 0
        cells_ = [(x, y) for y in range(80, 1060, 62) for x in range(30, 940, 66) if m[min(y, 1079), min(x, 1079)]]
        for k, (x, y) in enumerate(cells_):
            if k < len(cells_) * q:
                house(a, x, y + 24, 0.36)
        put(a, 930, 150, "大阪府", 150, WHITE, 1, "r")
        put(a, 930, 640, "ニュータウン", 64, CORAL, 1, "r")
        put(a, 930, 730, f"{18.9 * q:.1f}万ha", 100, CORAL, 1, "r")
        put(a, 930, 860, "大阪府の広さ", 64, WHITE, 1, "r")
        put(a, 930, 950, "19.0万ha", 100, WHITE, 1, "r")
        return a
    if j == 2:
        a = blank()
        number(a, u, 2022, "か所", y=150, size=250, start=0.02, end=0.45, unit_size=110)
        q = seg(u, 0.02, 0.5)
        for i in range(202):
            x, y = 55 + 46 * (i % 20), 340 + 62 * (i // 20)
            c = CORAL if i < 202 * q else LAND
            box(a, x - 13, y - 5, x + 13, y + 14, HIGH if i < 202 * q else LAND)
            poly(a, [(x - 19, y - 5), (x + 19, y - 5), (x, y - 21)], c)
        k = int(u * 32) * 37 % 202
        ring(a, 55 + 46 * (k % 20), 338 + 62 * (k // 20), 31, WHITE, 5)
        note(a, "家1つが10か所", 60, 1030)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.48)
        box(a, 60, 230, 470, 640, HIGH)
        box(a, 60, 230, 470, 330, CORAL)
        put(a, 265, 280, "昭和", 84, WHITE)
        put(a, 265, 480, "45〜49", 104, WHITE)
        put(a, 930, 330, "5年で", 110, WHITE, 1, "r")
        put(a, 930, 500, f"{530 * q:.0f}", 230, MINT, 1, "r")
        put(a, 930, 640, "か所", 92, WHITE, 1, "r")
        for i in range(53):
            if i < 53 * q:
                house(a, 60 + 50 * (i % 18), 800 + 95 * (i // 18), 0.34)
        k = int(u * 30) % 53
        if q == 1:
            ring(a, 60 + 50 * (k % 18), 776 + 95 * (k // 18), 33, WHITE, 5)
        put(a, 490, 110, "いちばん多い時", 116, WHITE)
        note(a, "家1つが10か所", 60, 1040)
        return a
    if j == 4:
        cam = drift(fit(135.30, 34.55, 135.72, 34.98, (0, 0, 980, 1080)), u, 0.06)
        a = land(cam)
        rings_on(a, cam, shapes("prefs-fine")["大阪府"], mix(LAND, WHITE, 0.14), 1, EDGE, 3)
        for n in ("吹田市", "豊中市"):
            city(a, cam, "大阪府", n, mix(LAND, MINT, 0.6), 1, EDGE)
        x, y = xy(cam, (135.505, 34.81))
        q = seg(u, 0.05, 0.4)
        for i, (d, h) in enumerate(((-110, 170), (0, 250), (110, 200))):
            building(a, x + d, y + 60, 90, h * q + 5, GREY, HIGH if int(u * 11 + i) % 3 else MINT)
        put(a, 490, 110, "千里ニュータウン", 112, WHITE)
        put(a, 490, 860, f"約{10 * q:.0f}万人", 200, MINT)
        return a
    a = blank()
    quiz(a, u, ["昭和", "平成"], y0=430, step=320, size=190, head="その街の生まれは")
    return a
