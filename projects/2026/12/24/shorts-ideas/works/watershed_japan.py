"""雨の行き先。根拠は projects/_ideas/watershed-japan/research/findings.md。

out/data/watershed-japan.json は、trial の流域 (z10 の標高から計算) と OSM の滑走路を切り出した物。
"""

from kit import *

C_CALC = f"流域：{C_GSI}して計算"
S_CALC = f"雨の行き先　国土地理院の標高タイルから流域を計算 https://maps.gsi.go.jp/development/ichiran.html\n{S_PREF}"
NOTE = "雨の行き先は、約125m四方の標高をもとに、地形だけで計算した物です。海の境は、津軽海峡と鹿児島湾を太平洋、大阪湾を瀬戸内海として数えています。"
JS, PO = mix(ICE, BG, 0.45), mix(GREEN, BG, 0.15)  # 日本海へ行く土地、太平洋の側へ行く土地

WORKS = {
    "chitose-rain": dict(
        title="新千歳空港のすぐ北で、雨はなぜ2つの海に分かれる？",
        sub="北海道千歳市 ｜ 新千歳空港",
        head="雨が2つに分かれる",
        lines=[
            ("新千歳空港のすぐ北で、雨は、なぜ2つの海に分かれるのでしょう？", "新千歳空港の北|雨が分かれる？", SKETCH),
            ("空港の北に、日本海と太平洋へ、雨を分ける線が通るからです。", "空港の北に|雨を分ける線", f"{C_CALC} ／ 滑走路：{OSM}"),
            ("北の雨は石狩川から日本海へ、南の雨は太平洋へ流れます。", "北は日本海へ|南は太平洋へ", f"{C_CALC} ／ {C_PREF}"),
            ("雨を分ける線の高さは、海から、たったの20メートルです。", "雨を分ける線|高さは20m", C_CALC),
            ("本州でいちばん低いのは、兵庫県丹波市の、95メートルです。", "本州で一番低い|丹波市は95m", f"{C_CALC} ／ 兵庫県の案内"),
            ("では、雨が3つの海に分かれる町は、九州の何県でしょうか？", "雨が3つの海へ|九州の何県？", C_CALC),
        ],
        basis=["分水界の高さ", "分水界の高さ (千歳。線は空港の民間の滑走路の北、約2km)", "雑学: いちばん低いのは北海道 / 結果2",
               "結果2 (19.9m)", "結果2 (石生95.9m、県の案内95.45m)", "結果3 (熊本県高森町。答えは別の回)"],
        note="線は新千歳空港の民間の滑走路の北、約2kmを通り、となりの千歳基地の滑走路の北の端を横切る。「空港の中」とは言わない。",
        description=f"""北海道の新千歳空港のすぐ北を、雨の行き先を日本海と太平洋に分ける線（中央分水界）が通っています。高さは約20メートルで、この計算では、海峡の近くを除いて日本でいちばん低い所です。本州でいちばん低いのは、同じく海峡の近くを除くと、兵庫県丹波市の石生（いそう）で、約95メートルです。

{NOTE}

出典・素材
石生の高さ　兵庫県 https://www.kankyo.pref.hyogo.lg.jp/jp/environment/leg_293/leg_295/leg_778/leg_804
滑走路　{S_OSM}
{S_CALC}""",
    ),
    "biwa-rain": dict(
        title="琵琶湖の北の山の雨は、なぜ5キロ先の日本海へ行かない？",
        sub="滋賀県と福井県の境 ｜ 琵琶湖の北",
        head="海まで5キロなのに",
        lines=[
            ("琵琶湖の北の山の雨は、なぜ、5キロ先の日本海へ行かないのでしょうか？", "日本海まで5キロ|なぜ行かない？", C_PREF),
            ("山の南側に降ると、日本海に背を向けて、琵琶湖へ下るからです。", "南側に降ると|琵琶湖へ下る", C_CALC),
            ("雨は、琵琶湖から淀川を通って、大阪湾まで流れていきます。", "琵琶湖から淀川|そして大阪湾へ", f"{C_CALC} ／ {C_PREF}"),
            ("大阪湾の出口までは、まっすぐ測っても、128キロあります。", "大阪湾の出口まで|128キロ", C_CALC),
            ("京都市や奈良市に降る雨も、着くのは、同じ大阪湾です。", "京都も奈良も|着くのは大阪湾", f"{C_CALC} ／ {C_PREF}"),
            ("では、海の無い長野県の雨は、いくつの海へ流れるでしょうか？", "海の無い長野県|雨はいくつの海へ", C_CALC),
        ],
        basis=["結果4 (敦賀湾まで4.9km)", "結果4", "結果4", "結果4 (直線128.5km)", "結果5 (京都市、大津市、奈良市は大阪湾)", "結果5 (2つ。別の回)"],
        note="",
        description=f"""滋賀県長浜市と福井県敦賀市の境の山は、日本海の敦賀湾まで約4.9キロです。それでも、山の南側に降った雨は、琵琶湖と淀川を通って、直線で約128キロ先の大阪湾へ出ます。

動画の川の道すじは目安で、山の断面は模式図です。{NOTE}

出典・素材
{S_CALC}""",
    ),
    "nagano-rain": dict(
        title="海の無い長野県に降った雨は、いくつの海へ流れる？",
        sub="長野県 ｜ 雨の行き先",
        head="長野の雨はどこへ？",
        lines=[
            ("海の無い長野県に降った雨は、いくつの海へ、流れるのでしょうか？", "海の無い長野県|雨はいくつの海へ", C_PREF),
            ("答えは2つ。北の雨は日本海へ、南の雨は太平洋へ流れます。", "答えは2つ|日本海と太平洋", f"{C_CALC} ／ {C_PREF}"),
            ("長野県の雨を海まで運ぶ川は、8本もあります。", "海まで運ぶ川は|8本もある", C_CALC),
            ("長野県に住む人の73パーセントは、日本海へ流れる側にいます。", "県民の73％は|日本海の側", f"人口：2020年の国勢調査 ／ {C_CALC}"),
            ("塩尻市奈良井の雨は、直線で260キロ先の新潟の海へ出ます。", "塩尻市の雨は|260km先の新潟へ", f"{C_CALC} ／ {C_PREF}"),
            ("では、日本でいちばん低い雨の分かれ目は、どの空港の近くでしょうか？", "一番低い分かれ目|どの空港の近く？", C_CALC),
        ],
        basis=["結果5 (長野県)", "結果5 (日本海と太平洋)", "結果5 (出口の川 8本)", "結果5 / sea_totals.json (1,491,291人 / 2,048,011人 = 72.8%)", "結果4 (260.5km)", "結果2 (千歳。別の回)"],
        note="",
        description=f"""海の無い長野県の雨の行き先を、地形から計算しました。日本海へ流れるのは、面積の59％、人口の73％です。雨を海まで運ぶ川は、信濃川、姫川、関川（日本海）、天竜川、木曽川、矢作川、富士川、利根川（太平洋）の8本でした。

{NOTE}

出典・素材
人口　総務省統計局「令和2年国勢調査」 https://www.e-stat.go.jp/
{S_CALC}""",
    ),
}


@lru_cache(1)
def data():
    d = json.loads((HERE / "out/data/watershed-japan.json").read_text())
    return {k: [np.array(q) for q in v] if k != "air_line" and k != "biwa_line" else np.array(v) for k, v in d.items()}


def rain(a, u, box_=(0, 0, 970, 700), n=26, color=ICE, w=8, q=1.0):
    """降り続ける雨。"""
    x0, y0, x1, y1 = box_
    for i in range(n):
        x = x0 + (i * 0.618 % 1) * (x1 - x0)
        y = y0 + ((i * 0.377 + u * (5 + i % 3)) % 1) * (y1 - y0)
        if q > 0:
            line(a, [(x, y), (x - 7, y + 44 * q)], color, w, halo=False)


def drop(a, x, y, s=1.0, color=ICE):
    t = np.linspace(0, math.pi, 40)
    poly(a, np.vstack([[(x, y - 70 * s)], np.stack([x + 38 * s * np.cos(t), y + 38 * s * np.sin(t)], 1)]), color)


def strips(a, cam):
    for i, p in enumerate(data()["runway"]):
        if 141.685 < p[0][0] < 141.70 or 141.66 < p[0][0] < 141.675:
            line(a, xy(cam, p), WHITE if p[0][0] > 141.685 else GREY, 26)


AIR = fit(141.625, 42.745, 141.765, 42.845, (0, 20, 980, 1040))


def chitose_rain(j, u):
    d = data()
    if j == 0:  # 滑走路から飛び立つ飛行機と雨
        a = blank()
        box(a, 0, 760, 1080, 1080, GREEN)
        poly(a, [(400, 760), (580, 760), (900, 1080), (80, 1080)], GREY)
        for i in range(6):
            f = ((i + u * 2.5) % 6) / 6
            y = 765 + 315 * f * f
            box(a, 490 - 4 - 12 * f, y, 490 + 4 + 12 * f, y + 8 + 34 * f, WHITE)
        rain(a, u, (0, 0, 970, 740), 34)
        plane(a, 200 + 420 * u, 640 - 90 * u, 2.3, 12)
        put(a, 490, 150, "新千歳空港", 160, WHITE)
        ask(a, 800, 400, 320, WHITE, seg(u, 0.15, 0.3), u)
        note(a)
        return a
    if j == 1:
        cam = drift(AIR, u, 0.05)
        a = blank()
        a[:] = rgb(LAND)
        q = seg(u, 0.05, 0.3)
        rings_on(a, cam, d["air_j"], JS, q)
        rings_on(a, cam, d["air_p"], PO, q)
        line(a, cut(xy(cam, d["air_line"]), 0, max(0.01, seg(u, 0.05, 0.5))), CORAL, 16)
        strips(a, cam)
        x, y = xy(cam, (141.6945, 42.7588))
        put(a, x, y + 75, "新千歳空港", 120, WHITE)
        put(a, 60, 120, "日本海へ", 130, WHITE, seg(u, 0.35, 0.5), "l")
        put(a, 930, 470, "太平洋へ", 130, WHITE, seg(u, 0.5, 0.65), "r")
        arrow(a, (740, 190), (740, 60), WHITE, 16, seg(u, 0.6, 0.8))
        arrow(a, (880, 560), (880, 700), WHITE, 16, seg(u, 0.7, 0.9))
        return a
    if j == 2:
        cam = drift(fit(141.0, 42.5, 142.0, 43.36, (0, 40, 980, 1040)), u, 0.05)
        a = land(cam)
        rings_on(a, cam, d["air_j"], JS)
        rings_on(a, cam, d["air_p"], PO)
        line(a, xy(cam, d["air_line"]), CORAL, 10)
        north = xy(cam, np.array([(141.68, 42.84), (141.62, 42.95), (141.56, 43.08), (141.46, 43.14), (141.40, 43.2), (141.33, 43.27)]))
        south = xy(cam, np.array([(141.70, 42.78), (141.71, 42.7), (141.72, 42.62), (141.74, 42.54)]))
        for p, t in ((north, 0.05), (south, 0.4)):
            q = seg(u, t, t + 0.3)
            if q > 0:
                line(a, cut(p, 0, max(q, 0.02)), WHITE, 18)
                run(a, p, q if q < 1 else (u * 2.5) % 1, WHITE)
        put(a, *xy(cam, (141.17, 43.29)), "日本海", 120, WHITE)
        put(a, *xy(cam, (141.45, 42.50)), "太平洋", 120, WHITE)
        put(a, *(xy(cam, (141.66, 43.12)) + [40, 0]), "石狩川", 92, WHITE, seg(u, 0.2, 0.3), "l")
        pin(a, xy(cam, (141.6925, 42.775)), "新千歳空港", 40, 10, 84, WHITE)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0, 0.4)
        waves(a, 880, u)
        x = np.linspace(200, 1080, 120)
        top = 880 - 200 * q * np.exp(-(((x - 640) / 330) ** 2))
        poly(a, np.vstack([np.stack([x, top], 1), [(1080, 1080), (200, 1080)]]), GREEN)
        building(a, 330, 868, 130, 200, GREY)
        rain(a, u, (430, 390, 860, 640), 12)
        line(a, [(640, 880 - 200 * q), (640, 880)], CORAL, 14)
        number(a, u, 20, "m", 220, 330, CORAL, end=0.4)
        put(a, 330, 610, "7階のビル", 72, WHITE, seg(u, 0.5, 0.62))
        note(a, "高さを強調した模式図", 930, 1022, "r")
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "雨の分かれ目の高さ", 84, WHITE)
        vbars(a, u, [("千歳市", 20, "20m", CORAL), ("丹波市", 95, "95m", MINT)], base=850, top=330, size=170, word=104, width=280, end=0.5)
        rain(a, u, (60, 180, 420, 560), 9)
        note(a, "海峡の近くは除く", 60, 1030)
        return a
    a = blank()
    quiz(a, u, ["熊本県", "大分県", "宮崎県"], 400, 235, 130, 560, "雨が3つの海へ")
    rain(a, u, (640, 30, 930, 300), 8)
    return a


BIWA = fit(135.80, 35.2, 136.42, 35.88, (0, 10, 975, 1040))
PEAK = (136.136, 35.671)
PATH = np.array([PEAK, (136.13, 35.56), (136.12, 35.42), (136.06, 35.27), (135.93, 35.08), (135.905, 34.98), (135.86, 34.91),
                 (135.80, 34.89), (135.70, 34.885), (135.60, 34.80), (135.50, 34.73), (135.39, 34.68)])  # fmt: skip


def biwa_rain(j, u):
    if j == 0:
        cam = drift(BIWA, u, 0.05)
        a = land(cam)
        put(a, *xy(cam, (136.0, 35.3)), "琵琶湖", 130, WHITE)
        put(a, *(xy(cam, (135.93, 35.82)) + [0, 0]), "日本海", 120, ICE)
        p = xy(cam, PEAK)
        poly(a, [p + [-62, 45], p + [62, 45], p + [0, -62]], GREEN)
        rain(a, u, (p[0] - 80, p[1] - 190, p[0] + 100, p[1] - 60), 8)
        arrow(a, p + [-75, 0], xy(cam, (136.05, 35.735)), CORAL, 13, seg(u, 0.15, 0.35))
        put(a, 950, p[1] + 20, "5キロ", 130, CORAL, seg(u, 0.3, 0.42), "r")
        ask(a, 850, 640, 330, WHITE, seg(u, 0.4, 0.55), u)
        return a
    if j == 1:
        a = blank()
        waves(a, 900, u)
        poly(a, [(230, 1080), (230, 900), (400, 330), (440, 330), (740, 830), (1080, 830), (1080, 1080)], GREEN)
        poly(a, [(715, 830), (1080, 830), (1080, 930), (790, 930)], WATER)
        rain(a, u, (300, 30, 640, 270), 14)
        put(a, 25, 780, "日本海", 88, ICE, 1, "l")
        put(a, 950, 740, "琵琶湖", 110, ICE, 1, "r")
        for k in range(3):  # 南の斜面を下る雨粒
            f = (u * 2.2 + k / 3) % 1
            drop(a, 450 + 290 * f, 345 + 483 * f - 45, 0.75, WHITE)
        put(a, 930, 330, "南側の雨", 108, WHITE, seg(u, 0.2, 0.35), "r")
        cross(a, 250, 560, 60, CORAL, seg(u, 0.45, 0.6))
        note(a, SKETCH, 60, 1022)
        return a
    if j == 2:
        cam = drift(fit(135.2, 34.45, 136.45, 35.78, (0, 30, 975, 1040)), u, 0.04)
        a = land(cam)
        p, q = xy(cam, PATH), seg(u, 0.03, 0.6)
        line(a, cut(p, 0, max(q, 0.02)), WHITE, 16)
        run(a, p, q if q < 1 else (u * 3) % 1, WHITE, 0.12)
        drop(a, p[0][0], p[0][1] - 15, 0.9, CORAL)
        put(a, p[2][0] + 90, p[2][1] + 40, "琵琶湖", 100, WHITE, 1, "l")
        put(a, *(xy(cam, (135.72, 34.80)) + [30, 20]), "淀川", 100, WHITE, seg(u, 0.4, 0.5), "l")
        put(a, 30, xy(cam, (135.3, 34.57))[1], "大阪湾", 124, CORAL, seg(u, 0.55, 0.68), "l")
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "山から海まで", 92, WHITE)
        hbars(a, u, [("日本海まで", 5, "5km", GREY), ("大阪湾まで", 128, "128km", CORAL)], 330, 330, h=130, size=130, word=72, end=0.55)
        drop(a, 90 + 830 * ((u * 1.6) % 1), 910, 0.7, WHITE)
        line(a, [(60, 985), (930, 985)], WATER, 18, halo=False)
        return a
    if j == 4:
        cam = drift(fit(135.15, 34.4, 136.1, 35.35, (0, 30, 975, 1040)), u, 0.05)
        a = land(cam)
        city(a, cam, "京都府", "京都市", MINT, seg(u, 0, 0.15))
        city(a, cam, "奈良県", "奈良市", MINT, seg(u, 0.15, 0.3))
        water(a, cam)
        o = xy(cam, (135.36, 34.62))
        k, n = xy(cam, (135.72, 35.08)), xy(cam, (135.87, 34.67))
        arrow(a, k + [-30, 70], o + [25, -25], WHITE, 18, seg(u, 0.25, 0.5))
        arrow(a, n + [-60, 10], o + [55, 15], WHITE, 18, seg(u, 0.4, 0.65))
        put(a, *k, "京都市", 108, WHITE)
        put(a, *n, "奈良市", 108, WHITE)
        put(a, 25, o[1] + 105, "大阪湾", 130, CORAL, seg(u, 0.5, 0.65), "l")
        rain(a, u, (k[0] - 100, k[1] - 260, k[0] + 200, k[1] - 80), 9)
        return a
    a = blank()
    put(a, 490, 120, "長野県の雨の行き先", 96, WHITE)
    rain(a, u, (60, 190, 920, 430), 20)
    waves(a, 760, u)
    for i, s in enumerate(("1つ", "2つ", "3つ")):
        on = int(u * 9) % 3 == i
        drop(a, 185 + 305 * i, 610 + 14 * math.sin(u * 14 + i), 2.7, MINT if on else HIGH)
        put(a, 185 + 305 * i, 620 + 14 * math.sin(u * 14 + i), s, 100, WHITE)
    ask(a, 490, 890, 250, WHITE, 1, u)
    return a


NAGANO = look("長野県", area=(120, 40, 860, 1030))
RIVERS = [("信濃川", 0), ("姫川", 0), ("関川", 0), ("天竜川", 1), ("木曽川", 1), ("矢作川", 1), ("富士川", 1), ("利根川", 1)]


@lru_cache(1)
def nagano_mask():
    """長野県の内側で、日本海へ流れる所だけの絵を作るための元の輪。"""
    return data()["nagano_j"], shapes("prefs-fine")["長野県"]


def split_nagano(a, cam, q=1.0):
    """長野県だけを、行き先の海で 2 色に塗る。"""
    j, n = nagano_mask()
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(xy(cam, g)).astype(np.int32) for g in n], 255, cv2.LINE_AA)
    t = np.full_like(a, rgb(PO))
    rings_on(t, cam, j, JS)
    k = (m[..., None] / 255.0) * q
    a[:] = (a * (1 - k) + t * k).astype(np.uint8)


def nagano_rain(j, u):
    if j in (0, 1):
        cam = drift(NAGANO, u, 0.05)
        a = land(cam, {"長野県": HIGH if j else MINT})
        if j == 0:
            put(a, 490, 400, "長野県", 170, WHITE)
            rain(a, u, (170, 20, 830, 1000), 30)
            ask(a, 490, 720, 340, WHITE, seg(u, 0.15, 0.3), u)
            return a
        split_nagano(a, cam, seg(u, 0.05, 0.3))
        put(a, 490, 120, "日本海へ", 150, WHITE, seg(u, 0.3, 0.42))
        put(a, 490, 900, "太平洋へ", 150, WHITE, seg(u, 0.5, 0.62))
        arrow(a, (480, 370), (480, 215), WHITE, 22, seg(u, 0.35, 0.6))
        arrow(a, (420, 660), (420, 810), WHITE, 22, seg(u, 0.55, 0.8))
        return a
    if j == 2:
        a = blank()
        put(a, 60, 130, "川は", 110, WHITE, 1, "l")
        put(a, 490, 130, "8本", 200, MINT, seg(u, 0.2, 0.35))
        for i, (n, k) in enumerate(RIVERS):
            q = seg(u, 0.05 * i, 0.05 * i + 0.12)
            x, y = 40 + 460 * (i % 2), 320 + 172 * (i // 2)
            t = np.linspace(0, max(q, 0.02), 60)
            line(a, np.stack([x + 420 * t, y + 80 + 10 * np.sin(t * 12 - u * 30)], 1), ICE if k == 0 else GREEN, 22, halo=False)
            put(a, x + 210, y, n, 104, WHITE, q)
        put(a, 60, 1015, "青は日本海へ", 56, ICE, 1, "l")
        put(a, 930, 1015, "緑は太平洋へ", 56, GREEN, 1, "r")
        return a
    if j == 3:
        a = blank()
        cells(a, u, 100, 73, ICE, GREEN, 10, 40, 330, 700, 0.02, 0.45)
        number(a, u, 73, "％", 170, 250, ICE, x=255, end=0.45)
        put(a, 940, 150, "日本海の側", 80, ICE, 1, "r")
        put(a, 940, 250, "に住む人", 84, WHITE, 1, "r")
        person(a, 855, 760 + 8 * math.sin(u * 20), 2.2, ICE)
        put(a, 855, 850, "日本海", 64, ICE)
        return a
    if j == 4:
        cam = drift(fit(136.9, 35.35, 139.7, 38.15, (0, 30, 975, 1040)), u, 0.05)
        a = land(cam, {"長野県": HIGH})
        p0, p1 = xy(cam, (137.831, 35.821)), xy(cam, (139.0656, 37.9458))
        q = seg(u, 0.05, 0.5)
        line(a, [p0, p0 + (p1 - p0) * max(q, 0.02)], ICE, 18)
        drop(a, *(p0 + (p1 - p0) * q + [0, 5]), 1.0, WHITE)
        put(a, p0[0] + 60, p0[1] + 30, "塩尻市奈良井", 88, WHITE, 1, "l")
        put(a, p1[0] - 60, p1[1] - 20, "新潟の海", 108, WHITE, seg(u, 0.4, 0.55), "r")
        put(a, 30, 480, "260km", 190, ICE, seg(u, 0.45, 0.6), "l")
        return a
    a = blank()
    line(a, [(0, 960), (980, 960)], GREY, 14, halo=False)
    for i in range(9):
        line(a, [((i * 130 - u * 600) % 1170 - 100, 1010), ((i * 130 - u * 600) % 1170 - 40, 1010)], WHITE, 12, halo=False)
    plane(a, 240 + 480 * u, 850 - 60 * u, 2.0, 8)
    for i, s in enumerate(("羽田", "福岡", "新千歳")):
        on = int(u * 9) % 3 == i
        box(a, 60, 60 + 210 * i, 560, 240 + 210 * i, mix(MINT, BG, 0.35) if on else LAND)
        put(a, 310, 150 + 210 * i, s, 130, WHITE)
    ask(a, 760, 350, 400, WHITE, 1, u)
    return a
