"""造られていない海峡の橋。根拠は projects/_ideas/unbuilt-strait-bridges/research/findings.md。"""

from kit import *

C_ROAD = f"道：{OSM} から計算 ／ 橋とつなぐ道は仮"
C_DEEP = "海の深さ：土木研究所の資料・本四高速 ／ 模式図"
S_ROAD = f"""道のりの計算に使った道の線　{S_OSM}"""

WORKS = {
    "matsuyama-oita": dict(
        probe="G2",
        title="もしも四国と九州が橋でつながったら、松山から大分まで何km？",
        sub="豊予海峡 ｜ もしもの計算",
        head="橋があれば何km？",
        lines=[
            ("もしも四国と九州が橋でつながったら、松山から大分まで、何キロ？", "松山から大分へ|橋があれば何km？", "模式図"),
            ("およそ171キロです。車で走る道のりは、3分の1になります。", "約171km|道のりは3分の1", C_ROAD),
            ("いまは、道だけを走ると、本州を回るので、516キロもあります。", "いまの道だけなら|本州を回り516km", C_ROAD),
            ("四国と九州の間は、幅14キロ、深さ200メートルの海です。", "間の海は幅14km|深さ約200m", "国土交通省 土木研究所の資料 ／ 模式図"),
            ("船なら、四国の港から九州の港まで、70分で渡れます。", "船なら|港から港まで70分", "船の時間：国道九四フェリー ／ 模式図"),
            ("では、東京湾の入口には、なぜ橋が無いのでしょうか？", "東京湾の入口に|橋が無いのは？", C_PREF),
        ],
        basis=[
            "4 節 (松山と大分)", "4 節 (516 km から 171 km、道のりは 3 分の 1)。summary.json で読み直した", "4 節 (道だけの値)", "2 節 (豊予 14 km と 200 m、土木研究所資料第 3205 号)",
            "6 節 (佐賀関と三崎 70 分)", "5 節 (別の回で答える)",
        ],
        note="橋の線は仮の物で、計画の道すじではない。船の時間と便を、公開の前に確かめる。",
        description=f"""もしも四国と九州の間の豊予海峡に橋があったら、松山から大分までの道のりは何kmになるのかを計算しました。橋と、橋へつながる道ができたと仮定すると、約171kmです。いまの道だけなら、瀬戸内海の橋と本州を通って516kmあります。

橋の線は岬と岬を結んだ仮の線で、決まった計画の道すじではありません。いちばん早く着く道を選んで計算しました。渋滞や料金は入れていません。いまは四国の三崎と九州の佐賀関の間を、船が約70分で結んでいます。

出典・素材
{S_ROAD}
海の幅と深さ　土木研究所資料第3205号 https://thesis.pwri.go.jp/files/doken_shiryou_3205_00.pdf
船の時間　国道九四フェリー https://koku94.jp/route
{S_PREF}""",
    ),
    "tokyo-bay-mouth": dict(
        title="東京湾の入口は明石海峡より浅いのに、なぜ橋が無い？",
        sub="神奈川県と千葉県 ｜ 東京湾口",
        head="なぜ橋が無い？",
        lines=[
            ("東京湾の入口は、明石海峡より浅いのに、なぜ橋が無いのでしょうか？", "東京湾の入口に|なぜ橋が無い？", C_PREF),
            ("国が2008年に、財政の厳しさなどから、橋の調査をやめたからです。", "2008年に|国が調査をやめた", "国会会議録（2008年・2019年）"),
            ("東京湾の入口は、深さ80メートル。明石海峡は110メートル。", "東京湾口は約80m|明石海峡は約110m", C_DEEP),
            ("海の深さだけなら、橋が架かっている明石海峡よりも、浅いのです。", "深さだけなら|明石より浅い", C_DEEP),
            ("横須賀からふっつは、道だけだと88キロ。橋があれば36キロ。", "横須賀から富津へ|88km→36km", C_ROAD),
            ("では、四国と九州に橋があったら、松山から大分まで、何キロ？", "松山から大分へ|橋があれば何km？", C_PREF),
        ],
        basis=[
            "2 節と 3 節", "5 節 (2008-03-12「今後行わないという決断」、2019-04-09「財政難を理由として実現が見通せない状況」)", "2 節 (東京湾口 80 m)、3 節 (明石 約 110 m)",
            "3 節 (東京湾口と伊勢湾口の最大水深は、橋がある明石海峡より浅い)", "4 節 (横須賀市と富津市 88 km から 36 km)。local.csv", "4 節 (171 km。別の回で答える)",
        ],
        note="造るべきかどうかは言わない。理由は財政だけではない。海峡の計画の続報を、公開の前に確かめる。",
        description=f"""東京湾の入口の海は、深い所で約80mです。橋がある明石海峡の約110mより浅いのに、橋はありません。国は東京湾口道路の調査をしていましたが、2008年に、個別の海峡の調査は今後行わないと決めました。2019年の国会では、財政難を理由として実現が見通せない状況だったと説明しています。

理由は1つではありません。東京湾口は海の幅が明石海峡より広く、費用や、使う車の数も関わります。「88kmが36km」は、岬と岬を結ぶ仮の橋と、橋へつながる道ができたと仮定して計算した値で、いまの88kmは道だけを走ったときの道のりです。いまは久里浜と金谷を結ぶ船もあります。断面の図は模式図です。

出典・素材
調査をやめた説明　国会会議録 https://kokkai.ndl.go.jp/txt/116904319X00720080312/37 、https://kokkai.ndl.go.jp/txt/119814319X00520190409/150
海の深さ　土木研究所資料第3205号 https://thesis.pwri.go.jp/files/doken_shiryou_3205_00.pdf
明石海峡　本州四国連絡高速道路 https://jb-honshi.co.jp/bridgeworld/bridge.html
{S_ROAD}
{S_PREF}""",
    ),
}


@lru_cache(1)
def routes():
    """いちばん早い道の線: いまの松山→大分 (道だけ)、橋がある時、いまの横須賀→富津、橋がある時。1 度目だけ計算する。"""
    f = HERE / "out/data/unbuilt-strait-bridges-routes.json"
    if not f.exists():
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import dijkstra

        d = pickle.loads((REPO / "tmp/.cache/national-routes-in-order/net.pkl").read_bytes())
        pos, e = np.asarray(d["pos"], float), np.asarray(d["E"], float)
        e = e[e[:, 4] == 0]
        fast = np.abs(e[:, 2] / np.maximum(e[:, 3], 1e-12) - 80) < 0.5
        car = np.unique(e[fast][:, :2].astype(int))
        ordinary = np.unique(e[~fast][:, :2].astype(int))
        near = lambda p, ids: int(ids[np.argmin(np.hypot((pos[ids, 0] - p[0]) * 0.83, pos[ids, 1] - p[1]))])  # noqa: E731
        km = lambda p, q: float(np.hypot((p[0] - q[0]) * 91.5, (p[1] - q[1]) * 111.2))  # noqa: E731

        def path(a, b, bridge):
            rows = [e[:, 0], e[:, 1], e[:, 2], e[:, 3]]
            if bridge:
                (p, pt), (q, qt) = bridge
                x, y = near(p, ordinary), near(q, ordinary)
                add = [(x, y, km(p, q))]
                for v, n, t in ((x, p, pt), (y, q, qt)):
                    m = near(t or n, car)
                    add.append((v, m, 1.2 * km(n, pos[m])))
                z = np.array(add)
                rows = [np.r_[r_, c] for r_, c in zip(rows, (z[:, 0], z[:, 1], z[:, 2], z[:, 2] / 80))]
            n = len(pos)
            u_, v_ = rows[0].astype(int), rows[1].astype(int)
            o = np.lexsort((rows[3],))
            key = np.minimum(u_, v_) * n + np.maximum(u_, v_)
            _, i = np.unique(key[o], return_index=True)
            i = o[i]
            g = csr_matrix((np.maximum(rows[3][i], 1e-7), (u_[i], v_[i])), (n, n))
            s, t = near(a, ordinary), near(b, ordinary)
            _, pre = dijkstra(g, directed=False, indices=s, return_predecessors=True)
            got = [t]
            while got[-1] != s:
                got.append(int(pre[got[-1]]))
            dist = dict(zip(key[i].tolist(), rows[2][i].tolist()))
            total = sum(dist[min(p, q) * n + max(p, q)] for p, q in zip(got, got[1:]))
            line_ = pos[got[::-1]]
            keep = np.r_[True, np.cumsum(np.hypot(*np.diff(line_, axis=0).T))[:-1] // 0.004 != np.cumsum(np.hypot(*np.diff(line_, axis=0).T))[1:] // 0.004, True] if len(line_) > 300 else np.ones(len(line_), bool)
            return dict(km=round(total, 1), line=line_[keep].round(4).tolist())

        ho = (((132.013, 33.3434), (132.52, 33.49)), ((131.9029, 33.2675), None))
        to = (((139.745, 35.258), None), ((139.862, 35.222), None))
        mat, oit, yok, fut = (132.7657, 33.8416), (131.6126, 33.2382), (139.672, 35.281), (139.857, 35.304)
        got = dict(now=path(mat, oit, None), bridge=path(mat, oit, ho), bay=path(yok, fut, None), mouth=path(yok, fut, to))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(got))
        print({k: v["km"] for k, v in got.items()})
    return {k: np.array(v["line"]) for k, v in json.loads(f.read_text()).items()}


WIDE = fit(130.5, 32.5, 135.0, 35.4, (30, 150, 950, 960))
CLOSE = fit(131.2, 32.75, 133.2, 34.25, (30, 150, 950, 960))
MAT, OIT = (132.7657, 33.8416), (131.6126, 33.2382)
BAY = fit(139.45, 34.95, 140.25, 35.72, (30, 60, 950, 1040))
HOYO = [(132.013, 33.3434), (131.9029, 33.2675)]
MOUTH = [(139.745, 35.258), (139.862, 35.222)]


def ends(a, cam, q=1.0):
    pin(a, xy(cam, MAT), "松山", 0, -80, 100, WHITE, q, 24)
    pin(a, xy(cam, OIT), "大分", 0, 85, 100, WHITE, q, 24)


def matsuyama_oita(j, u):
    if j == 0:
        a = blank()
        waves(a, 800, u, WATER, 10)
        box(a, 0, 720, 230, 1080, GREEN)
        box(a, 750, 720, 1080, 1080, GREEN)
        bridge(a, 190, 790, 700, 210, MINT, seg(u, 0.0, 0.4))
        car(a, 60 + 800 * u, 692, 0.7)
        put(a, 120, 860, "九州", 100, WHITE)
        put(a, 855, 860, "四国", 100, WHITE)
        put(a, 490, 110, "もしも橋があれば", 112, WHITE)
        ask(a, 490, 320, 280, MINT, 1, u)
        note(a, x=60, y=1035)
        return a
    if j == 1:
        cam = drift(CLOSE, u, 0.05)
        a = land(cam)
        p = xy(cam, routes()["bridge"])
        line(a, p, MINT, 20, max(seg(u, 0.0, 0.48), 0.01))
        if u > 0.5:
            run(a, p, (u - 0.5) * 2, WHITE)
        ends(a, cam)
        put(a, 490, 940, f"約{171 * max(seg(u, 0, 0.48), 0.02):.0f}km", 195, MINT)
        return a
    if j == 2:
        cam = drift(WIDE, u, 0.05)
        a = land(cam)
        p = xy(cam, routes()["now"])
        line(a, p, CORAL, 18, max(seg(u, 0.0, 0.48), 0.01))
        if u > 0.5:
            run(a, p, (u - 0.5) * 2, WHITE)
        ends(a, cam)
        put(a, 60, 120, f"{516 * max(seg(u, 0, 0.48), 0.02):.0f}km", 210, CORAL, 1, "l")
        put(a, 640, 950, "道だけの場合", 100, WHITE)
        return a
    if j == 3:
        a = blank()
        waves(a, 370, u, WATER, 8)
        t = np.linspace(0, 1080, 300)
        g = np.interp(t, [0, 150, 260, 420, 560, 700, 830, 940, 1080], [300, 300, 500, 640, 800, 660, 520, 300, 300])
        g = np.convolve(np.pad(g, 9, "edge"), np.ones(19) / 19, "valid")
        poly(a, np.vstack([np.stack([t, g], 1), [(1080, 1080), (0, 1080)]]), BROWN)
        put(a, 40, 230, "九州", 100, WHITE, 1, "l")
        put(a, 950, 230, "四国", 100, WHITE, 1, "r")
        q = seg(u, 0.0, 0.25)
        arrow(a, (540, 320), (540 - 350 * q, 320), ICE, 12)
        arrow(a, (540, 320), (540 + 350 * q, 320), ICE, 12)
        put(a, 540, 90, "幅14km", 150, ICE)
        arrow(a, (545, 390), (545, 790), WHITE, 16, seg(u, 0.3, 0.5))
        put(a, 500, 900, "深さ約200m", 150, WHITE, seg(u, 0.42, 0.54))
        note(a, x=60, y=1035)
        return a
    if j == 4:
        a = blank()
        waves(a, 640, u, WATER, 12)
        poly(a, [(0, 560), (150, 590), (230, 660), (230, 1080), (0, 1080)], GREEN)
        poly(a, [(1080, 540), (900, 580), (800, 660), (800, 1080), (1080, 1080)], GREEN)
        ship(a, 680 - 340 * u, 648 + 7 * math.sin(u * 26), 1.5)
        put(a, 490, 130, "船で", 120, WHITE)
        number(a, u, 70, "分", y=310, size=270)
        put(a, 40, 780, "九州", 100, WHITE, 1, "l")
        put(a, 950, 780, "四国", 100, WHITE, 1, "r")
        put(a, 490, 910, "佐賀関 ← 三崎", 100, WHITE)
        note(a, x=60, y=1035)
        return a
    cam = drift(BAY, u, 0.05)
    a = land(cam)
    p = xy(cam, MOUTH)
    line(a, p, CORAL, 20, 1, dash=DASH)
    pulse(a, p.mean(0), u, WHITE, 95)
    put(a, 60, 120, "東京湾の入口", 128, WHITE, 1, "l")
    ask(a, p.mean(0)[0] + 20, p.mean(0)[1] - 230, 280, CORAL, 1, u)
    return a


def bridge(a, x0, x1, y, h=170, color=WHITE, q=1.0, u=0.0):
    """吊り橋。y は路面。"""
    w = x1 - x0
    box(a, x0, y - 8, x0 + w * q, y + 8, color)
    for f in (0.25, 0.75):
        if q > f:
            x = x0 + w * f
            box(a, x - 9, y - h, x + 9, y + 60, color)
    t = np.linspace(0, 1, 60)
    s = np.where(t < 0.25, (t / 0.25) ** 2, np.where(t > 0.75, ((1 - t) / 0.25) ** 2, ((t - 0.5) / 0.25) ** 2 * 0.9 + 0.1))
    line(a, np.stack([x0 + w * t, y - h * s], 1), color, 7, q, halo=False)
    for i in range(1, 30):
        if i / 30 < q:
            line(a, [(x0 + w * i / 30, y), (x0 + w * i / 30, y - h * np.interp(i / 30, t, s))], color, 3, halo=False)


def tokyo_bay_mouth(j, u):
    if j == 0:
        cam = drift(BAY, u, 0.05)
        a = land(cam)
        p = xy(cam, MOUTH)
        put(a, *xy(cam, (139.76, 35.66)), "東京", 100, WHITE)
        put(a, *xy(cam, (139.62, 35.33)), "神奈川", 92, WHITE)
        put(a, *xy(cam, (140.05, 35.33)), "千葉", 100, WHITE)
        line(a, p, CORAL, 22, 1, dash=DASH)
        pulse(a, p.mean(0), u, WHITE, 90)
        put(a, 490, 960, "東京湾の入口", 110, CORAL)
        ask(a, 180, 760, 250, WHITE, seg(u, 0.1, 0.25), u)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 120, "2008年", 210, WHITE)
        box(a, 190, 260, 790, 960, HIGH)
        put(a, 490, 350, "橋の調査", 110, WHITE)
        for i in range(5):
            y = 470 + 85 * i
            line(a, [(260, y), (260 + (430 - 60 * (i % 2)), y)], GREY, 20, halo=False)
        q = seg(u, 0.25, 0.4)
        if q > 0:
            t = np.array([[math.cos(-0.16), -math.sin(-0.16)], [math.sin(-0.16), math.cos(-0.16)]])
            z = 1 + 0.5 * (1 - q)
            c = np.array([(-270, -105), (270, -105), (270, 105), (-270, 105), (-270, -105)]) * z @ t.T + [490, 650]
            line(a, c, CORAL, 22)
            put(a, 490, 650, "終わり", int(150 * z), CORAL, q)
        put(a, 490, 890, "財政の厳しさなど", 84, WHITE, seg(u, 0.5, 0.62))
        x = 260 + 430 * u
        dot(a, x, 795, 16, CORAL, 0)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        top = 330
        waves(a, top, u, WATER, 8)
        for x0, name, v, c in ((30, "東京湾の入口", 80, MINT), (505, "明石海峡", 110, CORAL)):
            t = np.linspace(0, 1, 100)
            y = top + 20 + 480 * v / 110 * np.sin(math.pi * t) ** 0.7
            poly(a, np.vstack([np.stack([x0 + 445 * t, y], 1), [(x0 + 445, 1080), (x0, 1080)]]), BROWN)
            arrow(a, (x0 + 222, top + 10), (x0 + 222, top + 15 + 480 * v / 110), c, 14, q)
            put(a, x0 + 222, 230, name, 72, c)
            put(a, x0 + 222, 915, f"約{v}m", 124, c, seg(q, 0.6, 1))
        box(a, 475, top + 20, 505, 1080, BROWN)
        put(a, 490, 95, "海の深さ", 130, WHITE)
        note(a, x=60, y=1040)
        return a
    if j == 3:
        a = blank()
        waves(a, 620, u, WATER, 10)
        box(a, 0, 560, 90, 1080, BROWN)
        box(a, 890, 560, 1080, 1080, BROWN)
        bridge(a, 60, 920, 540, 260, WHITE, seg(u, 0.0, 0.4))
        car(a, 100 + 760 * u, 532, 0.6)
        put(a, 490, 130, "明石海峡大橋", 130, WHITE)
        put(a, 490, 780, "約110mの海に橋", 112, CORAL, seg(u, 0.3, 0.42))
        put(a, 490, 930, "東京湾口は約80m", 108, MINT, seg(u, 0.5, 0.62))
        note(a, x=60, y=1035)
        return a
    if j == 4:
        cam = drift(BAY, u, 0.05)
        a = land(cam)
        now, new = xy(cam, routes()["bay"]), xy(cam, routes()["mouth"])
        line(a, now, CORAL, 18, max(seg(u, 0.0, 0.3), 0.01))
        line(a, new, MINT, 20, seg(u, 0.3, 0.5))
        if u > 0.5:
            run(a, new, (u - 0.5) * 2, WHITE)
        put(a, 60, 110, "道だけ 88km", 120, CORAL, 1, "l")
        put(a, 490, 950, "橋があれば36km", 108, MINT, seg(u, 0.38, 0.5))
        put(a, new[0][0] - 25, new[0][1] - 40, "横須賀", 84, WHITE, 1, "r")
        put(a, new[-1][0] + 55, new[-1][1] - 50, "富津", 84, WHITE, 1, "l")
        return a
    cam = drift(CLOSE, u, 0.05)
    a = land(cam)
    p = xy(cam, HOYO)
    line(a, p, MINT, 22, max(0.02, abs(math.sin(u * 7))))
    ends(a, cam)
    put(a, 60, 110, "橋があれば何km？", 100, WHITE, 1, "l")
    ask(a, 650, 830, 280, MINT, 1, u)
    return a
