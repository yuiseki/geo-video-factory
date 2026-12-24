"""仁宇布の「隣まで何キロ」と、美幸線のトロッコ。根拠は projects/_ideas/remotest-settlement/research/findings.md。"""

from kit import *

C_MESH = "令和2年国勢調査 250mメッシュから計算"
C_NEN = "美深町の年表"
S_MESH = "人口と人のいる場所　「令和2年国勢調査」250mメッシュ（総務省統計局、e-Stat）を加工"
S_NEN = "仁宇布の年表　美深町 https://town.bifuka.hokkaido.jp/cms/section/soumu/qlmcaj0000003y6f-att/qlmcaj0000003ybo.pdf"
S_TORO = "トロッコの客の数　https://kok.or.jp/publication/pdf/Chiikizukuri4_202502.pdf"
NIUPU = (142.573, 44.549)

WORKS = {
    "nearest-neighbour": dict(
        title="日本でいちばん隣の集落から遠い集落は、隣まで何キロ？",
        sub="10人以上の集落 ｜ 国勢調査で測る",
        head="隣まで何キロ？",
        lines=[
            ("日本でいちばん、隣から遠い集落は、隣まで、何キロでしょうか？", "隣から遠い集落|隣まで何キロ？", "模式図"),
            ("北海道の、にうぷという集落です。隣まで、12.8キロ。", "北海道の仁宇布|隣まで12.8キロ", C_MESH + " ／ 島を除く"),
            ("にうぷの人口は、59人。家と家の間は、牧草地です。", "仁宇布は59人|間には牧草地", C_MESH + " ／ 模式図"),
            ("ある年の冬には、合わせて19.4メートルもの雪が、降りました。", "ひと冬の雪|合計19.4m", C_NEN + "（1965年11月〜66年4月の新積雪の合計） ／ 模式図"),
            ("にうぷの学校には、留学の子どもが、延べ378人来ました。", "山村留学の子ども|のべ378人", "木材の業界団体の記事（2021年） ／ 模式図"),
            ("あなたの家から、いちばん近い隣の家まで、何メートルでしょうか？", "あなたの家は|隣まで何メートル？", "模式図"),
        ],
        basis=["計算 直線", "計算 仁宇布 59人、12.79 km / 親の点検", "計算 59人 / 弱い所 牧草地をはさんで離れている", "仁宇布の成り立ち 仁宇布駅 19.4 m", "学校 延べ378人", "(問いだけ)"],
        note="10人以上で、1km以内の家のまとまりを1つの集落と数えた時の答え。条件は上の小見出しと1行目の画に出している",
        description=f"""国勢調査で人が住む250m四方のマスを調べ、1km以内に続くまとまりを1つの集落と数えました。住む人が10人以上で、島を除くと、いちばん近い「ほかの人が住む所」までがいちばん遠いのは、北海道美深町の仁宇布（にうぷ）です。直線で12.8km、道のりでは約14kmあります。

10人より少ない所まで入れると、もっと遠い場所があります。家のまとめ方を800m以内にすると、答えは変わります。人口は2020年の数です。19.4mは、1965年11月から1966年4月に新しく積もった雪の合計で、雪がその高さまで積もったのではありません。

出典・素材
{S_MESH}
{S_NEN}
山村留学（2021年3月までの延べ人数）　https://woodplaza.or.jp/blog/9149
{S_PREF}""",
    ),
    "bikou-line": dict(
        title="廃止された北海道の鉄道に、なぜ1年で1万人も乗りに来た？",
        sub="北海道美深町 ｜ 美幸線の跡",
        head="なぜ1万人も来た？",
        lines=[
            ("廃止された北海道の鉄道に、なぜ、1年で1万人も来たのでしょう？", "廃止された鉄道に|なぜ1万人？", C_PREF),
            ("残した線路の上を、トロッコで、走ることができるからです。", "残した線路を|トロッコで走る", "地域づくりの雑誌（2025年2月） ／ 模式図"),
            ("びこう線は、100円かせぐのに、3233円かかりました。", "100円かせぐのに|3233円かかった", "1975年度の収支係数（国会答弁を整理した資料）"),
            ("美深の町長は、東京の銀座に出て、びこう線の切符を売りました。", "町長が銀座で|切符を売った", "北海道大学の論文 ／ 模式図"),
            ("そして線路を残してほしいと願い出たのは、地元に住む人たちでした。", "線路を残そうと|住む人が願った", "地域づくりの雑誌（2025年2月） ／ 模式図"),
            ("あなたの街に、列車の来なくなった線路は、残っているでしょうか？", "あなたの街に|線路の跡はある？", "模式図"),
        ],
        basis=["仕事と人の出入り 2023年度10,145人", "同 1998年7月に開業", "美幸線 収支係数 3,233", "美幸線 町長が銀座で仁宇布駅の切符を売った", "仕事と人の出入り 仁宇布自治会が線路の保存を町に求めた", "(問いだけ)"],
        note="1万人は2023年度 (10,145人)。別の季節は8,981人 (どの年かは未確認)。公開の時に「2023年度」と分かるように概要欄に書いた",
        description=f"""北海道美深町の美幸線（びこうせん）は、1964年に開業した21.2kmの路線で、1985年に廃止されました。線路の一部が残され、1998年7月からトロッコが走っています。2023年度の客は10,145人、別の季節は8,981人でした。

3233円は、1975年度に100円の収入を得るのにかかった費用（収支係数）です。線路を残すことは、仁宇布の自治会が町に求めました。地図の中の線は、駅と駅を結んだ目安です。

出典・素材
{S_TORO}
別の季節の客の数　https://dohoku.net/bifuka-torokko-okoku
収支係数　https://hokkaidodo.jp/abandoned-railways/bikou-line
銀座で売った切符　https://eprints.lib.hokudai.ac.jp/repo/huscap/all/66583/100Miyashita.pdf
{S_PREF}""",
    ),
}


@lru_cache(1)
def dots():
    return np.array(json.loads((HERE / "out/data/remotest-settlement-dots.json").read_text()))


def cow(a, x, y, s=1.0):
    box(a, x - 46 * s, y - 62 * s, x + 40 * s, y - 24 * s, WHITE)
    box(a, x + 34 * s, y - 80 * s, x + 66 * s, y - 50 * s, WHITE)
    box(a, x - 26 * s, y - 62 * s, x - 2 * s, y - 40 * s, BG)
    for d in (-38, -20, 16, 32):
        box(a, x + d * s - 4 * s, y - 26 * s, x + d * s + 4 * s, y, WHITE)


def nearest_neighbour(j, u):
    if j in (0, 5):
        a = blank()
        box(a, 0, 820, 1080, 1080, mix(BG, GREEN, 0.7))
        for i in range(30):
            dot(a, (i * 197) % 960 + 20, (i * 83) % 480 + 20, 3 + 2 * math.sin(u * 14 + i), WHITE, 0)
        if j == 0:
            house(a, 120, 850, 1.25)
            house(a, 860, 850, 1.25, HIGH, "#2f8f78")
            arrow(a, (215, 770), (770, 770), WHITE, 18, 0.12 + 0.88 * seg(u, 0.0, 0.6))
            put(a, 490, 560, "隣まで", 130, WHITE)
            put(a, 490, 330, "何キロ？", 230, MINT)
            run(a, [(120, 940), (860, 940)], (u * 1.4) % 1, CORAL, 0.12, 14)
            return a
        x = 560 + 270 * (0.5 - 0.5 * math.cos(u * 9))
        house(a, 230, 850, 1.7)
        house(a, x, 850, 1.7, HIGH, "#2f8f78")
        arrow(a, (365, 930), (x - 20, 930), WHITE, 16)
        put(a, 490, 170, "隣の家まで", 130, WHITE)
        put(a, 490, 400, "何メートル？", 150, MINT)
        return a
    if j == 1:
        cam = drift(fit(142.16, 44.30, 142.98, 44.86, (0, 60, 980, 1080)), u, 0.05)
        a = land(cam)
        for x, y in xy(cam, dots()):
            if -10 < x < 1090 and -10 < y < 1090:
                box(a, x - 9, y - 9, x + 9, y + 9, ICE)
        c = xy(cam, NIUPU)
        r1 = np.hypot(*(xy(cam, (NIUPU[0], NIUPU[1] + 12.8 / 111.13)) - c))
        ring(a, *c, max(r1 * seg(u, 0.05, 0.45), 14), CORAL, 11)
        dot(a, *c, 24, CORAL)
        put(a, c[0], c[1] - 80, "仁宇布", 110, WHITE)
        put(a, c[0], c[1] + 262, f"{12.8 * seg(u, 0.05, 0.45):.1f}km", 190, CORAL)
        put(a, 60, 85, "青は人が住む所", 84, ICE, 1, "l")
        note(a, "1km以内の家を1つの集落に数えた", 60, 1026)
        return a
    if j == 2:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
        mountain(a, 220, 560, 640, 260, mix(BG, GREEN, 0.55))
        mountain(a, 780, 560, 700, 330, mix(BG, GREEN, 0.65))
        box(a, 0, 555, 1080, 1080, GREEN)
        for x, y, s in ((130, 640, 0.75), (830, 660, 0.8), (470, 800, 1.0), (850, 1000, 1.25)):
            house(a, x, y, s)
        for i in range(5):
            cow(a, 110 + 150 * i + 22 * math.sin(u * 5 + i), 900 + 60 * (i % 2) - 150 * (i % 3 == 1), 1.0)
        number(a, u, 59, "人", y=180, size=300, start=0.02, end=0.4)
        put(a, 490, 385, "仁宇布に住む人", 100, WHITE)
        return a
    if j == 3:
        a = blank()
        h = 34 * 19.4  # 1 m = 34 px
        q = seg(u, 0.02, 0.48)
        box(a, 0, 960, 1080, 1080, LAND)
        for i in range(int(19.4 * q) + 1):
            t = min(1, 19.4 * q - i)
            if t > 0:
                box(a, 90, 960 - 34 * (i + t), 410, 960 - 34 * i - 3, WHITE)
        box(a, 605, 960 - 34 * 18, 835, 960, GREY)
        for i in range(18):
            x, y = 632 + 66 * (i % 3), 960 - 34 * 18 + 24 + 100 * (i // 3)
            box(a, x, y, x + 44, y + 52, HIGH if (int(u * 9) + i) % 5 else MINT)
        person(a, 510, 960, 34 * 1.65 / 142, CORAL)
        put(a, 490, 130, f"合計 {19.4 * q:.1f}m", 170, WHITE)
        put(a, 720, 270, "6階建て", 92, HIGH)
        for i in range(50):
            dot(a, (i * 137 + 30 * math.sin(u * 5 + i)) % 1080, (i * 211 + u * 800) % 950, 5 + i % 4, WHITE, 0)
        note(a, "新しく積もった分の合計（模式図）", 60, 1022)
        return a
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
    box(a, 0, 850, 1080, 1080, GREEN)
    box(a, 520, 520, 940, 860, BROWN)
    poly(a, [(490, 525), (970, 525), (730, 400)], CORAL)
    dot(a, 730, 480, 30, HIGH, 5)
    for i in range(3):
        box(a, 555 + 130 * i, 580, 645 + 130 * i, 670, HIGH)
    box(a, 680, 720, 780, 860, HIGH)
    number(a, u, 378, "人", y=180, size=280, start=0.02, end=0.45)
    for i in range(7):
        x = -60 + 130 * i + 260 * u
        if x < 900:
            y = 1010 - 14 * abs(math.sin(u * 20 + i))
            person(a, x, y, 0.95, (WHITE, MINT, ICE)[i % 3])
            box(a, x - 46, y - 82, x - 28, y - 36, CORAL)
    return a


def rails(a, y, u=0.0, weeds=0):
    """手前から見た線路 (横に走る)。"""
    for i in range(20):
        box(a, 10 + 56 * i, y - 6, 42 + 56 * i, y + 34, BROWN)
    line(a, [(0, y - 6), (1080, y - 6)], GREY, 16)
    for i in range(weeds):
        x = (i * 151) % 1040
        for k in (-1, 0, 1):
            line(a, [(x, y + 34), (x + 22 * k + 9 * math.sin(u * 13 + i), y - 50 - 30 * (i % 3))], GREEN, 9, halo=False)


def trolley(a, x, y, s=1.0, n=3, u=0.0):
    """屋根の無いトロッコと、乗る人。"""
    for i in range(n):
        person(a, x - 95 * s + 95 * s * i, y - 78 * s - 5 * abs(math.sin(u * 30 + i)), 0.95 * s, (WHITE, MINT, ICE)[i % 3])
    box(a, x - 165 * s, y - 105 * s, x + 165 * s, y - 34 * s, CORAL)
    box(a, x - 180 * s, y - 40 * s, x + 180 * s, y - 24 * s, HIGH)
    for d in (-105, 105):
        dot(a, x + d * s, y - 22 * s, 27 * s, GREY, 6)
        t = u * 40
        line(a, [(x + d * s - 20 * s * math.cos(t), y - 22 * s - 20 * s * math.sin(t)), (x + d * s + 20 * s * math.cos(t), y - 22 * s + 20 * s * math.sin(t))], BG, 5, halo=False)


def ticket(a, x, y, s=1.0):
    box(a, x - 230 * s, y - 120 * s, x + 230 * s, y + 120 * s, HIGH)
    for k in (-1, 1):
        dot(a, x + 230 * s * k, y, 34 * s, BG, 0)


def bikou_line(j, u):
    if j == 0:
        cam = drift(look("北海道", area=(50, 230, 950, 960)), u, 0.05)
        a = land(cam, {"北海道": mix(LAND, MINT, 0.25)})
        p = xy(cam, np.array([(142.343, 44.476), (142.45, 44.50), NIUPU]))
        line(a, p, CORAL, 14)
        pulse(a, p[1], u, WHITE, 62)
        put(a, p[1][0] - 20, p[1][1] - 115, "美幸線", 116, WHITE)
        put(a, 60, 105, "廃止された鉄道", 116, WHITE, 1, "l")
        put(a, 60, 905, "1万人が来た？", 130, MINT, seg(u, 0.35, 0.5), "l")
        return a
    if j == 1:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
        box(a, 0, 760, 1080, 1080, mix(BG, GREEN, 0.75))
        for i in range(9):
            tree(a, (150 * i - 560 * u) % 1350 - 120, 800, 1.7 + 0.35 * (i % 3), mix(GREEN, BG, 0.25 * (i % 2)))
        rails(a, 940)
        trolley(a, 420 + 60 * math.sin(u * 5), 935, 1.35, 3, u)
        number(a, u, 10145, "人", y=150, size=230, start=0.02, end=0.45)
        put(a, 490, 385, "2023年度のお客さん", 84, WHITE)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 105, "かせぐ", 92, WHITE, 1, "l")
        put(a, 930, 105, "100円", 130, MINT, 1, "r")
        dot(a, 460, 105, 44, MINT, 6)
        put(a, 60, 265, "かかる", 92, WHITE, 1, "l")
        q = seg(u, 0.05, 0.48)
        put(a, 930, 390, f"{3233 * q:,.0f}円", 190, CORAL, 1, "r")
        line(a, [(40, 205), (940, 205)], GREY, 7, halo=False)
        n = 32.33 * q
        for i in range(33):
            k = min(max(n - i, 0), 1)
            if k > 0:
                pie(a, 95 + 98 * (i % 9), 580 + 104 * (i // 9), 44, k, CORAL, LAND)
        if q == 1:
            k = int(u * 30) % 32
            ring(a, 95 + 98 * (k % 9), 580 + 104 * (k // 9), 48, WHITE, 7)
        note(a, "丸1つが100円", 60, 1000)
        return a
    if j == 3:
        a = blank()
        for i, h in enumerate((520, 640, 470, 580)):
            building(a, 120 + 245 * i, 880, 205, h, mix(GREY, BG, 0.35), HIGH if int(u * 9 + i) % 4 else MINT)
        box(a, 0, 875, 1080, 1080, LAND)
        put(a, 490, 110, "東京・銀座", 130, WHITE)
        person(a, 190, 1000, 2.0, MINT)
        y = 700 + 16 * math.sin(u * 13)
        q = seg(u, 0.05, 0.25)
        if q > 0.05:
            ticket(a, 600, y, 1.35 * q)
            put(a, 600, y - 62, "美幸線", 100, "#2f8f78", q)
            put(a, 600, y + 62, "切符", 120, "#2f8f78", q)
        for i in range(3):
            person(a, 960 - 90 * i - 160 * seg(u, 0.4 + 0.1 * i, 0.8), 1030, 1.1, WHITE)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, GREEN, 0.25))
        q = seg(u, 0.1, 0.45)
        rails(a, 940)
        for i in range(8):
            on = i < 8 * q
            y = 900 - 16 * abs(math.sin(u * 15 + i)) * on
            person(a, 90 + 112 * i, y, 1.45, MINT if on else GREY)
        put(a, 490, 180, "線路を", 170, WHITE)
        put(a, 490, 420, "残そう", 260, MINT, seg(u, 0.1, 0.25))
        return a
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.2))
    box(a, 0, 780, 1080, 1080, mix(BG, GREEN, 0.5))
    # 奥へ続く線路
    for i in range(12):
        f = (i / 12 + 0.12 * u) % 1
        z = f * f
        y, w = 560 + 520 * z, 40 + 380 * z
        line(a, [(490 - w, y), (490 + w, y)], BROWN, int(8 + 26 * z), halo=False)
    for k in (-1, 1):
        poly(a, [(490 + 26 * k, 560), (490 + 32 * k, 560), (490 + 330 * k, 1080), (490 + 290 * k, 1080)], GREY)
    for i in range(26):
        x = (i * 173) % 1040
        y = 800 + (i * 67) % 270
        for k in (-1, 0, 1):
            line(a, [(x, y), (x + 20 * k + 9 * math.sin(u * 13 + i), y - 85)], GREEN, 9, halo=False)
    ask(a, 490, 330, 420, WHITE, 1, u)
    put(a, 490, 95, "線路の跡は", 116, WHITE)
    return a
