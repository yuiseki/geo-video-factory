"""つながらなかった鉄道。根拠は projects/2026/12/26/muroto-missing-railway/research/findings.md。"""

from kit import *

C_LINE = f"線路：{OSM} ／ 県の形：国勢調査の境界データ"
C_GAP = "2025年末の駅の場所：国土数値情報（国土交通省）を加工 ／ 県の形：国勢調査の境界データ"


@lru_cache(1)
def rails():
    d = json.loads((HERE / "out/data/muroto-missing-railway-lines.json").read_text())
    return {k: (np.array(v) if isinstance(v, list) else v) for k, v in d.items()}


@lru_cache(1)
def gaps():
    return json.loads((HERE / "out/data/muroto-missing-railway-gaps.json").read_text())


WORKS = {
    "muroto-gap": dict(
        probe="B3",
        title="四国の室戸岬を回る鉄道は、なぜ真ん中だけつながらなかった？",
        sub="四国 ｜ 徳島県と高知県の海沿い",
        head="なぜ真ん中だけ？",
        lines=[
            ("室戸岬を回る鉄道は、なぜ、真ん中だけ、つながらなかったのでしょう？", "室戸岬を回る鉄道|なぜ真ん中が無い？", C_LINE),
            ("両側から造る途中で工事が止まり、両端だけが引き継がれたからです。", "工事が止まり|両端だけ引き継がれた", C_LINE),
            ("1967年に議員が、完成まで約30年と述べました。", "1967年の国会で議員が|完成まで約30年", "1967年7月18日 国会会議録（井上泉議員の発言）"),
            ("国鉄を立て直す1980年の法律のころ、工事は止まりました。", "1980年に新しい法律|翌年までに工事中断", "国鉄再建法（1980年）、阿佐海岸鉄道、土佐くろしお鉄道"),
            ("工事が進んでいた両端だけが開業し、直線で28キロが残りました。", "両端だけが開業|28キロが残った", C_LINE),
            ("終点どうしが、つながらなかった鉄道は、全国に何組あるでしょうか？", "つながらない鉄道|全国に何組？", "模式図"),
        ],
        basis=["もとは 1 本につながる計画だったか", "なぜ真ん中だけが残ったか / 予算と工期", "予算と工期 (井上泉議員「約三十年かかる勘定」) / 親の点検", "年表 (1980 年 12 月の法律、東側の中断。西側は 1981 年秋)",
               "造られなかった区間の長さ (甲浦と奈半利、直線 28.4 km) / なぜ真ん中だけが残ったか", "全国の数え上げ (少なくとも 8 組。もう 1 本で答える)"],
        note="線路と道路の両方を走る乗り物（DMV）は動画で触れていない。2026年12月の時点で運休中。",
        description=f"""徳島県と高知県の海沿いに、室戸岬を回る鉄道の計画がありました。1922年の法律に載り、両側から造られましたが、1980年に国鉄を立て直す法律ができ、翌年の秋までに、両側の工事が止まりました。そのあと、引き受ける会社ができた両端だけが開業しました。東は1992年に甲浦（かんのうら）駅まで、西は2002年に奈半利（なはり）駅までです。

残った区間は、駅と駅の直線で28.4キロです。真ん中が引き継がれなかった理由を書いた会社や県の文書は見つかっていません。「30年」は国会議員の発言です。点線は、計画の道筋の目安です。

出典・素材
会社の歩み　阿佐海岸鉄道 https://asatetu.com/about ／ 土佐くろしお鉄道 https://www.tosakuro.com/company-profile
国会での発言　国会会議録 1967年7月18日 https://kokkai.ndl.go.jp/txt/105503830X02619670718/91
駅の場所　国土数値情報 鉄道データ（国土交通省）を加工
線路　{S_OSM}
{S_PREF}""",
    ),
    "eight-missing-links": dict(
        title="線路の終点どうしがつながらずに終わった鉄道は、全国に何組ある？",
        sub="全国の鉄道 ｜ 造られなかった間",
        head="全国に何組？",
        lines=[
            ("終点どうしが、つながらずに終わった鉄道は、全国に何組でしょうか？", "つながらない終点|全国に何組？", C_GAP),
            ("少なくとも、8組です。青森県から高知県まで、あります。", "少なくとも8組|青森から高知まで", C_GAP),
            ("いちばん近い組は、千葉県の2つの駅。直線で、あと10キロでした。", "千葉県の2つの駅|あと10キロ", C_GAP),
            ("いちばん遠い組は、四国の宇和島と宿毛。直線で、35キロです。", "宇和島と宿毛|あと35キロ", C_GAP),
            ("2026年の報道では、2組は片側の線路が廃止の予定です。", "2026年の報道|2組は片側が廃止予定", "時事通信（津軽線）、JR東日本の発表を伝える報道（久留里線）、2026年"),
            ("8組の1つ、室戸岬の鉄道は、なぜ、つながらなかったのでしょうか？", "室戸岬の鉄道|なぜつながらない？", C_GAP),
        ],
        basis=["全国の数え上げ (定義)", "全国の数え上げ (少なくとも 8 組) / 親の点検", "全国の数え上げ (上総亀山と上総中野 10.1 km)", "全国の数え上げ (宇和島と宿毛 35.4 km)",
               "全国の数え上げ (津軽線、久留里線、2027 年 4 月 1 日)", "なぜ真ん中だけが残ったか (もう 1 本で答える)"],
        note="2027年4月1日に津軽線と久留里線の一部が廃止の予定。5行目は「2026年に報じられた予定」と言っているので、4月以降に出しても誤りにならない。4月以降なら、概要欄に廃止の結果を足すとよい。8組は2025年末の駅で数えた数。",
        description=f"""2025年の終わりの時点で両側に終点の駅があり、その間を結ぶ予定が昔あって、造られなかった組を数えました。三厩と津軽中里、左沢と荒砥、茂木と烏山、上総亀山と上総中野、修善寺と伊豆急下田、九頭竜湖と北濃、甲浦と奈半利、宇和島と宿毛の8組です。

「少なくとも8組」です。数え方で変わります。上総中野のように、別の会社の線とつながる駅も入ります。距離は駅と駅の直線です。2026年の報道によると、津軽線と久留里線の一部は、2027年4月1日に廃止の予定です。

出典・素材
駅の場所　国土数値情報 鉄道データ N02（国土交通省）を加工
予定された線　鉄道敷設法の別表 https://jahis.law.nagoya-u.ac.jp/lawdb/l/211a0037
廃止の予定　時事通信 2026年3月24日、JR東日本 2026年2月9日の発表
{S_PREF}""",
    ),
}

CAPE = fit(133.55, 33.18, 134.62, 34.12, (30, 40, 950, 1040))


def cape(u, cam=None, north=1.0, south=1.0, plan=1.0, color=MINT):
    """室戸岬のまわり。north と south は、両側から伸びた線の割合。"""
    cam = drift(CAPE if cam is None else cam, u, 0.05)
    a = land(cam)
    d = rails()
    g = xy(cam, d["gap"])
    if plan > 0:
        line(a, g, GREY, 12, plan, DASH)
    for k in ("徳島牟岐", "後免高知"):
        line(a, xy(cam, d[k]), WHITE, 12)
    n = np.vstack([xy(cam, d["牟岐阿波海南"]), xy(cam, d["海部甲浦"])])
    s = xy(cam, d["後免奈半利"])
    line(a, n, color, 24, north)
    line(a, s, color, 24, south)
    return a, cam, n, s, g


def muroto_gap(j, u):
    st = rails()["stations"]
    if j == 0:
        a, cam, n, s, g = cape(u, color=WHITE)
        put(a, 60, 110, "四国", 120, WHITE, 1, "l")
        put(a, 650, 975, "室戸岬", 120, WHITE, 1, "l")
        q = 0.5 + 0.5 * math.sin(u * 22)
        for x in (xy(cam, st["甲浦"]), xy(cam, st["奈半利"])):
            ring(a, *x, 40 + 14 * q, CORAL, 12)
        ask(a, 800, 640, 330, CORAL, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        f = seg(u, 0.02, 0.5)
        a, cam, n, s, g = cape(u, north=f, south=f)
        run(a, n, f if f < 1 else (u * 2) % 1, WHITE, 0.08, 13)
        run(a, s, f if f < 1 else (u * 2) % 1, WHITE, 0.05, 13)
        q = seg(u, 0.5, 0.62)
        for x in (xy(cam, st["甲浦"]), xy(cam, st["奈半利"])):
            cross(a, *x, 46, CORAL, q)
        put(a, 60, 110, "両側から造る", 120, MINT, 1, "l")
        put(a, 530, 975, "止まった", 104, CORAL, q, "l")
        note(a, "点線は計画の目安", 60, 1015)
        return a
    if j == 2:
        a = blank()
        number(a, u, 30, "年", y=230, size=340, pre="約")
        q = seg(u, 0.05, 0.5)
        for i in range(30):
            x, y = 70 + 86 * (i % 10), 500 + 130 * (i // 10)
            on = i < 30 * q
            box(a, x, y, x + 72, y + 108, MINT if on else LAND)
            box(a, x, y, x + 72, y + 24, mix(MINT, BG, 0.4) if on else EDGE)
        k = int(u * 45) % 30
        x, y = 70 + 86 * (k % 10), 500 + 130 * (k // 10)
        line(a, [(x, y), (x + 72, y), (x + 72, y + 108), (x, y + 108), (x, y)], WHITE, 8, halo=False)
        note(a, "国会議員の発言から", 60, 960)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 160, "1980年", 260, WHITE)
        q = seg(u, 0.35, 0.5)
        line(a, [(0, 880), (560, 880)], GREY, 16, halo=False)
        for x in range(20, 560, 60):
            box(a, x, 888, x + 30, 914, BROWN)
        x = 90 + 230 * min(u, 0.35) / 0.35
        for i in range(3):  # 線路をのばす人
            person(a, x + 85 * i, 872 + (8 * math.sin(u * 40 + i * 2) if q < 0.5 else 0), 1.15, mix(WHITE, GREY, q))
        for i in range(5):
            line(a, [(600 + 75 * i, 880), (640 + 75 * i, 880)], LAND, 14, halo=False)
        if q > 0:
            box(a, 590, 490 + 390 * (1 - q), 620, 900, GREY)
            sway = 8 * math.sin(u * 20)
            t = np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8
            poly(a, np.stack([605 + 190 * np.cos(t) + sway, 490 + 390 * (1 - q) + 190 * np.sin(t)], 1), CORAL)
            put(a, 605 + sway, 490 + 390 * (1 - q), "工事中断", 84, WHITE, q)
        return a
    if j == 4:
        a, cam, n, s, g = cape(u, plan=1)
        run(a, n, (u * 1.6) % 1, WHITE, 0.08, 13)
        run(a, s, (u * 1.6) % 1, WHITE, 0.05, 13)
        p, q = xy(cam, st["甲浦"]), xy(cam, st["奈半利"])
        line(a, [p, q], CORAL, 18, seg(u, 0.1, 0.4))
        pin(a, p, "甲浦駅", 45, -20, 92, WHITE)
        pin(a, q, "奈半利駅", -40, 70, 92, WHITE)
        number(a, u, 28, "km", y=930, size=230, color=CORAL, x=690)
        put(a, 60, 110, "両端は開業", 110, MINT, 1, "l")
        return a
    a = blank()
    put(a, 490, 140, "何組ある？", 170, WHITE)
    broken(a, u)
    ask(a, 490, 610, 420, WHITE, seg(u, 0.15, 0.3), u)
    return a


def broken(a, u):
    """つながらない線路を 3 本。"""
    for y, t in ((390, 0.0), (610, 0.4), (830, 0.8)):
        k = 40 * math.sin(u * 14 + t * 6)
        for x0, x1 in ((0, 330 + k), (650 - k, 1080)):
            line(a, [(x0, y), (x1, y)], GREY, 18, halo=False)
            for x in np.arange(x0 + 10, x1 - 20, 58):
                box(a, x, y + 9, x + 28, y + 34, BROWN)
        for x in (330 + k, 650 - k):
            box(a, x - 14, y - 78, x + 14, y + 12, CORAL)


def pair(a, cam, g, color=CORAL, q=1.0, r_=17, w=16):
    p, e = xy(cam, g[1]), xy(cam, g[3])
    line(a, [p, e], color, w, q)
    dot(a, *p, r_, color)
    if q > 0.95:
        dot(a, *e, r_, color)
    return p, e


def eight_missing_links(j, u):
    gs = gaps()
    if j == 0:
        a = blank()
        broken(a, u)
        put(a, 490, 140, "あと少しなのに", 130, WHITE)
        ask(a, 490, 610, 400, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, g in enumerate(gs):
            q = seg(u, 0.03 + 0.05 * i, 0.12 + 0.05 * i)
            if q > 0:
                p, e = pair(a, cam, g, CORAL, q)
                ring(a, *((p + e) / 2), 34 + 7 * math.sin(u * 20 + i), CORAL, 7)
        put(a, 60, 190, "8組", 300, CORAL, seg(u, 0.1, 0.3), "l")
        put(a, 940, 940, "少なくとも", 100, WHITE, 1, "r")
        return a
    if j == 2:
        cam = drift(move(fit(139.5, 34.85, 141.0, 36.2, (30, 60, 950, 1020)), fit(139.95, 35.1, 140.35, 35.45, (30, 60, 950, 1020)), seg(u, 0, 0.35)), u, 0.04)
        a = land(cam)
        p, e = pair(a, cam, gs[3], CORAL, seg(u, 0.25, 0.45), 26, 22)
        put(a, p[0], p[1] - 100, "上総亀山", 100, WHITE, seg(u, 0.2, 0.3))
        put(a, e[0], e[1] + 100, "上総中野", 100, WHITE, seg(u, 0.3, 0.4))
        put(a, 60, 120, "千葉県", 120, WHITE, 1, "l")
        number(a, u, 10, "km", y=930, size=240, color=CORAL, start=0.15, x=690)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "駅と駅のすき間", 110, WHITE)
        for i, (name, v, c) in enumerate((("千葉県の組", 10.1, GREY), ("宇和島と宿毛", 35.4, CORAL))):
            y = 250 + 370 * i
            q = seg(u, 0.05 + 0.18 * i, 0.25 + 0.2 * i)
            put(a, 60, y, name, 100, WHITE, 1, "l")
            w = 870 * v / 35.4
            line(a, [(75, y + 140), (75 + (w - 30) * max(q, 0.01), y + 140)], c, 60, halo=False)
            for x in (75, 75 + (w - 30) * max(q, 0.01)):
                dot(a, x, y + 140, 44, WHITE)
            put(a, 930, y + 250, f"{v:.0f} km", 150, c, seg(q, 0.6, 1), "r")
        x = 75 + 840 * ((u * 1.4) % 1)
        dot(a, x, 760, 18, WHITE, 0)
        note(a, "直線の距離")
        return a
    if j == 4:
        a = blank()
        put(a, 490, 130, "2026年の報道", 140, WHITE)
        for i, name in enumerate(("津軽線", "久留里線")):
            y = 480 + 370 * i
            q = seg(u, 0.15 + 0.2 * i, 0.4 + 0.2 * i)
            put(a, 60, y - 150, name, 104, WHITE, 1, "l")
            put(a, 940, y - 150, "廃止の予定", 84, CORAL, q, "r")
            for x0, x1, c in ((0, 400, mix(GREY, LAND, q)), (680, 1080, GREY)):
                line(a, [(x0, y), (x1, y)], c, 20, halo=False)
                for x in range(x0 + 10, x1 - 20, 58):
                    box(a, x, y + 10, x + 28, y + 36, mix(BROWN, LAND, q) if x0 == 0 else BROWN)
            cross(a, 200, y, 60 + 5 * math.sin(u * 20 + i), CORAL, q)
            x = 760 + 180 * abs(math.sin(u * 7 + i))
            box(a, x - 75, y - 78, x + 75, y - 10, MINT)
            for m in range(3):
                box(a, x - 58 + 43 * m, y - 64, x - 28 + 43 * m, y - 36, BG)
        note(a, "模式図。予定の日は2027年4月1日")
        return a
    a, cam, n, s, g = cape(u, color=WHITE)
    st = rails()["stations"]
    line(a, g, CORAL, 14, (u * 1.6) % 1, DASH)
    for x in (xy(cam, st["甲浦"]), xy(cam, st["奈半利"])):
        dot(a, *x, 24, CORAL)
    put(a, 60, 110, "室戸岬の鉄道", 120, WHITE, 1, "l")
    ask(a, 800, 640, 360, WHITE, seg(u, 0.2, 0.35), u)
    note(a, "点線は計画の目安")
    return a
