"""日本一長い路線バスと、列車の来なかったトンネル。根拠は projects/_ideas/longest-bus-route/research/findings.md。"""

from kit import *

C_BUS = "奈良交通の時刻表（2026年12月）"
C_WAY = f"道：国土数値情報、{OSM}"
C_MOVE = "十津川村の公式ページ"


@lru_cache(1)
def route():
    d = json.loads((HERE / "out/data/longest-bus-route-route.json").read_text())
    return np.array(d["path"]), np.array(d["s"]), np.array(d["h"]), {s[0]: s[1:] for s in d["stops"]}


def bus(a, x, y, s=1.0, color=MINT):
    box(a, x - 170 * s, y - 165 * s, x + 170 * s, y - 20 * s, color)
    for k in range(4):
        box(a, x - 145 * s + 76 * s * k, y - 135 * s, x - 90 * s + 76 * s * k, y - 78 * s, BG)
    for k in (-100, 100):
        dot(a, x + k * s, y - 20 * s, 30 * s, WHITE, 7)


def rail(a, x0, x1, y, color=GREY):
    line(a, [(x0, y), (x1, y)], color, 12, halo=False)
    for x in np.arange(x0 + 10, x1, 46):
        box(a, x, y + 6, x + 22, y + 26, BROWN)


def cars(a, x, y, s=1.0, color=CORAL):
    """2 両の列車。x は先頭 (右端)、y は足もと。"""
    for k in range(2):
        x1 = x - k * 250 * s
        box(a, x1 - 235 * s, y - 130 * s, x1, y - 18 * s, color)
        for i in range(4):
            box(a, x1 - 215 * s + 54 * i * s, y - 108 * s, x1 - 178 * s + 54 * i * s, y - 66 * s, BG)
        for i in (-190, -45):
            dot(a, x1 + i * s, y - 16 * s, 18 * s, WHITE, 5)


WORKS = {
    "train-never-came": dict(
        probe="B1",
        title="奈良県の山にある5キロの鉄道トンネル、なぜ列車が1本も走らなかった？",
        sub="奈良県五條市 ｜ 天辻トンネル",
        head="なぜ列車が来ない？",
        lines=[
            ("奈良県の鉄道トンネルを、なぜ、列車が1本も走らなかったのでしょうか？", "奈良県のトンネルに|なぜ列車が来ない？", "模式図"),
            ("五条から新宮への鉄道の工事が、途中で、止まってしまったからです。", "五条から新宮へ|鉄道工事が止まった", f"五條市の資料 ／ {C_WAY}"),
            ("てんつじトンネルは、長さおよそ5キロ。1971年にできました。", "天辻トンネル|約5キロ、1971年", "五條市公共施設等総合管理計画（5,039m）"),
            ("でも、その8年前には、谷の国道を、バスが走り始めていました。", "8年前の1963年に|谷の道をバスが走る", "奈良交通の資料"),
            ("国鉄の財政も重なり、1980年代に、工事は止まりました。", "1980年代のはじめ|工事は中止に", "奈良県と五條市の資料、国会会議録"),
            ("谷を走る日本一長い路線バスは、端から端まで、何時間でしょうか？", "日本一長い路線バス|端から端まで何時間？", "高速道路を使わない、1本の系統で（奈良交通）"),
        ],
        basis=["五新線の年表、1971 年", "答え / 年表 (1982 年に中止。1980 年とする記事もある)", "年表 1971 年 / 親の点検 (5,039.0 m)",
               "年表 1963 年 / 始まりは 1963-03-01", "答え (1 つの原因に決めない。国鉄の財政と紀勢線の全通も重なる)", "いまの路線 (6 時間 32 分。もう 1 本で答える)"],
        note="「バスのせいで中止になった」と書かない。工事が止まった年は、1980年と1982年の2通りがある。",
        description=f"""奈良県五條市の天辻（てんつじ）トンネルは、五条と和歌山県の新宮を結ぶ鉄道のために、1971年にできました。長さは5,039メートルです。谷の国道には、1963年から奈良と新宮を結ぶバスが走っていました。鉄道の工事は1980年代のはじめに止まり、列車は走りませんでした。

工事が止まったわけは、1つではありません。国鉄の赤字や、海沿いの紀勢線が先に全通したことなども重なっています。地図の点線は、計画の道筋の目安です。

出典・素材
トンネル　五條市公共施設等総合管理計画 https://www.city.gojo.lg.jp/material/files/group/55/sogokanri_202409.pdf
バスの始まり　奈良交通 https://www.narakotsu.co.jp/80th/shingu.html
工事の中止　奈良県 https://www.pref.nara.lg.jp/site/okuyamato/area/gojo.html
道のり　国土数値情報 バス停留所データ（国土交通省）、{S_OSM}
{S_PREF}""",
    ),
    "longest-bus-hours": dict(
        title="日本一長い路線バスは、端から端まで何時間かかる？",
        sub="奈良県から和歌山県へ ｜ 八木新宮線",
        head="端から端まで何時間？",
        lines=[
            ("日本一長い路線バスは、端から端まで、何時間かかるでしょうか？", "日本一長い路線バス|何時間かかる？", "高速道路を使わない、1本の系統で（奈良交通）"),
            ("6時間32分。奈良県と、和歌山県の新宮を結びます。", "6時間32分|奈良県から新宮駅へ", f"{C_BUS} ／ {C_WAY}"),
            ("道のりは、約170キロ。停留所は、168か所です。", "約170キロ|停留所は168か所", "奈良交通の公式ページ"),
            ("計算すると、端から端まで乗る人は、1便に、1人か2人ほどです。", "乗り通す人は|1便に1人か2人", "奈良交通の記念乗車証（2025年9月に1万人）からの計算"),
            ("停留所の近くに住む人の、4人に3人は、北の端の街にいます。", "住む人の4人に3人は|北の端の街に", "2020年国勢調査（停留所から500m以内を計算）"),
            ("日本一長い路線バスは、なぜ、奈良県の山を走るのでしょうか？", "日本一長いバスは|なぜ山の中を走る？", C_WAY),
        ],
        basis=["いまの路線", "いまの路線 (9:15 発、15:47 着)", "いまの路線 (169.3 km、168)", "だれが乗っているのか (1 便に 0.8 人、片道だけの証なら 1.6 人)",
               "だれが乗っているのか、沿線の人口 (76 %、道のりの 15 %)", "答え (もう 1 本で答える)"],
        note="2026年11月9日から2027年3月末まで谷瀬の吊り橋のあたりで迂回。6時間32分は迂回の期間中に見た時刻表の値で、画と帯に「2026年12月の時刻表」と入れてある。公開の前に、時刻と所要時間を奈良交通のページで確かめる。",
        description=f"""奈良県の大和八木駅と和歌山県の新宮駅を結ぶ、奈良交通の八木新宮線です。「日本一」は、高速道路を使わない路線を、1本の系統として数えた場合です。大和八木駅を9時15分に出る便は、新宮駅に15時47分に着きます（2026年12月に見た時刻表）。途中に3回の休憩があります。このときは、2027年3月末までの予定で、谷瀬の吊り橋のあたりを迂回していました。迂回が終わると、時間は変わるかもしれません。

乗り通す人の数は、記念の乗車証を受け取った人が約5年9か月で1万人になったことからの計算です。受け取らない人は入っていません。住む人は、停留所から500メートル以内を国勢調査のメッシュで数えました。北の端は、大和八木駅から五条駅までです。

出典・素材
路線　奈良交通 https://www.narakotsu.co.jp/temporary/yagi-shingu/ ／ https://www.narakotsu.co.jp/yagishingu_10000/
人口　総務省統計局「令和2年国勢調査」（e-Stat）を加工
道のり　国土数値情報 バス停留所データ（国土交通省）、{S_OSM}
{S_PREF}""",
    ),
    "shintotsukawa-name": dict(
        title="北海道の新十津川町は、なぜ奈良県の村と同じ名前？",
        sub="北海道と奈良県 ｜ 2つの十津川",
        head="なぜ同じ名前？",
        lines=[
            ("北海道のシントツカワチョウは、なぜ、奈良県の村と同じ名前なのでしょう？", "北海道の新十津川町|なぜ奈良県の名前？", C_PREF),
            ("奈良県の、十津川村の人たちが移り住んで、開いた町だからです。", "十津川村の人たちが|開いた町", C_MOVE + " ／ 県の形：国勢調査の境界データ"),
            ("明治の水害のあと、2489人が、北海道へ移りました。", "1889年の水害で|2489人が北海道へ", C_MOVE),
            ("シントツカワチョウは、奈良県の十津川村を、母の村と呼んでいます。", "十津川村を|母の村と呼ぶ", C_MOVE),
            ("町と村は、ひし形と十字の、同じしるしを使っています。", "町と村のしるしは|どちらも菱と十字", C_MOVE),
            ("あなたの街の名前にも、遠くのふるさとが、隠れているでしょうか？", "あなたの街の名前|ふるさとはどこ？", "模式図"),
        ],
        basis=["道と谷、1889 年の水害と新十津川町", "同じ節", "同じ節 (600 戸の 2,489 人)", "同じ節 (「母村」と呼ぶ)", "同じ節 (町章と村章は同じ菱十字)", "問いだけ"],
        note="水害で亡くなった人がいる。固定コメントや題で、被害の大きさを面白がる言い方をしない。",
        description=f"""1889年（明治22年）の大きな水害のあと、奈良県の十津川村から600戸、2,489人が北海道へ移りました。その人たちが開いたのが、いまの新十津川町です。町は十津川村を「母村（ぼそん）」と呼び、町の章と村の章は、どちらも同じ菱十字（ひしじゅうじ）です。

しるしの絵は、ひし形と十字という形の説明です。実物の写しではありません。

出典・素材
新十津川町とのつながり　十津川村 https://www.vill.totsukawa.lg.jp/about/shintotsukawa/
{S_PREF}""",
    ),
}

KII = fit(135.35, 33.62, 136.2, 34.62, (40, 40, 940, 1040))


def kii(u, cam=None):
    cam = drift(cam or KII, u, 0.05)
    a = land(cam, {"奈良県": mix(MINT, LAND, 0.72)})
    return a, cam


def portal(a, x, y, s=1.0):
    """山のトンネルの入り口。"""
    mountain(a, x, y, 1500 * s, 860 * s, GREEN)
    t = np.linspace(math.pi, 2 * math.pi, 40)
    for r_, c in ((262, GREY), (205, BG)):
        poly(a, np.vstack([[(x - r_ * s, y)], np.stack([x + r_ * s * np.cos(t), y - 190 * s + r_ * s * np.sin(t)], 1), [(x + r_ * s, y)]]), c)


def train_never_came(j, u):
    if j == 0:
        a = blank()
        portal(a, 490, 880)
        box(a, 0, 878, 1080, 1080, BROWN)
        for i in range(6):  # 奥へ続く、列車の来ない線路の土台
            y = 895 + i * 32
            line(a, [(490 - 60 - 26 * i, y), (490 + 60 + 26 * i, y)], mix(BROWN, BG, 0.45), 12, halo=False)
        put(a, 490, 110, "約5キロ", 170, WHITE)
        ask(a, 490, 700, 320, WHITE, seg(u, 0.2, 0.35), u)
        g = 0.5 + 0.5 * math.sin(u * 16)
        for k in (-1, 1):
            dot(a, 490 + 330 * k, 940, 26 + 8 * g, CORAL)
        return a
    if j == 1:
        a, cam = kii(u)
        p, s, _, st = route()
        k = int(np.argmin(np.abs(s - st["五条駅"][2])))
        q = xy(cam, p[k:])
        line(a, q, GREY, 12, 1, DASH)
        line(a, q, MINT, 26, 0.19 * seg(u, 0.05, 0.35))
        e = cut(q, 0, 0.19)[-1]
        cross(a, *e, 56, CORAL, seg(u, 0.4, 0.52))
        pin(a, q[0], "五条", -45, -20, 120, WHITE)
        pin(a, q[-1], "新宮", -45, -40, 120, WHITE)
        put(a, e[0] + 80, e[1], "止まった", 100, CORAL, seg(u, 0.45, 0.57), "l")
        if u > 0.55:
            run(a, q, 0.19 * ((u * 3) % 1), WHITE, 0.03, 12)
        note(a, "点線は計画の目安", 60, 1030)
        return a
    if j == 2:
        a = blank()
        mountain(a, 490, 760, 1300, 480, GREEN)
        box(a, 0, 758, 1080, 1080, BROWN)
        q = seg(u, 0.05, 0.45)
        line(a, [(75, 700), (75 + 830 * q, 700)], BG, 74, halo=False)
        for k in range(12):
            x = 110 + 70 * k
            if x < 60 + 830 * q:
                dot(a, x, 680, 9 + 4 * math.sin(u * 30 - k), MINT, 0)
        number(a, u, 5, "キロ", y=170, size=280, pre="約")
        put(a, 490, 900, "天辻トンネル", 130, WHITE)
        note(a)
        return a
    if j == 3:
        a = blank()
        mountain(a, 60, 830, 900, 560, GREEN)
        mountain(a, 960, 830, 900, 640, GREEN)
        box(a, 0, 800, 1080, 870, GREY)
        for i in range(8):
            box(a, 30 + 140 * i, 828, 100 + 140 * i, 842, WHITE)
        waves(a, 910, u)
        bus(a, -120 + 1050 * u, 815, 1.25)
        put(a, 490, 170, "1963年", 250, WHITE)
        put(a, 490, 380, "バスが先に走る", 120, MINT, seg(u, 0.2, 0.32))
        return a
    if j == 4:
        a = blank()
        years(a, u, [(1963, "1963年", "バス"), (1971, "1971年", "トンネル"), (1982, "80年代初め", "工事中止")], y=560, end=0.55, size=96, word=88)
        q = seg(u, 0.5, 0.65)
        put(a, 490, 110, "国鉄の財政なども", 96, WHITE)
        cross(a, 290, 905, 80, CORAL, q)
        cars(a, 60 + 420 * min(u, 0.55) / 0.55, 960, 0.8, mix(CORAL, LAND, q))
        rail(a, 40, 480, 968)
        if q > 0:
            for k in range(3):
                dot(a, 560 + 100 * k, 960, 14 + 6 * math.sin(u * 22 - k), GREY, 0)
        return a
    a = blank()
    box(a, 0, 830, 1080, 900, GREY)
    for i in range(9):
        x = (140 * i - u * 900) % 1260 - 120
        box(a, x, 858, x + 70, 872, WHITE)
    for i in range(4):
        x = (330 * i - u * 500) % 1320 - 130
        tree(a, x, 830, 1.6)
    bus(a, 400, 850 + 4 * math.sin(u * 50), 1.7)
    put(a, 490, 150, "何時間？", 210, WHITE)
    ask(a, 830, 480, 330, WHITE, seg(u, 0.2, 0.35), u)
    return a


def clock(a, x, y, r_, h, color=WHITE):
    """時計。h は時 (小数)。"""
    dot(a, x, y, r_, color, 0)
    dot(a, x, y, r_ * 0.9, BG, 0)
    for k in range(12):
        t = math.radians(30 * k)
        dot(a, x + r_ * 0.76 * math.sin(t), y - r_ * 0.76 * math.cos(t), r_ * 0.045, color, 0)
    for v, n, w in ((h / 12, 0.48, 0.09), (h % 1, 0.7, 0.05)):
        t = 2 * math.pi * v
        line(a, [(x, y), (x + r_ * n * math.sin(t), y - r_ * n * math.cos(t))], MINT, max(3, round(r_ * w)), halo=False)


def longest_bus_hours(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 880, 1080, 950, GREY)
        for i in range(9):
            x = (140 * i - u * 900) % 1260 - 120
            box(a, x, 908, x + 70, 922, WHITE)
        bus(a, 330, 900 + 4 * math.sin(u * 50), 1.6)
        clock(a, 700, 470, 230, 9.25 + 4 * u)
        put(a, 60, 130, "何時間？", 150, WHITE, 1, "l")
        return a
    if j == 1:
        a, cam = kii(u)
        p, s, _, st = route()
        q = xy(cam, p)
        f = seg(u, 0, 0.5)
        line(a, q, GREY, 10)
        line(a, q, MINT, 24, f)
        run(a, q, f if f < 1 else (u * 2.2) % 1, WHITE, 0.05, 14)
        pin(a, q[0], "大和八木駅", -50, 10, 84, WHITE)
        pin(a, q[-1], "新宮駅", -40, 10, 110, WHITE)
        m = int(392 * f)
        put(a, 60, 560, f"{m // 60}時間{m % 60}分", 150, MINT, 1, "l")
        put(a, 60, 690, "2026年12月の時刻表", 60, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        number(a, u, 170, "km", y=190, size=310, pre="約")
        n = int(168 * seg(u, 0.1, 0.5))
        for i in range(168):
            x, y = 70 + 40 * (i % 22), 470 + 52 * (i // 22)
            dot(a, x, y, 13, MINT if i < n else LAND, 0)
        k = int(u * 60) % 168
        dot(a, 70 + 40 * (k % 22), 470 + 52 * (k // 22), 21, WHITE, 0)
        put(a, 490, 960, "停留所 168", 150, WHITE)
        return a
    if j == 3:
        a = blank()
        box(a, 60, 330, 920, 850, MINT)
        for i in range(5):
            box(a, 95 + 165 * i, 380, 225 + 165 * i, 600, BG)
        for x in (230, 750):
            dot(a, x, 855, 80, WHITE, 14)
            dot(a, x, 855, 34, BG, 0)
        on = [seg(u, 0.1, 0.25), seg(u, 0.3, 0.45)]
        for i in range(5):  # 窓に人。乗り通す人だけ色が付く
            go = i in (1, 3)
            y = 600 + 8 * math.sin(u * 22 + i)
            if go or u < 0.65:
                person(a, 160 + 165 * i, y, 1.25, mix(GREY, CORAL, on[i == 3]) if go else mix(GREY, BG, seg(u, 0.4, 0.65)))
        put(a, 490, 170, "1人か2人", 210, CORAL, seg(u, 0.15, 0.3))
        put(a, 490, 985, "計算からの目安", 84, WHITE)
        return a
    if j == 4:
        a = blank()
        line(a, [(490, 90), (490, 1000)], GREY, 14, halo=False)
        q = seg(u, 0.05, 0.45)
        line(a, [(490, 90), (490, 90 + 136 * max(q, 0.01))], MINT, 44, halo=False)
        for i in range(12):
            g = seg(u, 0.03 * i, 0.12 + 0.03 * i)
            c = MINT if i < 9 else GREY
            x, y = (565 + 62 * (i % 5), 170 + 135 * (i // 5)) if i < 9 else (575 + 90 * (i - 9), 640 + 130 * (i - 9))
            if g > 0:
                person(a, x, y + 6 * math.sin(u * 20 + i), 0.85 * g, c)
        put(a, 440, 170, "北の街", 120, MINT, 1, "r")
        put(a, 440, 330, "4分の3", 130, MINT, seg(u, 0.3, 0.42), "r")
        put(a, 440, 760, "残り全部", 100, GREY, 1, "r")
        bus(a, 490, 140 + 830 * u, 0.42, WHITE)
        return a
    a, cam = kii(u)
    q = xy(cam, route()[0])
    line(a, q, MINT, 24)
    run(a, q, (u * 1.3) % 1, WHITE, 0.06, 15)
    for i, (x, y) in enumerate(((330, 560), (650, 480), (700, 700), (330, 760))):
        g = seg(u, 0.05 + 0.06 * i, 0.15 + 0.06 * i)
        if g > 0:
            mountain(a, x, y, 220 * g, 140 * g, GREEN)
    ask(a, 800, 420, 360, WHITE, seg(u, 0.25, 0.4), u)
    put(a, 60, 110, "奈良県の山", 120, WHITE, 1, "l")
    return a


HOK = look("北海道", area=(40, 170, 940, 930))
SHIN, TOTSU = (141.85, 43.54), (135.79, 33.98)


def mark(a, x, y, r_, color, q=1.0):
    """ひし形と十字。形の説明の絵で、実物の写しではない。"""
    poly(a, [(x, y - r_ * q), (x + r_ * q, y), (x, y + r_ * q), (x - r_ * q, y)], color)
    k = seg(q, 0.6, 1)
    if k > 0:
        line(a, [(x - r_ * 0.5 * k, y), (x + r_ * 0.5 * k, y)], BG, round(r_ * 0.2), halo=False)
        line(a, [(x, y - r_ * 0.5 * k), (x, y + r_ * 0.5 * k)], BG, round(r_ * 0.2), halo=False)


def shintotsukawa_name(j, u):
    if j == 0:
        cam = drift(HOK, u, 0.06)
        a = land(cam)
        city(a, cam, "北海道", "新十津川町", MINT)
        x = xy(cam, SHIN)
        pulse(a, x, u, MINT, 60)
        put(a, 490, 110, "新十津川町", 150, MINT)
        ask(a, 760, 800, 330, WHITE, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        city(a, cam, "北海道", "新十津川町", MINT)
        city(a, cam, "奈良県", "十津川村", MINT)
        s, e = xy(cam, TOTSU), xy(cam, SHIN)
        p = np.stack([np.linspace(s[0], e[0], 60) - 110 * np.sin(np.linspace(0, math.pi, 60)), np.linspace(s[1], e[1], 60) - 60 * np.sin(np.linspace(0, math.pi, 60))], 1)
        f = seg(u, 0.1, 0.5)
        line(a, p, CORAL, 16, f)
        run(a, p, f if f < 1 else (u * 2) % 1, WHITE, 0.08, 14)
        pin(a, s, "十津川村", 40, 85, 110, WHITE)
        pin(a, e, "新十津川町", -45, -30, 100, WHITE, seg(u, 0.35, 0.48))
        return a
    if j == 2:
        a = blank()
        waves(a, 900, u)
        ship(a, 120 + 640 * u, 920 + 8 * math.sin(u * 24), 1.9)
        number(a, u, 2489, "人", y=420, size=290)
        put(a, 490, 170, "1889年", 160, WHITE)
        note(a, "船は、海を渡ることを表す絵")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 880, 1080, 1080, LAND)
        mountain(a, 230, 880, 520, 330, GREEN)
        house(a, 230, 880, 1.7)
        house(a, 760, 880, 1.7, WHITE, MINT)
        q = seg(u, 0.2, 0.5)
        t = np.linspace(0, math.pi, 50)
        p = np.stack([495 + 265 * np.cos(t), 600 - 170 * np.sin(t)], 1)
        line(a, p, CORAL, 18, q)
        if q > 0.9:
            run(a, p, (u * 1.8) % 1, WHITE, 0.1, 13)
        put(a, 490, 160, "母の村", 220, CORAL, seg(u, 0.25, 0.4))
        put(a, 230, 980, "十津川村", 100, WHITE)
        put(a, 740, 980, "新十津川町", 86, WHITE)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.4)
        r_ = 215 + 8 * math.sin(u * 20)
        mark(a, 255, 480, r_, MINT, max(q, 0.05))
        mark(a, 715, 480, r_, MINT, max(q, 0.05))
        put(a, 490, 480, "＝", 120, WHITE, seg(u, 0.4, 0.5))
        put(a, 490, 130, "ひし形と十字", 130, WHITE)
        put(a, 255, 830, "十津川村", 100, WHITE)
        put(a, 715, 830, "新十津川町", 86, WHITE)
        note(a, "形の説明の絵")
        return a
    a = blank()
    box(a, 465, 300, 515, 1050, BROWN)
    for i, (y, d) in enumerate(((330, 1), (560, -1), (790, 1))):
        k = 14 * math.sin(u * 8 + i * 2)
        x0, x1 = (150, 760) if d > 0 else (200, 820)
        tip = (x1 + 90 + k, y) if d > 0 else (x0 - 90 - k, y)
        poly(a, [(x0, y - 85), (x1, y - 85), tip, (x1, y + 85), (x0, y + 85)] if d > 0 else [tip, (x0, y - 85), (x1, y - 85), (x1, y + 85), (x0, y + 85)], LAND)
        g = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
        put(a, (x0 + x1) / 2, y, ("あなたの街", "ふるさと", "？")[i], (110, 110, 170)[i], (WHITE, CORAL, WHITE)[i], g)
    put(a, 490, 120, "名前はどこから？", 110, WHITE)
    return a
