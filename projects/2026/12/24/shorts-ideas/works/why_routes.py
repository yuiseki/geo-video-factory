"""「なぜ、そのルートに決まった？」。選ばれなかった案と比べる。根拠は projects/_ideas/why-routes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, S_ROAD, coach, frame_of, shape
from why_shapes import rail, stations, top

C_JRTT = "鉄道・運輸機構「飯山トンネル」"
C_MLIT = "国土交通省の資料"
C_MUTSU = "陸奥新報"
C_KENSHI = "青森県史"
C_MAINICHI = "毎日新聞（2026年8月25日）"
C_OML = "大阪市立図書館「よくある質問」"
C_JRC = "JR東海の環境影響評価の資料"
C_ITM = "Business Media 誠（2009年）"

WORKS = {
    "iiyama": dict(
        title="北陸新幹線は、なぜ長野から富山へまっすぐ走らない？",
        sub="長野県と富山県 ｜ 北陸新幹線",
        head="なぜ直進しない？",
        lines=[
            ("北陸新幹線は、なぜ長野から富山へまっすぐ走らない？", "長野から富山へ|なぜ北を回る？", C_MAP),
            ("地熱の高い北アルプスを、約70キロも掘ることになるからです。", "高い地熱の中を|約70km掘る", f"{C_JRTT} ／ {C_GSI}"),
            ("長野から西へ抜ける案は、距離では最短でした。", "西へ貫く案も検討|距離は最短", f"{C_JRTT} ／ {C_GSI}"),
            ("でも、山の中で大量の水が湧くおそれもありました。", "大量の湧き水|水圧も高い", f"{C_MLIT} ／ 模式図"),
            ("選ばれたのは、工事をしやすい、飯山を回る道すじです。", "採用は飯山経由|工事の難しさが決め手", f"{C_JRTT} ／ {C_RAIL}"),
            ("隣の町へ直線を引くと、何を横切りますか？", "隣町まで直線なら|何を横切る？", "模式図"),
        ],
        basis=["1. 北陸新幹線",
               "1. 北陸新幹線 (機構「高熱地域に70kmに及ぶトンネルの建設が必要となり不可能と判断した」)",
               "1. 北陸新幹線 (機構「直進ルート（…）が最も距離も短く合理的」)",
               "1. 北陸新幹線 (国交省「高圧で大量の湧水」)",
               "1. 北陸新幹線 (機構「他ルートと比較すれば施工上最適なルートと判断した」)",
               "見た人への問い"],
        note="湧き水は、まっすぐの案で予想された課題。実際に掘って出た水ではない。",
        description=f"""北陸新幹線は、長野駅から富山駅へまっすぐ向かわず、飯山と上越を通って北を回ります。

ルートを決めるとき、長野市から西へ進み、北アルプスを貫く案も調べられました。距離はいちばん短い案でしたが、地熱の高い山に約70kmのトンネルが必要でした。高い圧力の水が大量に湧くことも、課題に挙がりました。鉄道・運輸機構は、ほかの案と比べて、飯山と上越を回るルートが、工事をするうえで最も適していると判断しました。

まっすぐの線は、長野駅と富山駅を結んだ模式図です。約70kmのトンネルの位置も、およその絵です。

出典・素材
鉄道・運輸機構「飯山トンネル」 https://www.jrtt.go.jp/construction/story/iiyama-tunnel.html
国土交通省の資料（4ページ） https://www1.mlit.go.jp/common/000125056.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "seikan": dict(
        title="青函トンネルは、なぜ大間のある東側を通らなかった？",
        sub="青森県と北海道 ｜ 青函トンネル",
        head="近いのは東なのに",
        lines=[
            ("青函トンネルは、なぜ、大間のある東側を、通らなかった？", "青函トンネル|なぜ大間を避けた？", C_MAP),
            ("東側は海が深いうえに、海底を火山帯が通り、地質に不安があったからです。", "深い海と火山帯|東側の地質に不安", f"{C_MUTSU} ／ {C_KENSHI} ／ 模式図"),
            ("海峡を渡る直線距離は、西の案が22キロ、大間を通る東の案は、19キロ。", "西の案は22km|東の案は19km", f"{C_MUTSU} ／ {C_GSI}"),
            ("ところが、海が深い東側のほうが、トンネルは長くなると、見込まれました。", "海の幅は短くても|トンネルは長くなる", f"{C_MAINICHI} ／ {C_MUTSU} ／ 模式図"),
            ("あなたの町の近道には、どんな難所がありますか？", "地元の近道に|難所はある？", "模式図"),
        ],
        basis=["2. 青函トンネル", "2. 青函トンネル (陸奥新報「海底を那須火山帯が走り、地質に不安がある」、県史「水深が浅い西ルート」)", "2. 青函トンネル (陸奥新報「西ルートは直線距離で２２キロメートル、東ルートは１９キロメートル」)",
               "2. 青函トンネル (毎日新聞「水深が深い東線の方がトンネル総延長が長くなる」)", "見た人への問い"],
        note="22 km と 19 km は、岬と対岸の直線距離。海底の区間の長さではない。西の案の北海道側の地名は、新聞と県史でちがう。船の話はしない。",
        description=f"""青函トンネルは、青森県の津軽半島と北海道の松前半島の間を通ります。東の、大間崎から汐首岬へ渡る案もありました。

海峡を渡る直線距離は、西の案が22km、東の案が19kmで、東のほうが近い案でした。しかし東側は海が深く、トンネルの全体は長くなると見込まれました。海底を火山帯が通ることから、地質にも不安がありました。

22kmと19kmは、岬と対岸を結んだ直線の距離です。トンネルの長さではありません。海の底と火山帯の図は模式図です。

出典・素材
陸奥新報 https://mutsushimpo.com/a_landscapes/xn9pwsfp/
青森県史 https://kenshi-archives.pref.aomori.lg.jp/il/meta_pub/G0000004txt_Moda5-06-02-4-263
毎日新聞（2026年8月25日）
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "osaka": dict(
        title="東海道新幹線は、なぜ大阪駅を通らず、新大阪駅を通る？",
        sub="大阪府大阪市 ｜ 東海道新幹線",
        head="なぜ大阪駅を外した？",
        lines=[
            ("東海道新幹線は、なぜ大阪駅でなく新大阪駅を通る？", "大阪駅を外して|なぜ新大阪へ？", f"{C_RAIL} ／ 川：{OSM}"),
            ("大阪駅のまわりの混雑を避けて、街を北へ広げるためです。", "駅前の混雑を避ける|街は北へ", f"{C_OML} ／ 川：{OSM}"),
            ("大阪駅に、新幹線のホームを造る案もありました。", "候補に挙がった|大阪駅への併設", f"{C_OML} ／ 模式図"),
            ("大阪駅が目的地なら、乗り換えなしで着ける案です。", "大阪駅まで|乗り換え不要の案", "模式図"),
            ("でも、大阪駅から山陽へ延ばすと、淀川を2度渡ることになります。", "山陽まで延ばすと|淀川を2度横断", f"大阪市立図書館 ／ 川：{OSM}"),
            ("あなたなら、新しい駅を街のどこに置きますか？", "新駅を造るなら|どこに置く？", "模式図"),
        ],
        basis=["3. 新大阪駅",
               "3. 新大阪駅 (市立図書館「都市施設・都市交通のさらなる混乱を招く」「都市発展上望ましい」)",
               "3. 新大阪駅 (市立図書館「現大阪駅に併設する案」)",
               "3. 新大阪駅 (新大阪駅から大阪駅は乗り換えが要る)",
               "3. 新大阪駅 (市立図書館「淀川を二度渡河することになる」)",
               "見た人への問い"],
        note="淀川だけを理由にしない。大阪駅を通る線は、在来線の形を借りた模式図。",
        description=f"""東海道新幹線は、大阪駅ではなく、淀川の北にある新大阪駅を通ります。

駅の場所を決めるとき、大阪駅にホームを並べて造る案もありました。大阪駅のまわりにこれ以上人が集まると、街と交通がさらに混乱すると考えられました。北へは地下鉄が延びる計画があり、千里ニュータウンも造られていて、街を北へ広げるのにも向いていました。工事の面では、大阪駅を通って山陽へ延ばすと、淀川を2度渡ることも理由の1つでした。

大阪駅を通る白い線は、在来線の線路の形を借りた模式図です。計画の線そのものではありません。

出典・素材
大阪市立図書館「大阪に関するよくある質問」 https://www.oml.city.osaka.lg.jp/torikomi/page/1297_yodogawa.html
{S_RAIL}
川の形　{S_OSM}""",
    ),
    "alps": dict(
        title="名古屋へ向かうリニア中央新幹線は、なぜ南アルプスを貫く？",
        sub="山梨県と長野県 ｜ リニア中央新幹線",
        head="なぜ山をよけない？",
        lines=[
            ("リニア中央新幹線は、なぜ南アルプスを貫く？", "リニアはなぜ|南アルプスを貫く？", f"{C_GSI} ／ 線は模式図"),
            ("諏訪を回るより短く、当時の見積もりでは建設費も低かったからです。", "距離が短い|当時の見積額も低い", f"{C_JRC} ／ {C_GSI}"),
            ("諏訪を回る案は、街に近くて使いやすいのが利点でした。", "諏訪を回る案|街から利用しやすい", f"{C_JRC} ／ {C_GSI}"),
            ("でも、品川から名古屋までが、346キロ。", "品川〜名古屋の想定|諏訪経由は346km", C_ITM),
            ("南アルプスを貫く案なら、286キロです。", "南アルプス経由|想定は286km", C_ITM),
            ("駅の近さと乗る時間の短さ、あなたはどちらを選びますか？", "駅までの行きやすさ|乗車時間の短さ", "模式図"),
        ],
        basis=["4. リニア中央新幹線",
               "4. リニア中央新幹線 (資料「路線延長が短くなり速達性に優れる」「建設費用が相対的に低くなる」)",
               "4. リニア中央新幹線 (資料「既存市街地に比較的近接する」「アクセス性という面で利点」)",
               "4. リニア中央新幹線 (記事「伊那谷ルートが346キロ」)",
               "4. リニア中央新幹線 (記事「南アルプスルートが286キロ」)",
               "見た人への問い"],
        note="距離と建設費は、2009 年から 2011 年ごろに案を比べたときの値。開業の年、静岡県との話、工事費の増えた額には触れない。",
        description=f"""リニア中央新幹線は、品川から名古屋へ向かう途中で、南アルプスをトンネルで貫く計画です。

ルートを決めるとき、甲府から諏訪のほうへ回り、伊那谷を通る案と比べられました。諏訪を回る案は街に近く、沿線の人が使いやすいのが利点でした。南アルプスを貫く案は、距離が短く速く着けて、建設費も低くなると見込まれました。

品川から名古屋までの距離は、2009年にJR東海が発表した想定で、諏訪を回る案が346km、南アルプスを貫く案が286kmです。どちらも、案を比べたときの値で、完成した線路の値ではありません。地図の線は、通る街を結んだ模式図です。

出典・素材
JR東海の環境影響評価の資料（11ページ） https://company.jr-central.co.jp/chuoshinkansen/assessment/prestatement/shizuoka/_pdf/shizuokas.pdf
Business Media 誠（2009年6月18日） https://www.itmedia.co.jp/makoto/spv/0906/18/news047.html
土地の高さ　{S_GSI}""",
    ),
}

relief("rt-iiyama", 136.75, 35.95, 138.75, 37.75, high=2800)
relief("rt-seikan", 139.55, 40.65, 141.65, 42.25, high=1100)
relief("rt-alps", 136.35, 34.05, 140.25, 37.05, high=3000)


# ---- 北陸新幹線
def crowd_dots(n, seed):
    return np.random.default_rng(seed).normal(0, 1, (n, 2))


def iiyama_map(u, j):
    p, st = rail("iiyama"), stations("iiyama")
    cam = drift(frame_of(p, area=(110, 300, 880, 900)), u, 0.04)
    a = ground("rt-iiyama", cam)
    m = xy(cam, p)
    s = np.array([m[0], m[-1]])
    way = np.linspace(s[0], s[1], 60)
    if j == 0:
        line(a, s, WHITE, 14, 1, DASH, False)
        line(a, m, CORAL, 28)
        run(a, m, u, WHITE)
        top(a, "なぜ北へ回る？", 150)
    elif j == 1:
        line(a, m, HIGH, 14)
        line(a, s, WHITE, 14, 1, DASH, False)
        line(a, way[6:54], CORAL, 40, 0.03 + 0.97 * seg(u, 0.1, 0.6))
        top(a, "約70km", 210, CORAL, seg(u, 0.25, 0.4))
        put(a, *(s.mean(0) + (0, -110)), "北アルプス", 110, WHITE)
        if u > 0.6:
            run(a, way, (u - 0.6) / 0.4, WHITE)
    elif j == 2:
        line(a, m, HIGH, 18)
        line(a, s, MINT, 30, 0.05 + 0.95 * seg(u, 0.05, 0.5))
        top(a, "最短の案", 190, MINT, seg(u, 0.2, 0.35))
        if u > 0.5:
            run(a, way, (u - 0.5) * 2, WHITE)
    else:
        line(a, s, GREY, 12, 1, DASH, False)
        line(a, m, CORAL, 30, 0.05 + 0.95 * seg(u, 0.08, 0.75))
        top(a, "北を回る", 190, CORAL, seg(u, 0.1, 0.22))
        pin(a, xy(cam, st["飯山"]), "飯山", 48, 10, 100, WHITE, seg(u, 0.3, 0.4), 22)
        pin(a, xy(cam, st["上越妙高"]), "上越", 48, -10, 100, WHITE, seg(u, 0.45, 0.55), 22)
        if u > 0.75:
            run(a, m, (u - 0.75) * 4, WHITE)
    pin(a, m[0], "長野", 0, 100, 110, WHITE, 1, 26)
    pin(a, m[-1], "富山", 0, 100, 110, WHITE, 1, 26)
    if j in (1, 2):
        note(a, "まっすぐの線は模式図", 60, 1036)
    return a


def iiyama(j, u):
    if j == 3:
        a = blank()
        poly(a, [(0, 1080), (0, 560), (200, 330), (380, 430), (600, 210), (820, 400), (1080, 260), (1080, 1080)], mix(GREEN, BG, 0.25))
        q = 0.35 + 0.25 * seg(u, 0, 0.4)
        x = 60 + 900 * q
        box(a, 0, 640, x, 860, BG)
        box(a, 0, 846, x, 862, GREY)
        box(a, x - 50, 640, x, 860, GREY)
        dot(a, x, 750, 100, GREY, 0)
        for i in range(24):  # 掘った面から噴き出す水
            k = seg(u, 0.25, 0.5)
            t = (u * 3 + i * 0.381) % 1
            y0 = 662 + 7 * i
            dot(a, x - 40 - 520 * t * k, y0 + (825 - y0) * (t * k) ** 2, 22 * k, ICE, 0)
        h = 120 * seg(u, 0.4, 1)
        if h > 3:
            box(a, 0, 846 - h, x - 50, 846, WATER)
        for i, y in enumerate((560, 940)):  # まわりから押す水の力
            for k in range(3):
                e = 26 * math.sin(u * 14 + k)
                d = 1 if i == 0 else -1
                arrow(a, (170 + 190 * k, y - d * (55 + e)), (170 + 190 * k, y + d * 60), ICE, 13)
        top(a, "水が湧くおそれ", 145, ICE, seg(u, 0.2, 0.35))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 5:
        a = blank()
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
        x = np.linspace(0, 1080, 90)
        c = np.stack([430 + 70 * np.sin(x / 130), x], 1)
        line(a, c[20:], WATER, 80, halo=False)
        for i in range(5):
            tree(a, 600 + 62 * i, 700 - 34 * (i % 2), 0.9, GREEN)
        p, q = (150, 640), (880, 640)
        for x0 in (90, 210):
            house(a, x0, 600, 0.8)
        for x0 in (820, 930):
            house(a, x0, 600, 0.8)
        line(a, [p, q], CORAL, 24, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        dot(a, *p, 26, WHITE)
        dot(a, *q, 26, WHITE)
        run(a, [p, q], (u * 2) % 1, WHITE)
        put(a, 60, 860, "自分の町", 100, WHITE, 1, "l")
        put(a, 950, 860, "隣の町", 100, WHITE, 1, "r")
        top(a, "何を横切る？", 165)
        note(a, SKETCH, 60, 1046)
        return a
    return iiyama_map(u, j)


# ---- 青函トンネル
TAPPI, YOSHIOKA = (140.342646, 41.261033), (140.235, 41.447)
OMA, SHIOKUBI = (140.912947, 41.546473), (140.967953, 41.710333)


def seikan_map(u, j):
    cam = drift(fit(139.98, 41.08, 141.22, 41.86, (40, 250, 960, 1000)), u, 0.04)
    a = ground("rt-seikan", cam)
    m = xy(cam, rail("seikan"))
    west, east = xy(cam, np.array([TAPPI, YOSHIOKA])), xy(cam, np.array([OMA, SHIOKUBI]))
    if j == 0:
        line(a, m, CORAL, 28)
        line(a, east, WHITE, 20, 1, DASH, False)
        run(a, m, u, WHITE)
        pulse(a, east.mean(0), u, WHITE, 70)
        top(a, "なぜ大間を避けた？", 130)
        put(a, *(west.mean(0) + (80, -60)), "青函", 115, CORAL, 1, "l")
    else:
        line(a, m, HIGH, 12)
        line(a, west, CORAL, 32, 0.05 + 0.95 * seg(u, 0.15, 0.4))
        line(a, east, MINT, 32, 0.05 + 0.95 * seg(u, 0.5, 0.75))
        put(a, 60, 130, "西22km", 100, CORAL, seg(u, 0.25, 0.38), "l")
        put(a, 940, 130, "東19km", 100, MINT, seg(u, 0.6, 0.73), "r")
        run(a, west if u < 0.5 else east, (u * 2) % 1, WHITE)
    pin(a, east[0], "大間", 0, 100, 115, WHITE, 1, 26)
    return a


def seabed(a, x0, x1, deep, sea=420, land=330):
    """陸、海、陸の断面。deep は海の底の y。底の線を返す。"""
    t = np.linspace(0, 1, 80)
    w = x1 - x0
    s = np.clip((t - 0.2) / 0.6, 0, 1)
    y = np.where((t < 0.2) | (t > 0.8), land, land + (deep - land) * np.sin(np.pi * s) ** 0.75)
    box(a, x0, sea, x1, deep, WATER)
    b = np.stack([x0 + w * t, y], 1)
    poly(a, np.vstack([b, [(x1, 1080), (x0, 1080)]]), mix(BROWN, BG, 0.45))
    return b


def seikan(j, u):
    if j in (0, 2):
        return seikan_map(u, j)
    a = blank()
    if j == 1:
        seabed(a, 0, 1080, 700, 400, 320)
        k = seg(u, 0.4, 0.6)
        for i in range(7):  # 海の底を通る火山帯
            dot(a, 330 + 70 * i, 880 + 22 * math.sin(i * 2 + u * 9), 62 * k, CORAL, 0)
        arrow(a, (540, 420), (540, 670), WHITE, 18, seg(u, 0.05, 0.3))
        put(a, 640, 500, "深い海", 105, WHITE, seg(u, 0.1, 0.25), "l")
        put(a, 540, 880, "火山帯", 135, WHITE, k)
        put(a, 30, 250, "大間", 100, WHITE, 1, "l")
        put(a, 950, 250, "北海道", 100, WHITE, 1, "r")
        ship(a, 250 + 330 * u, 398, 0.45)
        top(a, "東側の海", 150)
        note(a, SKETCH, 60, 1046)
        return a
    if j == 3:
        for x0, x1, deep, y, c, name, e in ((0, 500, 560, 690, CORAL, "西", 0.06), (540, 1080, 800, 930, MINT, "東", 0.0)):
            seabed(a, x0, x1, deep, 400, 330)
            w = x1 - x0
            pts = np.array([(x0 + w * e, 330), (x0 + w * 0.36, y), (x0 + w * 0.64, y), (x1 - w * e, 330)], float)
            q = seg(u, 0.1, 0.6)
            line(a, pts, c, 26, max(q, 0.03))
            dot(a, *cut(pts, 0, max(q, 0.03))[-1], 24, WHITE)
            if q >= 1:
                run(a, pts, (u - 0.6) / 0.4, WHITE)
            put(a, (x0 + x1) / 2 if x0 == 0 else 810, 480, name, 125, WHITE)
        box(a, 500, 200, 540, 1080, BG)
        top(a, "東のほうが長い", 145, MINT, seg(u, 0.35, 0.5))
        note(a, "模式図、深さと長さは実物の比でない", 60, 1046)
        return a
    box(a, 0, 230, 1080, 1080, LAND)  # 町の近道が、川で止まる
    x = np.linspace(0, 1080, 90)
    c = np.stack([560 + 50 * np.sin(x / 150), x], 1)
    line(a, c[20:], WATER, 130, halo=False)
    for y in (400, 980):
        line(a, [(0, y), (1080, y)], HIGH, 34, halo=False)
    line(a, [(150, 400), (150, 980)], HIGH, 34, halo=False)
    line(a, [(900, 400), (900, 980)], HIGH, 34, halo=False)
    way = [(150, 690), (480, 690)]
    line(a, [(480, 690), (900, 690)], WHITE, 14, 1, DASH, False)
    line(a, way, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.4))
    person(a, 150 + 300 * seg(u, 0.05, 0.4), 670 - 8 * abs(math.sin(u * 40)), 1.1)
    house(a, 150, 880, 1.1)
    pin(a, (900, 690), "", r_=30)
    ask(a, 720, 560, 230, WHITE, seg(u, 0.35, 0.5), u)
    top(a, "近道の難所は？", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 新大阪駅
OLD, NEW = (135.4957, 34.7024), (135.5018, 34.7341)


def osaka_map(u, wide=False):
    box_ = (135.432, 34.678, 135.556, 34.770) if wide else (135.462, 34.689, 135.540, 34.748)
    cam = drift(fit(*box_, (0, 230, 1000, 1060)), u, 0.04)
    a = blank()
    a[:] = rgb(LAND)
    for q in shape("osaka-water")["rings"]:
        poly(a, xy(cam, np.array(q)), WATER)
    p = np.vstack([rail("osaka-east"), rail("osaka-west")])
    return a, cam, xy(cam, p), xy(cam, rail("osaka-old"))


def osaka(j, u):
    if j in (0, 1, 4):
        a, cam, m, old = osaka_map(u, j == 4)
        o, n = xy(cam, OLD), xy(cam, NEW)
        if j == 0:
            line(a, m, CORAL, 30)
            run(a, m, 0.42 + 0.2 * u, WHITE, 0.03)
            pulse(a, o, u, WHITE, 62)
            top(a, "なぜ川の北？", 165)
            pin(a, o, "大阪駅", 0, 105, 120, WHITE, 1, 30)
            pin(a, n, "新大阪駅", 0, -95, 120, WHITE, 1, 30)
        elif j == 1:
            line(a, m, CORAL, 22)
            d = crowd_dots(90, 3)
            k = np.arange(90) / 90
            for i in range(90):  # 大阪駅の人の印が、北の新しい駅のまわりへも広がる
                f = seg(u, 0.35 + 0.3 * k[i], 0.6 + 0.3 * k[i]) if i % 2 else 0
                e = o + d[i] * (75, 50) + 6 * np.sin([u * 20 + i, u * 17 + i])
                g = n + d[i] * (150, 60)
                dot(a, *(e + (g - e) * f), 13, MINT if i % 2 and f > 0 else CORAL, 0)
            top(a, "混雑を避ける", 160, CORAL, 1 - seg(u, 0.32, 0.4))
            arrow(a, o + (230, -60), n + (230, 90), MINT, 24, seg(u, 0.35, 0.6))
            top(a, "街を北へ広げる", 145, MINT, seg(u, 0.4, 0.55))
            put(a, *(o + (0, 130)), "大阪駅", 115)
            put(a, *(n + (0, -120)), "新大阪駅", 115)
        else:
            i = int(np.argmin(np.hypot(*(old - n).T)))
            way = old[i:]
            line(a, m, GREY, 14)
            line(a, way, WHITE, 24, 0.05 + 0.95 * seg(u, 0.1, 0.7), DASH, False)
            for k, (lon, lat) in enumerate(((135.5034, 34.7195), (135.4745, 34.7085))):
                c, q = xy(cam, (lon, lat)), seg(u, 0.32 + 0.22 * k, 0.42 + 0.22 * k)
                if q > 0:
                    ring(a, *c, 60 * q, CORAL, 14)
                    put(a, *(c + ((110, 10) if k == 0 else (-95, -40))), k + 1, 140, CORAL, q)
            top(a, "淀川を2度渡る", 150, CORAL, seg(u, 0.55, 0.68))
            if u > 0.7:
                run(a, way, (u - 0.7) / 0.3, WHITE)
            pin(a, o, "大阪駅", 60, -5, 110, WHITE, 1, 26)
            pin(a, n, "新大阪駅", 0, -90, 110, WHITE, 1, 26)
            note(a, "白い線は在来線の形を借りた模式図", 60, 1046)
        return a
    a = blank()
    if j == 2:
        top(a, "大阪駅に造る案", 145)
        for i, y in enumerate((330, 470, 610)):
            box(a, 0, y - 52, 1080, y + 52, LAND)
            line(a, [(0, y + 30), (1080, y + 30)], GREY, 10, halo=False)
            x = (u * 700 * (1 if i % 2 else -1) + 300 * i) % 1400 - 160
            for k in range(3):
                coach(a, (x + 176 * k, y + 14), (x + 176 * k + 10, y + 14), 0.95, HIGH)
        q = seg(u, 0.15, 0.45)
        box(a, 0, 720, 1080 * q, 930, mix(CORAL, BG, 0.35))
        for y in (720, 930):
            line(a, [(0, y), (1080, y)], CORAL, 12, max(q, 0.01), DASH, False)
        put(a, 490, 825, "新幹線ホーム案", 118, WHITE, q)
        note(a, SKETCH, 60, 1036)
        return a
    if j == 3:
        rows = ((440, "新大阪駅を通る", ("新大阪", "大阪"), GREY), (830, "大阪駅を通る案", ("大阪",), MINT))
        for y, name, _, c in rows:
            put(a, 60, y - 172, name, 96, c if c != GREY else WHITE, 1, "l")
            line(a, [(80, y), (900, y)], c, 22)
        dot(a, 560, 440, 34, CORAL)
        put(a, 560, 535, "乗り換え", 100, CORAL)
        for y in (440, 830):
            dot(a, 900, y, 34, WHITE)
        put(a, 940, 930, "大阪駅", 100, WHITE, 1, "r")
        f = min(1, u / 0.35) if u < 0.35 else 1
        x = 90 + 470 * f + (320 * seg(u, 0.65, 0.95))
        coach(a, (min(x, 860), 428), (min(x, 860) + 10, 428), 1.0, WHITE if u < 0.65 else HIGH)
        x = 90 + 770 * seg(u, 0.05, 0.6)
        coach(a, (x, 818), (x + 10, 818), 1.0, WHITE)
        top(a, "乗り換えなし", 150, MINT, seg(u, 0.45, 0.6))
        note(a, SKETCH, 60, 1036)
        return a
    box(a, 0, 230, 1080, 1080, LAND)  # 新しい駅の印が、街の中を動く
    x = np.linspace(0, 1080, 90)
    line(a, np.stack([x, 640 + 60 * np.sin(x / 170)], 1), WATER, 100, halo=False)
    rng = np.random.default_rng(8)
    for i in range(16):
        x0, h = 60 + 58 * i, 60 + 130 * math.exp(-(((i - 5) / 3) ** 2)) + 20 * rng.random()
        building(a, x0, 1000, 44, h, HIGH)
    for i in range(6):
        house(a, 90 + 160 * i, 480 + 20 * (i % 2), 0.7)
    spots = np.array([(300, 820), (760, 380), (820, 880), (240, 380), (300, 820)], float)
    k = min(int(u * 4), 3)
    f = seg(u * 4 - k, 0.45, 1)
    p = spots[k] + (spots[k + 1] - spots[k]) * f
    ring(a, *p, 70 + 6 * math.sin(u * 30), CORAL, 14)
    put(a, *p, "駅", 110, WHITE)
    top(a, "どこに置く？", 170)
    note(a, SKETCH, 60, 1046)
    return a


# ---- リニア中央新幹線
SHINAGAWA, KOFU, SUWA, INA, IIDA_, NAGOYA = (
    (139.7387, 35.6285), (138.568298, 35.662231), (138.114166, 36.039165), (137.955, 35.83), (137.821518, 35.515007), (136.8815, 35.1709))  # fmt: skip


def smooth(p, n=160):
    """点の列を、なめらかな線でつなぐ (Catmull-Rom)。"""
    p = np.array([p[0], *p, p[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n // (len(p) - 3))[:, None]
        a, b, c, d = p[i - 1 : i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack(out)


STRAIGHT = smooth([SHINAGAWA, KOFU, IIDA_, NAGOYA])
AROUND = smooth([SHINAGAWA, KOFU, SUWA, INA, IIDA_, NAGOYA])


def alps_map(u, j):
    near = j == 2
    cam = drift(fit(137.45, 35.25, 138.95, 36.30, (40, 260, 960, 990)) if near else fit(136.88, 35.0, 139.74, 36.2, (90, 260, 890, 1000)), u, 0.04)
    a = ground("rt-alps", cam)
    s, w = xy(cam, STRAIGHT), xy(cam, AROUND)
    mount = xy(cam, (138.20, 35.56))
    if j == 0:
        line(a, w, WHITE, 14, 1, DASH, False)
        line(a, s, CORAL, 28)
        run(a, s, u, WHITE)
        top(a, "なぜ山を貫く？", 150)
    elif j == 1:
        line(a, w, GREY, 14, 1, DASH, False)
        line(a, s, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.45))
        put(a, 490, 110, "短い", 165, CORAL, seg(u, 0.2, 0.32))
        put(a, 490, 255, "見積もりも低い", 115, CORAL, seg(u, 0.55, 0.68))
        if u > 0.45:
            run(a, s, (u - 0.45) / 0.55, WHITE)
    else:
        line(a, s, GREY, 14, 1, DASH, False)
        line(a, w, MINT, 30, 0.05 + 0.95 * seg(u, 0.02, 0.5))
        for q, n, t in ((KOFU, "甲府", 0.1), (SUWA, "諏訪", 0.25), (IIDA_, "飯田", 0.45)):
            c = xy(cam, q)
            k = seg(u, t, t + 0.12)
            for i, d in enumerate(crowd_dots(12, 4)):  # 街の家の印
                if k > 0:
                    box(a, *(c + d * 46 - 9), *(c + d * 46 + 9), WHITE)
            put(a, *(c + ((-120, -45) if n == "飯田" else (0, -110))), n, 115, WHITE, k)
        top(a, "街に近い", 190, MINT, seg(u, 0.3, 0.45))
        if u > 0.5:
            run(a, w, (u - 0.5) * 2, WHITE)
    if near:
        put(a, *(mount + (90, 90)), "南アルプス", 105, WHITE)
    else:
        put(a, *(mount + (10, 105)), "南アルプス", 100, WHITE)
        pin(a, s[0], "品川", 0, 90, 100, WHITE, 1, 24)
        pin(a, s[-1], "名古屋", 0, 95, 100, WHITE, 1, 24)
        pin(a, xy(cam, SUWA), "諏訪", 0, -80, 100, WHITE, 1, 22)
    note(a, "線は模式図", 60, 1036)
    return a


def alps(j, u):
    if j < 3:
        return alps_map(u, j)
    a = blank()
    if j in (3, 4):
        top(a, "346km" if j == 3 else "286km", 230, MINT if j == 3 else CORAL, seg(u, 0.4, 0.55) if j == 3 else seg(u, 0.25, 0.4))
        for y, v, n, c, q in ((410, 346, "諏訪を回る案", MINT, seg(u, 0.05, 0.55) if j == 3 else 1), (740, 286, "南アルプスを貫く案", CORAL, 0 if j == 3 else seg(u, 0.05, 0.4))):
            if n[0] == "諏" or j == 4:
                put(a, 60, y - 110, n, 94, WHITE, 1, "l")
            box(a, 60, y - 40, 930, y + 70, LAND)
            box(a, 60, y - 40, 60 + max(870 * v / 346 * q, 4), y + 70, c)
            if q > 0:
                coach(a, (60 + max(870 * v / 346 * q - 100, 100), y + 56), (1000, y + 56), 0.9, WHITE)
        if j == 3:
            put(a, 490, 755, "？", 110, GREY)
        x = 60 + 870 * ((u * 1.5) % 1)
        line(a, [(60, 950), (930, 950)], GREY, 10, halo=False)
        dot(a, x, 950, 18, WHITE)
        put(a, 60, 1015, "品川", 76, WHITE, 1, "l")
        put(a, 930, 1015, "名古屋", 76, WHITE, 1, "r")
        return a
    box(a, 0, 230, 485, 1080, mix(MINT, BG, 0.25))
    box(a, 495, 230, 1080, 1080, mix(CORAL, BG, 0.25))
    house(a, 100, 700, 1.0)
    box(a, 330, 560, 460, 700, HIGH)
    put(a, 395, 625, "駅", 90)
    line(a, [(40, 706), (470, 706)], GREY, 10, halo=False)
    person(a, 160 + 160 * ((u * 1.5) % 1), 700, 1.0)
    dot(a, 760, 580, 150, WHITE, 0)
    dot(a, 760, 580, 128, BG, 0)
    for r1, t in ((100, u * 14), (66, u * 2.4)):
        line(a, [(760, 580), (760 + r1 * math.sin(t), 580 - r1 * math.cos(t))], WHITE, 16, halo=False)
    put(a, 242, 850, "駅が近い", 100)
    put(a, 750, 850, "早く着く", 100)
    top(a, "どちらを選ぶ？", 150)
    note(a, SKETCH, 60, 1046)
    return a
