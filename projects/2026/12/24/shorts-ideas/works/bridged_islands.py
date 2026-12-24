"""橋で本土とつながった島の数、淡路島の離島の指定。根拠は projects/_ideas/bridged-islands/research/findings.md。"""

from kit import *

C_COUNT = f"{OSM}・国勢調査から計算"
C_ACT = "国土交通省の資料（離島の指定が外れた表）"
S_ACT = "離島の指定が外れた表　国土交通省 https://www.mlit.go.jp/policy/shingikai/content/001621216.pdf"
AWAJI = [("兵庫県", n) for n in ("淡路市", "洲本市", "南あわじ市")]

WORKS = {
    "bridged-count": dict(
        title="淡路島のように橋で本土とつながった島は、日本にいくつある？",
        sub="人が住む島と橋 ｜ 全国",
        head="橋の島はいくつ？",
        lines=[
            ("淡路島のように、橋で本土とつながった島は、いくつあるでしょうか？", "橋でつながる島|いくつある？", C_PREF),
            ("数えると、およそ100。人が住む島の、4つに1つです。", "およそ100の島|4つに1つ", C_COUNT),
            ("島づたいに渡っても、海が1.5キロ以上あくと、橋は0です。", "渡る海の幅は|1.5キロが分かれ目", f"{C_COUNT} ／ 模式図"),
            ("いちばん広くても、淡路島の鳴門側の、1.3キロほどです。", "最大は淡路島|鳴門まで1.3キロ", f"{C_COUNT} ／ 県の形：国勢調査"),
            ("人が多い島ほど橋があり、3000人以上では、9割にのぼります。", "人が多い島ほど|橋がある", C_COUNT),
            ("では、橋が架かった島は、そのあとも、離島なのでしょうか？", "橋が架かっても|離島のまま？", SKETCH),
        ],
        basis=["島の数 (102、国の資料は 97)", "島の数 (有人島の約 4 つに 1 つ)", "海の幅と橋の割合 (1.5 km 以上は 208 のうち 0)",
               "同 (橋のある側の最大は淡路島の 1.28 km、鳴門の側。明石の側はもっと広い)", "人口と橋の割合 (海の幅 1.5 km 未満だけ。22 のうち 20)。棒は 100 人未満 19/100、100〜1,000 人 45/82、1,000〜3,000 人 19/26、3,000 人以上 20/22", "同じ企画の awaji-island へつなぐ"],
        note="",
        description=f"""自然の島のうち、車の道で本州、北海道、四国、九州、沖縄本島とつながった、人が住む島を数えました。計算では102島、国の資料では97島です（決め方が違います）。人が住む島は、国の資料で417あります。

海の幅は、本土まで島づたいに渡るとき、いちばん広く空いた海の幅です。橋の長さではありません。淡路島は、広い明石の側ではなく、狭い鳴門の側の約1.3kmで比べました。人が多い島の割合は、海の幅が1.5km未満の島だけで比べました（3,000人以上は22島のうち20島）。人口は2020年の値で、人が多いから橋が架かった、とまでは言えません。宮古島と伊良部島のような、島どうしだけの橋は数えていません。埋立地と、堤防などで地続きの島は入れていません。

出典・素材
島と道　{S_OSM}
人口　令和2年国勢調査（総務省統計局、e-Stat）を加工
人が住む島の数　国土交通省 https://www.mlit.go.jp/kokudoseisaku/chirit/content/001477518.pdf
{S_PREF}""",
    ),
    "awaji-island": dict(
        title="明石海峡大橋が開いたのに、なぜ淡路島の一部は17年も「離島」のままだった？",
        sub="淡路島 ｜ 離島の法律",
        head="橋があるのに離島？",
        lines=[
            ("明石海峡大橋が開いた後も、淡路島の一部は、なぜ離島のままだった？", "橋が開いたのに|なぜ離島のまま？", C_PREF),
            ("島の中の県道が、できあがるのを、待っていたからです。", "島の中の県道を|待っていた", f"{C_ACT} ／ {SKETCH}"),
            ("橋で、いつでも行き来できると、法律の上の離島では、なくなります。", "橋が架かると|離島の指定が外れる", f"{C_ACT} ／ {SKETCH}"),
            ("国の表では、橋などで指定が外れた例が、58あります。", "橋などで外れた例|全国に58", C_ACT),
            ("淡路島の一部が外れたのは、2015年。橋の17年後でした。", "2015年に外れた|橋の17年後", C_ACT),
            ("では、瀬戸大橋が通る、香川県の与島は、離島でしょうか？", "瀬戸大橋の与島は|離島なのか？", C_PREF),
        ],
        basis=["雑学 6 章 (1998 年の後も 2015 年まで、県道の整備を待った)", "同", "橋がかかると制度が変わる", "同 (架橋などによる解除は 58)",
               "雑学 6 章 (2015 - 1998 = 17)", "雑学 5 章 (櫃石島、岩黒島、与島は 2026 年 4 月の一覧でも指定が残る。概要欄に書く)"],
        note="与島などの指定は2026年4月の一覧の値。公開の前に、新しい一覧があれば見る。",
        description=f"""離島振興法で「離島」に指定された島は、橋が架かり、いつでも陸の交通で行き来できるようになると、指定が外れます。淡路島の一部は、1998年に明石海峡大橋が開いた後も、島の中の県道の整備を待って、2015年まで指定が残りました。

橋などで指定が外れた58は、国の表の数です。最後の問いの答えは、2026年4月の一覧では「離島」です。瀬戸大橋が通る与島、岩黒島、櫃石島は、指定が残っています。

出典・素材
{S_ACT}
離島の一覧　国土交通省 https://www.mlit.go.jp/kokudoseisaku/chirit/content/001886615.pdf
{S_PREF}""",
    ),
}


@lru_cache(1)
def islands():
    d = json.loads((HERE / "out/data/bridged-islands-shapes.json").read_text())
    return [(x["name"], x["cls"], (x["lon"], x["lat"]), [np.array(g) for g in x["g"]]) for x in d]


def bridge(a, x0, x1, y, color=WHITE, q=1.0, h=230):
    """つり橋。x0 から x1 へ伸びる。"""
    if q <= 0.02:
        return
    e = x0 + (x1 - x0) * q
    line(a, [(x0, y), (e, y)], color, 18, halo=False)
    t0, t1 = x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75
    for t in (t0, t1):
        if e >= t:
            line(a, [(t, y + 90), (t, y - h)], CORAL, 18, halo=False)
    t = np.linspace(0, 1, 80)
    x = x0 + (x1 - x0) * t
    v = np.where(t < 0.25, (t / 0.25) ** 2, np.where(t > 0.75, ((1 - t) / 0.25) ** 2, ((t - 0.5) / 0.25) ** 2))
    k = x <= e
    if k.sum() > 2:
        line(a, np.stack([x[k], (y - 12) - (h - 12) * v[k]], 1), color, 8, halo=False)


def hill(a, x, y, w, h, color=GREEN):
    t = np.linspace(0, math.pi, 60)
    poly(a, np.stack([x - w / 2 * np.cos(t), y - h * np.sin(t)], 1), color)


def awaji(a, cam, color, q=1.0):
    for p, n in AWAJI:
        city(a, cam, p, n, color, q)


SETO = fit(134.55, 34.12, 135.25, 34.72, (40, 130, 940, 1000))


def bridged_count(j, u):
    if j == 0:
        cam = drift(SETO, u, 0.06)
        a = land(cam)
        awaji(a, cam, MINT)
        for p, q in (((135.021, 34.63), (135.021, 34.598)), ((134.632, 34.236), (134.668, 34.244))):
            line(a, xy(cam, [p, q]), WHITE, 20)
        put(a, *xy(cam, (134.83, 34.38)), "淡路島", 120)
        for p in ((135.021, 34.614), (134.65, 34.24)):
            pulse(a, xy(cam, p), u, CORAL, 40)
        put(a, 930, 800, "橋の島は", 104, WHITE, seg(u, 0.1, 0.25), "r")
        put(a, 930, 930, "いくつ？", 150, WHITE, seg(u, 0.1, 0.25), "r")
        return a
    if j == 1:
        cam = drift(WEST, u, 0.05)
        a = land(cam)
        got = [x for x in islands() if x[1] == "bridged"]
        q = seg(u, 0, 0.5) * len(got)
        for i, (_, _, p, g) in enumerate(got):
            if i < q:
                rings_on(a, cam, g, MINT)
                dot(a, *xy(cam, p), 11 + (4 * math.sin(u * 30 + i) if u > 0.5 else 0), MINT, 3)
        number(a, u, 100, "島", 160, 230, MINT, pre="約")
        put(a, 930, 920, "4つに1つ", 150, WHITE, seg(u, 0.5, 0.62), "r")
        note(a, "人が住む自然の島。沖縄本島は本土の側", 60, 1035)
        return a
    if j == 2:
        a = blank()
        for i, (w, t, c) in enumerate(((430, "1.5km未満", MINT), (660, "1.5km以上", CORAL))):
            y = 400 + 510 * i
            hill(a, 60, y + 20, 260, 130, LAND)
            hill(a, 60 + w + 190, y + 20, 260, 130, GREEN)
            waves(a, y + 12, u, WATER, 7, y + 90)
            q = seg(u, 0.1 + 0.25 * i, 0.4 + 0.2 * i)
            if i == 0:
                bridge(a, 150, 60 + w + 110, y - 40, WHITE, q, 130)
            else:
                cross(a, 480, y - 60, 60 + 5 * math.sin(u * 20), CORAL, q)
            put(a, 60, y - 260, t, 116, c, 1, "l")
            put(a, 930, y - 158, "橋もある" if i == 0 else "橋は0", 92, WHITE, q, "r")
        note(a, y=1035)
        return a
    if j == 3:
        cam = drift(fit(134.52, 34.13, 134.82, 34.36, (40, 130, 940, 1000)), u, 0.08)
        a = land(cam)
        awaji(a, cam, MINT)
        p, q = xy(cam, (134.6405, 34.2375)), xy(cam, (134.6625, 34.2435))
        line(a, [p, q], CORAL, 26, seg(u, 0.1, 0.4))
        pulse(a, (p + q) / 2, u, CORAL, 70)
        put(a, *xy(cam, (134.745, 34.265)), "淡路島", 120)
        put(a, *xy(cam, (134.585, 34.19)), "鳴門", 120)
        number(a, u, 1.3, "km", 160, 230, CORAL, ".1f", "約")
        return a
    if j == 4:
        a = blank()
        rows = [("〜100人", 19, "19%", GREY), ("〜千人", 55, "55%", GREY), ("〜3千人", 73, "73%", GREY), ("3千人〜", 91, "91%", MINT)]
        vbars(a, u, rows, 900, 330, 160, 100, 58)
        put(a, 60, 110, "橋がある割合", 116, WHITE, 1, "l")
        note(a, "島の人口ごと。海の幅1.5km未満の島", y=205)
        if u > 0.5:
            run(a, [(152, 790), (377, 555), (602, 440), (827, 325)], (u - 0.5) * 2, WHITE)
        return a
    a = blank()
    waves(a, 780, u)
    hill(a, 0, 800, 420, 260, LAND)
    hill(a, 860, 800, 420, 330, GREEN)
    waves(a, 795, u)
    bridge(a, 170, 700, 700, WHITE, 1, 250)
    car(a, 220 + 440 * u, 694, 0.7)
    put(a, 490, 130, "橋の架かった島は", 108)
    put(a, 440, 310, "離島？", 190, WHITE)
    ask(a, 860, 640, 230, WHITE, seg(u, 0.1, 0.25), u)
    return a


def awaji_island(j, u):
    if j == 0:
        cam = drift(SETO, u, 0.06)
        a = land(cam)
        awaji(a, cam, MINT)
        p = xy(cam, [(135.021, 34.63), (135.021, 34.598)])
        line(a, p, WHITE, 24, seg(u, 0.0, 0.2))
        pulse(a, p.mean(0), u, CORAL, 52)
        put(a, p[0][0] - 60, p.mean(0)[1], "明石海峡大橋", 92, WHITE, 1, "r")
        put(a, *xy(cam, (134.84, 34.39)), "淡路島", 116)
        put(a, 930, 920, "離島？", 180, CORAL, seg(u, 0.2, 0.35), "r")
        return a
    if j == 1:
        a = blank()
        waves(a, 900, u)
        t = np.linspace(0, 2 * math.pi, 90)
        poly(a, np.stack([490 + 430 * np.cos(t), 560 + 330 * np.sin(t) + 18 * np.sin(5 * t)], 1), GREEN)
        for x, y in ((250, 440), (760, 720), (420, 380), (610, 760)):
            tree(a, x, y, 0.7, "#2f8f78")
        x = np.linspace(130, 850, 60)
        w = np.stack([x, 560 + 75 * np.sin((x - 130) / 115)], 1)
        line(a, w, EDGE, 44, 1, DASH, False)
        q = 0.25 + 0.75 * seg(u, 0.1, 0.8)
        line(a, w, GREY, 48, q)
        line(a, w, WHITE, 6, q, DASH, False)
        e = cut(w, 0, q)[-1]
        car(a, e[0] - 20, e[1] + 14, 0.75)
        put(a, 490, 120, "県道の完成待ち", 128)
        put(a, 490, 990, "島の中の道", 104)
        return a
    if j == 2:
        a = blank()
        waves(a, 850, u)
        hill(a, 0, 870, 380, 210, LAND)
        hill(a, 880, 870, 380, 270, GREEN)
        waves(a, 865, u)
        q = seg(u, 0.0, 0.4)
        bridge(a, 150, 740, 780, WHITE, q, 210)
        if q > 0.95:
            car(a, 200 + 480 * seg(u, 0.4, 1), 774, 0.7)
        k = seg(u, 0.45, 0.65)
        box(a, 230, 90, 750, 420, mix(HIGH, BG, 0.75 * k))
        put(a, 490, 190, "法律の上の", 92)
        put(a, 490, 320, "離島", 160)
        cross(a, 490, 255, 130, CORAL, k, 30)
        return a
    if j == 3:
        a = blank()
        n = 58 * seg(u, 0.0, 0.5)
        for i in range(58):
            x, y = 85 + 90 * (i % 10), 520 + 90 * (i // 10)
            hill(a, x, y + 18, 76, 40, MINT if i < n else LAND)
            line(a, [(x - 38, y + 24), (x + 38, y + 24)], WATER, 8, halo=False)
        if n >= 58:
            i = int(u * 60) % 58
            hill(a, 85 + 90 * (i % 10), 538 + 90 * (i // 10), 76, 52, WHITE)
        number(a, u, 58, "の例", 270, 300)
        put(a, 490, 75, "橋などで外れた", 100)
        return a
    if j == 4:
        a = blank()
        years(a, u, [(1998, "1998年", "明石海峡大橋"), (2015, "2015年", "離島の指定が外れた")], 460, 0.0, 0.5, 100, 64)
        put(a, 490, 890, "17年", 260, CORAL, seg(u, 0.45, 0.6))
        car(a, 130 + 720 * seg(u, 0.05, 1), 448, 0.6)
        return a
    cam = drift(fit(133.72, 34.33, 133.93, 34.46, (40, 100, 940, 1010)), u, 0.08)
    a = land(cam)
    for n, _, p, g in islands():
        if n in ("櫃石島", "岩黒島", "与島"):
            rings_on(a, cam, g, MINT)
    w = xy(cam, [(133.808, 34.437), (133.808, 34.418), (133.815, 34.405), (133.8165, 34.392), (133.818, 34.372), (133.822, 34.352)])
    line(a, w, WHITE, 16)
    run(a, w, u)
    p = xy(cam, (133.8175, 34.39))
    pulse(a, p, u, CORAL, 62)
    put(a, p[0] - 90, p[1], "与島", 130, WHITE, 1, "r")
    put(a, 930, 330, "瀬戸大橋", 104, WHITE, 1, "r")
    put(a, 930, 800, "離島？", 180, CORAL, seg(u, 0.15, 0.3), "r")
    return a
