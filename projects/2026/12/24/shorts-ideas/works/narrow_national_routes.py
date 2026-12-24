"""狭い国道。根拠は projects/_ideas/narrow-national-routes/research/findings.md。"""

import csv

from kit import *

C_STAT = "国土交通省「道路統計年報2025」（2024年3月末）"
C_CALC = "国土交通省「道路統計年報2025」から計算"
S_STAT = "国道の長さと幅　国土交通省 道路統計年報2025 https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/nenpo02.html"

WORKS = {
    "narrow-km": dict(
        title="国道なのに2車線が取れない道は、日本に何キロある？",
        sub="全国の国道 ｜ 車道の幅を数える",
        head="何キロある？",
        lines=[
            ("国道なのに、2車線が取れないほど狭い道は、何キロあるでしょうか？", "国道なのに狭い道|日本に何キロ？", SKETCH),
            ("答えは、およそ3400キロ。日本の国道の、6％です。", "約3,400キロ|国道の6％", C_STAT),
            ("そのうち764キロ以上は、車2台がすれ違えないほどの幅です。", "764キロは|すれ違えない幅", f"{C_STAT} ／ 道路構造令"),
            ("徳島県では、国道の4分の1が、2車線に足りない幅です。", "徳島県では|国道の4分の1", f"{C_CALC} ／ {C_PREF}"),
            ("でも、国が直接管理する国道なら、狭い道は1.2キロだけ。", "国の管理では|1.2キロだけ", C_STAT),
            ("では、そんなに狭い道が、なぜ、国道になったのでしょうか？", "狭い道が|なぜ国道に？", SKETCH),
        ],
        basis=["1 数え方", "2 全国の長さ (3,385.7 km、6.0%)", "2 (3.5 m 未満が764.4 km)、1 (小型車どうしで3.4 m)", "4 都道府県 (徳島 25.6%)", "2 (国の管理 24,261.6 km のうち 1.2 km)", "6 (別の回で答える)"],
        note="3,386 km の全部を「すれ違えない」と言わない。すれ違えない幅は「少なくとも764 km」",
        description=f"""車道の幅が5.5mに足りない国道の長さです。5.5mは、2.75mの車線を2本並べた幅です。2024年3月末で、全国の国道56,193kmのうち3,386km（6.0％）が、5.5mより狭い道でした。そのうち、車道の幅が3.5mに足りない区間は、少なくとも764kmあります。小型の車を2台並べた幅が3.4mなので、広い所で待たないと、すれ違えません。

割合がいちばん高いのは徳島県（25.6％）、長さがいちばん長いのは新潟県（212km）です。国が直接管理する国道（24,262km）では1.2kmだけで、残りは都道府県と政令指定都市が管理する国道にあります。

出典・素材
{S_STAT}
車の幅　道路構造令 第4条
{S_PREF}""",
    ),
    "why-narrow": dict(
        title="国道なのに、なぜ車がすれ違えないほど狭い道がある？",
        sub="全国の国道 ｜ 国道の決め方",
        head="なぜ狭い国道が？",
        lines=[
            ("国道なのに、なぜ、車がすれ違えないほど、狭い道があるのでしょうか？", "国道なのに|なぜこんなに狭い", SKETCH),
            ("国道を決める法律の条件に、道の幅が、入っていないからです。", "国道の条件に|道の幅は無い", "道路法 第5条"),
            ("街と街をつなぐ役目で、先に国道に決めて、広げるのは後でした。", "先に国道に決め|広げるのは後", "道路法 第5条 ／ 国会の会議録"),
            ("だから、減っていた狭い国道が、国道を増やした年に、また増えました。", "国道を増やすと|狭い国道も増えた", C_CALC),
            ("四国の439号は、2車線が取れない所が112キロあります。", "2車線が取れない|439号に112キロ", f"国土交通省の統計 ／ {C_PREF}"),
            ("あなたの街の国道にも、車がすれ違えない所は、ありますか？", "あなたの街の|国道はどう？", SKETCH),
        ],
        basis=["1 と 2", "6 なぜ国道なのに狭いのか (道路法 第5条)", "6 指定の理由と、その時の言葉", "3 昔からの移り変わり (1970、1975、1982、1993年に増える)、history.csv", "5 路線 (幅5.5 m未満。すれ違えない3.5 m未満は、439号で57.5 km。439号 112.3 km、425号 109.3 km)", "問い"],
        note="車の少ない山の中の道が多い。面白がって走りに行くことをすすめない",
        description=f"""国道に、車がすれ違えないほど狭い区間がある理由の話です。道路法の第5条は、国道を、都市や港などを結ぶ役目で決めていて、道の幅の条件はありません。つなぎたい所の道を先に国道にして、広げる工事は後から進めてきました。

折れ線は、幅5.5m以上に改良されていない国道の長さです。1953年の17,305kmから減ってきましたが、1963年、1970年、1975年、1982年、1993年に、国道が増えたのに合わせて増えました。2024年は3,691kmです（まだ改良と数えていない、幅の広い道も含みます）。車道の幅が5.5mに足りない区間が長い路線は、国道439号（四国、112km）と国道425号（紀伊半島、109km）です。

出典・素材
{S_STAT}
国道の決め方　道路法 第5条 https://laws.e-gov.go.jp/law/327AC1000000180
国道を増やした時の説明　1992年5月14日と1993年2月23日 参議院 建設委員会 会議録
路線の形　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(1)
def history():
    f = IDEAS / "narrow-national-routes/research/history.csv"
    return np.array([(float(r_["april"]), float(r_["not_improved_km"])) for r_ in csv.DictReader(open(f))])


@lru_cache(2)
def route(n):
    return [np.array(p) for p in json.loads((HERE / f"out/data/narrow-national-routes-{n}.json").read_text())]


def shield(a, x, y, s=1.0, num="439", word=True):
    """国道の標識: 角の丸い逆三角形。"""
    p = []
    c = np.array([(-150, -120), (150, -120), (0, 160)], float) * s
    for k in range(3):
        v, l_, r_ = c[k], c[k - 1], c[(k + 1) % 3]
        e0, e1 = v + (l_ - v) * 0.24, v + (r_ - v) * 0.24
        t = np.linspace(0, 1, 14)[:, None]
        p.append((1 - t) ** 2 * e0 + 2 * t * (1 - t) * v + t**2 * e1)
    p = np.vstack(p)
    poly(a, p * 1.1 + [x, y - 4 * s], WHITE)
    poly(a, p + [x, y], "#3f6f86")
    if word:
        put(a, x, y - 75 * s, "国道", max(int(56 * s), 56), WHITE)
    put(a, x, y - 5 * s, num, max(int(96 * s), 56), WHITE)


def front(a, x, y, s=1.0, color=CORAL):
    """正面から見た車。幅 1.7 m が 170*s px。"""
    poly(a, [(x - 66 * s, y - 80 * s), (x + 66 * s, y - 80 * s), (x + 50 * s, y - 145 * s), (x - 50 * s, y - 145 * s)], mix(color, WHITE, 0.45))
    box(a, x - 85 * s, y - 85 * s, x + 85 * s, y - 18 * s, color)
    for d in (-1, 1):
        box(a, x + d * 64 * s - 16 * s, y - 24 * s, x + d * 64 * s + 16 * s, y, BG)
        dot(a, x + d * 58 * s, y - 55 * s, 14 * s, WHITE, 0)


def pass_(a, y, half, road_=GREY):
    """山の中の狭い道の断面: 左は斜面、右は谷。"""
    poly(a, [(0, y - 420), (490 - half, y), (490 - half, 1080), (0, 1080)], GREEN)
    poly(a, [(490 + half, y), (1080, y + 330), (1080, 1080), (490 + half, 1080)], GREEN)
    box(a, 490 - half, y, 490 + half, 1080, BROWN)
    box(a, 490 - half, y, 490 + half, y + 26, road_)


def narrow_km(j, u):
    if j == 0:
        a = blank()
        pass_(a, 800, 200)
        q = 14 * math.sin(u * 14)
        front(a, 405 + q * 0.3, 800, 1.0, CORAL)
        front(a, 590 + 260 * (1 - seg(u, 0.05, 0.4)) - q * 0.3, 800 - 60 * (1 - seg(u, 0.05, 0.4)), 1.0, ICE)
        shield(a, 800, 420, 1.05, "???", True)
        put(a, 490, 110, "国道なのに狭い", 130, WHITE)
        ask(a, 300, 380, 250, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 110, "2車線が取れない国道", 94, WHITE)
        put(a, 490, 205, "車道の幅が5.5m未満", 60, GREY)
        number(a, u, 3400, "km", 330, 190, MINT, pre="約", x=520)
        cells(a, u, 100, 6, CORAL, LAND, 20, 60, 530, 860, 0.1, 0.5, False)
        put(a, 490, 830, "国道の6％", 150, CORAL, seg(u, 0.4, 0.52))
        box(a, 0, 960, 1080, 1080, GREY)
        car(a, -80 + 1100 * u, 1040, 1.0, ICE)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 110, "少なくとも", 100, WHITE, 1, "l")
        number(a, u, 764, "km", 300, 280, CORAL)
        s = 1.75  # 1 m = 175 px
        box(a, 490 - 175 * s, 900, 490 + 175 * s, 940, GREY)
        x = 900 - 260 * seg(u, 0.3, 0.6)
        front(a, 490 - 88 * s, 900, s, CORAL)
        front(a, 490 + 88 * s + (x - 640), 900, s, ICE)
        arrow(a, (490, 965), (490 - 175 * s, 965), WHITE, 10)
        arrow(a, (490, 965), (490 + 175 * s, 965), WHITE, 10)
        put(a, 490, 1028, "3.5m", 84, WHITE)
        put(a, 490, 520, "2台で3.4m", 104, WHITE, seg(u, 0.55, 0.68))
        for k in range(3):
            dot(a, 860 + 34 * k, 110, 12, CORAL if int(u * 15) % 3 >= k else LAND)
        return a
    if j == 3:
        cam = drift(look("徳島県", area=(80, 250, 910, 860)), u, 0.05)
        a = land(cam, {"徳島県": LAND})
        pref(a, cam, "徳島県", mix(LAND, WHITE, 0.4))
        for p in route("439"):
            line(a, xy(cam, p), CORAL, 12, seg(u, 0.05, 0.7) or 0.01)
        c = xy(cam, centre("徳島県"))
        put(a, 60, 110, "徳島県", 140, WHITE, 1, "l")
        put(a, 940, 110, "国道の", 96, WHITE, 1, "r")
        pie(a, 200, 900, 130, 0.256, CORAL, GREY, seg(u, 0.1, 0.45))
        number(a, u, 25.6, "％", 930, 190, CORAL, ".1f", x=640)
        put(a, c[0] - 60, c[1] - 110, "国道439号", 76, CORAL, seg(u, 0.4, 0.55))
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "5.5mより狭い国道", 104, WHITE)
        hbars(a, u, [("国が直接管理", 1.2, "1.2km", MINT), ("県や市が管理", 3384.5, "3,385km", CORAL)], 290, 330, h=130, size=104, word=62, end=0.7)
        car(a, 60 + 850 * u, 1050, 0.85, ICE)
        return a
    a = blank()
    pass_(a, 850, 130)
    front(a, 490, 850 - 5 * abs(math.sin(u * 20)), 1.1, CORAL)
    shield(a, 490, 420 + 10 * math.sin(u * 9), 1.35, "？", True)
    put(a, 490, 110, "なぜ国道に？", 150, WHITE)
    ask(a, 850, 640, 260, WHITE, 1, u)
    return a


def why_narrow(j, u):
    if j == 0:
        a = blank()
        q = seg(u, 0.05, 0.4)
        # 手前へ続く細い道
        for x, s in ((90, 2.6), (240, 1.7), (770, 1.8), (910, 2.5)):
            tree(a, x, 900 if s > 2 else 760, s)
        t = np.linspace(0, 1, 40)
        w = 8 + 190 * t**1.6
        cx = 490 + 60 * np.sin(4 * t) * (1 - t)
        y = 540 + 540 * t
        poly(a, np.vstack([np.stack([cx - w, y], 1), np.stack([cx + w, y], 1)[::-1]]), GREY)
        front(a, 490, 860 + 40 * q, 1.35 + 0.15 * q, CORAL)
        front(a, 508, 640 + 20 * q, 0.42 + 0.12 * q, ICE)
        shield(a, 190, 330, 1.0, "425")
        put(a, 490, 110, "すれ違えない国道", 112, WHITE)
        ask(a, 640, 370, 280, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        box(a, 50, 60, 940, 1040, HIGH)
        put(a, 490, 170, "国道の条件", 124, WHITE)
        for i, (t, ok) in enumerate((("県庁と街を結ぶ", 1), ("大きな港へ行く", 1), ("道の幅", 0))):
            y = 390 + 215 * i
            q = seg(u, 0.05 + 0.17 * i, 0.15 + 0.17 * i)
            put(a, 280, y, t, 80 if ok else 130, "#2f8f78" if ok else CORAL, q, "l")
            if ok:
                line(a, [(165, y), (195, y + 32), (245, y - 36)], "#2f8f78", 20, q, halo=False)
            else:
                cross(a, 205, y, 40, CORAL, seg(u, 0.5, 0.6), 18)
        put(a, 490, 965, "条件に無い", 100, CORAL, seg(u, 0.55, 0.68))
        dot(a, 160 + 660 * u, 275, 10, CORAL, 0)
        return a
    if j == 2:
        a = blank()
        for x in (110, 870):
            building(a, x - 40, 560, 80, 200, GREY)
            building(a, x + 45, 560, 80, 290, GREY)
        w = 16 + 80 * seg(u, 0.55, 0.9)
        box(a, 190, 560 - w / 2, 790, 560 + w / 2, MINT if u > 0.55 else GREY)
        box(a, 0, 610, 1080, 616, LAND)
        shield(a, 490, 320, 1.0, "国道", False) if u > 0.12 else None
        put(a, 60, 750, "1 先に国道に決める", 96, WHITE, seg(u, 0.08, 0.2), "l")
        put(a, 60, 920, "2 後から広げる", 110, MINT, seg(u, 0.5, 0.62), "l")
        car(a, 230 + 500 * u, 562, 0.55, CORAL)
        note(a, SKETCH, 940, 1020, "r")
        return a
    if j == 3:
        a = blank()
        d = history()
        x = lambda v: 90 + 830 * (v - 1953) / 71  # noqa: E731
        y = lambda v: 890 - 640 * v / 17305  # noqa: E731
        line(a, [(80, 890), (940, 890)], GREY, 7, halo=False)
        p = np.stack([x(d[:, 0]), y(d[:, 1])], 1)
        q = seg(u, 0, 0.75)
        now = 1953 + 71 * q
        line(a, p[: max(2, int((d[:, 0] <= now).sum()))], GREY, 12)
        for v in (1963, 1970, 1975, 1982, 1993):
            i = int(np.where(d[:, 0] == v)[0][0])
            if now > v:
                line(a, p[i - 1 : i + 1], CORAL, 20)
        put(a, 940, 110, "狭い国道の長さ", 104, WHITE, 1, "r")
        put(a, 940, 280, "国道を増やした年", 96, CORAL, seg(u, 0.55, 0.7), "r")
        put(a, 90, 940, "1953年", 72, GREY, 1, "l")
        put(a, 930, 940, "2024年", 72, GREY, 1, "r")
        dot(a, *p[max(1, int((d[:, 0] <= now).sum())) - 1], 18 + 4 * math.sin(u * 25), WHITE)
        note(a, "幅5.5m以上に改良していない国道", 490, 1045, "m")
        return a
    if j == 4:
        cam = drift(fit(132.4, 32.75, 136.6, 34.9, (30, 190, 960, 900)), u, 0.04)
        a = land(cam)
        for i, (n, c, dy) in enumerate((("439", (133.55, 33.68), 175), ("425", (135.85, 34.02), 215))):
            q = max(seg(u, 0.05 + 0.3 * i, 0.4 + 0.3 * i), 0)
            if q > 0:
                for p in route(n):
                    line(a, xy(cam, p), CORAL, 12, q)
            x = xy(cam, c)
            put(a, x[0] - 20, x[1] + dy, f"{n}号", 104, CORAL, seg(u, 0.1 + 0.3 * i, 0.2 + 0.3 * i))
        put(a, 490, 110, "2車線が取れない所", 104, WHITE)
        put(a, 60, 925, "四国 112km", 88, WHITE, seg(u, 0.3, 0.42), "l")
        put(a, 940, 830, "紀伊 109km", 88, WHITE, seg(u, 0.6, 0.72), "r")
        note(a, "赤い線は路線の全体", 940, 1040, "r")
        return a
    a = blank()
    box(a, 0, 820, 1080, 1080, GREEN)
    w = 330 - 190 * (0.5 - 0.5 * math.cos(u * 6))
    poly(a, [(470, 560), (510, 560), (490 + w, 1080), (490 - w, 1080)], GREY)
    front(a, 490, 1000, 1.25, CORAL)
    shield(a, 190, 560, 1.15, "？")
    ask(a, 800, 560, 300, WHITE, 1, u)
    put(a, 490, 120, "あなたの街の", 130, WHITE)
    put(a, 490, 290, "国道は広い？", 144, MINT)
    return a
