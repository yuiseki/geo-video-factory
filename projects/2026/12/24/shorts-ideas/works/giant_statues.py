"""大きな仏像の 2 本。根拠は projects/_ideas/giant-statues/research/findings.md と trial/statues.csv。"""

import csv

from kit import *

CSV = IDEAS / "giant-statues/trial/statues.csv"
C_LIST = "台座を含めて25m以上の仏像、確かめた26体を集計"
C_OFUNA = "大船観音寺の公式サイト"

WORKS = {
    "statues-1980s": dict(
        title="日本の巨大な大仏と観音は、なぜ1980年代に次々と建った？",
        sub="高さ25メートル以上の仏像 ｜ 全国",
        head="なぜ次々と建った？",
        lines=[
            ("日本の巨大な大仏や観音は、なぜ、80年代に次々と建った？", "巨大な大仏と観音|なぜ1980年代？", C_PREF),
            ("お寺の新しい像と、観光の像が、同じころに重なったからかもしれません。", "お寺の像と観光の像|重なったのかも", "26体の年と目的を集計して推測"),
            ("確かめた26体のうち、10体が、80年代に完成しました。", "26体のうち|10体が80年代", C_LIST),
            ("1974年までは、7体のうち4体が、慰霊のための像でした。", "1974年までは|慰霊の像が4体", C_LIST),
            ("そのあと25年間の18体は、8体が、観光のための像でした。", "そのあとの18体|観光の像が8体", C_LIST),
            ("あなたの街からいちばん近い、大きな像は、どこにありますか？", "あなたの街に近い|大きな像は？", "絵は模式図"),
        ],
        basis=["1 1980 年代がいちばん多い", "2 目的が慰霊から観光へ移り、1980 年代に重なった (体数と資料からの説明)", "1 26 体、1980 年代 10 体", "2 慰霊 1974 年まで 7 体中 4 体", "2 観光 1975〜99 年 18 体中 8 体", "問い"],
        note="26 体のうち 10 体は年や高さが二次資料だけ。『日本に 26 体しか無い』とは言わない",
        description=f"""台座を含めた高さが25メートル以上の大仏や観音像を、確かめられただけで26体集めて、完成した年と目的を数えました。1980年代が10体で、いちばん多くなりました。1974年までの7体では、4体が慰霊を目的に入れています。1975年から1999年までの18体では、慰霊が2体、観光が8体です。1つの像に、目的が2つ以上あるものもあります。

「なぜ」の答えは、数と資料から組み立てた推測です。26体は、すべてを数えたという意味ではありません。10体は、年や高さを旅行の案内などで確かめたもので、弱い3体を除いても、1980年代がいちばん多くなります。崖に彫った像や、宗派を開いた人の像は入れていません。

出典・素材
像の一覧　各寺院と自治体の公式サイトなどから地理動画工場が集計
{S_PREF}
先行の研究　津川康雄「宗教的ランドマークとその要件」立命館地理学10号（1998年） https://www.ritsumei.ac.jp/lt/area/assets/file/research/geo/letter/10/10-1998-tsugawa.pdf""",
    ),
    "ofuna-kannon": dict(
        title="大船観音は、なぜ23年間も未完成のままだった？",
        sub="神奈川県鎌倉市 ｜ 大船観音",
        head="なぜ未完成だった？",
        lines=[
            ("おおふな観音は、なぜ、23年間も、未完成のままだったのでしょう？", "大船観音はなぜ|23年間も未完成？", "絵は模式図"),
            ("お寺によると、寄付が集まらず、工事が止まったからです。", "寄付が集まらず|工事が止まった", f"{C_OFUNA} ／ 絵は模式図"),
            ("工事は1929年に始まり、5年で、止まってしまいました。", "1929年に始まり|5年で止まった", C_OFUNA),
            ("はじめの計画は、いまと違う、高さ30メートルの、立ち姿でした。", "はじめの計画は|30mの立ち姿", f"{C_OFUNA} ／ 絵は模式図"),
            ("1957年に工事が再開して、その3年後に、完成しました。", "1957年に再開|3年後に完成", C_OFUNA),
            ("もしも計画どおりの立ち姿なら、おおふな駅から、どう見えたでしょうか？", "もしも立ち姿なら|どう見えた？", "絵は模式図"),
        ],
        basis=["5 大船観音 (23 年間未完成)", "5 世界恐慌の中で寄付が集まらず昭和 9 年に止まった", "5 昭和 4 年 4 月 14 日起工、昭和 9 年に止まる", "5 初めは 30 尺の台石に身長 100 尺の立像の計画", "5 昭和 32 年再起工、35 年 4 月 28 日落慶", "問い"],
        note="『戦争で止まった』とする観光の紹介もある。寺の説明を採った",
        description="""大船観音は、1929年（昭和4年）4月に工事が始まりました。大船観音寺の説明では、世界恐慌の中で寄付が集まらず、1934年（昭和9年）に工事が止まり、1957年（昭和32年）まで23年間、未完成のままでした。1960年（昭和35年）4月に完成しています。初めの計画は、台石の上に、身長100尺（およそ30メートル）の立ち姿の観音を載せるものでした。

工事が止まった理由を、戦争とする観光の案内もあります。この動画は、お寺の説明によりました。観音の絵は、形を簡単にした模式図です。

出典・素材
大船観音寺 公式サイト https://oofuna-kannon.or.jp/about-us/""",
    ),
}


@lru_cache(1)
def statues():
    rows = [(int(r["year"]), float(r["total_m"]), r["purpose"], r["name"]) for r in csv.DictReader(open(CSV))]
    assert len(rows) == 26 and sum(1980 <= y < 1990 for y, *_ in rows) == 10
    assert sum("慰霊" in p for y, _, p, _ in rows if y <= 1974) == 4 and sum(y <= 1974 for y, *_ in rows) == 7
    assert sum("観光" in p for y, _, p, _ in rows if 1975 <= y <= 1999) == 8 and sum(1975 <= y <= 1999 for y, *_ in rows) == 18
    return sorted(rows)


def kannon(a, x, y, h, color=WHITE, cutoff=1.0):
    """立ち姿の観音。y は足もと。cutoff は下から何割まで出来ているか。"""
    keep = a.copy() if cutoff < 1 else None
    s = h / 100
    box(a, x - 21 * s, y - 9 * s, x + 21 * s, y, mix(color, BG, 0.45))
    poly(a, [(x - 15 * s, y - 9 * s), (x + 15 * s, y - 9 * s), (x + 12 * s, y - 40 * s), (x + 15.5 * s, y - 64 * s), (x + 10 * s, y - 75 * s),
             (x - 10 * s, y - 75 * s), (x - 15.5 * s, y - 64 * s), (x - 12 * s, y - 40 * s)], color)  # fmt: skip
    t = np.linspace(0, 2 * math.pi, 40)
    oval = lambda cy, rx, ry, c: poly(a, np.stack([x + rx * s * np.cos(t), y - cy * s + ry * s * np.sin(t)], 1), c)  # noqa: E731
    oval(83, 17, 17, mix(color, BG, 0.55))  # 光背
    oval(82, 9, 12, mix(color, BG, 0.18))
    oval(95.5, 4, 4.5, mix(color, BG, 0.18))
    oval(81, 6, 7.6, color)
    d = mix(color, BG, 0.4)
    w = max(2, round(1.1 * s))
    line(a, [(x - 9 * s, y - 60 * s), (x, y - 55 * s), (x + 9 * s, y - 60 * s)], d, w, halo=False)
    line(a, [(x - 7 * s, y - 14 * s), (x - 4 * s, y - 50 * s)], d, w, halo=False)
    line(a, [(x + 7 * s, y - 14 * s), (x + 4 * s, y - 50 * s)], d, w, halo=False)
    if h > 250:
        for k in (-1, 1):
            line(a, [(x + k * 1.2 * s, y - 84 * s), (x + k * 3.8 * s, y - 84.4 * s)], d, max(2, w - 1), halo=False)
    if keep is not None:
        k = int(y - h * cutoff)
        a[:k] = keep[:k]


def daibutsu(a, x, y, h, color=WHITE):
    """すわった大仏。"""
    s = h / 100
    box(a, x - 48 * s, y - 12 * s, x + 48 * s, y, mix(color, BG, 0.45))
    t = np.linspace(math.pi, 2 * math.pi, 30)
    poly(a, np.stack([x + 45 * s * np.cos(t), y - 12 * s + 26 * s * np.sin(t)], 1), color)
    poly(a, [(x - 27 * s, y - 20 * s), (x + 27 * s, y - 20 * s), (x + 24 * s, y - 60 * s), (x + 10 * s, y - 68 * s), (x - 10 * s, y - 68 * s), (x - 24 * s, y - 60 * s)], mix(color, BG, 0.12))
    dot(a, x, y - 80 * s, 14 * s, color, 0)
    dot(a, x, y - 95 * s, 6 * s, color, 0)
    line(a, [(x - 14 * s, y - 32 * s), (x, y - 26 * s), (x + 14 * s, y - 32 * s)], mix(color, BG, 0.4), max(2, round(2 * s)), halo=False)


def statues_1980s(j, u):
    z = statues()
    a = blank()
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        now = 1955 + 45 * seg(u, 0.0, 0.8)
        for x in sorted(csv.DictReader(open(CSV)), key=lambda x: int(x["year"])):
            y = int(x["year"])
            if y <= now:
                p, on = xy(cam, (float(x["lon"]), float(x["lat"]))), 1980 <= y < 1990
                kannon(a, p[0], p[1] + 20, (120 if on else 84) + 60 * max(0, 1 - (now - y) / 3), CORAL if on else HIGH)
        put(a, 60, 120, "巨大な仏像", 130, WHITE, 1, "l")
        put(a, 60, 270, f"{now:.0f}年", 150, CORAL if 1980 <= now < 1990 else WHITE, 1, "l")
        ask(a, 830, 850, 300, WHITE, 1, u)
        return a
    if j == 1:
        q = seg(u, 0.1, 0.5)
        box(a, 0, 850, 1080, 1080, "#2c3a36")
        for x0, c, name, k in ((60, MINT, "お寺の像", 1), (920, CORAL, "観光の像", -1)):
            for i in range(3):
                x = x0 + k * (150 * i + 115 * q)
                kannon(a, x, 852, 380 + 60 * (i == 1), mix(c, WHITE, 0.25))
            put(a, 240 if k == 1 else 740, 330 - 90 * 0, name, 104, c)
        box(a, 490 - 200 * q, 868, 490 + 200 * q, 882, WHITE)
        put(a, 490, 945, "同じころに重なる", 104, WHITE, seg(u, 0.35, 0.5))
        put(a, 490, 140, "1980年代", 170, WHITE)
        dot(a, 490 + 190 * math.sin(u * 10), 875, 14, MINT)
        note(a, "推測", 60, 40)
        return a
    if j == 2:
        n = [sum(d <= y < d + 10 for y, *_ in z) for d in range(1930, 2010, 10)]
        for i, v in enumerate(n):
            x = 95 + 113 * i
            q = seg(u, 0.05 * i, 0.05 * i + 0.12)
            for k in range(v):
                if k < v * q:
                    c = MINT if i == 5 else GREY
                    if i == 5 and int(u * 24) % 10 == k:
                        c = WHITE
                    kannon(a, x, 900 - 66 * k, 62, c)
            put(a, x, 955, f"{(1930 + 10 * i) % 100:02d}", 72, MINT if i == 5 else WHITE)
        line(a, [(30, 908), (950, 908)], GREY, 6, halo=False)
        put(a, 60, 150, "10体", 250, MINT, seg(u, 0.25, 0.4), "l")
        note(a, "完成した年代（30は1930年代）", 60, 1025)
        return a
    if j in (3, 4):
        rows = [r for r in z if (r[0] <= 1974 if j == 3 else 1975 <= r[0] <= 1999)]
        key, c = ("慰霊", ICE) if j == 3 else ("観光", CORAL)
        rows.sort(key=lambda r: key not in r[2])
        n = sum(key in r[2] for r in rows)
        cols = 7 if j == 3 else 9
        h = 430 if j == 3 else 300
        for i, r_ in enumerate(rows):
            x, y = (90 + 133 * i if j == 3 else 80 + 102 * (i % cols)), 850 if j == 3 else 600 + 330 * (i // cols)
            on = i < n and seg(u, 0.05 + 0.05 * i, 0.12 + 0.05 * i) > 0.5
            c1 = c if on else "#5a5d6b"
            if on and int(u * 14) % n == i:
                c1 = mix(c, WHITE, 0.6)
            kannon(a, x, y, h, c1)
        put(a, 60, 150, f"{len(rows)}体のうち", 100, WHITE, 1, "l")
        put(a, 940, 150, f"{n}体", 190, c, seg(u, 0.1, 0.3), "r")
        if j == 3:
            put(a, 490, 960, "亡くなった人のため", 100, ICE)
        else:
            put(a, 490, 1005, "観光のため", 92, CORAL)
        return a
    box(a, 0, 860, 1080, 1080, "#2c3a36")
    q = 0.5 - 0.5 * math.cos(u * 7)
    kannon(a, 220, 862, 420 + 260 * q, HIGH)
    for i in range(4):
        house(a, 500 + 130 * i, 862, 0.85)
    person(a, 640, 965, 0.9)
    ask(a, 690, 360, 460, MINT, 1, u)
    return a


def bust(a, x, y, h, color=WHITE):
    """胸から上の観音。"""
    s = h / 100
    poly(a, [(x - 52 * s, y), (x + 52 * s, y), (x + 40 * s, y - 34 * s), (x + 17 * s, y - 45 * s), (x - 17 * s, y - 45 * s), (x - 40 * s, y - 34 * s)], color)
    t = np.linspace(0, 2 * math.pi, 50)
    poly(a, [(x - 26 * s, y - 38 * s), *zip(x + 26 * s * np.cos(t[25:]), y - 66 * s + 27 * s * np.sin(t[25:])), (x + 26 * s, y - 38 * s)], mix(color, BG, 0.18))
    dot(a, x, y - 94 * s, 7 * s, mix(color, BG, 0.18), 0)
    poly(a, np.stack([x + 16 * s * np.cos(t), y - 62 * s + 21 * s * np.sin(t)], 1), color)
    d = mix(color, BG, 0.45)
    w = max(2, round(1.2 * s))
    for k in (-1, 1):
        line(a, [(x + k * 4 * s, y - 64 * s), (x + k * 11 * s, y - 65 * s)], d, w, halo=False)
    line(a, [(x - 4 * s, y - 50 * s), (x + 4 * s, y - 50 * s)], d, w, halo=False)
    line(a, [(x - 34 * s, y - 14 * s), (x, y - 26 * s), (x + 34 * s, y - 14 * s)], d, w, halo=False)


def scaffold(a, x0, y0, x1, y1, color=BROWN):
    for i in range(6):
        x = x0 + (x1 - x0) * i / 5
        line(a, [(x, y0), (x, y1)], color, 9, halo=False)
    for i in range(6):
        y = y0 + (y1 - y0) * i / 5
        line(a, [(x0, y), (x1, y)], color, 7, halo=False)


def ofuna_kannon(j, u):
    a = blank()
    hill = [(0, 900), (120, 800), (330, 740), (680, 740), (880, 810), (1080, 900), (1080, 1080), (0, 1080)]
    if j == 0:
        poly(a, hill, GREEN)
        keep = a.copy()
        bust(a, 490, 745, 560)
        k = 520
        a[:k] = keep[:k]
        scaffold(a, 230, 260, 750, 745)
        ask(a, 490, 380, 330, WHITE, 1, u)
        n = 1 + min(22, int(u * 40))
        put(a, 490, 900, f"未完成 {n}年", 160, CORAL)
        return a
    if j == 1:
        box(a, 0, 860, 1080, 1080, "#2c3a36")
        box(a, 250, 560, 730, 860, BROWN)
        box(a, 390, 580, 590, 606, BG)
        put(a, 490, 720, "寄付", 170, WHITE)
        for i in range(6):
            f = u * 2.6 - 0.22 * i
            if 0 < f < 1 and i < 4:
                y = 120 + 450 * f * f
                dot(a, 490 + 30 * math.sin(i * 2), y, 40, GREY)
                put(a, 490 + 30 * math.sin(i * 2), y, "円", 56, WHITE)
        q = seg(u, 0.5, 0.65)
        put(a, 490, 250, "集まらない", 170, CORAL, q)
        if q >= 1:
            box(a, 390 + 200 * ((u * 4) % 1) * 0.9, 584, 410 + 200 * ((u * 4) % 1) * 0.9, 602, CORAL)
        return a
    if j == 2:
        years(a, u, [(1929, "1929年", "工事が始まる"), (1934, "1934年", "止まる"), (1957, "1957年", "再開")], y=500, start=0.02, end=0.6, size=104, word=76)
        x = lambda v: 130 + 720 * (v - 1929) / 28  # noqa: E731
        q = seg(u, 0.25, 0.6)
        line(a, [(x(1934), 500), (x(1934) + (x(1957) - x(1934)) * max(q, 0.01), 500)], CORAL, 22, halo=False)
        put(a, 490, 880, f"{int(23 * q)}年間", 260, CORAL, seg(u, 0.25, 0.32))
        if q >= 1:
            run(a, [(x(1934), 500), (x(1957), 500)], u * 4 % 1, WHITE)
        return a
    if j == 3:
        box(a, 0, 900, 1080, 1080, "#2c3a36")
        q = seg(u, 0.05, 0.42)
        kannon(a, 300, 902, 780, "#c9d3e6", q)
        line(a, [(560, 900), (560, 900 - 780 * max(q, 0.01))], MINT, 12)
        for y in (900, 900 - 780 * q):
            line(a, [(530, y), (590, y)], MINT, 12, halo=False)
        put(a, 780, 440, "30m", 200, MINT, seg(u, 0.3, 0.45))
        put(a, 780, 610, "立ち姿", 120, WHITE, seg(u, 0.35, 0.5))
        person(a, 690 + 180 * u, 902, 0.42)
        note(a)
        return a
    if j == 4:
        poly(a, hill, GREEN)
        keep = a.copy()
        bust(a, 490, 745, 560)
        q = 0.4 + 0.6 * seg(u, 0.05, 0.5)
        k = int(745 - 560 * q)
        a[:k] = keep[:k]
        if q < 1:
            scaffold(a, 230, max(k - 60, 160), 750, 745)
        else:
            for i in range(9):
                t = i * 2 * math.pi / 9 + u * 3
                d = 340
                x, y = 490 + d * math.cos(t), 440 + d * 0.8 * math.sin(t)
                if y < 700:
                    dot(a, x, y, 12, MINT)
        put(a, 490, 850, f"{1957 + min(3, int(3 * seg(u, 0.05, 0.5) + 0.01))}年", 160, MINT)
        put(a, 490, 1015, "完成", 84, WHITE, seg(u, 0.5, 0.6))
        return a
    poly(a, [(0, 900), (150, 700), (420, 620), (640, 660), (860, 800), (1080, 900), (1080, 1080), (0, 1080)], GREEN)
    k = int(u * 6) % 2
    kannon(a, 420, 640, 560, HIGH if k else "#c9d3e6")
    box(a, 0, 905, 1080, 1080, "#2c3a36")
    line(a, [(0, 975), (1080, 975)], GREY, 8, halo=False)
    x = 1100 - 900 * u
    for i in range(3):
        box(a, x + 170 * i, 895, x + 162 + 170 * i, 968, WHITE)
        box(a, x + 170 * i, 942, x + 162 + 170 * i, 956, MINT)
        for m in range(3):
            box(a, x + 170 * i + 16 + 48 * m, 908, x + 170 * i + 48 + 48 * m, 932, BG)
    ask(a, 780, 330, 430, WHITE, 1, u)
    return a
