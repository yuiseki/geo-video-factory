"""元は有料だった道路。根拠は projects/_ideas/toll-roads-now-free/research/findings.md。"""

import csv

from kit import *

C_MLIT = "国土交通省「無料開放された道路」（2026年）"
C_YAKI = "国土交通省 九州地方整備局の資料（2026年6月）"
S_MLIT = "無料になった道路の一覧　国土交通省 道路データブック 2026「無料開放された道路」 https://www.mlit.go.jp/road/toukei_chousa/road_db/pdf/2026/9-3.pdf"

WORKS = {
    "freed-toll-roads": dict(
        title="昔は有料で、いまは無料の道路は、日本にいくつある？",
        sub="全国の元有料道路 ｜ 料金所の跡",
        head="いくつある？",
        lines=[
            ("昔は有料で、いまは無料の道路は、日本に、いくつあるでしょうか？", "昔は有料の道路|いまは無料いくつ", SKETCH),
            ("国の一覧を数えると、およそ280本です。", "国の一覧で|およそ280本", f"国土交通省の一覧 ／ {C_PREF}"),
            ("そのうち50本は、開通から、ちょうど30年で、無料になりました。", "50本は開通から|ちょうど30年", f"{C_MLIT}から計算"),
            ("一覧の最長は、北九州の若戸大橋。56年も有料でした。", "いちばん長いのは|若戸大橋の56年", C_MLIT),
            ("箱根新道も、姫路バイパスも、昔は、料金を払う道路でした。", "箱根新道も|姫路バイパスも", C_MLIT),
            ("では、無料になったのに、なぜ、また有料に戻った道路があるのでしょう？", "無料の道路が|なぜまた有料に？", SKETCH),
        ],
        basis=["数え方", "数え方 (283本、その後の2本を足し、1本を引いて284本)", "いつ無料になったか (前後1日で50本。freed-roads.csv から計算し直した)", "いつ無料になったか (56.2年)",
               "国道なのに昔は有料だった所 (1号と2号)", "無料から有料に戻った道 (別の回で答える)"],
        note="公開の前に、五輪大橋（長野市、2026年12月26日に無料になる予定）などで本数が動いていないかを見る。「約280本」なら変えなくてよい",
        description=f"""国土交通省の一覧に載る、無料になった有料道路を数えました。日本道路公団の80本と、都道府県や道路公社などの203本で、合わせて283本（2026年4月1日まで）。その後、11月までに無料になった2本を足し、有料に戻った八木山バイパスを引くと、284本です。2026年12月26日に無料になる予定の五輪大橋（長野市）を入れると、285本です。1本の道が2行に分かれる例などがあるので、「およそ280本」としました。

開通からちょうど30年（前後1日）で無料になったのは50本。いちばん長く有料だった若戸大橋は、1962年9月から2018年12月までの約56年です。民間の観光道路や林道、高速自動車国道は、この数に入っていません。

出典・素材
{S_MLIT}
地図の点の約半分は、おおよその位置です
橋などの位置　{S_OSM}
{S_PREF}""",
    ),
    "yakiyama-toll": dict(
        title="福岡県の八木山バイパスは、なぜ無料から有料に戻った？",
        sub="福岡県 ｜ 国道201号",
        head="なぜ有料に戻った？",
        lines=[
            ("福岡県の八木山バイパスは、なぜ、無料から有料に戻った？", "八木山バイパスは|なぜまた有料に？", f"{OSM} ／ 県の形：国勢調査"),
            ("道を4車線に広げるお金を、通る人の料金で、まかなうためです。", "4車線に広げる|お金のため", C_YAKI),
            ("有料で開通して、およそ30年後の2014年に、無料になりました。", "有料で開通して|約30年後に無料", C_MLIT),
            ("無料になると、1日に通る車は、それまでの2倍を超えました。", "無料になると|車が2倍を超えた", C_YAKI),
            ("有料に戻ると車は減りましたが、昔の有料の頃よりは、多めです。", "有料に戻っても|昔より多い", C_YAKI),
            ("あなたの街に、昔は料金所があった道路は、ありますか？", "あなたの街にも|料金所の跡？", SKETCH),
        ],
        basis=["無料から有料に戻った道", "同 (2025年3月30日に再び有料。4車線にする費用)", "同、freed-roads.csv (1985-02-26、2014-10-01)", "同 (13,500台から29,300台)", "同 (22,400台)", "問い"],
        note="「全国初」とは言わない（ほかにも例があると報じられている）。通行料金の280円は変わりうるので、台詞に入れていない",
        description=f"""福岡県の篠栗町と飯塚市を結ぶ八木山バイパス（国道201号）は、1985年に有料で開通し、2014年10月1日に無料になりました。その後、道を4車線に広げる費用に充てるため、2025年3月30日に、ふたたび有料になりました。

1日に通る車は、有料の頃が約13,500台、無料の頃が約29,300台、有料に戻った後が約22,400台です。車線の数も変わったので、台数の変化は、料金だけの効果とは言えません。

出典・素材
車の台数と有料に戻った理由　国土交通省 九州地方整備局の資料 https://www.qsr.mlit.go.jp/kitakyu/data_files/260610_yakiyamaBP4shasennkaitsuugo.pdf
{S_MLIT}
道路の形　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(1)
def spots():
    f = IDEAS / "toll-roads-now-free/research/road-locations.csv"
    return np.array([(float(r_["lon"]), float(r_["lat"])) for r_ in csv.DictReader(open(f)) if r_["lon"]])


@lru_cache(1)
def yaki():
    return json.loads((HERE / "out/data/toll-roads-now-free-yakiyama.json").read_text())


def booth(a, x, y, s=1.0, up=0.0, color=CORAL, word="料金所", on=1.0):
    """料金所: 大きい屋根、小さい箱、上がる棒。up は棒の上がり方。"""
    c = mix(LAND, color, on)
    box(a, x - 290 * s, y - 330 * s, x + 290 * s, y - 250 * s, c)
    for k in (-240, 0, 240):
        box(a, x + (k - 12) * s, y - 250 * s, x + (k + 12) * s, y, mix(LAND, HIGH, on))
        box(a, x + (k - 40) * s, y - 130 * s, x + (k + 40) * s, y, mix(LAND, HIGH, on))
        box(a, x + (k - 26) * s, y - 112 * s, x + (k + 26) * s, y - 62 * s, BG)
    for k in (-240, 0):
        t = math.radians(80 * up)
        p = np.array([x + (k + 44) * s, y - 50 * s])
        line(a, [p, p + [150 * s * math.cos(t), -150 * s * math.sin(t)]], WHITE if on > 0.5 else GREY, max(int(14 * s), 4))
    if word:
        put(a, x, y - 290 * s, word, max(int(68 * s), 56), WHITE)


def road(a, y, u):
    box(a, 0, y, 1080, y + 190, GREY)
    for x in range(-60, 1100, 130):
        box(a, x, y + 90, x + 70, y + 102, WHITE)


def coin(a, x, y, s=1.0, color=HIGH):
    dot(a, x, y, 62 * s, color)
    ring(a, x, y, 46 * s, BROWN, 6)
    put(a, x, y, "円", max(int(64 * s), 56), BROWN)


def freed_toll_roads(j, u):
    if j == 0:
        a = blank()
        road(a, 850, u)
        q = seg(u, 0.35, 0.55)
        booth(a, 490, 850, 1.25, q)
        put(a, 490, 110, "昔は有料、いま無料", 100, WHITE)
        ask(a, 490, 300, 220, WHITE, 1, u)
        car(a, 60 + 360 * min(u, 0.45) / 0.45 + 620 * seg(u, 0.5, 1.1), 965, 1.4, ICE)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        p = xy(cam, spots())
        for x, y in p[: int(len(p) * seg(u, 0, 0.6))]:
            dot(a, x, y, 8, MINT, 2)
        put(a, 60, 100, "無料になった道", 96, WHITE, 1, "l")
        number(a, u, 280, "本", 270, 170, MINT, pre="約", x=350, end=0.45)
        note(a, "点の約半分は、およその位置", 940, 1015, "r")
        return a
    if j == 2:
        a = blank()
        put(a, 490, 110, "ちょうど30年で無料", 100, WHITE)
        for i in range(30):
            x, y = 95 + 88 * (i % 10), 260 + 100 * (i // 10)
            q = i < 30 * seg(u, 0, 0.45)
            box(a, x - 36, y - 40, x + 36, y + 40, CORAL if q else LAND)
        put(a, 90, 555, "1マスが1年", 64, GREY, 1, "l")
        number(a, seg(u, 0.4, 0.75), 50, "本", 750, 300, MINT, end=1.0)
        put(a, 490, 975, "283本のうち", 92, WHITE)
        car(a, -80 + 1100 * u, 1060, 0.6, ICE)
        return a
    if j == 3:
        a = blank()
        waves(a, 830, u)
        box(a, 0, 660, 1080, 690, CORAL)
        for x in (250, 790):  # 赤いつり橋
            box(a, x - 20, 300, x + 20, 900, CORAL)
            box(a, x - 60, 890, x + 60, 960, HIGH)
        t = np.linspace(-1, 1, 60)
        for c, w, x0 in ((520, 270, 520),):
            p = np.stack([x0 + w * t, 310 + 320 * (1 - t**2)], 1)
            line(a, p, CORAL, 12)
            for q in p[4:-4:5]:
                line(a, [q, (q[0], 662)], CORAL, 5, halo=False)
        line(a, [(250, 310), (0, 640)], CORAL, 12)
        line(a, [(790, 310), (1080, 660)], CORAL, 12)
        for i in range(3):
            car(a, (i * 380 + 700 * u) % 1240 - 90, 664, 0.7, (ICE, WHITE, MINT)[i])
        ship(a, 1000 - 700 * u, 935, 0.8, WHITE, "#2f8f78")
        put(a, 490, 110, "若戸大橋は有料が", 108, WHITE)
        number(a, u, 56, "年", 475, 230, MINT, x=520)
        return a
    if j == 4:
        a = blank()
        for i, (n, w) in enumerate((("箱根新道", "国道1号"), ("姫路バイパス", "国道2号"))):
            y = 300 + 440 * i
            q = seg(u, 0.08 + 0.35 * i, 0.3 + 0.35 * i)
            box(a, 40, y - 150, 940, y + 160, LAND)
            put(a, 490, y - 55, n, 136, WHITE)
            put(a, 270, y + 90, w, 88, ICE)
            box(a, 40, y + 170, 940, y + 200, GREY)
            car(a, 100 + 760 * u, y + 190, 0.8, (ICE, WHITE)[i])
            if q > 0:
                put(a, 730, y + 90, "元は有料", 88, CORAL, q)
        return a
    a = blank()
    road(a, 850, u)
    q = 0.5 + 0.5 * math.cos(u * 9)
    booth(a, 600, 850, 1.05, q)
    for i in range(3):
        coin(a, 200 + 290 * i, 290 + 24 * math.sin(u * 12 + i), 1.2)
    ask(a, 150, 640, 260, WHITE, 1, u)
    put(a, 490, 110, "また有料に？", 150, WHITE)
    car(a, 120 + 60 * u, 965, 1.3, ICE)
    return a


def yakiyama_toll(j, u):
    if j == 0:
        cam = drift(move(fit(129.9, 32.95, 131.2, 34.0, (30, 170, 960, 1010)), fit(130.42, 33.52, 130.72, 33.72, (30, 230, 960, 900)), seg(u, 0.1, 0.5)), u, 0.04)
        a = land(cam, {"福岡県": mix(LAND, WHITE, 0.25)})
        for p in yaki()["old"]:
            line(a, xy(cam, p), GREY, 8, halo=False)
        for p in yaki()["bypass"]:
            line(a, xy(cam, p), CORAL, 18, halo=False)
        c = xy(cam, (130.583, 33.614))
        q = seg(u, 0.4, 0.55)
        put(a, 490, 110, "八木山バイパス", 124, CORAL)
        if q < 0.5:
            pulse(a, c, u, CORAL, 60)
        put(a, c[0] - 330, c[1] + 130, "福岡市側", 80, WHITE, q)
        put(a, c[0] + 270, c[1] + 160, "飯塚市側", 80, WHITE, q)
        ask(a, 490, 890, 250, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.25, 0.6)
        h = 130 + 130 * q
        y0 = 700 - h
        box(a, 0, y0, 1080, 700 + h, GREY)
        box(a, 0, 694, 1080, 706, WHITE)
        for x in range(-60, 1100, 130):
            if q > 0.3:
                for y in (700 - h / 2, 700 + h / 2):
                    box(a, x, y - 5, x + 70, y + 5, WHITE)
        for i in range(4):
            y = (700 - h * 0.75, 700 - h * 0.25, 700 + h * 0.25, 700 + h * 0.75)[i]
            if q > 0.6 or i in (1, 2):
                x = (i * 270 + 500 * u) % 1220 - 80
                car(a, x if i < 2 else 1060 - x, y + 42, 0.85, (ICE, CORAL, WHITE, MINT)[i])
        put(a, 490, 120, "2車線から4車線へ", 110, WHITE)
        put(a, 490, 300, "料金で広げる", 140, MINT, seg(u, 0.45, 0.6))
        for i in range(5):
            coin(a, 130 + 180 * i, 1010 - 12 * abs(math.sin(u * 12 + i)), 0.95) if i < 6 * u else None
        return a
    if j == 2:
        a = blank()
        years(a, u, [(1985, "1985年", "有料で開通"), (2014, "2014年", "無料に"), (2025, "2025年", "また有料")], 400, 0.0, 0.8, 100, 76)
        booth(a, 490, 990, 0.95, seg(u, 0.5, 0.65) * (1 - seg(u, 0.8, 0.9)))
        return a
    if j in (3, 4):
        a = blank()
        rows = [("有料", 13500, "13,500", GREY), ("無料", 29300, "29,300", MINT), ("また有料", 22400, "22,400", CORAL)]
        put(a, 60, 100, "1日に通る車", 100, WHITE, 1, "l")
        if j == 3:
            vbars(a, u, rows[:2] + [("", 1, "", BG)], 860, 330, size=96, word=84, end=0.75)
            put(a, 790, 560, "2.2倍", 116, WHITE, seg(u, 0.55, 0.68))
        else:
            vbars(a, 1, rows[:2] + [("", 1, "", BG)], 860, 330, size=96, word=84)
            k = seg(u, 0.05, 0.45)
            box(a, 697, 860 - 530 * 22400 / 29300 * max(k, 0.01), 883, 860, CORAL)
            put(a, 790, 860 - 530 * 22400 / 29300 * k - 70, "22,400", 96, CORAL, seg(k, 0.7, 1))
            put(a, 790, 928, "また有料", 72, WHITE)
            y = 860 - 530 * 13500 / 29300
            line(a, [(100, y), (100 + 830 * max(seg(u, 0.5, 0.75), 0.01), y)], WHITE, 8, 1, DASH)
        for i in range(3):
            car(a, (i * 380 + 400 * u) % 1240 - 90, 1055, 0.75, (ICE, WHITE, CORAL)[i])
        return a
    a = blank()
    road(a, 850, u)
    booth(a, 490, 850, 1.25, 1, GREY, "", 0.25 + 0.6 * abs(math.sin(u * 5)))
    put(a, 490, 120, "料金所の跡", 150, WHITE)
    ask(a, 490, 330, 260, WHITE, 1, u)
    car(a, -80 + 1100 * u, 965, 1.3, ICE)
    return a
