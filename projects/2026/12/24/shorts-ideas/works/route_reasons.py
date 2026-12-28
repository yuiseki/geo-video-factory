"""「なぜ、その道すじになった？」の続き。根拠は projects/_ideas/route-reasons/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, frame_of
from why_shapes import rail, stations, top

C_NORI = "乗りものニュース（2014年）"
C_MYNAVI = "マイナビニュース（2012年）"
C_NAGASAKI = "長崎新聞（2022年）"
C_KANAGAWA = "神奈川県立公文書館の展示資料"
C_ASAHI = "朝日新聞（2021年）"
C_JSCE = "土木学会東北支部の発表資料（2024年）"

WORKS = {
    "nakayama": dict(
        title="上越新幹線は、なぜ山のトンネルの中で急カーブを曲がる？",
        sub="群馬県 ｜ 上越新幹線 中山トンネル",
        head="なぜトンネルで曲がる？",
        lines=[
            ("上越新幹線は、なぜ、山のトンネルの中で、急なカーブを曲がる？", "トンネルの中で|なぜ急カーブ？", C_MAP),
            ("掘っている途中で、大量の水が噴き出し、まっすぐ進めなくなったからです。", "工事中に大量の水|まっすぐ掘れない", f"{C_NORI} ／ 模式図"),
            ("場所は、群馬県の中山トンネル。水は、1分間に、40トンを超えました。", "群馬県の中山トンネル|1分間に40トン超", f"{C_NORI} ／ {C_GSI}"),
            ("そこで、水の多い所をよけて、トンネルを掘り直しました。", "水の多い所をよけて|掘り直した", f"{C_NORI} ／ {C_MYNAVI} ／ {C_RAIL}"),
            ("新幹線のカーブは、半径4000メートル以上が原則。ここは、1500メートルです。", "原則は半径4000m|ここは1500m", f"{C_MYNAVI} ／ 模式図"),
            ("このカーブには、時速160キロの、速度制限が付きました。", "カーブの制限は|時速160km", f"{C_NORI} ／ 模式図"),
            ("あなたの町の道には、何かをよけて曲がる場所が、ありますか？", "何かをよけて|曲がる道はある？", "模式図"),
        ],
        basis=["1. 中山トンネル", "1. 中山トンネル (乗りものニュース「掘削中に大規模な出水が発生」)", "1. 中山トンネル (乗りものニュース「1分間に40トンを越える水が噴き出しました」)",
               "1. 中山トンネル (乗りものニュース「この区間を迂回してトンネルを掘り直す」、マイナビ「湧水地帯を迂回する措置」)", "1. 中山トンネル (マイナビ「曲線半径が4,000m以上」「この区間だけは半径1,500m」)",
               "1. 中山トンネル (乗りものニュース「160km/hの速度制限」)", "見た人への問い"],
        note="元のまっすぐな案の位置は資料に無いので描かない。160 km は 2014 年の記事の値で、「付きました」と過去の形で言う。事故の話にはしない。",
        description=f"""上越新幹線は、高崎駅と上毛高原駅の間で、中山トンネルを通ります。このトンネルの中には、新幹線としては急な、半径1500mのカーブがあります。

トンネルを掘っている途中で、大量の水が噴き出しました。1分間に40トンを超える量でした。もとの道すじでは掘り進められなくなり、水の多い所をよけて、トンネルを掘り直しました。その結果、急なカーブができ、時速160kmの速度制限が付きました。新幹線のカーブは、半径4000m以上が原則です。

地図の線路は、国土数値情報の線から描いた概算です。水の図と、2つのカーブを比べた図は模式図です。

出典・素材
乗りものニュース（2014年12月） https://trafficnews.jp/post/36489
マイナビニュース「鉄道トリビア」（2012年） https://news.mynavi.jp/article/trivia-173
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "sasebo": dict(
        title="西九州新幹線は、なぜ佐世保を通らない？",
        sub="佐賀県と長崎県 ｜ 西九州新幹線",
        head="なぜ佐世保を外した？",
        lines=[
            ("西九州新幹線は、なぜ、佐世保を通らない？", "西九州新幹線|なぜ佐世保を外した？", C_MAP),
            ("佐世保を回る案では、収支が良くならないと、JR九州が表明したからです。", "佐世保を回る案は|収支が良くならない", f"{C_NAGASAKI} ／ {C_GSI}"),
            ("もとの計画は、武雄から、佐世保市の早岐を回って、長崎へ向かう道すじでした。", "もとの計画は|早岐を回る", f"{C_NAGASAKI} ／ 線は在来線の形"),
            ("ところが1987年、JR九州は、この案では効果が出ないと、表明します。", "1987年 JR九州|早岐回りを見直し", f"{C_NAGASAKI} ／ {C_GSI}"),
            ("1992年、武雄と大村を、ほぼまっすぐ結ぶ近道に、決まりました。", "1992年に決定|武雄と大村を直結", f"{C_NAGASAKI} ／ {C_RAIL}"),
            ("線路は、嬉野温泉を通り、武雄温泉から、約66キロで長崎に着きます。", "武雄温泉から長崎|線路は約66km", f"{C_RAIL}から計算"),
            ("あなたの町に新幹線を通すなら、どの街を回りますか？", "新幹線を通すなら|どの街を回る？", "模式図"),
        ],
        basis=["2. 西九州新幹線", "2. 西九州新幹線 (長崎新聞「早岐回りのフル規格では収支改善効果が現れない」)", "2. 西九州新幹線 (長崎新聞「早岐回り」)",
               "2. 西九州新幹線 (長崎新聞「87年にJR九州が…表明」)", "2. 西九州新幹線 (長崎新聞「92年に…武雄と大村をほぼ直線で結ぶ短絡ルートに決まった」)",
               "2. 西九州新幹線 (武雄温泉から長崎まで、線の形から 66.0 km)", "見た人への問い"],
        note="早岐を回る線は、佐世保線と大村線の形を借りた模式図で、計画の線そのものではない。嬉野温泉を通すためだった、とは言わない。佐賀県内の未着工の区間の話はしない。",
        description=f"""西九州新幹線は、佐賀県の武雄温泉駅と長崎駅を結びます。途中で、佐世保市は通りません。

もとの計画は、武雄から佐世保市の早岐を回って、長崎へ向かう道すじでした。1987年、JR九州は、早岐を回る案では収支を良くする効果が現れないと表明しました。道すじは見直され、1992年に、佐世保を通らず、武雄と大村をほぼまっすぐ結ぶ近道に決まりました。

武雄温泉駅から長崎駅までの約66kmは、国土数値情報の線路の形から計算した長さで、運賃の計算に使う営業キロとは違います。早岐を回る白い線は、在来線の佐世保線と大村線の形を借りた模式図です。

出典・素材
長崎新聞（2022年） https://www.nagasaki-np.co.jp/kijis/?kijiid=869019439799549952
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "shinyoko": dict(
        title="東海道新幹線は、なぜ横浜駅を通らず、新横浜を通る？",
        sub="神奈川県 ｜ 東海道新幹線",
        head="なぜ横浜駅を外した？",
        lines=[
            ("東海道新幹線は、なぜ、横浜駅を通らず、新横浜を通る？", "横浜駅を通らず|なぜ新横浜へ？", C_MAP),
            ("できるだけ短く、まっすぐ結ぶ方針で、道すじを選んだからです。", "できるだけ短く|まっすぐ結ぶ方針", f"{C_KANAGAWA} ／ {C_GSI}"),
            ("在来線の東海道線は、海ぞいの横浜駅を回って、小田原へ向かいます。", "東海道線は|海ぞいの横浜を回る", f"{C_RAIL} ／ {C_GSI}"),
            ("新幹線は、内陸を、ほぼ一直線に、小田原へ抜けました。", "新幹線は内陸を|ほぼ一直線", f"{C_KANAGAWA} ／ {C_RAIL}"),
            ("東京から小田原まで、線路の長さは、東海道線が約83キロ、新幹線は約77キロ。", "東海道線 約83km|新幹線 約77km", f"{C_RAIL}から計算"),
            ("新しい駅の場所は、横浜市の中心に近いことなどから、選ばれました。", "新横浜駅の場所|市の中心に近い", f"{C_KANAGAWA} ／ {C_GSI}"),
            ("あなたなら、駅を、街の中心と、まっすぐな線路の、どちらに合わせますか？", "街の中心か|まっすぐな線路か", "模式図"),
        ],
        basis=["3. 新横浜", "3. 新横浜 (公文書館「可能な限り最短距離であること（直線的かつ経済的）」)", "3. 新横浜 (東海道線は横浜駅を通る)",
               "3. 新横浜 (公文書館「内陸部をほぼ一直線に小田原へ抜けるルート」)", "3. 新横浜 (東京から小田原まで、線の形から 83.4 km と 76.6 km)",
               "3. 新横浜 (公文書館「横浜市の中心に近いこと」)", "見た人への問い"],
        note="「横浜駅を避けた」とは言わない。資料にあるのは、全線の方針と、新横浜の位置の理由。約 83 km と約 77 km は線の形から測った値で、営業キロではない。",
        description=f"""東海道新幹線は、神奈川県で、横浜駅ではなく、内陸の新横浜駅を通ります。

道すじを選ぶときの条件は、できるだけ短く、まっすぐであること、弱い地盤を避けること、買う土地を少なくすることなどでした。神奈川県内は、海ぞいを回る東海道線と違い、内陸をほぼ一直線に小田原へ抜ける道すじになりました。新しい駅の場所は、横浜市の中心に近いこと、横浜線と東横線が交わる菊名駅に近いことなどから選ばれました。

東京駅から小田原駅までの約83kmと約77kmは、国土数値情報の線路の形から計算した長さで、営業キロとは違います。

出典・素材
神奈川県立公文書館「新幹線が拓いた半世紀」展示資料の解説 https://archives.pref.kanagawa.jp/exhibition/2024/09/11/2013_sinkansen_pamphlet2.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "fukushima": dict(
        title="山形新幹線は、福島駅でなぜ東北新幹線の線路を横切る？",
        sub="福島県福島市 ｜ 山形新幹線",
        head="なぜ線路を横切る？",
        lines=[
            ("東京へ向かう山形新幹線は、福島駅で、なぜ、東北新幹線の下り線を横切る？", "東京行きのつばさ|なぜ下り線を横切る？", "模式図"),
            ("駅へ入る線路が1本だけで、下りのホームに、つながっているからです。", "駅へ入る線は1本|下りホームへ続く", f"{C_ASAHI} ／ 模式図"),
            ("東京行きのやまびこも、つばさと連結するために、下りのホームへ入ります。", "やまびこも|下りホームへ入る", f"{C_JSCE} ／ 模式図"),
            ("入るときと、出るときで、下りの線路を、2回横切ります。", "入るときと出るとき|下り線を2回横切る", f"{C_JSCE} ／ 模式図"),
            ("そこで、上り専用の新しい線が、約1300メートル、造られました。", "上り専用の新しい線|約1300m", f"{C_JSCE} ／ 模式図"),
            ("2027年3月のダイヤ改正から使う予定で、横切る場面は、なくなります。", "2027年3月から|横切らなくなる予定", "乗りものニュース（2026年12月） ／ 模式図"),
            ("あなたの町の駅には、線路が交わる場所が、ありますか？", "地元の駅に|交わる線路はある？", "模式図"),
        ],
        basis=["4. 福島駅", "4. 福島駅 (朝日新聞「下り線ホームにつながる1本のみ」)", "4. 福島駅 (土木学会「併結・分離は全て下り2番線で行っている」)",
               "4. 福島駅 (土木学会「東北新幹線下り線で2度の平面交差が発生」)", "4. 福島駅 (土木学会「アプローチ線新設総延長 約1300m」)",
               "4. 福島駅 (乗りものニュース「実施日は2027年3月13日」「平面交差が解消」)", "見た人への問い"],
        note="2027 年 3 月 13 日より前に出す。開業のときに線を 1 本にした理由は、資料に無いので言わない。配線の図は模式図で、ホームと線路の数を省いている。",
        description=f"""東京へ向かう山形新幹線「つばさ」は、福島駅で、東北新幹線の下りの線路を横切ります。

山形からの線路が福島駅へ入る線は1本だけで、下りのホームにつながっています。東京行きの「やまびこ」も、「つばさ」と連結するために下りのホームへ入ります。このため、ホームへ入るときと出るときの2回、下りの線路を横切ります。

上り専用の新しい線は、長さが約1300mです。JR東日本は、2027年3月13日のダイヤ改正から使い始めると発表しました。使い始めると、下りの線路を横切る場面はなくなります。

配線の図は模式図です。ホームと線路の数を省いています。

出典・素材
朝日新聞（2021年6月） https://www.asahi.com/articles/ASP696VV1P50UGTB00F.html
土木学会東北支部 技術研究発表会のパネル（2024年） https://jsce.or.jp/branch/tohoku/info/taikai2024/panel/panel/d-5_01.pdf
乗りものニュース（2026年12月11日）""",
    ),
}

relief("rr-nakayama", 138.40, 36.22, 139.60, 36.80, high=2000)
relief("rr-nakayama-near", 138.925, 36.560, 139.010, 36.635, high=1300)
relief("rr-nishi", 129.45, 32.60, 130.35, 33.35, high=1000)
relief("rr-yoko", 139.00, 35.12, 139.95, 35.80, high=1500)


def town_road(u, word):
    """見た人への問い。道が池をよけて曲がる。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    dot(a, 520, 640, 150, WATER, 0)
    t = np.linspace(0, 1, 80)
    road = np.stack([40 + 1000 * t, 640 + 0 * t - 250 * np.exp(-(((t - 0.48) / 0.2) ** 2))], 1)
    line(a, [(40, 640), (1040, 640)], WHITE, 12, 1, DASH, False)
    line(a, road, HIGH, 44, halo=False)
    for x0 in (110, 250, 830, 950):
        house(a, x0, 860, 0.8)
    f = (u * 1.3) % 1
    car(a, *cut(road, 0, max(f, 0.02))[-1] - (0, 30), 0.9)
    ask(a, 520, 640, 200, WHITE, seg(u, 0.25, 0.4), u)
    top(a, word, 160)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 中山トンネル
BEND = (138.9665, 36.600)  # 線が西へふくらむ所 (国土数値情報の線から)


def nakayama(j, u):
    if j in (0, 2):
        p = rail("rr-nakayama")
        cam = drift(fit(138.62, 36.28, 139.36, 36.73, (40, 300, 940, 960)), u, 0.04)
        a = ground("rr-nakayama", cam)
        m, b = xy(cam, p), xy(cam, BEND)
        line(a, m, CORAL, 26)
        run(a, m, u, WHITE)
        pulse(a, b, u, WHITE, 70)
        pin(a, m[0], "高崎", 110, 0, 110, WHITE, 1, 26)
        pin(a, m[-1], "上毛高原", 190, 0, 110, WHITE, 1, 26)
        if j == 0:
            top(a, "なぜ曲がる？", 170)
        else:
            top(a, "1分に40トン", 165, ICE, seg(u, 0.35, 0.5))
            put(a, *(b + (-250, -20)), "中山トンネル", 96, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 1:
        a = blank()
        poly(a, [(0, 1080), (0, 520), (220, 330), (420, 440), (640, 250), (860, 420), (1080, 300), (1080, 1080)], mix(GREEN, BG, 0.25))
        x = 60 + 900 * (0.3 + 0.25 * seg(u, 0, 0.35))
        box(a, 0, 640, x, 860, BG)
        box(a, 0, 846, x, 862, GREY)
        dot(a, x, 750, 100, GREY, 0)
        k = seg(u, 0.25, 0.5)
        for i in range(26):  # 掘った面から噴き出す水
            t = (u * 3 + i * 0.381) % 1
            y0 = 660 + 7 * i
            dot(a, x - 40 - 520 * t * k, y0 + (830 - y0) * (t * k) ** 2, 24 * k, ICE, 0)
        h = 150 * seg(u, 0.4, 1)
        if h > 3:
            box(a, 0, 846 - h, x - 50, 846, WATER)
        cross(a, x + 170, 750, 80, CORAL, seg(u, 0.6, 0.75))
        top(a, "水が噴き出す", 160, ICE, seg(u, 0.2, 0.35))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 3:
        p = rail("rr-nakayama")
        cam = drift(fit(138.925, 36.560, 139.010, 36.635, (60, 260, 940, 1010)), u, 0.03)
        a = ground("rr-nakayama-near", cam)
        m, b = xy(cam, p), xy(cam, BEND)
        line(a, m, CORAL, 30)
        k = seg(u, 0.1, 0.4)
        for i, d in enumerate(np.random.default_rng(5).normal(0, 1, (26, 2))):  # 水の多い所の印
            dot(a, *(b + (150, 10) + d * (55, 130)), 20 * k, ICE, 0)
        put(a, *(b + (330, 10)), "水", 150, ICE, k)
        arrow(a, b + (120, -160), b + (-30, -160), WHITE, 20, seg(u, 0.45, 0.65))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE, 0.06)
        top(a, "水をよけた", 175, CORAL, seg(u, 0.4, 0.55))
        note(a, "線路は地図からの概算、水の位置は模式図", 60, 1046)
        return a
    if j == 4:
        a = blank()
        top(a, "半径1500m", 190, CORAL, seg(u, 0.5, 0.62))
        s = 0.4  # 1 m あたりの px。2 つのカーブは同じ縮尺で、どちらも長さ 2 km
        for r_, c, q, name, at in ((4000, MINT, seg(u, 0.05, 0.4), "原則 4000m", (620, 640)), (1500, CORAL, seg(u, 0.4, 0.75), "ここ 1500m", (930, 330))):
            t = np.linspace(0, 2000 / r_, 80)
            arc = np.stack([120 + r_ * s * np.sin(t), 960 - r_ * s * (1 - np.cos(t))], 1)
            line(a, arc, c, 28, max(q, 0.02))
            put(a, *at, name, 90 if r_ == 4000 else 100, c, seg(q, 0.3, 0.6), "l" if r_ == 4000 else "r")
            if q >= 1:
                run(a, arc, (u * 2) % 1, WHITE, 0.08)
        note(a, "同じ縮尺の模式図", 60, 262)
        return a
    if j == 5:
        a = blank()
        box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.75))
        t = np.linspace(0, 1, 90)
        way = np.stack([40 + 1000 * t, 780 - 330 * np.sin(np.pi * t) ** 1.2], 1)
        line(a, way, HIGH, 60, halo=False)
        line(a, way, GREY, 8, 1, DASH, False)
        f = seg(u, 0.05, 0.95)
        g, g2 = cut(way, 0, max(f, 0.03))[-1], cut(way, 0, min(max(f, 0.03) + 0.02, 1))[-1]
        coach(a, g - (0, 6), g2 - (0, 6), 1.3, WHITE)
        dot(a, 800, 420, 150, WHITE, 0)
        ring(a, 800, 420, 150, CORAL, 22)
        put(a, 800, 420, "160", 150, BG)
        top(a, "時速160km", 175, CORAL, seg(u, 0.2, 0.35))
        note(a, SKETCH, 60, 1046)
        return a
    return town_road(u, "何をよけて曲がる？")


# ---- 西九州新幹線
SASEBO = (129.7222, 33.1630)  # 佐世保駅のあたり


def sasebo_lines():
    old = np.vstack([rail("rr-nishi-sasebo"), rail("rr-nishi-omura")])
    return rail("rr-nishi"), old, stations("rr-nishi")


def sasebo_map(u, j):
    new, old, st = sasebo_lines()
    cam = drift(fit(129.62, 32.70, 130.16, 33.26, (60, 250, 940, 1010)), u, 0.04)
    a = ground("rr-nishi", cam)
    n, o, s = xy(cam, new), xy(cam, old), xy(cam, SASEBO)
    i = int(np.argmin(np.hypot(*(n - xy(cam, st["新大村"])).T)))
    if j == 0:
        line(a, n, CORAL, 28)
        run(a, n, u, WHITE)
        pulse(a, s, u, WHITE, 70)
        top(a, "なぜ佐世保を外した？", 130)
    elif j == 1:
        line(a, n, HIGH, 14)
        line(a, o, WHITE, 22, 0.05 + 0.95 * seg(u, 0.05, 0.5), DASH, False)
        cross(a, *xy(cam, (129.83, 33.13)), 90, CORAL, seg(u, 0.55, 0.7))
        top(a, "収支が良くならない", 135, CORAL, seg(u, 0.5, 0.65))
    elif j == 2:
        line(a, n[i:], HIGH, 14)
        line(a, o, WHITE, 26, 0.05 + 0.95 * seg(u, 0.05, 0.6), DASH, False)
        pin(a, o[len(rail("rr-nishi-sasebo")) - 1], "早岐", 120, 0, 105, WHITE, seg(u, 0.3, 0.42), 24)
        if u > 0.6:
            run(a, o, (u - 0.6) / 0.4, WHITE)
        top(a, "早岐を回る計画", 150)
        note(a, "白い線は模式図", 930, 1046, "r")
    elif j == 3:
        line(a, n[i:], HIGH, 14)
        line(a, o, GREY, 22, 1, DASH, False)
        ask(a, *xy(cam, (129.83, 33.12)), 230, WHITE, seg(u, 0.3, 0.45), u)
        top(a, "1987年", 200, CORAL, seg(u, 0.05, 0.2))
    else:
        line(a, o, GREY, 14, 1, DASH, False)
        line(a, n[i:], HIGH, 18)
        line(a, n[: i + 1], CORAL, 32, 0.05 + 0.95 * seg(u, 0.1, 0.6))
        pin(a, xy(cam, st["新大村"]), "大村", 110, 0, 105, WHITE, seg(u, 0.5, 0.62), 24)
        if u > 0.6:
            run(a, n[: i + 1], (u - 0.6) / 0.4, WHITE)
        top(a, "1992年 近道に", 160, CORAL, seg(u, 0.1, 0.25))
    pin(a, n[0], "武雄", 115, 0, 105, WHITE, 1, 24)
    pin(a, n[-1], "長崎", -120, 0, 105, WHITE, 1, 24)
    put(a, *(s + (-10, -95)), "佐世保", 105, WHITE)
    dot(a, *s, 22, WHITE)
    return a


def sasebo(j, u):
    if j < 5:
        return sasebo_map(u, j)
    if j == 5:
        new, old, st = sasebo_lines()
        cam = drift(fit(129.62, 32.70, 130.16, 33.26, (60, 330, 940, 1010)), u, 0.04)
        a = ground("rr-nishi", cam)
        n = xy(cam, new)
        line(a, n, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.7))
        for name, dx in (("武雄温泉", 150), ("嬉野温泉", 150), ("長崎", -120)):
            pin(a, xy(cam, st[name]), name, dx, 0, 96, WHITE, 1, 22)
        number(a, u, 66, "km", 150, 210, CORAL, pre="約", start=0.05, end=0.7)
        return a
    a = blank()  # 見た人への問い。3 つの街のどれを回るか
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    spots = np.array([(260, 420), (760, 520), (330, 860)], float)
    for x0, y0 in spots:
        for dx in (-60, 20):
            house(a, x0 + dx, y0, 0.7)
    k = min(int(u * 3), 2)
    way = np.array([(60, 640), spots[k] + (0, 40), (1020, 700)], float)
    line(a, way, CORAL, 24, 0.05 + 0.95 * seg(u * 3 - k, 0.05, 0.8))
    top(a, "どの街を回る？", 160)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 新横浜
YOKOHAMA = (139.62179, 35.46533)


def shinyoko_map(u, j):
    new, old = rail("rr-yoko-shin"), rail("rr-yoko-old")
    st = stations("rr-yoko-shin")
    near = j == 5
    cam = drift(fit(139.45, 35.36, 139.80, 35.62, (60, 260, 940, 1000)) if near else frame_of(new, old, area=(70, 290, 900, 960)), u, 0.04)
    a = ground("rr-yoko", cam)
    n, o, y, s = xy(cam, new), xy(cam, old), xy(cam, YOKOHAMA), xy(cam, st["新横浜"])
    if j == 0:
        line(a, o, GREY, 14)
        line(a, n, CORAL, 28)
        run(a, n, u, WHITE)
        pulse(a, y, u, WHITE, 60)
        top(a, "なぜ新横浜へ？", 160)
    elif j == 1:
        line(a, o, GREY, 14)
        line(a, [n[0], n[-1]], WHITE, 14, 1, DASH, False)
        line(a, n, CORAL, 28, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        top(a, "短く まっすぐ", 165, CORAL, seg(u, 0.25, 0.4))
    elif j == 2:
        line(a, n, HIGH, 14)
        line(a, o, MINT, 28, 0.05 + 0.95 * seg(u, 0.05, 0.65))
        if u > 0.65:
            run(a, o, (u - 0.65) / 0.35, WHITE)
        top(a, "海ぞいを回る", 165, MINT, seg(u, 0.25, 0.4))
    elif j == 3:
        line(a, o, GREY, 14)
        line(a, n, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        if u > 0.6:
            run(a, n, (u - 0.6) / 0.4, WHITE)
        top(a, "内陸を一直線", 165, CORAL, seg(u, 0.25, 0.4))
    else:
        line(a, o, GREY, 14)
        line(a, n, CORAL, 24)
        pulse(a, s, u, CORAL, 70)
        top(a, "市の中心に近い", 150, CORAL, seg(u, 0.25, 0.4))
    if near:
        pin(a, y, "横浜駅", 150, 20, 105, WHITE, 1, 26)
        pin(a, s, "新横浜", -150, -30, 105, WHITE, 1, 26)
    else:
        pin(a, n[0], "東京", -110, 0, 100, WHITE, 1, 24)
        pin(a, n[-1], "小田原", 0, 95, 100, WHITE, 1, 24)
        pin(a, y, "横浜", 105, 30, 100, WHITE, 1, 24)
        if j in (0, 3):
            pin(a, s, "新横浜", -150, -30, 100, WHITE, 1, 24)
    if j == 1:
        note(a, "点線は2駅を結ぶ直線", 930, 1046, "r")
    return a


def shinyoko(j, u):
    if j in (0, 1, 2, 3, 5):
        return shinyoko_map(u, j)
    a = blank()
    if j == 4:
        hbars(a, u, [("東海道線", 83, "約83km", MINT), ("新幹線", 77, "約77km", CORAL)], y0=330, step=300)
        top(a, "東京から小田原", 150)
        line(a, [(60, 960), (930, 960)], GREY, 10, halo=False)
        run(a, [(60, 960), (930, 960)], (u * 1.5) % 1, WHITE)
        return a
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))  # 見た人への問い。街の中心か、まっすぐな線か
    rng = np.random.default_rng(8)
    for i in range(9):
        building(a, 640 + 44 * i, 960, 36, 70 + 150 * math.exp(-(((i - 4) / 2.2) ** 2)) + 20 * rng.random(), HIGH)
    line(a, [(40, 520), (1040, 380)], CORAL, 22)
    t = np.linspace(0, 1, 60)
    line(a, np.stack([40 + 1000 * t, 520 - 140 * t + 400 * np.sin(np.pi * t) ** 2 * (t > 0.3)], 1), MINT, 22, 0.05 + 0.95 * seg(u, 0.1, 0.7))
    k = seg(u, 0.5, 0.7)
    pulse(a, (560, 450), u, CORAL, 50)
    pulse(a, (800, 760), u + 0.2 * k, MINT, 50)
    top(a, "どちらに合わせる？", 140)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 福島駅 (模式図。左が東京、右が仙台。上が上り、下が下り)
Y_UP, Y_DOWN, Y_PLAT = 470, 640, 800  # 上りの本線、下りの本線、下りのホームの線
X0, X1 = 250, 760  # ホームの線が本線から分かれる所と、戻る所


FRESH = np.array([(1080, Y_PLAT + 150), (950, Y_PLAT + 110), (870, Y_UP + 60), (X1 - 80, Y_UP)], float)  # 新しい上りの線


def fukushima_base(a, new=0.0):
    for y in (Y_UP, Y_DOWN):
        line(a, [(0, y), (1080, y)], HIGH, 16, halo=False)
    side = np.array([(X0 - 130, Y_DOWN), (X0, Y_PLAT), (X1, Y_PLAT), (X1 + 130, Y_DOWN)], float)
    line(a, side, HIGH, 16, halo=False)
    box(a, X0 + 20, Y_PLAT + 22, X1 - 20, Y_PLAT + 70, GREY)  # 下りのホーム
    box(a, X0 + 20, Y_UP - 70, X1 - 20, Y_UP - 22, GREY)  # 上りのホーム
    app = np.array([(X1 - 60, Y_PLAT), (X1 + 90, Y_PLAT + 50), (1080, Y_PLAT + 110)], float)  # 山形からの 1 本の線
    line(a, app, MINT, 16, halo=False)
    for x, w in ((60, "東京"), (1020, "仙台")):
        put(a, x, Y_UP - 150, w, 84, WHITE, 1, "l" if x < 500 else "r")
    put(a, 1020, Y_PLAT + 215, "山形", 84, MINT, 1, "r")
    if new > 0:  # 新しい上りの線。下りの本線を越えて、上りの側へ入る
        line(a, FRESH, CORAL, 20, max(new, 0.02))
        # 下りの本線は上を越える (同じ高さでは交わらない)
        line(a, [(850, Y_DOWN), (990, Y_DOWN)], BG, 44, halo=False)
        line(a, [(850, Y_DOWN), (990, Y_DOWN)], HIGH, 16, halo=False)
    return side, app


def fukushima(j, u):
    if j == 6:
        return fukushima_ask(u)
    a = blank()
    side, app = fukushima_base(a, seg(u, 0.1, 0.7) if j == 4 else (1.0 if j == 5 else 0.0))
    out = np.array([(X1 - 60, Y_PLAT), (X0, Y_PLAT), (X0 - 130, Y_DOWN), (X0 - 300, Y_UP), (0, Y_UP)], float)  # ホームから東京へ。下りを横切って上りへ
    tsubasa = np.vstack([app[::-1], out[1:]])
    yama = np.array([(1080, Y_UP), (X1 + 300, Y_UP), (X1 + 130, Y_DOWN), (X1, Y_PLAT), (X1 - 200, Y_PLAT)], float)  # 仙台から来て、下りのホームへ
    c1, c2 = (X0 - 215, (Y_UP + Y_DOWN) / 2 + 42), (X1 + 215, (Y_UP + Y_DOWN) / 2 + 42)
    if j == 0:
        f = seg(u, 0.05, 0.9)
        line(a, tsubasa, MINT, 22, max(f, 0.02))
        pulse(a, c1, u, CORAL, 70)
        top(a, "なぜ横切る？", 170)
    elif j == 1:
        line(a, app, MINT, 30, 0.05 + 0.95 * seg(u, 0.05, 0.5))
        run(a, app[::-1], (u * 1.5) % 1, WHITE)
        put(a, 400, Y_PLAT + 135, "下りのホーム", 88, WHITE, seg(u, 0.4, 0.55))
        top(a, "入る線は1本", 170, MINT, seg(u, 0.15, 0.3))
    elif j == 2:
        line(a, yama, CORAL, 22, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        line(a, app, MINT, 22)
        k = seg(u, 0.6, 0.8)
        coach(a, (X1 - 330, Y_PLAT - 8), (X1 - 340, Y_PLAT - 8), 1.0, MINT)
        coach(a, (X1 - 330 + 300 * (1 - k) + 150, Y_PLAT - 8), (X1 - 340 + 300 * (1 - k) + 150, Y_PLAT - 8), 1.0, CORAL)
        top(a, "下りホームで連結", 145, WHITE, seg(u, 0.5, 0.65))
    elif j == 3:
        line(a, yama, CORAL, 18)
        line(a, out, CORAL, 18)
        for i, c in enumerate((c2, c1)):
            q = seg(u, 0.15 + 0.3 * i, 0.3 + 0.3 * i)
            if q > 0:
                ring(a, *c, 70 * q, WHITE, 14)
                put(a, c[0], c[1] - 130, i + 1, 130, WHITE, q)
        run(a, np.vstack([yama, out[1:]]), (u * 1.2) % 1, WHITE, 0.08, 16)
        top(a, "2回横切る", 180, CORAL, seg(u, 0.6, 0.72))
    elif j == 4:
        if u > 0.7:
            run(a, FRESH, (u - 0.7) / 0.3, WHITE, 0.15, 16)
        top(a, "約1300m", 190, CORAL, seg(u, 0.3, 0.45))
    else:
        fresh = np.vstack([FRESH, [(0, Y_UP)]])
        run(a, fresh, (u * 1.3) % 1, WHITE, 0.12, 16)
        top(a, "2027年3月から", 160, CORAL)
    note(a, "模式図。線路の数を省いている", 60, 1046)
    return a


def fukushima_ask(u):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.8))
    line(a, [(0, 520), (1080, 760)], HIGH, 20, halo=False)
    line(a, [(0, 800), (1080, 480)], HIGH, 20, halo=False)
    box(a, 120, 860, 520, 920, GREY)
    f = (u * 1.2) % 1
    coach(a, (40 + 900 * f, 520 + 200 * f - 8), (60 + 900 * f, 524 + 200 * f - 8), 1.2, WHITE)
    ask(a, 540, 640, 220, WHITE, seg(u, 0.2, 0.35), u)
    top(a, "交わる線路はある？", 140)
    note(a, SKETCH, 60, 1046)
    return a
