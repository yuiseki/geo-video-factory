"""昔の東京湾の上に住む人。根拠は projects/_ideas/edo-coastline-population/research/findings.md。"""

from kit import *

C_SEA = "国土交通省 土地履歴調査・令和2年国勢調査から計算"
C_MAP = "国土交通省 土地履歴調査を加工 ／ 県の形：国勢調査の境界データ"
S_SEA = f"""昔の海の範囲　国土交通省国土調査（土地分類基本調査、土地履歴調査）を加工 https://nlftp.mlit.go.jp/kokjo/inspect/landclassification/download.html
人口　「令和2年国勢調査」（総務省統計局、e-Stat）を加工
{S_PREF}"""

WORKS = {
    "edo-sea-people": dict(
        title="もしも東京湾が江戸時代の前のままなら、何人が海の上に住んでいる？",
        sub="東京湾 ｜ 1600年ごろの海岸線",
        head="海の上に何人？",
        lines=[
            ("もしも、東京湾が江戸時代の前のままなら、何人が海の上でしょうか？", "海が昔のままなら|何人が海の上？", C_MAP),
            ("国の調査から数えると、昔の海には、およそ150万人が住んでいます。", "昔の海の上に|およそ150万人", C_SEA),
            ("沖縄県に住む人の数と、ほとんど同じです。", "沖縄県の人口と|ほとんど同じ", C_SEA),
            ("いちばん多い区は江東区で、およそ37万人です。", "いちばん多いのは|江東区の37万人", C_SEA),
            ("ところが、明治より後に埋めた土地の7割には、人が住んでいません。", "新しい埋立地の|7割は人が住まない", C_SEA),
            ("では、銀座のある中央区は、何割の人が、昔の海の上でしょうか？", "銀座のある中央区|何割が海の上？", C_SEA),
        ],
        basis=["前提 (海岸線のデータは得られるか)", "計算の結果 本命 1,478,215 人 (population.csv で狭い案 1,422,828 と吉田新田の差から照合)", "計算の結果 参考: 沖縄県 1,467,480",
               "市区ごと 江東区 369,896、江戸川区 175,889、中央区 158,258", "年代ごとの違い 205 km2 のうち人のいるマスは 57.5 km2 (28 %)", "市区ごと 中央区 94 % (もう 1 本で答える)"],
        note="東京の低い土地の回 (lowland-population) と続けて出さない。",
        description=f"""東京湾の海岸線が1600年ごろのままだったら、昔の海の上に何人が住んでいるかを数えました。2020年の国勢調査で、およそ150万人です。

1600年ごろの海岸線は、国の調査による復元で、測量した地図ではありません。海と湿地の境ははっきりせず、小名木川の北の湿地（墨田区の南部、亀戸、大島）は、国の図では昔の海ですが、陸があったとする資料もあるので外しました。入れると、およそ175万人になります。人口は250mのマスを面積で分けた値で、数え方により123万〜176万人の幅があります。千葉県の市原市の南から富津市までは、データが無いので数えていません。区ごとの人数は、町丁ごとの人口から数えました。「明治より後」は、1909年ごろの地図より後に埋めた土地です。7割は、人の住むマスの外にある面積の割合です。

出典・素材
{S_SEA}""",
    ),
    "chuo-ward-sea": dict(
        title="銀座のある東京の中央区、住む人の何割が昔の海の上？",
        sub="東京都中央区 ｜ 1600年ごろの海",
        head="何割が海の上？",
        lines=[
            ("銀座のある東京の中央区は、何割の人が、昔の海の上でしょうか？", "東京の中央区|何割が海の上？", C_MAP),
            ("答えは、9割です。1600年ごろの海の範囲と、重ねました。", "住む人の9割が|昔の海の上", C_SEA),
            ("勝どき、晴海、月島は、ほぼ全部が、昔の海の上です。", "勝どきも晴海も|ほぼ全部が海", C_MAP),
            ("でも、日本橋の室町や、東京駅前の八重洲は、昔も陸でした。", "室町と八重洲は|昔からの陸", C_MAP),
            ("月島は、船の通り道を深く掘った土で、明治時代に生まれました。", "船の道を掘った土で|月島ができた", "遠藤毅（2004）地学雑誌113巻6号 ／ 模式図"),
            ("あなたの街は、江戸時代より前、陸でしょうか、海でしょうか？", "あなたの街は|昔の陸？昔の海？", "模式図"),
        ],
        basis=["前提", "市区ごと 中央区 158,258 (94 %)", "親の点検 (勝どき、晴海、月島、佃はほぼ 100 %)。by_chocho.csv で読み直した", "親の点検 (日本橋室町、八重洲は 0 %)", "埋立の年代と目的 月島 1883 年からの浚渫の土", "次の問い"],
        note="銀座は 37 % だけが昔の海。銀座を海の代表として見せない。",
        description=f"""東京都中央区に住む人の94%は、1600年ごろに海だった所に住んでいます（2020年の国勢調査）。勝どき、晴海、月島、佃は、ほぼ全部が昔の海です。日本橋室町や八重洲は、江戸前島と呼ばれる陸地の上にあります。銀座は、その陸と海の境目です。

1600年ごろの海岸線は、国の調査による復元で、測量した地図ではありません。縮尺5万分の1の調査なので、1軒ごとに海だったかどうかは分かりません。月島は、1883年からの東京湾の航路の工事で掘った土で生まれました。

出典・素材
{S_SEA}
月島の成り立ち　遠藤毅「東京都臨海域における埋立地造成の歴史」（地学雑誌113巻6号、2004年）""",
    ),
}


@lru_cache(None)
def sea(name):
    d = json.loads((HERE / "out/data/edo-coastline-population-sea.json").read_text())
    return [np.array(g) for g in d[name]]


BAY = fit(139.62, 35.28, 140.17, 35.75, (30, 60, 950, 1000))
CORE = fit(139.757, 35.638, 139.800, 35.698, (60, 50, 950, 1010))


def edo_sea_people(j, u):
    if j in (0, 1):
        cam = drift(BAY, u, 0.06)
        a = land(cam)
        q = 0.5 + 0.5 * math.sin(u * 13 - 1.5) if j == 0 else 1
        rings_on(a, cam, sea("bay"), mix(LAND, ICE, 0.15 + 0.75 * q))
        if j == 0:
            put(a, 620, 640, "東京湾", 130, ICE)
            put(a, 60, 110, "海が戻ると？", 120, WHITE, 1, "l")
            ask(a, 780, 850, 260, WHITE, seg(u, 0.1, 0.25), u)
        else:
            number(a, u, 150, "万人", 130, 250, MINT, pre="約", x=490)
            put(a, 620, 640, "昔の海", 130, ICE)
            note(a, "湿地まで入れると 約175万人")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0, 0.45)
        for x, c, name, v in ((270, ICE, "昔の海の上", 148), (710, GREY, "沖縄県", 147)):
            box(a, x - 130, 880 - 560 * q * v / 150, x + 130, 880, c)
            put(a, x, 950, name, 84)
            put(a, x, 240, f"{v}万人", 104, MINT if c == ICE else WHITE, seg(u, 0.3, 0.45))
        waves(a, 0, u, bottom=-20)
        line(a, [(60, 880), (930, 880)], GREY, 8, halo=False)
        for x in (270, 710):
            person(a, x, 870 - 10 * abs(math.sin(u * 14 + x)), 1.7, WHITE)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 100, "昔の海の上に住む人", 84, WHITE, 1, "l")
        hbars(a, u, [("江東区", 37.0, "37万人", MINT), ("江戸川区", 17.6, "18万人", ICE), ("中央区", 15.8, "16万人", ICE)], 260, 240, h=100, size=110, word=88, end=0.5)
        for i in range(4):
            person(a, 150 + 210 * i, 424 - 8 * abs(math.sin(u * 13 + i)), 0.6, BG)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 90, "明治より後の埋立地", 88, WHITE, 1, "l")
        cells(a, u, 100, 28, MINT, LAND, 10, 160, 165, 660, 0.0, 0.3, False)
        put(a, 490, 905, "7割は住む人なし", 104, CORAL, seg(u, 0.35, 0.5))
        note(a, "1マスは面積の1% ／ 1909年ごろより後")
        k = int(u * 40)
        for i in range(28, 100):
            if (i * 7 + k) % 19 == 0:
                box(a, 160 + 66 * (i % 10) + 6, 165 + 66 * (i // 10) + 6, 160 + 66 * (i % 10) + 60, 165 + 66 * (i // 10) + 60, "#77747d")
        return a
    a = blank()
    quiz(a, u, ["3割", "6割", "9割"], 380, 230, 150, head="中央区に住む人の")
    return a


SPOT = {"勝どき": (139.7750, 35.6580), "晴海": (139.7845, 35.6545), "月島": (139.7815, 35.6640)}


def chuo_ward_sea(j, u):
    if j == 1:
        a = blank()
        put(a, 490, 190, "9割", 330, MINT, seg(u, 0.05, 0.2))
        waves(a, 640, u, mix(WATER, BG, 0.25))
        for i in range(10):
            x, y = 110 + 188 * (i % 5), 710 + 240 * (i // 5)
            sea_ = i < 9
            person(a, x, y - (8 * abs(math.sin(u * 15 + i)) if sea_ else 0), 1.25, mix(GREY, ICE, seg(u, 0.05 + 0.04 * i, 0.12 + 0.04 * i)) if sea_ else GREY)
        put(a, 490, 420, "昔の海の上に住む", 104, ICE, seg(u, 0.35, 0.5))
        return a
    if j in (0, 2, 3):
        cam = drift(CORE, u, 0.04)
        a = land(cam)
        city(a, cam, "東京都", "中央区", HIGH if j else MINT)
        if j:
            b = land(cam)
            rings_on(b, cam, sea("now"), ICE)
            rings_on(b, cam, sea("core"), ICE)
            m = np.zeros((1080, 1080), np.uint8)
            for g in town("東京都", "中央区"):
                cv2.fillPoly(m, [np.round(xy(cam, g)).astype(np.int32)], 255)
            changed = np.abs(b.astype(int) - land(cam)).sum(2) > 6
            k = (m > 0) & changed
            a[k] = b[k]
        for g in town("東京都", "中央区"):
            line(a, xy(cam, np.vstack([g, g[:1]])), WHITE, 7, halo=False)
        if j == 0:
            put(a, 60, 100, "東京の中央区", 124, WHITE, 1, "l")
            put(a, *xy(cam, (139.7665, 35.6715)), "銀座", 92)
            ask(a, 760, 720, 320, WHITE, seg(u, 0.1, 0.25), u)
        elif j == 2:
            for i, (n, p) in enumerate(SPOT.items()):
                q, end = seg(u, 0.02 + 0.15 * i, 0.12 + 0.15 * i), (640, 960 - 160 * i)
                if q <= 0:
                    continue
                line(a, [xy(cam, p), end], WHITE, 7, q)
                dot(a, *xy(cam, p), 17 * max(q, 0.01), WHITE)
                put(a, 650, end[1], n, 104, WHITE, q, "l")
            put(a, 60, 110, "ほぼ全部、昔の海", 104, ICE, seg(u, 0.55, 0.68), "l")
        else:
            for i, (n, p) in enumerate({"室町": (139.7740, 35.6868), "八重洲": (139.7705, 35.6793)}.items()):
                put(a, *xy(cam, p), n, 100, WHITE, seg(u, 0.1 + 0.25 * i, 0.2 + 0.25 * i))
            put(a, 940, 760, "昔の海", 100, ICE, 1, "r")
            put(a, 60, 960, "昔からの陸", 124, HIGH, seg(u, 0.5, 0.65), "l")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.75)
        waves(a, 480, u, bottom=1080)
        # 海の底。左は船の道として深くなり、右は島になる
        deep = 760 + 150 * q
        top = 860 - 470 * q
        poly(a, [(0, 1080), (0, 780), (110, 780), (170, deep), (400, deep), (460, 780), (560, 780), (650, top), (900, top), (980, 780), (1080, 780), (1080, 1080)], BROWN)
        ship(a, 285, 470 + 6 * math.sin(u * 20), 1.35)
        for i in range(9):
            f = (u * 2.2 + i / 9) % 1
            if u < 0.8:
                dot(a, 300 + 470 * f, 640 - 330 * math.sin(math.pi * f) + 60 * (1 - f), 15, HIGH, 0)
        put(a, 285, 700, "船の道", 88, WHITE)
        put(a, 775, 250, "月島", 170, MINT, seg(u, 0.5, 0.68))
        if u > 0.6:
            house(a, 720, top, 0.7 * seg(u, 0.6, 0.72))
            house(a, 830, top, 0.7 * seg(u, 0.66, 0.78))
        note(a)
        return a
    a = blank()
    y = 700 + 130 * math.sin(u * 9)
    box(a, 0, 850, 1080, 1080, BROWN)
    for x, c in ((180, HIGH), (400, GREY), (620, HIGH)):
        house(a, x, 850, 1.35, c)
    b = a.copy()
    waves(b, y, u)
    cv2.addWeighted(b, 0.6, a, 0.4, 0, a)
    put(a, 60, 170, "陸？", 210, HIGH, 1, "l")
    put(a, 940, 170, "海？", 210, ICE, 1, "r")
    put(a, 490, 420, "あなたの街", 130, WHITE)
    note(a)
    return a
