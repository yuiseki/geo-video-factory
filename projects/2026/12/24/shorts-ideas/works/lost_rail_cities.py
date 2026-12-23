"""鉄道の駅が消えた市町村。根拠は projects/_ideas/lost-rail-cities/research/findings.md。"""

from collections import Counter

from kit import *

C_COUNT = "国と自治体、会社の資料などから集計（2026年4月1日の状態）"
S_COUNT = """北海道の廃止の一覧　北海道運輸局 https://wwwtb.mlit.go.jp/hokkaido/content/000368328.pdf
近年廃止された鉄道路線　国土交通省 https://www.mlit.go.jp/common/000021485.pdf
いまの駅　国土数値情報（鉄道 N02-25、国土交通省）を加工"""
RINTETSU = "鹿島臨海鉄道の会社の案内"

WORKS = {
    "most-lost-year": dict(
        probe="",
        title="日本の街から鉄道の駅がいちばん多く消えたのは、何年？",
        sub="全国1,741市区町村 ｜ 消えた駅",
        head="何年にいちばん？",
        lines=[
            ("日本の街から、鉄道の駅が、いちばん多く消えたのは、何年でしょう？", "駅がいちばん消えた年|何年？", "模式図"),
            ("1987年です。24の街で、駅がゼロになりました。", "1987年|24の街で駅がゼロに", C_COUNT),
            ("24のうち17は、北海道の市と町でした。", "24のうち17は|北海道", f"{C_COUNT} ／ {C_PREF}"),
            ("昔は駅があったのに、1つも無くなった市町村は、少なくとも170です。", "駅が無くなった街は|少なくとも170", f"{C_COUNT} ／ {C_PREF}"),
            ("いちばん人口が多いのは、沖縄県の宜野湾市。10万人が住んでいます。", "人口がいちばん多いのは|宜野湾市 10万人", "国勢調査（2025年） ／ 沖縄県公文書館の資料"),
            ("あなたの街にも、むかし列車が走っていた道が、あるでしょうか？", "あなたの街にも|線路の跡がある？", "模式図"),
        ],
        basis=["確かめた事実 (駅が消えた年)", "確かめた事実 (1987 年の 24)", "確かめた事実 (北海道 17)", "確かめた事実 (170)", "確かめた事実 (宜野湾市 100,084 人)", "問いかけ"],
        note="170 は 2026 年 4 月 1 日の状態。東峰村の鉄道の廃止などで変わる。",
        description=f"""昔は旅客列車の駅があったのに、1つも無くなった市町村を数えました。少なくとも170あり、そうなった市町村がいちばん多い年は、1987年の24です。消えた駅の数ではなく、駅が無くなった市町村の数で比べました。このうち17は北海道の市町村でした。国鉄の客の少ない線が、バスや別の会社に替わっていった時期です。

2026年4月1日の状態です。その街で最後の旅客列車が走らなくなった年で数えました。電車や蒸気の軌道を含み、馬車の軌道は含みません。古い時代の線に漏れがあるかもしれないので、「少なくとも」としました。宜野湾市には、沖縄県営鉄道の線がありましたが、1945年の沖縄戦のころに失われました。

出典・素材
{S_COUNT}
沖縄県営鉄道　沖縄県公文書館 https://archives.pref.okinawa.jp/wp-content/uploads/No.17_PF-B05-light-railway.pdf
人口　令和7年国勢調査（総務省統計局）
{S_PREF}""",
    ),
    "kamisu-train": dict(
        probe="",
        title="茨城県の神栖市に、なぜ5年4か月だけ旅客列車が走った？",
        sub="茨城県神栖市 ｜ 鹿島臨海鉄道",
        head="なぜ5年4か月だけ？",
        lines=[
            ("茨城県の神栖市に、なぜ5年4か月だけ、旅客列車が走った？", "神栖市の旅客列車|なぜ5年4か月だけ？", C_PREF),
            ("成田空港の、飛行機の燃料を運ぶ線路に、なったからです。", "成田空港の|燃料を運ぶ線路に", f"{RINTETSU} ／ 模式図"),
            ("1978年から、燃料の貨物列車が成田へ走りました。", "1978年から|燃料の貨物列車", f"{RINTETSU} ／ {C_PREF}"),
            ("鹿島臨海鉄道は、これに合わせて、人を乗せる列車も走らせました。", "これに合わせて|人を乗せる列車も", f"{RINTETSU} ／ 模式図"),
            ("燃料の列車が終わると、4か月ほどあとに、旅客列車も終わりました。", "燃料が終わると|旅客列車も終わる", RINTETSU),
            ("では、鉄道の駅が1つも無い市は、全国に、いくつあるでしょうか？", "駅が1つも無い市|全国にいくつ？", "模式図"),
        ],
        basis=["確かめた事実 (神栖 1978-07-25 から 1983-11-30)", "確かめた事実 (国の要請で航空燃料を運び、関連して旅客営業)", "確かめた事実 (燃料は 1978-03-02 から)", "確かめた事実 (関連して旅客営業)", "trivia.md 7 章 (燃料の終わりから 4 か月近くあと)", "確かめた事実 (市 63。村の東峰村の数え方で市町村は 486 か 487 になるが、市は 63 のまま。答えは概要欄)"],
        note="",
        description=f"""茨城県神栖市を通る鹿島臨海鉄道の鹿島臨港線には、1978年7月25日から1983年11月30日まで、旅客列車が走りました。国の要請で成田空港の航空燃料を運び（1978年3月2日〜1983年8月6日）、これに関連して旅客の営業をしたと、会社は説明しています。線路には、貨物列車が残りました。

神栖市の人口は93,309人（2025年）です。鉄道の駅が1つも無い市は、2026年4月1日の状態で、全国に63あります。燃料を運んだ道筋の線は、2つの場所を結んだ模式図です。

出典・素材
鹿島臨海鉄道 https://rintetsu.co.jp/company
駅の無い市　国土数値情報（鉄道 N02-25、国土交通省）から計算
人口　令和7年国勢調査（総務省統計局）
{S_PREF}""",
    ),
}


@lru_cache(1)
def lost():
    """駅を失った 170 の市町村。(県, 市町村, 年)"""
    p = IDEAS / "lost-rail-cities/research/lost_list.txt"
    t = [x.split("|") for x in p.read_text().splitlines() if x and x[0] != "#"]
    return [(x[0], x[1], int(x[6])) for x in t if x[4] in ("鉄道", "軌道")]


def railcar(a, x, y, s=1.0, color=MINT):
    box(a, x - 170 * s, y - 150 * s, x + 170 * s, y - 24 * s, color)
    box(a, x - 158 * s, y - 166 * s, x + 158 * s, y - 148 * s, GREY)
    box(a, x - 170 * s, y - 62 * s, x + 170 * s, y - 44 * s, WHITE)
    for k in range(5):
        box(a, x + (-146 + 62 * k) * s, y - 128 * s, x + (-102 + 62 * k) * s, y - 80 * s, BG)
    for k in (-110, -64, 64, 110):
        dot(a, x + k * s, y - 16 * s, 16 * s, GREY, 0)


def tank(a, x, y, s=1.0, color=GREY):
    """燃料を運ぶタンク車。"""
    box(a, x - 130 * s, y - 42 * s, x + 130 * s, y - 28 * s, WHITE)
    box(a, x - 85 * s, y - 130 * s, x + 85 * s, y - 42 * s, color)
    for d in (-85, 85):
        dot(a, x + d * s, y - 86 * s, 44 * s, color, 0)
    box(a, x - 22 * s, y - 150 * s, x + 22 * s, y - 128 * s, color)
    for k in (-90, -45, 45, 90):
        dot(a, x + k * s, y - 15 * s, 15 * s, GREY, 0)


def engine_(a, x, y, s=1.0):
    """右向きの機関車。"""
    box(a, x - 140 * s, y - 115 * s, x + 140 * s, y - 28 * s, CORAL)
    box(a, x - 30 * s, y - 175 * s, x + 55 * s, y - 115 * s, CORAL)
    box(a, x - 14 * s, y - 160 * s, x + 40 * s, y - 125 * s, BG)
    box(a, x - 140 * s, y - 60 * s, x + 140 * s, y - 46 * s, WHITE)
    for k in (-100, -52, 52, 100):
        dot(a, x + k * s, y - 16 * s, 16 * s, GREY, 0)


def track(a, y, color=GREY, dash=None):
    line(a, [(0, y), (1080, y)], color, 14, 1, dash, halo=False)


def most_lost_year(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 760, 1080, 1080, LAND)
        for v in (300, 680):
            box(a, v - 14, 350, v + 14, 760, GREY)
        box(a, 150, 170, 830, 410, HIGH)
        q = 0.5 + 0.5 * math.cos(u * 12)
        put(a, 490, 285, "駅", 200, WHITE, max(q, 0.12))
        track(a, 850, GREY, DASH if q < 0.5 else None)
        y = 1950 + int(u * 75)
        put(a, 490, 620, f"{y}年？", 200, MINT)
        put(a, 490, 975, "いちばん消えた年は？", 92, WHITE)
        return a
    if j == 1:
        a = blank()
        c = Counter(y for _, _, y in lost())
        x = lambda y: 60 + 870 * (y - 1933) / 94  # noqa: E731
        for y in range(1933, 2027):
            q = seg(u, (y - 1933) / 94 * 0.35, (y - 1933) / 94 * 0.35 + 0.12)
            h = 17 * c[y] * q
            box(a, x(y), 880 - max(h, 1), x(y) + 8, 880, CORAL if y == 1987 else GREY)
        line(a, [(50, 882), (940, 882)], GREY, 7, halo=False)
        for y in (1940, 1960, 1980, 2000, 2020):
            put(a, x(y) + 4, 940, y, 56, GREY)
        g = seg(u, 0.12, 0.25)
        put(a, 60, 130, "1987年", 200, CORAL, g, "l")
        put(a, 60, 330, "24の街", 160, WHITE, g, "l")
        ring(a, x(1987) + 4, 472, 34 + 7 * math.sin(u * 22), WHITE, 8) if u > 0.35 else None
        note(a, "駅を失った市町村の数（年ごと）", y=1010)
        return a
    if j == 2:
        cam = drift(look("北海道", area=(40, 190, 960, 1020)), u, 0.05)
        a = land(cam)
        t = [(p, n) for p, n, y in lost() if p == "北海道" and y == 1987]
        for i, (p, n) in enumerate(t):
            city(a, cam, p, n, CORAL, seg(u, 0.02 + 0.022 * i, 0.1 + 0.022 * i), WHITE if int(u * 24) % 17 == i else None)
        put(a, 60, 130, f"{min(17, 1 + int(17 * seg(u, 0.02, 0.42)))}", 240, CORAL, 1, "l")
        put(a, 940, 165, "24のうち", 100, WHITE, 1, "r")
        put(a, 930, 960, "北海道", 130, WHITE, 1, "r")
        return a
    if j == 3:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        q = seg(u, 0.02, 0.5)
        for i, (p, n, y) in enumerate(sorted(lost(), key=lambda z: z[2])):
            if i < 170 * q:
                city(a, cam, p, n, CORAL)
        put(a, 60, 150, f"{round(170 * q)}", 260, CORAL, 1, "l")
        put(a, 60, 345, "の市町村", 110, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 110, "沖縄県の宜野湾市", 108, WHITE, 1, "l")
        number(a, u, 10, "万人", 330, 300, MINT)
        n = 60 * seg(u, 0.05, 0.5)
        for i in range(60):
            if i < n:
                w = 5 * max(0, math.sin(u * 26 - i * 0.35))
                person(a, 85 + 58 * (i % 15), 600 + 108 * (i // 15) - w, 0.66, HIGH if i % 4 else ICE)
        put(a, 490, 1015, "駅は0", 100, CORAL, seg(u, 0.55, 0.68))
        return a
    a = blank()
    poly(a, [(420, 330), (560, 330), (1000, 1080), (-20, 1080)], LAND)
    for i in range(11):
        t = ((i + u * 2) % 11) / 11
        y = 330 + 750 * t**2
        w = 60 + 390 * (y - 330) / 750
        line(a, [(490 - w, y), (490 + w, y)], BROWN, max(4, int(26 * t)), halo=False)
    for d in (-1, 1):
        line(a, [(490 + 40 * d, 330), (490 + 300 * d, 1080)], GREY, 18, halo=False)
    for x, s in ((150, 1.5), (300, 0.9), (700, 1.0), (850, 1.5)):
        tree(a, x, 420 + 190 * s, s)
    put(a, 490, 130, "線路の跡？", 170, WHITE)
    ask(a, 490, 720, 300, MINT, 1, u)
    return a


KAMISU, NARITA = (140.665, 35.93), (140.386, 35.765)


def kamisu_train(j, u):
    if j == 0:
        cam = drift(fit(139.7, 35.45, 141.0, 36.7, (40, 60, 950, 1020)), u, 0.05)
        a = land(cam, {"茨城県": mix(LAND, MINT, 0.3)})
        city(a, cam, "茨城県", "神栖市", CORAL, 1, WHITE)
        put(a, 60, 120, "茨城県", 110, MINT, 1, "l")
        x, y = xy(cam, KAMISU)
        put(a, 490, 720, "神栖市", 130, WHITE)
        put(a, 490, 890, "5年4か月だけ？", 124, WHITE, seg(u, 0.25, 0.4))
        pulse(a, (x, y), u, WHITE, 60)
        railcar(a, 150 + 620 * u, 480, 0.8, ICE)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 905, 1080, 1080, LAND)
        track(a, 905)
        x = 260 + 560 * seg(u, 0, 0.9)
        engine_(a, x + 280, 900, 1.0)
        for i in range(4):
            tank(a, x - 5 - 275 * i, 900, 1.0, HIGH)
        plane(a, 480 + 260 * u, 330 - 90 * u, 3.2, 14)
        put(a, 490, 560, "飛行機の燃料", 150, WHITE)
        put(a, 60, 90, "成田空港", 110, ICE, 1, "l")
        return a
    if j == 2:
        cam = drift(fit(140.18, 35.62, 140.9, 36.1, (0, 180, 980, 1010)), u, 0.05)
        a = land(cam)
        city(a, cam, "茨城県", "神栖市", mix(LAND, CORAL, 0.55))
        k, n = xy(cam, KAMISU), xy(cam, NARITA)
        m = (k + n) / 2 + [-40, -190]
        t = np.linspace(0, 1, 50)[:, None]
        p = (1 - t) ** 2 * k + 2 * t * (1 - t) * m + t**2 * n
        line(a, p, CORAL, 14, max(seg(u, 0.02, 0.4), 0.01))
        for d in (0, 0.33, 0.66):
            f = (u * 1.3 + d) % 1
            if f < seg(u, 0.02, 0.4):
                q = cut(p, 0, max(f, 0.001))[-1]
                box(a, q[0] - 30, q[1] - 22, q[0] + 30, q[1] + 22, HIGH)
        pin(a, k, "神栖市", 0, 95, 120)
        pin(a, n, "成田空港", 0, 95, 112)
        put(a, 60, 110, "1978年", 180, WHITE, 1, "l")
        note(a, "道筋は模式図", y=1025)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 850, 1080, 1080, LAND)
        track(a, 850)
        go = 700 * seg(u, 0.62, 1.05)
        railcar(a, 560 + go, 845, 2.0, ICE)
        for i in range(6):
            f = seg(u, 0.05 + 0.08 * i, 0.3 + 0.08 * i)
            if f < 1:
                person(a, -60 - 80 * i + (480 + 80 * i) * f, 860, 1.5, HIGH if i % 2 else MINT)
        put(a, 490, 130, "人を乗せる列車も", 112, WHITE)
        put(a, 490, 310, "1978年7月から", 116, ICE)
        put(a, 490, 975, "鹿島臨海鉄道", 110, WHITE)
        return a
    if j == 4:
        a = blank()
        x = lambda v: 60 + 860 * (v - 1978) / 6  # noqa: E731
        for v in range(1978, 1985):
            line(a, [(x(v), 220), (x(v), 880)], LAND, 6, halo=False)
        for v in (1978, 1980, 1982, 1984):
            put(a, x(v), 945, v, 72, GREY)
        for y, name, b, e, c, s in ((330, "燃料の列車", 1978.17, 1983.6, CORAL, 0.0), (640, "旅客列車", 1978.56, 1983.92, ICE, 0.12)):
            q = seg(u, s, s + 0.45)
            put(a, 60, y - 45, name, 100, c, 1, "l")
            box(a, x(b), y + 35, x(b) + max((x(e) - x(b)) * q, 3), y + 145, c)
        g = seg(u, 0.58, 0.68)
        if g > 0:
            for v in (1983.6, 1983.92):
                line(a, [(x(v), 330), (x(v), 800)], WHITE, 8, 1, DASH)
            put(a, 920, 120, "約4か月あと", 120, WHITE, g, "r")
            dot(a, x(1983.6) + (x(1983.92) - x(1983.6)) * ((u * 6) % 1), 560, 16, WHITE)
        return a
    a = blank()
    for i in range(5):
        x = 105 + 192 * i
        building(a, x, 760, 110, 210 + 70 * ((i * 2) % 3), GREY if i % 2 else HIGH, MINT if (int(u * 14) + i) % 3 else None)
    track(a, 840, GREY, DASH)
    cross(a, 490, 840, 60 + 8 * math.sin(u * 22), CORAL, 1, 22)
    put(a, 490, 110, "駅が無い市", 150, WHITE)
    put(a, 490, 975, "いくつ？", 140, MINT)
    return a
