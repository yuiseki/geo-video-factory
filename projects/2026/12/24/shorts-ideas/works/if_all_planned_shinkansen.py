"""計画の新幹線が全部できた日本。根拠は projects/_ideas/if-all-planned-shinkansen/research/findings.md。"""

import csv

from kit import *

C_KOKUJI = "国の告示（1971〜1973年）"
C_CALC = "計算値（途中の線と駅、時間は、仮に置いた計算）"
S_KOKUJI = "新幹線の計画　運輸省告示（国土交通省 告示・通達データベース）https://www.mlit.go.jp/notice/noticedata/sgml/1973/62035a03/62035a03.html"
S_N02 = "駅の位置　国土数値情報（鉄道 N02-25、国土交通省）を加工"
LAST = ("茨城県", "千葉県", "和歌山県", "沖縄県")
NOW17 = "三重県 千葉県 和歌山県 大分県 奈良県 宮崎県 山形県 山梨県 島根県 徳島県 愛媛県 沖縄県 秋田県 茨城県 香川県 高知県 鳥取県".split()

WORKS = {
    "no-station-four": dict(
        probe="",
        title="もしも計画の新幹線が全部できたら、駅が無い県はいくつ残る？",
        sub="全国の新幹線 ｜ 計画の線を全部",
        head="駅が無い県は？",
        lines=[
            ("もしも計画の新幹線が全部できたら、駅が無い県は、いくつ残る？", "計画の線が全部できた|駅が無い県は？", f"{C_KOKUJI} ／ 線路：{OSM} ／ 途中の線は仮"),
            ("茨城県と千葉県、和歌山県と沖縄県の、4つだけが残ります。", "残るのは|4つの県だけ", f"{C_KOKUJI} から集計 ／ 途中の線は仮 ／ {C_PREF}"),
            ("駅が無い県は、2026年の時点の17から、4つに減ります。", "駅が無い県|17から4へ", f"国土数値情報（鉄道）と{C_KOKUJI} から集計"),
            ("遠い県が残るのではなく、3つは、東京か大阪の近くの県です。", "4つのうち3つは|東京か大阪の近く", C_PREF),
            ("千葉県には、成田新幹線の計画がありましたが、消えました。", "成田新幹線の計画は|消えた", "国会会議録（1988年4月25日 参議院）"),
            ("あなたの県に来る新幹線は、いまの線と計画の線の、どちらですか？", "あなたの県は|いまの線？ 計画？", f"{C_KOKUJI} から集計 ／ {C_PREF}"),
        ],
        basis=["計画の一覧", "全部できても新幹線の駅が無い県", "全部できても新幹線の駅が無い県 (いま 17、全部で 4)", "親の点検 / 全部できても新幹線の駅が無い県", "計画に備えて造られた物 (成田新幹線)", "trial/out/prefectures.txt"],
        note="和歌山県は、四国新幹線が海をどこで渡るかで変わる。概要欄に断りあり。新しい駅の開業があれば 17 を数え直す。",
        description=f"""国が1973年までに計画した新幹線が全部できたと考えて、新幹線の駅が無い都道府県を数えました。2026年の時点で17、全部できると4つです。残るのは、茨城県、千葉県、和歌山県、沖縄県です。

国の告示にあるのは、起点、終点、主な経過地だけです。途中の線と駅は、この動画で仮に置きました。和歌山県は、四国新幹線が淡路島へどこから渡るかで変わります。ここでは大阪から淡路島へまっすぐ渡るとしました。和歌山県を通る道筋なら、残るのは3つになるかもしれません。山形新幹線と秋田新幹線は、在来線を走る区間なので、いまの駅に数えていません。効力が無くなった成田新幹線は入れていません。

出典・素材
{S_KOKUJI}
国会会議録検索システム https://kokkai.ndl.go.jp/txt/111214103X00419880425/162
{S_N02}
線路の形　{S_OSM}
{S_PREF}""",
    ),
    "shikoku-end": dict(
        probe="",
        title="もしも四国新幹線ができていたら、終点は何県だった？",
        sub="四国新幹線の計画 ｜ 1973年",
        head="終点は何県だった？",
        lines=[
            ("もしも四国新幹線ができていたら、終点は、何県だったでしょうか？", "四国新幹線の終点は|何県だった？", f"{C_KOKUJI} ／ 途中の線は仮 ／ 県の形：国勢調査の境界データ"),
            ("終点は、九州の大分県です。大阪市と大分市を結ぶ計画でした。", "終点は九州の|大分県", f"{C_KOKUJI} ／ 途中の線は仮 ／ 県の形：国勢調査の境界データ"),
            ("大阪から、徳島と高松と松山のそばを通って、海を渡ります。", "徳島 高松 松山を通り|海を渡る", "国の告示（1973年11月15日）"),
            ("松山から大分までは、鉄道だけだと岡山を回り、6時間近くです。", "鉄道だけだと|6時間近く", f"時刻表から計算（5時間45分） ／ 線路：{OSM} ほか"),
            ("四国新幹線があれば、計算では、およそ40分に縮みます。", "四国新幹線なら|およそ40分", C_CALC),
            ("四国新幹線のための場所を、もう持っている橋は、どこでしょうか？", "新幹線の場所がある橋|どこにある？", "模式図"),
        ],
        basis=["告示の原文 (四国: 大阪市から大分市)", "告示の原文", "告示の原文 (経過地)", "県庁所在地どうし (345 分)", "県庁所在地どうし (41 分、表定 210 km/h)", "計画に備えて造られた物 (naruto-bridge で答える)"],
        note="naruto-bridge の前に出すとつながる。",
        description=f"""1973年に国が告示した四国新幹線の計画は、大阪市から大分市までです。徳島市、高松市、松山市の付近を通ります。終点は、四国ではなく九州にあります。

松山から大分までの5時間45分は、鉄道だけで岡山と小倉を回った場合の計算値です（乗り換えを15分と仮定）。実際には、四国と九州を結ぶフェリーがあります。およそ40分は、平均210km/hで走ると仮定した計算値（41分）です。途中の線の形は、仮に置いた物です。

出典・素材
{S_KOKUJI}
{S_N02}
線路の形　{S_OSM}
{S_PREF}""",
    ),
    "naruto-bridge": dict(
        probe="",
        title="大鳴門橋の道路の下には、なぜ新幹線の空間がある？",
        sub="徳島県と淡路島 ｜ 大鳴門橋",
        head="なぜ新幹線の空間？",
        lines=[
            ("大鳴門橋の道路の下には、なぜ、新幹線の通る空間があるのでしょうか？", "大鳴門橋の下に|なぜ新幹線の空間？", "模式図"),
            ("大阪と四国を結ぶ四国新幹線を、橋に通す計画だったからです。", "四国新幹線を|通す計画だった", f"{C_KOKUJI} ／ 途中の線は仮 ／ 県の形：国勢調査の境界データ"),
            ("ところが、淡路島の先にある明石海峡大橋は、道路だけの橋です。", "明石海峡大橋は|道路だけの橋", "国会会議録（1987年5月14日 参議院） ／ 模式図"),
            ("空いた場所は、うず潮を見る、450メートルの遊歩道になりました。", "空いた場所は|うず潮の遊歩道", "徳島県の資料 ／ 模式図"),
            ("徳島県は、四国新幹線ができるまで、自転車の道にも使うとしています。", "新幹線ができるまで|自転車道にも", "徳島県の資料 ／ 模式図"),
            ("では、瀬戸大橋にも、新幹線のための場所は、あるのでしょうか？", "瀬戸大橋にも|新幹線の場所？", "模式図"),
        ],
        basis=["計画に備えて造られた物 (大鳴門橋、1987-05-14 の視察報告)", "告示の原文 / 計画に備えて造られた物", "計画に備えて造られた物 (明石海峡大橋)", "計画に備えて造られた物 (渦の道 450 m)", "計画に備えて造られた物 (桁下の新幹線空間、自転車道)", "計画に備えて造られた物 (瀬戸大橋。答えは概要欄)"],
        note="自転車道が開通したら 4 行目を直す。",
        description=f"""徳島県と淡路島を結ぶ大鳴門橋は、上が自動車の道路、その下が新幹線の規格の鉄道、という併用橋として造られました。四国新幹線の計画があったためです。淡路島と本州の間の明石海峡大橋は、道路だけの橋になりました。大鳴門橋の空いた場所には、うず潮を見る遊歩道「渦の道」（450m）があり、徳島県は自転車道にも使うとしています。

瀬戸大橋の児島と坂出の間は、1981年の国会で、在来線の複線と新幹線の複線が通る橋として工事をしていると説明されました。橋の図は、形を簡単にした模式図です。

出典・素材
国会会議録検索システム https://kokkai.ndl.go.jp/txt/110814149X00319870514/256
同 https://kokkai.ndl.go.jp/txt/109404149X01219810422/161
渦の道　徳島県 https://pref.tokushima.lg.jp/japanese/tourism/spot/uzunomichi
自転車道　徳島県 https://www.pref.tokushima.lg.jp/file/attachment/831604.pdf
{S_KOKUJI}
{S_PREF}""",
    ),
}


@lru_cache(1)
def plan():
    """計画の線を、駅を結ぶ折れ線にして返す。{線: 座標}。いまの駅で終わる線は、その駅につなぐ。"""
    at = {}
    base = IDEAS / "if-all-planned-shinkansen/trial"
    for x in csv.DictReader(open(base / "stations.csv")):
        at[x["station"]] = (float(x["lon"]), float(x["lat"]))
    for t in r.tracks().values():
        for n, p in t["st"].items():
            at.setdefault(n, (float(p[0]), float(p[1])))
    got = {}
    for x in csv.DictReader(open(base / "sections.csv")):
        if x["a"] in at and x["b"] in at:
            got.setdefault(x["line"], []).append([at[x["a"]], at[x["b"]]])
    return got, at


def route(*names):
    return np.array([plan()[1][n] for n in names], float)


SHIKOKU = "新大阪 洲本 徳島 讃岐白鳥 高松 宇多津 伊予三島 新居浜 今治 松山 五十崎 八幡浜 大分".split()


def now_lines(a, cam, color=ICE, w=8):
    for n, e in r.ENDS.items():
        line(a, xy(cam, between(n, *e)), color, w)


def loco(a, x, y, s=1.0, color=ICE):
    """右向きの新幹線の先頭車。x は先頭、y はレール。"""
    t = np.linspace(0, 1, 20)
    nose = np.stack([x - 170 * s * (1 - t), y - (112 - 92 * t**2.2) * s], 1)
    poly(a, np.vstack([[(x - 385 * s, y - 16 * s), (x - 385 * s, y - 112 * s)], nose, [(x - 8 * s, y - 16 * s)]]), color)
    box(a, x - 385 * s, y - 44 * s, x - 20 * s, y - 34 * s, WATER)
    for k in range(3):
        box(a, x - (365 - 62 * k) * s, y - 92 * s, x - (325 - 62 * k) * s, y - 62 * s, BG)
    poly(a, [(x - 150 * s, y - 98 * s), (x - 112 * s, y - 92 * s), (x - 96 * s, y - 72 * s), (x - 150 * s, y - 72 * s)], BG)


def shape(a, name, x, y, size, color, main=True):
    """県の形を、真ん中 (x, y)、大きさ size の中に描く。"""
    g = shapes("prefs")[name]
    b = bounds(g[:1] if main else g)
    rings_on(a, fit(*b, (x - size / 2, y - size / 2, x + size / 2, y + size / 2)), g[:1] if main else g, color)


def no_station_four(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        segs = plan()[0]
        for k, (n, ss) in enumerate(segs.items()):
            q = seg(u, 0.05 + 0.03 * k, 0.3 + 0.03 * k)
            for i, s in enumerate(ss):
                f = min(max(q * len(ss) - i, 0), 1)
                if f > 0:
                    line(a, xy(cam, s), CORAL, 8, f)
        now_lines(a, cam)
        put(a, 60, 120, "全部できたら？", 116, WHITE, 1, "l")
        put(a, 60, 260, "いまの線", 84, ICE, 1, "l")
        put(a, 60, 365, "計画の線", 84, CORAL, seg(u, 0.05, 0.2), "l")
        return a
    if j == 1:
        a = blank()
        for i, n in enumerate(LAST):
            x, y = 255 + 460 * (i % 2), 195 + 475 * (i // 2)
            q = seg(u, 0.12 + 0.14 * i, 0.24 + 0.14 * i)
            on = int(u * 12) % 4 == i and u > 0.7
            shape(a, n, x, y, 330 * (0.9 + 0.1 * q), WHITE if on else mix(GREY, CORAL, q))
            put(a, x, y + 225, n, 104, WHITE, q)
        note(a, "和歌山県は、四国新幹線の通り道で変わる", y=1025)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.12, 0.5)
        n = round(17 - 13 * q)
        put(a, 60, 120, "駅が無い県", 100, WHITE, 1, "l")
        order = [p for p in NOW17 if p not in LAST] + ["茨城県", "千葉県", "沖縄県", "和歌山県"]
        for i, p in enumerate(order):
            x, y = 125 + 146 * (i % 6), 420 + 175 * (i // 6)
            gone = i < 17 - n
            dot(a, x, y, 62, MINT if gone else CORAL, 0)
            put(a, x, y - 4, p[:-1], 56, WHITE)
        put(a, 940, 165, f"{n}", 260, CORAL, 1, "r")
        put(a, 490, 930, "13の県に駅ができる", 96, MINT, seg(u, 0.55, 0.68))
        note(a, "山形・秋田新幹線は在来線なので数えない", y=1025)
        k = int(u * 30) % 4
        ring(a, 125 + 146 * ((13 + k) % 6), 420 + 175 * ((13 + k) // 6), 70, WHITE, 8)
        return a
    if j == 3:
        cam = drift(fit(134.0, 33.3, 141.2, 37.0, (0, 120, 980, 980)), u, 0.06)
        a = land(cam, {p: CORAL for p in LAST})
        now_lines(a, cam, ICE, 9)
        for (n, p, dx, dy) in (("東京", (139.767, 35.681), -190, -100), ("大阪", (135.5, 34.73), -20, -130)):
            x, y = xy(cam, p)
            dot(a, x, y, 22, WHITE)
            pulse(a, (x, y), u, WHITE, 52)
            put(a, x + dx, y + dy, n, 120, WHITE)
        put(a, 950, 215, "茨城", 100, CORAL, seg(u, 0.1, 0.2), "r")
        put(a, 950, 650, "千葉", 100, CORAL, seg(u, 0.2, 0.3), "r")
        put(a, 60, 890, "和歌山", 100, CORAL, seg(u, 0.3, 0.4), "l")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.45, 0.6)
        box(a, 0, 690, 1080, 1080, LAND)
        c = mix(ICE, GREY, q)
        plane(a, 250 + 500 * u, 250 - 60 * u, 1.7, 10)
        box(a, 60, 760, 920, 960, BG)
        line(a, [(60, 940), (920, 940)], GREY, 9, 1, DASH if q > 0.5 else None, halo=False)
        loco(a, 420 + 330 * seg(u, 0, 0.45), 935, 1.15, c)
        put(a, 490, 440, "成田新幹線", 150, WHITE)
        put(a, 490, 600, "東京〜成田空港", 92, WHITE)
        cross(a, 490, 850, 110 + 8 * math.sin(u * 22), CORAL, q, 30)
        return a
    cam = drift(JAPAN, u, 0.05)
    s = 0.5 + 0.5 * math.sin(u * 16)
    fills = {}
    for p in shapes("prefs"):
        fills[p] = LAND if p in LAST else mix(LAND, CORAL, 0.35 + 0.65 * s) if p in NOW17 else mix(LAND, ICE, 1 - 0.65 * s)
    a = land(cam, fills)
    put(a, 60, 120, "いまの線？", 120, ICE, 1, "l")
    put(a, 60, 270, "計画の線？", 120, CORAL, 1, "l")
    return a


def west_map(u, z=0.05):
    return drift(fit(130.9, 32.1, 136.0, 35.5, (0, 130, 980, 1010)), u, z)


def shikoku_end(j, u):
    if j in (0, 1):
        cam = west_map(u)
        a = land(cam, {p: mix(LAND, MINT, 0.35) for p in ("徳島県", "香川県", "愛媛県", "高知県")})
        p = xy(cam, route(*SHIKOKU))
        if j == 0:
            line(a, p, CORAL, 15, max(0.8 * seg(u, 0.02, 0.5), 0.02))
            ask(a, 160, 610, 300, WHITE, seg(u, 0.35, 0.5), u)
            pin(a, xy(cam, plan()[1]["新大阪"]), "大阪", 0, -80, 100)
            put(a, 640, 690, "四国", 150, WHITE)
            return a
        pref(a, cam, "大分県", MINT, seg(u, 0.1, 0.3))
        line(a, p, CORAL, 15, 0.8 + 0.2 * seg(u, 0.05, 0.4))
        run(a, p, (u * 1.4) % 1, WHITE)
        pin(a, p[0], "大阪市", 0, -80, 100)
        pin(a, p[-1], "大分市", 90, 95, 110, WHITE, seg(u, 0.2, 0.35))
        put(a, 60, 130, "終点は九州", 150, WHITE, seg(u, 0.3, 0.45), "l")
        return a
    if j == 2:
        a = blank()
        names = ["大阪", "徳島", "高松", "松山", "大分"]
        line(a, [(230, 120), (230, 960)], CORAL, 22, halo=False)
        waves(a, 822, u, WATER, 6, 888)
        line(a, [(230, 800), (230, 890)], CORAL, 22)
        for i, n in enumerate(names):
            y = 110 + 212 * i
            q = seg(u, 0.02 + 0.11 * i, 0.1 + 0.11 * i)
            dot(a, 230, y, 34, WHITE if q > 0.5 else GREY)
            put(a, 330, y, n, 130, WHITE, q, "l")
            put(a, 930, y, ("出発", "四国", "四国", "四国", "九州")[i], 84, MINT if i in (1, 2, 3) else ICE, q, "r")
        y = 110 + 848 * min(u * 1.05, 1)
        dot(a, 230, y, 22, MINT)
        put(a, 640, 855, "海を渡る", 60, WHITE, seg(u, 0.35, 0.45))
        return a
    if j == 3:
        cam = west_map(u, 0.04)
        a = land(cam)
        p = np.vstack([route("松山", "今治", "新居浜", "伊予三島", "宇多津", "植松", "岡山"), between("山陽", "岡山", "小倉"), route("小倉", "行橋", "東中津", "暘谷", "大分")])
        p = xy(cam, p)
        line(a, p, GREY, 9)
        q = seg(u, 0.03, 0.6)
        line(a, p, CORAL, 15, max(q, 0.01))
        run(a, p, max(q, 0.01) if u < 0.6 else (u - 0.6) * 2.4, WHITE)
        pin(a, p[0], "松山", 70, 30, 100)
        pin(a, p[-1], "大分", 0, 90, 100)
        pin(a, xy(cam, plan()[1]["岡山"]), "岡山", 0, -80, 84)
        pin(a, xy(cam, plan()[1]["小倉"]), "小倉", 0, -80, 84)
        put(a, 490, 110, "5時間45分", 170, CORAL)
        put(a, 640, 960, "鉄道だけの場合", 84, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 105, "松山から大分", 110, WHITE, 1, "l")
        hbars(a, u, [("鉄道だけ", 345, "345分", GREY), ("四国新幹線", 41, "41分", MINT)], y0=290, step=300, h=120, size=150, word=92, end=0.45)
        loco(a, 240 + 720 * seg(u, 0.4, 1.0), 970, 1.0, ICE)
        line(a, [(0, 972), (1080, 972)], GREY, 9, halo=False)
        return a
    a = blank()
    bridge(a, u, 60, 920, 620)
    waves(a, 800, u)
    f = u * 1.3
    loco(a, 100 + 900 * min(f, 1), 712, 0.62, ICE)
    put(a, 490, 960, "どの橋？", 170, WHITE)
    put(a, 490, 110, "新幹線の場所がある", 92, WHITE)
    return a


def bridge(a, u, x0, x1, y, lower=True, towers=(0.22, 0.78), h=330, w=16, under=95):
    """つり橋を横から。y が道路の面。lower なら、その下に鉄道の空間がある。"""
    t = [x0 + (x1 - x0) * k for k in towers]
    for v in t:
        box(a, v - 16, y - h, v + 16, y + 260, HIGH)
    z = np.linspace(0, 1, 40)
    mid = np.stack([t[0] + (t[1] - t[0]) * z, y - h + 10 + (h - 40) * 4 * z * (1 - z)], 1)
    left = np.stack([x0 + (t[0] - x0) * z, y - (h - 10) * z**1.3], 1)
    right = np.stack([x1 - (x1 - t[1]) * z, y - (h - 10) * z**1.3], 1)
    for c in (mid, left, right):
        line(a, c, HIGH, 8, halo=False)
        for p in c[2:-2:3]:
            line(a, [p, (p[0], y)], GREY, 4, halo=False)
    box(a, x0, y - w, x1, y + 6, GREY)
    if lower:
        line(a, [(x0, y + under), (x1, y + under)], GREY, 12, halo=False)
        n = max(2, int((x1 - x0) / 70))
        for i in range(n):
            a0, a1 = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            line(a, [(a0, y + under), ((a0 + a1) / 2, y), (a1, y + under)], mix(GREY, BG, 0.35), 5, halo=False)


def section(a, u, inside=None):
    """大鳴門橋を輪切りにした図。上が道路、下が空間。"""
    for i in (0, 1):
        x = 90 if i == 0 else 890
        box(a, x - 18, 60, x + 18, 860, HIGH)
    box(a, 60, 380, 920, 420, GREY)
    for x, c in ((260, CORAL), (490, MINT), (720, ICE)):
        s = 6 * math.sin(u * 30 + x)
        box(a, x - 75, 270 + s, x + 75, 360 + s, c)
        poly(a, [(x - 55, 270 + s), (x + 55, 270 + s), (x + 38, 205 + s), (x - 38, 205 + s)], mix(c, WHITE, 0.45))
        for d in (-48, 48):
            dot(a, x + d, 362, 18, WHITE, 5)
    box(a, 110, 420, 870, 840, inside or BG)
    for p in ([(110, 420), (110, 840), (870, 840), (870, 420)],):
        line(a, p, GREY, 24, halo=False)
    return a


def person2(a, x, y, s, c, f):
    person(a, x, y - 10 * s - 4 * abs(math.sin(f)), s, c)
    for d in (-1, 1):
        line(a, [(x + 8 * d * s, y - 14 * s), (x + 8 * d * s + 16 * s * math.sin(f) * d, y + 12 * s)], c, max(3, int(12 * s)), halo=False)


def naruto_bridge(j, u):
    if j == 0:
        a = blank()
        q = 0.25 + 0.2 * math.sin(u * 16)
        section(a, u, mix(BG, MINT, max(q, 0.05)))
        put(a, 490, 110, "道路", 130, WHITE)
        ask(a, 490, 630, 330, WHITE, 1, u)
        waves(a, 960, u, WATER, 12)
        return a
    if j == 1:
        cam = drift(fit(133.9, 33.7, 135.8, 34.95, (0, 220, 980, 1070)), u, 0.03)
        a = land(cam)
        p = xy(cam, route("新大阪", "洲本", "徳島", "讃岐白鳥", "高松"))
        line(a, p, CORAL, 16, max(seg(u, 0.05, 0.6), 0.01))
        b = xy(cam, (134.65, 34.24))
        pin(a, p[0], "大阪", 0, -80, 110)
        put(a, 250, 900, "徳島県", 110, WHITE)
        dot(a, *b, 20, MINT)
        pulse(a, b, u, MINT, 48)
        put(a, 60, 105, "四国新幹線", 140, CORAL, 1, "l")
        put(a, b[0] - 30, b[1] - 130, "大鳴門橋", 100, MINT, seg(u, 0.15, 0.3), "r")
        return a
    if j == 2:
        a = blank()
        waves(a, 690, u, WATER, 9)
        for x0, x1 in ((0, 110), (400, 580), (870, 1080)):
            poly(a, [(x0 - 20, 760), (x0, 610), (x1, 610), (x1 + 20, 760), (x1 + 20, 1080), (x0 - 20, 1080)], GREEN)
        bridge(a, u, 100, 410, 610, True, h=230, under=70)
        bridge(a, u, 570, 880, 610, False, h=330)
        f = seg(u, 0.05, 0.4)
        k = 0.42 + 0.03 * math.sin(u * 30) if f >= 1 else 0.42 * f
        line(a, [(0, 650), (90 + 430 * f, 650)], ICE, 26, halo=False)
        dot(a, 90 + 430 * f, 650, 22, WHITE)
        cross(a, 725, 690, 70 + 8 * math.sin(u * 22), CORAL, seg(u, 0.4, 0.52), 26)
        put(a, 250, 250, "大鳴門橋", 92, MINT)
        put(a, 725, 170, "明石海峡大橋", 80, WHITE)
        put(a, 490, 850, "淡路島", 100, WHITE)
        put(a, 725, 950, "道路だけ", 110, CORAL, seg(u, 0.42, 0.55))
        note(a)
        return a
    if j == 3:
        a = blank()
        c = (490, 830)
        waves(a, 640, u, WATER, 10)
        for i in range(5):
            z = np.linspace(0, 4.2, 60) + i * 2 * math.pi / 5 + u * 9
            rr = np.linspace(20, 330, 60)
            line(a, np.stack([c[0] + rr * np.cos(z), c[1] + rr * 0.42 * np.sin(z)], 1), ICE, 12, halo=False)
        box(a, 0, 210, 1080, 240, GREY)
        car(a, (120 + 900 * u) % 1080, 212, 1.0, CORAL)
        for i in range(8):
            line(a, [(140 * i, 560), (140 * i + 70, 240), (140 * i + 140, 560)], mix(GREY, BG, 0.4), 9, halo=False)
        box(a, 0, 560, 1080, 590, GREY)
        for i, (x, c2) in enumerate(((160, MINT), (330, WHITE), (620, MINT), (820, WHITE))):
            person2(a, x + 90 * u, 548, 1.15, c2, u * 30 + i)
        put(a, 490, 730, "450m", 220, WHITE, seg(u, 0.1, 0.25))
        put(a, 490, 975, "うず潮の上を歩く", 100, WHITE)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 250, 1080, 280, GREY)
        for i in range(8):
            line(a, [(140 * i, 760), (140 * i + 70, 280), (140 * i + 140, 760)], mix(GREY, BG, 0.5), 9, halo=False)
        box(a, 0, 760, 1080, 800, GREY)
        waves(a, 900, u, WATER, 10)
        for x0, c in ((-90, MINT), (420, WHITE)):
            x = x0 + 480 * u
            for d in (-95, 95):
                ring(a, x + d, 685, 66, c, 12)
                for k in range(3):
                    t = u * 22 + k * math.pi / 3
                    line(a, [(x + d - 62 * math.cos(t), 685 - 62 * math.sin(t)), (x + d + 62 * math.cos(t), 685 + 62 * math.sin(t))], c, 4, halo=False)
            line(a, [(x - 95, 685), (x - 35, 590), (x + 70, 590), (x, 685), (x - 95, 685)], c, 12, halo=False)
            line(a, [(x + 95, 685), (x + 65, 560)], c, 12, halo=False)
            line(a, [(x, 685), (x - 45, 560)], c, 12, halo=False)
            line(a, [(x - 45, 555), (x + 5, 440), (x + 65, 555)], CORAL, 34, halo=False)
            dot(a, x + 25, 385, 34, CORAL, 0)
        put(a, 490, 130, "新幹線ができるまで", 100, WHITE)
        put(a, 490, 975, "自転車の道にも", 124, MINT)
        return a
    a = blank()
    bridge(a, u, 0, 980, 520, True, h=330, under=110)
    waves(a, 780, u)
    x = 1000 * u
    for i in range(3):
        box(a, x - 130 * i - 120, 560, x - 130 * i, 622, CORAL)
    put(a, 490, 90, "瀬戸大橋", 130, WHITE)
    put(a, 490, 930, "新幹線の場所は？", 112, WHITE)
    ask(a, 490, 715, 170, MINT, 1, u)
    return a
