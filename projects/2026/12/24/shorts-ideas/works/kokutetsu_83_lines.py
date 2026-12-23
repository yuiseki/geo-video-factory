"""国鉄が手放した 83 の路線。根拠は projects/_ideas/kokutetsu-83-lines/research/findings.md。"""

from kit import *

C_LINE = "線の位置：国土数値情報（鉄道）ほか（消えた線は駅を結んだ目安） ／ 県の形：国勢調査の境界データ"
C_KOKU = "国土交通省の資料と各社の案内から集計（2026年12月23日）"
C_STAT = "国土交通省 鉄道統計年報（2023年度） ／ 国鉄の値は1977〜79年度の平均"
S_KOKU = "83の路線の数　国土交通省 https://www.mlit.go.jp/tetudo/content/001464075.pdf"
S_STAT = "2023年度のお客の数　国土交通省 鉄道統計年報 https://www.mlit.go.jp/tetudo/tetudo_tk1_000074.html"
S_N02 = "線の位置　国土数値情報（鉄道 N02-25、国土交通省）を加工、消えた線はウィキデータなどの駅の位置を結んだ目安"

WORKS = {
    "eighty-three": dict(
        probe="",
        title="国鉄が手放した83の路線のうち、列車が残ったのはいくつ？",
        sub="全国の赤字の線路 ｜ 1980年代",
        head="いくつ残った？",
        lines=[
            ("国鉄が手放した83の路線で、列車が残った線は、いくつある？", "国鉄が手放した83線|いくつ残った？", C_LINE),
            ("2026年の時点で30本です。45本はバスになりました。", "列車が走るのは30本|45本はバスに", C_KOKU),
            ("北海道では22本が選ばれて、列車が残る線は、1本もありません。", "北海道の22本は|1本も残らず", f"国土交通省の資料などから集計（2026年12月） ／ {C_LINE}"),
            ("お客が多くても、残るとは限りません。島根の大社線はバスです。", "お客が多くても|大社線はバスに", "国の選定の時のお客の数（1977〜79年度の平均、二次資料）"),
            ("秋田の角館線は、お客が大社線の10分の1ほどでも、残りました。", "角館線は10分の1でも|列車が残った", "国の選定の時のお客の数（1977〜79年度の平均、二次資料）"),
            ("あなたの街には、国鉄が手放した線路が、あったでしょうか？", "あなたの街にも|あった？", C_LINE),
        ],
        basis=["題の答え (83 本)", "題の答え (30、運休中 1、後で廃止 7、バス 45)", "北海道と九州 (22 本、いま 0 本)", "残った 38 本とバスになった 45 本の比べ (大社線 2,661 人)", "同じ節 (角館線 284 人)", "trial/03_geometry.py の線の形"],
        note="公開の直前に、30 本の運行を確かめ直す (とくに信楽、甘木、いすみ、平成筑豊の 3 本)。",
        description=f"""1980年代に国鉄が手放した83の路線（特定地方交通線、3,157km）の行き先を数えました。2026年12月23日の時点で、列車が走るのは30本、全線で運休中が1本（いすみ鉄道）、鉄道で残ったあとに廃止されたのが7本、手放された時にバスになったのが45本です。

一部の区間だけ走る線も、走る線に数えました。お客の数は、国が路線を選んだ時の、1kmあたり1日の人数です。大社線は2,661人、角館線は284人でした。角館線は、となりの阿仁合線と線路がつながり、秋田内陸線になりました。路線ごとの人数は二次資料によります。

出典・素材
{S_KOKU}
{S_N02}
{S_PREF}""",
    ),
    "amagi-line": dict(
        probe="",
        title="国鉄が手放した福岡県の甘木線、お客は何倍に増えた？",
        sub="福岡県と佐賀県 ｜ 甘木鉄道",
        head="お客は何倍に？",
        lines=[
            ("国鉄が手放した福岡県の甘木線、お客は、何倍に増えた？", "国鉄が手放した甘木線|お客は何倍に？", "模式図"),
            ("約3倍です。653人が1926人になりました。", "653人から1926人|およそ3倍", C_STAT),
            ("列車は、国鉄のころの1日7往復から、32往復に増えました。", "1日7往復から|32往復へ", "国会会議録（1986年10月20日 衆議院）"),
            ("でも、国鉄の線を継いだ26の会社で、お客が増えたのは4社だけ。", "26の会社のうち|増えたのは4社", C_STAT),
            ("同じ区間のまま増えたのは、甘木鉄道と、三重県の伊勢鉄道だけです。", "同じ区間で増えたのは|甘木と伊勢だけ", f"鉄道統計年報（2023年度） ／ {C_LINE}"),
            ("北海道の白糠線はバスになり、7つの駅が、いくつの停留所になった？", "白糠線の7つの駅は|いくつの停留所に？", "運輸白書（昭和58年） ／ 模式図"),
        ],
        basis=["切り離されたあとの客の数 (653 から 1,926)", "切り離されたあとの客の数", "切り離されたあとの客の数 (7 往復から 32 往復)", "切り離されたあとの客の数 (26 社のうち 4 社)", "切り離されたあとの客の数 (甘木鉄道と伊勢鉄道)", "転換のお金 (白糠線、7 駅が 29 の停留所。答えは概要欄)"],
        note="",
        description=f"""国鉄の甘木線は、1986年に甘木鉄道になりました。1kmあたり1日のお客は、1977〜79年度の平均653人から、2023年度の1,926人へ、2.95倍に増えました。列車は1日7往復から32往復に増えています。ただし、列車を増やしたからお客が増えた、とは言い切れません。

国鉄を離れた線を引き継いだ26の会社のうち、お客が増えたのは、甘木鉄道、伊勢鉄道、愛知環状鉄道、阿武隈急行の4社です。あとの2社は、線路が延びたあとの全線の数字です。北海道の白糠線は、1983年にバスになり、7つの駅が29の停留所になりました。

出典・素材
{S_STAT}
国会会議録検索システム https://kokkai.ndl.go.jp/txt/110704971X00719861020/438
運輸白書 https://www.mlit.go.jp/hakusyo/transport/shouwa58/ind010601/005.html
{S_N02}
{S_PREF}""",
    ),
}


@lru_cache(1)
def data():
    d = json.loads((HERE / "out/data/kokutetsu-83-lines-lines.json").read_text())
    return [(x["name"], x["pref"], x["now"], [np.array(c, float) for c in x["lines"]]) for x in d]


def tram(a, x, y, s=1.0, color=MINT):
    """1 両の気動車。x は真ん中、y はレール。"""
    box(a, x - 170 * s, y - 150 * s, x + 170 * s, y - 24 * s, color)
    box(a, x - 158 * s, y - 166 * s, x + 158 * s, y - 148 * s, GREY)
    box(a, x - 170 * s, y - 62 * s, x + 170 * s, y - 44 * s, WHITE)
    for k in range(5):
        box(a, x + (-146 + 62 * k) * s, y - 128 * s, x + (-102 + 62 * k) * s, y - 80 * s, BG)
    for k in (-110, -64, 64, 110):
        dot(a, x + k * s, y - 16 * s, 16 * s, GREY, 0)


def bus(a, x, y, s=1.0, color=CORAL):
    """路線バス。x は真ん中、y は道。"""
    box(a, x - 170 * s, y - 165 * s, x + 170 * s, y - 28 * s, color)
    for k in range(4):
        box(a, x + (-150 + 72 * k) * s, y - 145 * s, x + (-90 + 72 * k) * s, y - 92 * s, BG)
    box(a, x + 136 * s, y - 145 * s, x + 170 * s, y - 80 * s, BG)
    for k in (-100, 100):
        dot(a, x + k * s, y - 26 * s, 30 * s, WHITE, 6)


def eighty_three(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, (n, p, now, ls) in enumerate(data()):
            q = seg(u, 0.004 * i, 0.12 + 0.004 * i)
            for c in ls:
                line(a, xy(cam, c), CORAL, 9, q)
        put(a, 60, 130, "83の路線", 160, WHITE, 1, "l")
        put(a, 60, 290, "いくつ残った？", 100, WHITE, seg(u, 0.35, 0.5), "l")
        return a
    if j == 1:
        a = blank()
        n = 30 * seg(u, 0.05, 0.45)
        m = 45 * seg(u, 0.35, 0.65)
        s = 880 / 14
        for i in range(83):
            x, y = 50 + s * (i % 14 + 0.5), 420 + s * (i // 14 + 0.5)
            c = MINT if i < n else CORAL if 0 <= 82 - i < m else LAND
            dot(a, x, y, 25, c, 0)
        put(a, 60, 170, "列車", 104, MINT, 1, "l")
        put(a, 300, 160, f"{round(n)}本", 230, MINT, 1, "l")
        put(a, 60, 880, "バス", 104, CORAL, seg(u, 0.35, 0.45), "l")
        put(a, 300, 870, "45本", 150, CORAL, seg(u, 0.4, 0.55), "l")
        note(a, "残りの8本は、運休か、あとで廃止", x=930, y=1035, anchor="r")
        k = int(u * 36) % 30
        ring(a, 50 + s * (k % 14 + 0.5), 420 + s * (k // 14 + 0.5), 31, WHITE, 6)
        return a
    if j == 2:
        cam = drift(look("北海道", area=(40, 170, 960, 1010)), u, 0.05)
        a = land(cam)
        ls = [c for n, p, now, cs in data() if p == "北海道" for c in cs]
        q = seg(u, 0.3, 0.55)
        for i, c in enumerate(ls):
            line(a, xy(cam, c), mix(CORAL, GREY, q), 13, max(seg(u, 0.005 * i, 0.12 + 0.005 * i), 0.01), DASH if q > 0.5 else None)
        put(a, 60, 120, f"{22 - round(22 * q)}本", 230, WHITE, 1, "l")
        put(a, 490, 975, "列車が残る線は無い", 100, CORAL, seg(u, 0.55, 0.68))
        return a
    if j == 3:
        a = blank()
        put(a, 60, 105, "島根県の大社線", 110, WHITE, 1, "l")
        put(a, 60, 265, "1日 2661人", 150, WHITE, 1, "l")
        for i in range(26):
            person(a, 90 + 66 * (i % 13), 560 - 0 + 120 * (i // 13) - 60, 0.72, HIGH if i % 3 else ICE)
        q = seg(u, 0.4, 0.6)
        line(a, [(0, 905), (1080, 905)], GREY, 14, 1, DASH if q > 0.5 else None, halo=False)
        if q < 0.5:
            tram(a, 330 + 120 * u, 900, 1.25)
        else:
            bus(a, 330 + 420 * (u - 0.45), 900, 1.25)
        put(a, 930, 985, "バスに", 130, CORAL, q, "r")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 90, "1日のお客（1kmあたり）", 76, WHITE, 1, "l")
        vbars(a, u, [("大社線", 2661, "2661人", CORAL), ("角館線", 284, "284人", MINT)], base=800, top=290, size=130, word=104, end=0.4)
        put(a, 265, 985, "バス", 110, CORAL)
        put(a, 715, 985, "列車", 110, MINT)
        tram(a, 715 + 60 * math.sin(u * 8), 610, 0.95, MINT)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    for i, (n, p, now, ls) in enumerate(data()):
        s = 0.5 + 0.5 * math.sin(u * 14 + i * 1.7)
        for c in ls:
            line(a, xy(cam, c), mix(GREY, WHITE, s), 9 if s > 0.5 else 7)
    put(a, 60, 140, "あなたの", 130, WHITE, 1, "l")
    put(a, 60, 300, "街にも？", 150, WHITE, 1, "l")
    return a


def amagi_line(j, u):
    if j == 0:
        a = blank()
        put(a, 60, 110, "福岡県の甘木線", 110, WHITE, 1, "l")
        put(a, 490, 330, "？倍", 300, MINT)
        box(a, 0, 905, 1080, 1080, LAND)
        n = int(3 + 11 * seg(u, 0.05, 0.5))
        for i in range(n):
            person(a, 80 + 65 * i, 640 + 6 * abs(math.sin(u * 20 + i)), 0.8, HIGH if i % 3 else ICE)
        line(a, [(0, 905), (1080, 905)], GREY, 14, halo=False)
        tram(a, 250 + 520 * u, 900, 1.2)
        return a
    if j == 1:
        a = blank()
        vbars(a, u, [("国鉄のころ", 653, "653人", GREY), ("2023年度", 1926, "1926人", MINT)], base=850, top=380, size=130, word=88, end=0.45)
        put(a, 60, 110, "約3倍", 170, MINT, seg(u, 0.42, 0.55), "l")
        note(a, "1日のお客（線路1kmあたり）")
        for i in range(3):
            line(a, [(600, 850 - 176 * (i + 1)), (830, 850 - 176 * (i + 1))], BG, 6, halo=False) if u > 0.45 + 0.05 * i else None
        run(a, [(715, 840), (715, 340)], (u * 2) % 1, WHITE, 0.15) if u > 0.45 else None
        return a
    if j == 2:
        a = blank()
        put(a, 60, 110, "国鉄", 104, WHITE, 1, "l")
        put(a, 930, 110, "7往復", 150, WHITE, 1, "r")
        put(a, 60, 500, "甘木鉄道", 104, WHITE, 1, "l")
        put(a, 940, 500, "32往復", 126, MINT, seg(u, 0.35, 0.45), "r")
        for y0, n, c, s in ((230, 7, GREY, 0.0), (620, 32, MINT, 0.15)):
            for i in range(n):
                q = seg(u, s + 0.012 * i, s + 0.05 + 0.012 * i)
                x, y = 100 + 97 * (i % 9), y0 + 95 * (i // 9)
                if q > 0:
                    box(a, x - 40 * q, y - 30, x + 40 * q, y + 24, c)
                    for d in (-22, 0, 22):
                        box(a, x + d - 7, y - 18, x + d + 7, y - 2, BG)
                    for d in (-22, 22):
                        dot(a, x + d, y + 28, 8, WHITE, 0)
        k = int(u * 30) % 32
        if u > 0.5:
            ring(a, 100 + 97 * (k % 9), 620 + 95 * (k // 9), 52, WHITE, 6)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 120, "26の会社", 100, WHITE, 1, "l")
        put(a, 940, 120, "増えた4", 110, MINT, seg(u, 0.4, 0.52), "r")
        for i in range(26):
            x, y = 110 + 126 * (i % 7), 340 + 170 * (i // 7)
            q = seg(u, 0.05 + 0.012 * i, 0.15 + 0.012 * i)
            up = i < 4
            c = MINT if up else GREY
            d = -1 if up else 1
            s = 44 * max(q, 0.05) * (1 + (0.12 * math.sin(u * 22) if up else 0))
            poly(a, [(x - s, y - d * s * 0.7), (x + s, y - d * s * 0.7), (x, y + d * s)], c)
        put(a, 490, 985, "22の会社では減った", 100, WHITE, seg(u, 0.55, 0.68))
        return a
    if j == 4:
        cam = drift(fit(129.6, 32.2, 137.4, 36.0, (0, 150, 980, 980)), u, 0.05)
        a = land(cam)
        for n, p, now, ls in data():
            on = n in ("甘木線", "伊勢線")
            for c in ls:
                line(a, xy(cam, c), MINT if on else GREY, 17 if on else 6)
        for name, p, d, t in (("甘木鉄道", (130.6, 33.42), (30, -130), 0.1), ("伊勢鉄道", (136.55, 34.8), (-60, 260), 0.35)):
            q = xy(cam, p)
            pulse(a, q, u, WHITE, 48)
            put(a, q[0] + d[0], q[1] + d[1], name, 116, MINT, seg(u, t, t + 0.13))
        put(a, 60, 120, "同じ区間で増えた", 100, WHITE, 1, "l")
        return a
    a = blank()
    put(a, 60, 100, "鉄道の駅は7つ", 104, WHITE, 1, "l")
    line(a, [(40, 330), (940, 330)], GREY, 14, halo=False)
    for i in range(7):
        dot(a, 90 + 133 * i, 330, 28, ICE)
    tram(a, 150 + 640 * ((u * 1.2) % 1), 285, 0.55, MINT)
    line(a, [(40, 760), (940, 760)], GREY, 26, halo=False)
    bus(a, 160 + 660 * ((u * 0.9) % 1), 745, 0.95, CORAL)
    put(a, 60, 500, "バスの停留所は", 104, WHITE, 1, "l")
    put(a, 490, 920, "いくつ？", 200, WHITE)
    return a
