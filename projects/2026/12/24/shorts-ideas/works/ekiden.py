"""駅伝のショート。台本と根拠は projects/_ideas/ekiden/。東海道の線は tokaido-post-town-stations と同じ物を使う。"""

from kit import *
from line_shapes import top

C_CODH = "昔の東海道：CODH"
S_CODH = "東海道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
T21 = "陸上競技のルーツをさぐる21"
T20 = "陸上競技のルーツをさぐる20"
relief("ekiden-kiso", 136.45, 34.90, 137.05, 35.28, zoom=12, high=500)
relief("ekiden-hamana", 137.35, 34.56, 137.95, 34.90, zoom=12, high=500)

WORKS = {
    "four-ferries": dict(
        title="日本で最初の駅伝は、なぜ途中で4回も船に乗った？",
        sub="京都〜東京 ｜ 1917年の駅伝",
        head="走るのに船で4回？",
        lines=[
            ("日本で最初の駅伝は、なぜ途中で4回も船に乗った？", "最初の駅伝|船に4回", f"{C_CODH} ／ 国勢調査の境界データ"),
            ("木曽川にも浜名湖にも、道の橋が無かったからです。", "道の橋が|無かった", f"長島の郷土史のページ ／ しずおか文化資源DB ／ 地理院タイル ／ OpenStreetMap"),
            ("走者は揖斐川、木曽川、浜名湖、天竜川を渡し船で越えました。", "川と湖を|船で越える", f"岡尾惠市「{T21}」 ／ {C_CODH}"),
            ("浜名湖の橋は、嵐で落ちて、渡し船に戻っていました。", "橋は嵐で落ち|船に戻った", "しずおか文化資源データベース ／ 模式図"),
            ("船の時間は前もって決め、先に着いた走者は岸で待ちました。", "先に着いても|岸で待つ", f"岡尾惠市「{T21}」 ／ 模式図"),
            ("あなたの町の川は、橋の前、どう渡っていた？", "橋ができる前|どう渡った？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "owari_nagasima.html「それまで船運に頼っていた国道１号線の前ヶ須・桑名間が直線道路で結ばれることとなった」 ／ hamana_shizuoka.html「再び渡船に戻ってしまいます」",
            "tsukuba21.md「揖斐川、木曾川、浜名湖今切、天龍川の４か所は「渡し船」で渡らねばならなかったのです」",
            "hamana_shizuoka.html「明治32年（1899年）の暴風雨により落橋し、再び渡船に戻ってしまいます」",
            "tsukuba21.md「各チームが公平になるようあらかじめ実地で査定しておき、対岸に着いた選手を所定の時間まで待機させた」",
            "見た人への問い",
        ],
        note="「4か所とも橋が無かった」と言わない。天竜川には明治から木の橋があり、渡し船だった理由は確かめられていない。理由を言うのは木曽川と浜名湖だけ。鉄道の橋は既にあったので「道の橋」と言う。総距離は資料で割れるので台詞で言わない。",
        description=f"""1917年（大正6年）4月27日から29日まで、京都の三条大橋から東京の上野不忍池まで、23の区間を走りついだ大会の話です。渡し船で越えた4か所は、揖斐川、木曽川、浜名湖の今切、天竜川です。天竜川にはこの前から木の橋もあり、この時に船で渡った理由は確かめられていません。総距離は、当時の新聞の発表で507キロ、後の研究で514から516キロと、資料で違います。地図の線は江戸時代の東海道に、桑名と名古屋の間の陸の道を足した目安で、走った道そのものではありません。岸と船と橋の絵は模式図です。

出典・素材
長島の郷土史のページ「尾張大橋」　https://www5c.biglobe.ne.jp/~ito/nagasima/owarioohasi.html
しずおか文化資源データベース「浜名橋」　https://artscouncil-shizuoka.jp/culture-resource-db/detail.php?id=1474
岡尾惠市「陸上競技のルーツをさぐる21」　https://tsukuba-ac-ob.com/kiko/okao_20190115/
ランニング学会「駅伝誕生100年」　https://e-running.net/0380cafe_no25.html
{S_CODH}
{S_PREF}
川の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "what-eki": dict(
        title="駅伝の「駅」は、何の駅？",
        sub="駅伝 ｜ 名前の由来",
        head="何の駅のこと？",
        lines=[
            ("駅伝の駅は、何の駅？", "駅伝の「駅」|何の駅？", "模式図"),
            ("電車の駅ではなく、馬を乗りかえる場所です。", "馬を替える|場所だった", "豊橋市美術博物館「古代・中世の東海道」 ／ 模式図"),
            ("古代の道には、およそ16キロごとに駅があり、使者が馬を替えて走りました。", "約16キロごとに|馬を替える", "豊橋市美術博物館「古代・中世の東海道」 ／ 模式図"),
            ("1917年の大会は、はじめマラソンリレーという名前でした。", "最初の名前は|マラソンリレー", f"レファレンス協同データベース ／ {C_CODH}"),
            ("武田千代三郎が、古い書物の言葉から駅伝をすすめました。", "古い言葉から|「駅伝」へ", f"岡尾惠市「{T20}」 ／ {C_CODH}"),
            ("あなたの近くに、駅やシュクのつく地名はある？", "「駅」や「宿」|近くにある？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "toyohashi_kodai.txt「駅馬が乗り継がれ」",
            "toyohashi_kodai.txt「駅路には 30 里（約 16km）ごとに駅家が設けられて」",
            "crd.html「「奠都記念マラソン・リレーの快挙」という見出しで、この段階ではまだ「駅伝」という名称は用いられていない」",
            "tsukuba20.md「武田氏は「宿場宿場を伝わって來るのなら、東海道を使うことでもあるし、『驛傳』というのはどうだろうか？」 ／ erunning25.md「土岐善麿氏が大会顧問である武田千代三郎（50歳：皇學館館長、日本体育協会副会長）氏に相談したところ」",
            "見た人への問い",
        ],
        note="名前を付けた人は資料で割れる (武田千代三郎、土岐善麿、2人)。「すすめた」までにする。武田の手紙は「宿場宿場を伝わって来る」とも書くので、古代の駅だけが由来とは言い切らない。「駅伝」の字が日本書紀にある、とは言わない (確かめていない)。",
        description=f"""「駅」という字は、電車ができるより前から、道の途中で馬を替える場所を指していました。古代の国の道には、30里（約16キロ）ごとに駅家（うまや）が置かれました。1917年の大会は、2月の新聞では「マラソン・リレー」と書かれ、3月1日の紙面で「駅伝」の名前に決まりました。武田千代三郎は、宿場を伝わって来ることと、古い書物にある言葉から「駅伝」をすすめたと伝えられています。名付けた人は、主催した新聞社の土岐善麿とする資料もあります。地図の線は江戸時代の東海道の目安です。駅、馬、道の絵は模式図です。

出典・素材
豊橋市美術博物館「古代・中世の東海道」資料　https://toyohashi-bihaku.jp/wp-content/uploads/2026/07/080721%E5%8F%A4%E4%BB%A3%E3%83%BB%E4%B8%AD%E4%B8%96%E3%81%AE%E6%9D%B1%E6%B5%B7%E9%81%93%E3%80%80%E8%B3%87%E6%96%99%EF%BC%88%E5%A0%B1%E9%81%93%E7%94%A8%EF%BC%89.pdf
レファレンス協同データベース　https://crd.ndl.go.jp/reference/entry/index.php?id=1000048179&page=ref_view
岡尾惠市「陸上競技のルーツをさぐる20」　https://tsukuba-ac-ob.com/kiko/okao_20190108/
ランニング学会「駅伝誕生100年」　https://e-running.net/0380cafe_no25.html
{S_CODH}
{S_PREF}""",
    ),
}


# ---- 1917 年の道 (目安)
FERRY = {"揖斐川": (136.705, 35.072), "木曽川": (136.735, 35.098), "浜名湖": (137.572, 34.694), "天竜川": (137.797, 34.735)}


@lru_cache(1)
def road():
    """京都から上野。熱田と桑名の間の海の線は、長島を通る陸の線に替える。"""
    p = np.array(json.loads((HERE / "out/data/tokaido-post-town-stations-lines.json").read_text())["road"])[::-1]
    sea = (p[:, 0] > 136.70) & (p[:, 0] < 136.905)
    i = np.where(sea)[0]
    land_way = [(136.69, 35.064), (136.705, 35.072), (136.72, 35.088), (136.735, 35.098), (136.80, 35.118), (136.86, 35.122)]
    return np.vstack([p[: i[0]], land_way, p[i[-1] + 1 :], [(139.7722, 35.6985), (139.7707, 35.7105)]])


@lru_cache(1)
def rivers():
    return {k: [np.array(v) for v in vs] for k, vs in json.loads((HERE / "out/data/ekiden-rivers.json").read_text()).items()}


def flows(a, cam, names, w, color=ICE):
    for n in names:
        for v in rivers()[n]:
            line(a, xy(cam, v), color, w, halo=False)


def runner(a, x, y, s, u, color=CORAL, go=True):
    """横向きに走る人。たすきを掛ける。"""
    t = math.sin(u * 60) if go else 0.15
    P = lambda dx, dy: (x + dx * s, y + dy * s)  # noqa: E731
    lean = 14 if go else 0
    for k in (1, -1):
        line(a, [P(0, -70), P(34 * t * k + 8, -36), P(52 * t * k - (16 if go else 0), 0)], color, int(max(8, 17 * s)), halo=False)
    for k in (1, -1):
        line(a, [P(lean, -128), P(lean - 30 * t * k, -100), P(lean - 30 * t * k + 30, -88)], color, int(max(6, 12 * s)), halo=False)
    line(a, [P(0, -70), P(lean, -132)], color, int(max(10, 32 * s)), halo=False)
    line(a, [P(lean - 14, -134), P(12, -80)], WHITE, int(max(4, 9 * s)), halo=False)
    dot(a, *P(lean + 6, -168), 23 * s, color, 0)


def horse(a, x, y, s, u, color=BROWN, go=True):
    t = math.sin(u * 50) if go else 0.0
    P = lambda dx, dy: (x + dx * s, y + dy * s)  # noqa: E731
    for dx, k in ((-62, 1), (-46, -1), (50, -1), (64, 1)):
        line(a, [P(dx, -70), P(dx + 20 * t * k, -36), P(dx + 38 * t * k, 0)], color, int(max(6, 15 * s)), halo=False)
    poly(a, [P(-82, -118), P(70, -118), P(82, -96), (x + 74 * s, y - 62 * s), P(-76, -62), P(-88, -92)], color)
    poly(a, [P(44, -116), P(80, -84), P(128, -168), P(104, -186)], color)
    poly(a, [P(98, -190), P(118, -192), P(172, -148), P(160, -130), P(112, -150)], color)
    poly(a, [P(102, -186), P(110, -212), P(120, -186)], color)
    line(a, [P(-82, -110), P(-112, -84 + 8 * t), P(-116, -46)], color, int(max(6, 13 * s)), halo=False)
    line(a, [P(56, -126), P(96, -186)], BG, int(max(4, 9 * s)), halo=False)


def rider(a, x, y, s, u, color=BROWN, go=True):
    horse(a, x, y, s, u, color, go)
    poly(a, [(x - 26 * s, y - 112 * s), (x + 20 * s, y - 112 * s), (x + 26 * s, y - 186 * s), (x - 14 * s, y - 186 * s)], WHITE)
    dot(a, x + 10 * s, y - 210 * s, 23 * s, WHITE, 0)


def whole(u, s=0.04, area=(40, 330, 950, 800)):
    cam = drift(fit(135.5, 34.35, 140.0, 35.95, area), u, s)
    a = land(cam)
    return cam, a, xy(cam, road())


def four_ferries(j, u):
    if j == 0:
        cam, a, p = whole(u)
        line(a, p, GREY, 9)
        f = 0.06 + 0.94 * seg(u, 0.0, 0.85)
        line(a, p, MINT, 15, f)
        here = cut(p, 0, f)[-1]
        put(a, 60, 125, "京都 → 東京", 140, WHITE, 1, "l")
        k = 0
        for i, q in enumerate(xy(cam, list(FERRY.values()))):
            if here[0] >= q[0]:
                k += 1
                x, y = (210, 320, 500, 620)[i], (900, 760, 900, 760)[i]
                line(a, [q, (x, y - 70)], ICE, 6)
                dot(a, *q, 15, ICE)
                ship(a, x, y + 5 * math.sin(u * 20 + i), 0.62)
        dot(a, *here, 24, CORAL)
        put(a, 930, 275, f"船 {k}回", 160, CORAL, 1, "r")
        return a
    if j == 1:
        first = u < 0.42
        t = u / 0.42 if first else (u - 0.42) / 0.58
        if first:
            cam = drift(fit(136.60, 34.98, 136.86, 35.19, (0, 220, 1000, 1030)), t, 0.05)
            a = ground("ekiden-kiso", cam)
            flows(a, cam, ("揖斐川", "長良川"), 20, WATER)
            flows(a, cam, ("木曽川",), 34)
            gaps = [("木曽川", FERRY["木曽川"], 0.0065)]
        else:
            cam = drift(fit(137.46, 34.62, 137.70, 34.80, (0, 220, 1000, 1030)), t, 0.05)
            a = ground("ekiden-hamana", cam)
            water(a, cam, ICE)
            gaps = [("浜名湖", FERRY["浜名湖"], 0.018)]
        name, c, w = gaps[0]
        p = road()
        near = p[(p[:, 0] > c[0] - 0.4) & (p[:, 0] < c[0] + 0.4)]
        fine = cut(near, 0, 1)
        fine = np.column_stack([np.interp(np.linspace(0, 1, 1500), np.linspace(0, 1, len(fine)), fine[:, k]) for k in (0, 1)])
        west, east = fine[fine[:, 0] < c[0] - w], fine[fine[:, 0] > c[0] + w]
        west, east = xy(cam, west), xy(cam, east)
        line(a, west, WHITE, 20)
        line(a, east, WHITE, 20)
        line(a, [west[-1], east[0]], CORAL, 12, 1, DASH)
        m = (west[-1] + east[0]) / 2
        cross(a, *m, 62, CORAL, seg(t, 0.15, 0.4))
        v = west[west[:, 0] > -20]
        run(a, v, min(1, t * 1.15), MINT)
        put(a, 490, m[1] - 190, name, 130, ICE)
        top(a, "道の橋が無い", 150, CORAL, 1 if not first else seg(t, 0.1, 0.35))
        return a
    if j == 2:
        cam = drift(fit(136.45, 34.45, 138.05, 35.35, (40, 130, 950, 640)), u, 0.04)
        a = land(cam)
        flows(a, cam, ("揖斐川", "木曽川", "天竜川"), 8, WATER)
        p = xy(cam, road())
        line(a, p, GREY, 9)
        x0, x1 = 136.5, 138.0
        rr = road()
        v = xy(cam, rr[(rr[:, 0] > x0) & (rr[:, 0] < x1)])
        f = max(0.02, seg(u, 0.05, 0.92))
        line(a, v, MINT, 15, f)
        here = cut(v, 0, f)[-1]
        for i, (n, q) in enumerate(FERRY.items()):
            q = xy(cam, q)
            on = here[0] >= q[0] - 3
            x, y = (250, 720)[i % 2], (770, 930)[i // 2]
            put(a, x, y, n, 128, ICE if on else GREY)
            dot(a, *q, 20 if on else 12, CORAL if on else WHITE)
            if on and here[0] - q[0] < 70:
                pulse(a, q, u, CORAL, 40)
        ship(a, here[0], here[1] - 40, 0.55)
        put(a, 60, 105, "1917年", 130, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        waves(a, 720, u)
        fell = seg(u, 0.3, 0.52)
        for x in range(190, 900, 130):
            k = 1 if 320 < x < 780 else 0
            box(a, x - 12, 610 + 260 * fell * k, x + 12, 800 + 260 * fell * k, BROWN)
        for i, x in enumerate(range(180, 860, 110)):
            k = 1 if 2 <= i <= 4 or (i == 1 and fell > 0.5) else 0
            d = fell * k
            poly(a, [(x, 590 + 340 * d), (x + 112, 590 + 340 * d + 50 * d), (x + 112, 620 + 340 * d + 50 * d), (x, 620 + 340 * d)], HIGH)
        waves(a, 850, u + 0.3, mix(WATER, BG, 0.25))
        poly(a, [(0, 600), (190, 600), (230, 1080), (0, 1080)], GREEN)
        poly(a, [(1080, 600), (880, 600), (840, 1080), (1080, 1080)], GREEN)
        if u > 0.16 and u < 0.56:  # 雨と風
            for i in range(26):
                x, y = (i * 173 + u * 2600) % 1150 - 40, (i * 97 + u * 3300) % 640 + 190
                line(a, [(x, y), (x + 26, y + 46)], ICE, 5, halo=False)
        if u > 0.55:
            ship(a, 300 + 480 * seg(u, 0.55, 1), 742 + 6 * math.sin(u * 22), 0.95)
        year = "1881年 橋" if u < 0.22 else "1899年 嵐" if u < 0.55 else "また渡し船"
        put(a, 490, 130, year, 150, WHITE if u < 0.22 else CORAL if u < 0.55 else MINT)
        put(a, 490, 290, "浜名湖", 110, ICE)
        note(a)
        return a
    if j == 4:
        a = blank()
        waves(a, 800, u)
        poly(a, [(430, 760), (1080, 760), (1080, 1080), (470, 1080)], GREEN)
        ship(a, 110 + 250 * seg(u, 0, 0.25), 822 + 5 * math.sin(u * 22), 1.0)
        t = seg(u, 0.25, 0.8)
        for k in range(36):  # 待ち時間の輪
            g = 2 * math.pi * k / 36 - math.pi / 2
            on = k < 36 * t
            dot(a, 690 + 165 * math.cos(g), 400 + 165 * math.sin(g), 14, MINT if on else GREY, 0)
        g = 2 * math.pi * t - math.pi / 2
        line(a, [(690, 400), (690 + 120 * math.cos(g), 400 + 120 * math.sin(g))], WHITE, 16, halo=False)
        if u < 0.25:
            runner(a, 110 + 250 * seg(u, 0, 0.25), 770, 0.9, 0, CORAL, False)
        elif u < 0.8:
            runner(a, 560 + 40 * seg(u, 0.25, 0.32), 760, 1.15, u, CORAL, u < 0.32)
        else:
            runner(a, 600 + 300 * (u - 0.8) / 0.2, 760, 1.15, u, CORAL)
        put(a, 490, 125, "岸で待つ" if u < 0.8 else "時間です、出発", 150 if u < 0.8 else 120, WHITE if u < 0.8 else MINT)
        note(a)
        return a
    a = blank()
    poly(a, [(330, 0), (720, 0), (640, 1080), (240, 1080)], WATER)
    for i in range(12):
        y = (i * 97 + u * 420) % 1130 - 30
        x = 540 - y * 0.09 + 90 * math.sin(i * 2.1)
        line(a, [(x - 50, y), (x + 50, y)], ICE, 6, halo=False)
    for x in (110, 850):
        house(a, x, 480 if x < 500 else 560, 1.1)
        tree(a, x + 20, 960, 1.1)
    line(a, [(0, 640), (290, 640)], HIGH, 26, halo=False)
    line(a, [(680, 640), (1080, 640)], HIGH, 26, halo=False)
    ship(a, 385 + 200 * (0.5 - 0.5 * math.cos(u * 6.28)), 660, 0.8)
    top(a, "橋の前は？", 170)
    ask(a, 480, 400, 260, WHITE, 1, u)
    note(a)
    return a


def what_eki(j, u):
    if j == 0:
        a = blank()
        put(a, 490, 300, "駅伝", 400, WHITE)
        ring(a, 300, 300, 205 + 9 * math.sin(u * 18), CORAL, 14)
        line(a, [(0, 880), (1080, 880)], GREY, 14, halo=False)
        for x in range(-40, 1080, 90):
            box(a, x + 20, 890, x + 50, 915, GREY)
        x = -420 + 1100 * seg(u, 0, 0.9)
        for k in range(2):
            box(a, x + 330 * k, 720, x + 315 + 330 * k, 868, MINT)
            for i in range(4):
                box(a, x + 24 + 330 * k + 72 * i, 748, x + 72 + 330 * k + 72 * i, 800, BG)
        ask(a, 830, 660, 300, CORAL, 1, u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.12, 0.3)
        box(a, 60, 120, 430, 300, mix(MINT, BG, 0.35 * q))
        for i in range(4):
            box(a, 90 + 82 * i, 150, 145 + 82 * i, 215, BG)
        put(a, 700, 210, "電車", 170, GREY if q > 0.5 else WHITE)
        cross(a, 245, 210, 105, CORAL, q, 26)
        line(a, [(0, 900), (1080, 900)], GREEN, 30, halo=False)
        for x in (620, 900):  # 馬小屋
            box(a, x - 10, 590, x + 10, 890, BROWN)
        poly(a, [(540, 600), (980, 600), (900, 490), (620, 490)], HIGH)
        t = seg(u, 0.35, 0.95)
        horse(a, 760, 888, 1.05, u, WHITE if t < 0.5 else BROWN, False)
        if t < 0.5:
            rider(a, 60 + 560 * t, 888, 1.15, u, BROWN, True)
        else:
            rider(a, 760 + 560 * (t - 0.5), 888, 1.15, u, WHITE, True)
        put(a, 270, 480, "馬の駅", 150, MINT, seg(u, 0.4, 0.55))
        note(a)
        return a
    if j == 2:
        a = blank()
        n, d = 4, 560
        f = u * 2.6  # 何番目の駅まで来たか
        off = f * d - 380
        line(a, [(0, 800), (1080, 800)], HIGH, 34, halo=False)
        for k in range(-1, 6):
            x = k * d - off
            if -250 < x < 1300:
                box(a, x - 75, 640, x + 75, 782, BROWN)
                poly(a, [(x - 105, 645), (x + 105, 645), (x + 60, 560), (x - 60, 560)], MINT)
                if 60 < x < 915:
                    put(a, x, 712, "駅", 96, WHITE)
                if -60 < x + d / 2 < 1140:
                    line(a, [(x + 110, 880), (x + d - 110, 880)], WHITE, 8, halo=False)
        rider(a, 380, 796, 0.95, u, (BROWN, WHITE, CORAL)[int(f) % 3], True) if f % 1 > 0.1 or f < 0.1 else rider(a, 380, 796, 0.95, 0, ICE, False)
        number(a, u, 16, "キロごと", 220, 300, MINT, pre="約", end=0.25, unit_size=110)
        put(a, 490, 970, "着くたびに、馬を替える", 82, WHITE)
        note(a, x=60, y=420)
        return a
    if j in (3, 4):
        cam, a, p = whole(u, 0.04, (40, 400, 950, 860))
        if j == 3:
            line(a, p, GREY, 9)
            line(a, p, ICE, 15, max(0.02, seg(u, 0.05, 0.7)))
            run(a, p, u, CORAL)
            put(a, 490, 120, "1917年", 130, WHITE)
            put(a, 490, 290, "マラソン・リレー", 112, ICE)
        else:
            line(a, p, MINT, 15)
            q = seg(u, 0.4, 0.55)
            if q < 0.5:
                put(a, 490, 200, "マラソン・リレー", 112, GREY)
            else:
                put(a, 490, 200, "駅伝", 300, MINT)
            z = cut(p, 0, 1)
            for i in range(9):  # たすきが道の上を渡っていく
                dot(a, *cut(p, 0, 0.001 + 0.998 * i / 8)[-1], 20, WHITE if i <= u * 9 else GREY)
            run(a, z, u, CORAL)
        put(a, 60, 960, "京都", 110, WHITE, 1, "l")
        put(a, 930, 960, "東京", 110, WHITE, 1, "r")
        return a
    a = blank()
    for i, (n, x, y) in enumerate((("新宿", 250, 330), ("原宿", 710, 480), ("？駅", 250, 700), ("？宿", 710, 850))):
        q = seg(u, 0.1 * i, 0.1 * i + 0.1)
        b = 7 * math.sin(u * 14 + i)
        if q > 0:
            box(a, x - 190, y - 105 + b, x + 190, y + 105 + b, LAND)
            put(a, x - 78, y + b, n[0], 150, WHITE, q)
            put(a, x + 78, y + b, n[1], 150, MINT, q)
    top(a, "近くにある？", 140)
    return a
