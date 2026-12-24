"""河口が動いた川。根拠は projects/_ideas/rivers-new-mouths/research/findings.md。"""

from kit import *

C_KDS = f"北海道開発局 帯広開発建設部 ／ 川：{OSM}"
C_TONE = f"国土交通省「日本の川」 ／ 県の形：国勢調査の境界データ ／ 湖：{OSM}"


@lru_cache(1)
def rivers():
    d = json.loads((HERE / "out/data/rivers-new-mouths-tokachi.json").read_text())
    return {n: [np.array(g) for g in v] for n, v in d.items()}


OLD_MOUTH, NEW_MOUTH, SPLIT = (143.7048, 42.724), (143.6627, 42.6922), (143.6033, 42.7233)

WORKS = {
    "tokachi-river-closed": dict(
        probe="A2",
        title="北海道の十勝川は、なぜ1963年に昔の本流をせき止めた？",
        sub="北海道 ｜ 十勝川の河口",
        head="なぜせき止めた？",
        lines=[
            ("北海道の十勝川は、なぜ、昔の本流を、せき止めたのでしょうか？", "北海道の十勝川|なぜ本流を止めた？", C_KDS),
            ("昔の河口のまわりを、洪水から守るためです。", "昔の河口の側を|洪水から守るため", "浦幌十勝導水路の記念碑（帯広開発建設部の冊子）"),
            ("1963年に、川の分かれ道を、堤防でふさぎました。", "1963年|堤防で水を止めた", C_KDS),
            ("となりを流れていた大津川が、いまの十勝川に、なりました。", "となりの大津川が|いまの十勝川に", C_KDS),
            ("昔の本流には、1982年に、水を送る水路ができました。", "1982年|昔の本流へ水を送る", "浦幌十勝導水路の記念碑（帯広開発建設部の冊子）"),
            ("では、江戸時代に東京湾から移った、利根川の河口は、どこでしょうか？", "利根川の河口は|どこへ移った？", C_PREF),
        ],
        basis=["答え 12、十勝川", "当時の文書と会議録、十勝川の碑文 (洪水防止を目的とし、締切堤を築造)", "同じ碑文 (昭和 38 年 9 月)",
               "昔の流れはいま何か (昔は大津川と呼ばれた流れが、いまの十勝川)", "動かしたあとに困ったこと、十勝川 (1982 年、水を送る水路)", "答え 1、利根川 (別の回で答える)"],
        note="長編を作るかどうかの判定に使う 1 本。昔の本流は、いまの浦幌十勝川。",
        description=f"""北海道の十勝川は、昔は十勝太（とかちぶと）で海へ出ていました。1963年9月、昔の河口の側の洪水を防ぐために、分かれ道に堤防が築かれ、となりの大津川だった流れが、いまの十勝川になりました。昔の本流は、浦幌十勝川の名で残っています。水が減って水はけが悪くなったため、1982年に水を送る水路ができました。

川の線は、いまの流れです。工事のころの岸とは少し違います。

出典・素材
締め切りと水路の記録　北海道開発局 帯広開発建設部「時をこえて十勝の川を旅しよう！」 https://www.hkd.mlit.go.jp/ob/tisui/kds/pamphlet/tabi/ctll1r0000004727.html
川の歴史　国土交通省「日本の川」
川の線　{S_OSM}
{S_PREF}""",
    ),
    "tone-river-mouth": dict(
        title="利根川の河口は、江戸時代の工事で何キロ動いた？",
        sub="利根川 ｜ 東京湾から銚子へ",
        head="何キロ動いた？",
        lines=[
            ("利根川の河口は、江戸時代の工事で、何キロ動いたでしょうか？", "利根川の河口|何キロ動いた？", C_TONE),
            ("直線で、およそ99キロ。東京湾から、銚子へ移りました。", "約99キロ|東京湾から銚子へ", f"{C_TONE}"),
            ("川をつなぐ工事は、1654年ごろまで、60年ほど続きました。", "60年ほど続いた|川をつなぐ工事", "国土交通省「日本の川」"),
            ("昔の河口は、いまの隅田川の河口の、あたりです。", "昔の河口は|いまの隅田川の口", C_TONE),
            ("でも大水の時は、いまの計画でも、4割の水が東京湾へ向かいます。", "大水の4割は|いまの計画も東京湾へ", "国土交通省 利根川水系の河川整備基本方針（栗橋の計画の量）"),
            ("大きな川109本のうち、工事で河口が移った川は、いくつでしょうか？", "大きな川109本|工事で移った河口は？", "国土交通省 一級水系109の本流を数えた"),
        ],
        basis=["答え / 動いた距離の順 1", "動いた距離の順 1 (約 99 km。rivers.csv の座標から 98.7 km)", "動いた距離の順 1 (1590 年代から 1654 年ごろ)",
               "動いた距離の順 1 (いまの隅田川の筋)", "計画高水流量で見た、いまの主な口 (栗橋 17,500 のうち 7,000)", "答え (17 本。動画では答えない)"],
        note="利根川の工事の目的には説がいくつもあるので、動画では理由を言っていない。",
        description=f"""江戸時代のはじめ、東京湾へ流れていた利根川は、銚子へ流れるように変わりました。昔の口（いまの隅田川の河口のあたり）と、いまの口（銚子）を直線で結ぶと、およそ99キロです。工事は1590年代から1654年ごろまでとされます。

大水のときに流す計画の量は、埼玉県の栗橋で毎秒17,500立方メートル。そのうち7,000を、江戸川から東京湾へ分けます。最後の問いの答えは、この数え方では17本です（一級水系109の本川で、工事で主な河口が2キロ以上動いた川。確かめられない川が11本あります）。

出典・素材
川の歴史　国土交通省「日本の川」 https://www.mlit.go.jp/river/toukei_chousa/kasen/jiten/nihon_kawa/0316_tonegawa/0316_tonegawa_01.html
大水の計画　国土交通省 利根川水系河川整備基本方針
{S_PREF}""",
    ),
}

LAST = fit(143.545, 42.672, 143.725, 42.785, (20, 170, 960, 960))
HOKKAIDO = look("北海道", area=(40, 200, 940, 960))
KANTO = fit(138.9, 34.95, 141.0, 36.75, (30, 60, 950, 1020))
TOKYO, CHOSHI, SEKI = (139.7649, 35.6515), (140.852, 35.745), (139.78, 36.10)
EAST_WAY = [SEKI, (139.95, 36.0), (140.05, 35.89), (140.25, 35.86), (140.45, 35.9), (140.62, 35.86), (140.75, 35.78), CHOSHI]
SOUTH_WAY = [(139.70, 36.13), (139.74, 36.0), (139.80, 35.88), (139.80, 35.76), TOKYO]
EDO_WAY = [SEKI, (139.82, 36.0), (139.89, 35.86), (139.91, 35.74), (139.93, 35.68)]
TOP = [(139.15, 36.5), (139.3, 36.33), (139.5, 36.2), (139.70, 36.13)]


def smooth(p):
    t = np.arange(len(p))
    k = np.linspace(0, len(p) - 1, 80)
    p = np.array(p, float)
    s = np.stack([np.interp(k, t, p[:, i]) for i in (0, 1)], 1)
    w = np.ones(9) / 9
    e = np.pad(s, ((4, 4), (0, 0)), "edge")
    return np.stack([np.convolve(e[:, i], w, "valid") for i in (0, 1)], 1)


def flow(a, p, u, n=4, color=ICE):
    for k in range(n):
        run(a, p, (u * 1.5 + k / n) % 1, color, 0.05, 11)


def tokachi_map(u, old=1.0, new=1.0, cam=None):
    cam = drift(LAST if cam is None else cam, u, 0.05)
    a = land(cam, {"北海道": LAND})
    for g in rivers()["十勝川"]:
        line(a, xy(cam, g), mix(LAND, WATER, new), 30, halo=False)
    for g in rivers()["浦幌十勝川"]:
        line(a, xy(cam, g), mix(LAND, ICE, old), 30, halo=False)
    return a, cam


def longest(name):
    """川の区間を、上流から下流の 1 本につなぐ。"""
    parts = [g for g in rivers()[name]]
    end = np.array(OLD_MOUTH if name == "浦幌十勝川" else NEW_MOUTH)
    out = []
    while parts:
        d = [min(np.hypot(*(g[0] - end)), np.hypot(*(g[-1] - end))) for g in parts]
        i = int(np.argmin(d))
        if d[i] > 0.012:
            break
        g = parts.pop(i)
        g = g if np.hypot(*(g[0] - end)) < np.hypot(*(g[-1] - end)) else g[::-1]
        out.append(g)
        end = g[-1]
    return np.vstack(out)[::-1]


def tokachi_river_closed(j, u):
    if j == 0:
        a, cam = tokachi_map(u, 1, 1, move(HOKKAIDO, LAST, seg(u, 0.05, 0.4)))
        if u < 0.3:
            pulse(a, xy(cam, (143.68, 42.70)), u, CORAL, 40)
            put(a, 490, 110, "北海道", 120, WHITE)
        if u > 0.42:
            flow(a, xy(cam, longest("浦幌十勝川")), u)
            put(a, 940, 330, "昔の本流", 120, ICE, seg(u, 0.42, 0.52), "r")
            x = xy(cam, (143.612, 42.7255))
            cross(a, *x, 62, CORAL, seg(u, 0.6, 0.7))
        return a
    if j == 1:
        a = blank()
        up = 50 * seg(u, 0.05, 0.6) * (1 + 0.15 * math.sin(u * 30))
        for i, x in enumerate((200, 420, 640, 860)):
            house(a, x, 850 - 14 * (i % 2), 1.55)
        waves(a, 850 - 1.5 * up, u, h=18)
        put(a, 490, 160, "洪水から守る", 150, WHITE)
        g = seg(u, 0.55, 0.75)
        if g > 0:
            box(a, 60, 1000 - 330 * g, 100, 1050, GREEN)
            box(a, 910, 1000 - 330 * g, 950, 1050, GREEN)
        put(a, 490, 400, "昔の河口の側", 110, ICE, seg(u, 0.15, 0.3))
        note(a)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.25, 0.5)
        main = np.array([(60, 620), (330, 620), (520, 760), (700, 900), (940, 960)], float)
        side = np.array([(330, 620), (560, 560), (740, 620), (940, 560)], float)
        line(a, side, mix(ICE, LAND, 0.85 * q), 80, halo=False)
        line(a, main, WATER, 80, halo=False)
        flow(a, main, u, 4)
        if q < 0.5:
            flow(a, side, u, 3, WHITE)
        else:
            w = seg(u, 0.4, 0.6)
            line(a, [(440, 590 - 95 * w), (440, 590 + 95 * w)], CORAL, 46)
        put(a, 490, 160, "1963年", 230, WHITE)
        put(a, 480, 400, "堤防", 130, CORAL, seg(u, 0.45, 0.58))
        note(a)
        return a
    if j == 3:
        a, cam = tokachi_map(u, 0.25, 1)
        p = xy(cam, longest("十勝川"))
        line(a, p, MINT, 30, seg(u, 0.05, 0.45), halo=False)
        flow(a, p, u, 5, WHITE)
        q = seg(u, 0.4, 0.55)
        put(a, 60, 850, "大津川", 130, GREY, 1 - q, "l")
        put(a, 60, 850, "十勝川", 150, MINT, q, "l")
        put(a, 940, 330, "昔の本流", 100, ICE, 1, "r")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.15, 0.5)
        line(a, [(60, 900), (940, 900)], WATER, 90, halo=False)
        line(a, [(60, 600), (940, 600)], mix(LAND, ICE, 0.25 + 0.75 * seg(u, 0.45, 0.8)), 90, halo=False)
        line(a, [(300, 900), (300, 900 - 300 * q)], MINT, 44, halo=False)
        flow(a, np.array([(60, 900), (940, 900)], float), u, 4)
        if u > 0.5:
            flow(a, np.array([(300, 880), (300, 600), (940, 600)], float), u, 4, WHITE)
        put(a, 490, 170, "1982年", 230, WHITE)
        put(a, 920, 440, "昔の本流", 110, ICE, 1, "r")
        put(a, 350, 755, "水を送る水路", 100, MINT, seg(u, 0.3, 0.45), "l")
        note(a)
        return a
    cam = drift(KANTO, u, 0.06)
    a = land(cam)
    p = xy(cam, smooth(TOP + SOUTH_WAY[1:]))
    line(a, p, ICE, 26, seg(u, 0, 0.3), halo=False)
    if u > 0.3:
        flow(a, p, u, 4, WHITE)
    put(a, 60, 110, "昔の利根川", 110, ICE, 1, "l")
    e = xy(cam, TOKYO)
    cross(a, *e, 50, CORAL, seg(u, 0.4, 0.5))
    ask(a, 760, 480, 400, WHITE, seg(u, 0.5, 0.65), u)
    note(a, "川の線は目安")
    return a


def tone_map(u, cam=None):
    cam = drift(KANTO if cam is None else cam, u, 0.05)
    return land(cam), cam


def tone_river_mouth(j, u):
    old, new = smooth(TOP + SOUTH_WAY[1:]), smooth(TOP + EAST_WAY)
    if j == 0:
        a, cam = tone_map(u)
        p = xy(cam, old)
        line(a, p, ICE, 26, seg(u, 0, 0.3), halo=False)
        flow(a, p, u, 4, WHITE)
        put(a, 60, 110, "昔の利根川", 120, ICE, 1, "l")
        x = xy(cam, TOKYO)
        pulse(a, x, u, WHITE, 44)
        arrow(a, x + [40, 60], x + [330 * seg(u, 0.35, 0.6) + 60, 60], CORAL, 20, seg(u, 0.35, 0.55))
        put(a, 560, 870, "何キロ？", 150, CORAL, seg(u, 0.45, 0.6), "l")
        note(a, "川の線は目安")
        return a
    if j == 1:
        a, cam = tone_map(u)
        line(a, xy(cam, old), LAND if u > 0.3 else ICE, 10, halo=False)
        p = xy(cam, new)
        line(a, p, WATER, 26, seg(u, 0, 0.35), halo=False)
        flow(a, p, u, 4)
        s, e = xy(cam, TOKYO), xy(cam, CHOSHI)
        line(a, [s, e], CORAL, 18, seg(u, 0.2, 0.45), DASH)
        pin(a, s, "東京湾", -70, 70, 90, WHITE)
        pin(a, e, "銚子", 0, -90, 100, WHITE, seg(u, 0.4, 0.5))
        number(a, u, 99, "km", y=900, size=230, color=CORAL, pre="約", x=600)
        note(a, "川の線は目安", 60, 60)
        return a
    if j == 2:
        a = blank()
        put(a, 490, 170, "約60年", 260, WHITE)
        years(a, u, [(1594, "1590年代", "工事の始まり"), (1654, "1654年ごろ", "銚子へ")], y=600, end=0.5, size=84, word=72, color=ICE)
        for i in range(3):  # 土を運ぶ人
            x = (u * 700 + 330 * i) % 1100 - 40
            person(a, x, 1010, 0.8)
            poly(a, [(x + 40, 950), (x + 110, 950), (x + 95, 985), (x + 55, 985)], BROWN)
        line(a, [(0, 1018), (1080, 1018)], BROWN, 18, halo=False)
        return a
    if j == 3:
        near = fit(139.45, 35.45, 140.1, 35.95, (30, 60, 950, 1020))
        a, cam = tone_map(u, move(KANTO, near, seg(u, 0, 0.35)))
        p = xy(cam, old)
        line(a, p, ICE, 34, halo=False)
        flow(a, p, u, 4, WHITE)
        x = xy(cam, TOKYO)
        pulse(a, x, u, CORAL, 60)
        put(a, 60, 120, "昔の利根川", 110, ICE, 1, "l")
        put(a, 490, 890, "いまの隅田川の口", 100, CORAL, seg(u, 0.35, 0.5))
        note(a, "川の線は目安")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.1, 0.45)
        put(a, 490, 120, "大水のとき", 120, WHITE)
        line(a, [(60, 420), (330, 420)], WATER, 170, halo=False)
        line(a, cut([(330, 454), (940, 454)], 0, q) if q > 0.02 else [(330, 454), (331, 454)], WATER, 102, halo=False)
        south = np.array([(300, 480), (330, 640), (420, 840), (560, 860), (940, 860)], float)
        line(a, south, ICE, 68, q, halo=False)
        if q > 0.9:
            flow(a, np.array([(60, 430), (940, 454)], float), u, 4)
            flow(a, south, u, 4, WHITE)
        put(a, 940, 320, "銚子へ 6割", 110, WHITE, seg(u, 0.25, 0.4), "r")
        put(a, 940, 690, "東京湾へ 4割", 130, ICE, seg(u, 0.35, 0.5), "r")
        note(a)
        return a
    a = blank()
    put(a, 60, 150, "大きな川", 90, WHITE, 1, "l")
    put(a, 940, 150, "109本", 160, ICE, 1, "r")
    for i in range(109):  # 川を 1 本ずつ、小さな波で
        x, y = 75 + 51 * (i % 17), 330 + 98 * (i // 17)
        t = np.linspace(0, 1, 9)
        b = 0.5 + 0.5 * math.sin(u * 16 + i * 1.7)
        line(a, np.stack([x + 9 * np.sin(6 * t - u * 24 + i), y + 72 * t], 1), mix(WATER, ICE, b), 13, halo=False)
    ask(a, 490, 640, 480, WHITE, seg(u, 0.3, 0.45), u)
    return a
