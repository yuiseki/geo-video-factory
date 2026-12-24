"""松江の輪の道、不忍池、目黒の競馬場。根拠は projects/_ideas/vanished-racecourses/research/findings.md と、土木学会の松江の論文。"""

from kit import *

C_PAPER = "岡・樋口・馬場 (2014) 土木学会中国支部"
C_MAP = f"道：{OSM}"
C_UENO = "台東区立図書館デジタルアーカイブ"
C_MEGURO = "目黒区「歴史を訪ねて 目黒競馬場」"

WORKS = {
    "matsue-loop": dict(
        probe="D1",
        title="島根県松江市の住宅地の道は、なぜ細長い輪になっている？",
        sub="島根県松江市 ｜ 昭和のはじめ",
        head="なぜ道が細長い輪？",
        lines=[
            ("島根県松江市の住宅地の道は、なぜ、細長い輪になっているのでしょうか？", "松江市の住宅地|なぜ道が輪の形？", C_MAP),
            ("昭和4年にできた、競馬場の、走路の跡だからです。", "昭和4年にできた|競馬場の走路の跡", C_PAPER),
            ("1周は、1000メートル。レースの間も、輪の中は田んぼだったそうです。", "1周1000m|輪の中は田んぼ", C_PAPER),
            ("競馬が終わり、戦後になると、走路の跡に、市営住宅が並びました。", "戦後になると|走路の跡に市営住宅", C_PAPER),
            ("松江市の土地は、走路の部分だけ。それで、輪の形が残ったとみられます。", "市の土地は走路だけ|それで輪が残った？", f"{C_PAPER} ／ {C_MAP}"),
            ("では、上野の、しのばずの池の岸は、なぜ、丸いのでしょうか？", "上野の不忍池も|なぜ岸が丸い？", f"池：{OSM}"),
        ],
        basis=[
            "8. 残る街と残らない街 (松江)。OSM の道の輪を測ると 1 周 約 1008 m",
            "土木学会の論文: 昭和4年10月17日に竣工、第1回は18日から (松江市誌 1989、乃木郷土誌 1999 を引く)",
            "同じ論文: 1周1,000m、走路幅約16m。走路の内側で稲作が行われていたという地元の人の証言",
            "8. 1946年度以降、計59棟の市営住宅。終わりの年は1935年と1937年で資料が割れる (trivia.md) ので言わない",
            "同じ論文の結論: 走路とスタンドの部分だけを買い、内側と外側を買わなかった。戦後、その市有地に急いで市営住宅を建てた",
            "答えは shinobazu-shore で答える",
        ],
        note="人が住む所。家に寄らない。「全国で唯一」と言わない。昭和4年、1周1000m、田んぼの証言、市が走路とスタンドの部分だけを買った話は、2026-12-24 に論文の原文で確かめた (論文では廃止は1937年)。",
        description=f"""島根県松江市の住宅地に残る、細長い輪の道の話です。昭和4年（1929年）10月に、1周1000メートルの松江競馬場ができました。競馬が終わった年は、昭和10年とする資料と昭和12年とする資料があります。昭和21年度から、走路の跡とそのまわりに市営住宅が建ちました。いまの道の輪を地図で測ると、1周およそ1キロです。

輪の中で米を作っていたという話は、論文にある地元の人の証言です。いまは住宅地です。見学のときは、住んでいる人の迷惑にならないようにお願いします。

出典・素材
岡正太郎・樋口輝久・馬場俊介「松江競馬場跡地における住宅街形成の経緯」土木学会中国支部 第66回研究発表会 (2014) http://library.jsce.or.jp/jsce/open/00549/2014/66-04-0024.pdf
道と線路　{S_OSM}""",
    ),
    "shinobazu-shore": dict(
        probe="D2",
        title="上野の不忍池の岸は、なぜ丸い？",
        sub="東京都台東区 ｜ 明治時代",
        head="なぜ岸が丸い？",
        lines=[
            ("東京の上野の、しのばずの池の岸は、なぜ、丸いのでしょうか？", "上野の不忍池|なぜ岸が丸い？", f"池：{OSM}"),
            ("明治時代に、池のまわりで、競馬をするためでした。", "明治時代に|競馬をするため", C_UENO),
            ("1884年に、池の一部を埋めて、ゆるやかな楕円に整えました。", "1884年に一部を埋め|ゆるやかな楕円に", f"{C_UENO} ／ 池：{OSM}"),
            ("その年の11月1日に、池をまわる最初の競馬が、開かれました。", "その年の11月1日|最初の競馬", C_UENO),
            ("池の競馬は、1892年まで。8年ほどで、終わりました。", "競馬は1892年まで|8年ほどで終わる", C_UENO),
            ("あなたの街にも、訳の分からない丸い道や池が、ありませんか？", "あなたの街にも|丸い道や池は無い？", C_UENO),
        ],
        basis=[
            "7. 不忍池の岸の形",
            "7. 共同競馬会社が 1884 年に池の一部を埋めた",
            "7. 「今日のようなゆるやかな楕円形に整備」",
            "7. 同年 11 月 1 日に最初の競馬",
            "7. 1892 年まで",
            "問い",
        ],
        note="1884年の線が、そのままいまの岸だとは言わない。岸はその後も手が入っている。",
        description=f"""上野の不忍池は、1884年（明治17年）に、競馬のために池の一部が埋められ、ゆるやかな楕円の形に整えられました。競馬は、その年の11月1日から1892年まで、池のまわりで開かれました。

池の岸は、そのあとも手が入っています。1884年の線が、そのまま残っているという意味ではありません。画の池の形は、いまの地図の形です。埋める前の岸の線は、模式図です。

出典・素材
台東区立図書館デジタルアーカイブ（ジャパンサーチ） https://jpsearch.go.jp/item/adeac-R100000094_I000119664_00
池と道　{S_OSM}""",
    ),
    "meguro-to-fuchu": dict(
        title="東京の目黒にあった競馬場は、なぜ府中へ引っ越した？",
        sub="東京都目黒区 ｜ 1907年から1933年",
        head="なぜ府中へ引っ越し？",
        lines=[
            ("東京の目黒にあった競馬場は、なぜ、府中へ引っ越したのでしょうか？", "目黒にあった競馬場|なぜ府中へ？", C_MEGURO),
            ("まわりに家がどんどん増えて、宅地の波に、勝てなくなったからです。", "まわりに家が増え|競馬場が街の中に", C_MEGURO),
            ("昭和3年には、目黒の町の人口は、5万5000人を超えていました。", "昭和3年の目黒町|5万5000人を超えた", C_MEGURO),
            ("しかも、土地はほとんどが借り物で、借り賃は、相場の4倍でした。", "土地はほぼ借り物|借り賃は相場の4倍", C_MEGURO),
            ("昭和8年に府中へ。目黒には、曲がった道が残りました。", "昭和8年に府中へ|目黒には曲がった道", f"{C_MEGURO} ／ {C_PREF}"),
            ("では、松江市の住宅地の道は、なぜ、輪の形なのでしょうか？", "松江市の住宅地は|なぜ道が輪の形？", C_MAP),
        ],
        basis=[
            "6. 東京 (目黒から府中、1933)",
            "6. 「押し寄せる宅地化の波には勝てず」府中へ",
            "6. 目黒町の人口は 1928 年に 55,839 人",
            "6. 6 万 4,000 余坪、大部分が借地で、借地料は相場の 4 倍",
            "6. 1933 年。confirmed_sites.csv の目黒競馬場: 住宅地などの道",
            "答えは matsue-loop で答える",
        ],
        note="",
        description=f"""1907年に目黒に開いた競馬場は、1933年に、いまの府中へ移りました。広さは6万4000坪あまり。土地の大部分は借地で、借り賃は相場の4倍だったと、目黒区は書いています。昭和3年（1928年）の目黒町の人口は5万5839人でした。

目黒の住宅地には、走路に沿って曲がった道の一部が残ります。人が住む所なので、見学のときは静かにお願いします。

出典・素材
目黒区「歴史を訪ねて 目黒競馬場」 https://www.city.meguro.tokyo.jp/shougaigakushuu/bunkasports/rekishibunkazai/keiba1.html
{S_PREF}""",
    ),
}


@lru_cache(2)
def data(name):
    return json.loads((HERE / f"out/data/vanished-racecourses-{name}.json").read_text())


def oval(x, y, w, h, n=120):
    """陸上のトラックの形。左右が半円。"""
    r0 = h / 2
    t = np.linspace(-math.pi / 2, math.pi / 2, n // 2)
    k = w / 2 - r0
    right = np.stack([x + k + r0 * np.cos(t), y + r0 * np.sin(t)], 1)
    left = np.stack([x - k - r0 * np.cos(t), y - r0 * np.sin(t)], 1)
    p = np.vstack([right, left])
    return np.vstack([p, p[:1]])


def horse(a, x, y, s, u, color=BROWN, rider=CORAL):
    """右へ走る馬と騎手。y は足もと。"""
    g = u * 40
    y -= 8 * s * abs(math.sin(g / 2))
    for dx, ph in ((-58, 0), (-44, 2.2), (44, 3.6), (58, 5.4)):  # 脚
        k = math.sin(g + ph)
        hip, knee = (x + dx * s, y - 82 * s), (x + (dx + 22 * k) * s, y - 45 * s)
        line(a, [hip, knee, (x + (dx + 40 * k - 10) * s, y - max(0, 14 * math.cos(g + ph)) * s)], color, max(4, int(13 * s)), halo=False)
    cv2.ellipse(a, (int(x), int(y - 98 * s)), (int(82 * s), int(33 * s)), 0, 0, 360, rgb(color), -1, cv2.LINE_AA)
    poly(a, [(x + 45 * s, y - 118 * s), (x + 78 * s, y - 78 * s), (x + 128 * s, y - 158 * s), (x + 102 * s, y - 178 * s)], color)
    poly(a, [(x + 98 * s, y - 180 * s), (x + 122 * s, y - 182 * s), (x + 168 * s, y - 140 * s), (x + 152 * s, y - 126 * s), (x + 112 * s, y - 145 * s)], color)
    poly(a, [(x + 102 * s, y - 176 * s), (x + 108 * s, y - 200 * s), (x + 118 * s, y - 178 * s)], color)
    line(a, [(x - 78 * s, y - 108 * s), (x - 118 * s, y - (92 + 14 * math.sin(g)) * s)], color, max(4, int(14 * s)), halo=False)
    poly(a, [(x - 22 * s, y - 126 * s), (x + 12 * s, y - 126 * s), (x + 46 * s, y - 178 * s), (x + 16 * s, y - 192 * s)], rider)
    dot(a, x + 44 * s, y - 204 * s, 19 * s, WHITE, 0)


def racer(a, p, f, c=CORAL, r_=17):
    """輪の上を走る点。"""
    q = cut(p, 0, max(f % 1, 0.002))[-1]
    dot(a, *q, r_, c)


def town_map(u, roads=LAND, zoom=0.05):
    d = data("matsue")
    cam = drift(fit(133.0508, 35.4478, 133.0578, 35.4524, (30, 160, 950, 960)), u, zoom)
    a = blank()
    for k, c, w in (("river", WATER, 16), ("roads", roads, 9), ("rail", GREY, 7)):
        for p in d[k]:
            line(a, xy(cam, p), c, w, halo=False)
    return a, cam, xy(cam, d["loop"])


def matsue_loop(j, u):
    if j == 0:
        a, cam, p = town_map(u, "#5d5b62")
        line(a, p, MINT, 26, max(0.01, 0.35 + 0.65 * seg(u, 0, 0.3)))
        ask(a, 820, 370, 330, WHITE, seg(u, 0.25, 0.4), u)
        put(a, 60, 120, "松江市の道", 130, WHITE, 1, "l")
        return a
    a = blank()
    if j == 1:
        p = oval(490, 370, 860, 400)
        line(a, p, BROWN, 62, halo=False)
        line(a, p, MINT, 8, halo=False)
        for k in range(5):
            racer(a, p, 0.1 + 0.055 * k + u * (0.75 + 0.03 * k), (CORAL, WHITE, ICE, MINT, GREY)[k], 20)
        put(a, 490, 370, "競馬場", 170, WHITE)
        line(a, [(0, 905), (1080, 905)], GREY, 8, halo=False)
        for k in range(3):
            horse(a, -120 + 1150 * u - 260 * k + 330, 900, 1.05, u + k * 0.13, (BROWN, GREY, "#9d8673")[k], (CORAL, MINT, ICE)[k])
        put(a, 490, 990, "昭和4年", 104, MINT, seg(u, 0.1, 0.25))
        return a
    if j == 2:
        p = oval(490, 640, 880, 560)
        poly(a, oval(490, 640, 800, 480), mix(GREEN, BG, 0.4))
        for i in range(6):  # 稲
            for k in range(13):
                x, y = 200 + 48 * k, 490 + 66 * i
                g = 5 * math.sin(u * 14 + k + i)
                for d in (-9, 0, 9):
                    line(a, [(x, y), (x + d + g, y - 34)], GREEN, 5, halo=False)
        line(a, p, BROWN, 58, halo=False)
        f = seg(u, 0.03, 0.5)
        line(a, p, MINT, 16, max(f, 0.01), halo=False)
        for k in range(3):
            racer(a, p, 0.05 * k + u * 1.1, (CORAL, WHITE, ICE)[k], 21)
        number(a, u, 1000, "m", 175, 230, MINT, end=0.5)
        put(a, 490, 660, "中は田んぼ", 140, WHITE, seg(u, 0.5, 0.65))
        return a
    if j == 3:
        p = oval(490, 640, 800, 480)
        q = seg(u, 0.25, 0.4)
        line(a, p, mix(BROWN, GREY, q), 60, halo=False)
        if q < 0.6:
            for k in range(3):
                racer(a, p, 0.06 * k + u * 1.6, (CORAL, WHITE, ICE)[k], 20)

        for i in range(24):
            g = seg(u, 0.35 + 0.018 * i, 0.44 + 0.018 * i)
            x, y = cut(p, 0, (i + 0.5) / 24)[-1]
            if g > 0:
                house(a, x, y + 25, 0.62 * g + 0.02)
        put(a, 60, 130, "競馬が終わる" if u < 0.4 else "戦後は市営住宅", 124, CORAL if u < 0.4 else MINT, 1, "l")
        put(a, 490, 640, "走路の跡に家" if u > 0.5 else "走路の跡", 116, WHITE, seg(u, 0.05, 0.15) if u < 0.5 else seg(u, 0.5, 0.62))
        note(a, SKETCH, 60, 1035)
        return a
    if j == 4:
        a, cam, p = town_map(u, "#5d5b62", 0.08)
        q = seg(u, 0.1, 0.45)
        poly(a, p, GREEN, 0.35 * q)
        line(a, p, MINT, 40, 1)
        racer(a, p, u * 1.2, WHITE, 18)
        c = p.mean(0)
        put(a, 60, 120, "市の土地は輪だけ", 112, MINT, seg(u, 0.05, 0.2), "l")
        put(a, *c, "中は別の人の土地", 84, WHITE, seg(u, 0.35, 0.5))
        put(a, 930, 985, "輪が道に残る", 120, WHITE, seg(u, 0.55, 0.7), "r")
        return a
    d = data("shinobazu")
    cam = drift(fit(139.7680, 35.7092, 139.7735, 35.7145, (60, 220, 920, 1020)), u, 0.06)
    p = xy(cam, d["shore"])
    poly(a, p, WATER)
    line(a, np.vstack([p, p[:1]]), ICE, 12)
    racer(a, p, u * 0.8, CORAL, 24)
    put(a, 60, 120, "上野の不忍池", 130, WHITE, 1, "l")
    ask(a, *(p.mean(0) + [0, 20]), 360, WHITE, 1, u)
    return a


def shinobazu_shore(j, u):
    d = data("shinobazu")
    cam = drift(fit(139.7680, 35.7092, 139.7735, 35.7145, (60, 190, 920, 1030)), u + (0 if j < 3 else 0.3), 0.05)
    p = xy(cam, d["shore"])
    c = p.mean(0)
    a = blank()
    if j == 0:
        for g in d["roads"]:
            line(a, xy(cam, g), LAND, 10, halo=False)
        for g in d["rail"]:
            line(a, xy(cam, g), GREY, 4, halo=False)
        poly(a, p, WATER)
        for k in range(12):  # さざ波
            x, y = c[0] - 190 + 85 * (k % 5), c[1] - 250 + 170 * (k // 4) + 14 * math.sin(u * 12 + k)
            line(a, [(x, y), (x + 60, y)], ICE, 5, halo=False)
        line(a, np.vstack([p, p[:1]]), ICE, 12, max(0.01, seg(u, 0, 0.35)))
        put(a, 60, 115, "不忍池", 160, WHITE, 1, "l")
        ask(a, c[0] + 20, c[1] + 40, 380, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        waves(a, 520, u, WATER, 10, 800)
        box(a, 0, 790, 1080, 1080, mix(GREEN, BG, 0.4))
        box(a, 0, 850, 1080, 960, BROWN)
        for k in range(8):
            tree(a, 60 + 140 * k, 520, 0.8)
        for k in range(3):
            horse(a, 860 - 300 * k + 420 * u - 180, 950, 1.35, u + 0.17 * k, (GREY, "#9d8673", HIGH)[k], (CORAL, MINT, ICE)[k])
        put(a, 490, 170, "池のまわりで競馬", 114, MINT, seg(u, 0.05, 0.2))
        put(a, 490, 335, "明治時代", 104, WHITE, seg(u, 0.2, 0.35))
        return a
    if j == 2:
        q = seg(u, 0.25, 0.6)
        n = len(p)
        t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        bump = 1 + (1 - q) * (0.10 + 0.13 * np.sin(5 * t + 0.6) + 0.06 * np.sin(9 * t))
        poly(a, c + (p - c) * np.maximum(bump, 1)[:, None], WATER)
        if 0.02 < q < 0.98:
            for k in range(16):
                m = c + (p[(k * n) // 16] - c) * (1.12 + 0.05 * math.sin(k * 3))
                dot(a, *m, 26 * math.sin(math.pi * q), BROWN, 0)
        line(a, np.vstack([p, p[:1]]), MINT, 16, q)
        racer(a, p, u * 0.7, WHITE, 16)
        put(a, 60, 110, "1884年", 170, WHITE, 1, "l")
        put(a, *c, "ゆるやかな楕円", 104, WHITE, seg(u, 0.5, 0.62))
        note(a, "元の岸は模式図", 60, 1035)
        return a
    if j == 3:
        box(a, 170, 120, 810, 560, HIGH)  # 日めくり
        box(a, 170, 120, 810, 235, CORAL)
        for x in (300, 680):
            box(a, x - 14, 80, x + 14, 160, GREY)
        put(a, 490, 180, "1884年", 92)
        put(a, 490, 395, "11月1日", 170, WHITE, seg(u, 0.02, 0.15))
        box(a, 0, 880, 1080, 960, BROWN)
        for k in range(3):
            horse(a, 200 + 270 * k + 330 * seg(u, 0.1, 1) - 190, 940, 1.3, u + 0.21 * k, ("#9d8673", GREY, HIGH)[k], (MINT, CORAL, ICE)[k])
        put(a, 490, 1015, "最初の競馬", 92, MINT, seg(u, 0.3, 0.45))
        return a
    if j == 4:
        line(a, [(110, 560), (870, 560)], GREY, 14, halo=False)
        q = seg(u, 0.05, 0.5)
        line(a, [(110, 560), (110 + 760 * max(q, 0.01), 560)], MINT, 24, halo=False)
        for k in range(9):
            if q >= k / 8 - 0.01:
                dot(a, 110 + 95 * k, 560, 19, MINT)
        horse(a, 110 + 760 * q, 535, 0.8, u if q < 1 else 0.2, GREY, CORAL)
        put(a, 170, 680, "1884年", 108)
        put(a, 815, 680, "1892年", 108, WHITE, seg(u, 0.4, 0.5))
        put(a, 490, 190, "8年ほど", 210, MINT, seg(u, 0.4, 0.55))
        waves(a, 860, u)
        put(a, 490, 975, "池は残った", 116, WHITE, seg(u, 0.6, 0.75))
        return a
    p = oval(490, 640, 760, 420)  # 街の中の丸い道
    for k in range(6):
        line(a, [(0, 330 + 135 * k), (1080, 330 + 135 * k)], LAND, 12, halo=False)
        line(a, [(80 + 185 * k, 260), (80 + 185 * k, 1080)], LAND, 12, halo=False)
    poly(a, p, BG)
    line(a, p, MINT, 34)
    for i in range(16):
        x, y = cut(oval(490, 655, 900, 560), 0, (i + 0.5) / 16)[-1]
        house(a, x, y + 25, 0.6)
    car(a, *(cut(p, 0, max((u * 0.8) % 1, 0.002))[-1] + [0, 22]), 0.6, CORAL)
    ask(a, 490, 640, 330, WHITE, 1, u)
    put(a, 60, 120, "丸い道、丸い池", 126, WHITE, 1, "l")
    return a


def meguro_to_fuchu(j, u):
    a = blank()
    if j == 0:
        p = oval(490, 420, 860, 440)
        poly(a, p, mix(GREEN, BG, 0.4))
        line(a, p, BROWN, 58, halo=False)
        for k in range(4):
            racer(a, p, 0.05 * k + u * 0.9, (CORAL, WHITE, ICE, MINT)[k], 20)
        put(a, 490, 420, "目黒の競馬場", 120)
        horse(a, 200 + 420 * u, 985, 1.5, u, BROWN, CORAL)
        ask(a, 850, 850, 330, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        p = oval(490, 620, 540, 300)
        spots = [(x, y) for y in range(330, 1060, 105) for x in range(75, 1010, 118) if not (165 < x < 815 and 440 < y < 880)]
        spots.sort(key=lambda s: -abs(s[0] - 490) * 0.9 - abs(s[1] - 640))
        for i, (x, y) in enumerate(spots):
            g = seg(u, 0.05 + 0.6 * i / len(spots), 0.13 + 0.6 * i / len(spots))
            if g > 0:
                house(a, x, y, 0.62 * g + 0.01)
        poly(a, p, mix(GREEN, BG, 0.4))
        line(a, p, BROWN, 44, halo=False)
        for k in range(3):
            racer(a, p, 0.07 * k + u * 1.1, (CORAL, WHITE, ICE)[k], 17)
        put(a, 490, 620, "競馬場", 116)
        put(a, 490, 150, "家が押し寄せる", 126, CORAL, seg(u, 0.2, 0.35))
        return a
    if j == 2:
        number(a, u, 55839, "人", 210, 210, MINT)
        k = seg(u, 0.02, 0.6)
        for i in range(56):
            if i < 56 * k:
                person(a, 95 + 60 * (i % 14), 590 + 132 * (i // 14) + 4 * math.sin(u * 15 + i), 0.74, MINT if i % 5 else WHITE)
        put(a, 60, 440, "昭和3年の目黒町", 88, WHITE, 1, "l")
        note(a, "1人の絵で約1000人", 60, 1035)
        return a
    if j == 3:
        vbars(a, u, [("相場", 1, "1", GREY), ("競馬場", 4, "4倍", CORAL)], 860, 400, 260, 170, 110, 0.02, 0.5)
        put(a, 60, 130, "土地の借り賃", 120, WHITE, 1, "l")
        for k in range(4):  # 4 段の区切り
            y = 860 - 115 * k
            if k and seg(u, 0.26, 0.5) > k / 4:
                line(a, [(585, y), (845, y)], BG, 8, halo=False)

        put(a, 265, 420, "高い！", 130, WHITE, seg(u, 0.55, 0.7))
        dot(a, 265 + 180 * math.sin(u * 5), 585, 14, CORAL, 0)
        return a
    if j == 4:
        cam = drift(fit(139.40, 35.57, 139.80, 35.76, (60, 200, 930, 960)), u, 0.05)
        a = land(cam)
        city(a, cam, "東京都", "目黒区", GREY, 0.8)
        city(a, cam, "東京都", "府中市", MINT, 0.85 * seg(u, 0.35, 0.55))
        p0, p1 = xy(cam, (139.702, 35.629)), xy(cam, (139.485, 35.665))
        arrow(a, p0, p1 + [40, -5], WHITE, 20, seg(u, 0.1, 0.45))
        f = seg(u, 0.1, 0.5)
        m = p0 + (p1 - p0) * f
        horse(a, m[0], m[1] - 25, 0.75, u, BROWN, CORAL) if f < 1 else None
        dot(a, *p0, 22, CORAL)
        put(a, *(p0 + [0, 95]), "目黒", 130, CORAL)
        put(a, *(p1 + [30, 110]), "府中", 130, MINT, seg(u, 0.4, 0.55))
        put(a, 60, 120, "昭和8年", 170, WHITE, 1, "l")
        q = seg(u, 0.6, 0.75)
        if q > 0:
            line(a, np.array([(p0[0] + 60 * math.cos(t), p0[1] + 60 * math.sin(t)) for t in np.linspace(-2.6, 0.9, 40)]), MINT, 14, q)
        run(a, np.array([p0, p1]), (u * 2) % 1, WHITE, 0.05)
        return a
    a, cam, p = town_map(u, "#5d5b62")

    line(a, p, MINT, 22)
    car(a, *(cut(p, 0, max((u * 0.7 + 0.1) % 1, 0.002))[-1] + [0, 20]), 0.55, CORAL)
    ask(a, *(p.mean(0) + [0, 5]), 300, WHITE, 1, u)
    put(a, 60, 120, "島根県松江市", 126, WHITE, 1, "l")
    return a
