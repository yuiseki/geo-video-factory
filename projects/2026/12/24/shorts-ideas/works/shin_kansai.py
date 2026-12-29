"""浜松、山崎、敦賀の「なぜ、その道すじ？」の新幹線 3 本。根拠は projects/_ideas/shin-kansai/README.md。線と川は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape
from route_curves import along, smooth
from why_shapes import rail, stations, top

C_SENRO = "土木学会誌（1964年10月）"
C_TOYO = "東洋経済オンライン（2016年）"
C_HANKYU = "阪急電鉄「阪急沿線おしらべ係」（2021年）"
C_NIKKEI = "日本経済新聞（2015年5月）"
C_NACSJ = "日本自然保護協会（2015年）"
C_WATER = f"{C_RAIL} ／ 水面：{OSM} ／ {C_GSI}"
C_W2 = "国土数値情報 ／ © OpenStreetMap ／ 地理院タイル"  # 資料の名前と並べるときの短い形
S_SENRO = "土木学会誌 49巻10号「線路選定」（1964年10月） http://library.jsce.or.jp/jsce/open/00034/49-10/49-10-14999.pdf"

WORKS = {
    "hamamatsu": dict(
        title="東海道新幹線は、なぜ浜松駅の前後でS字に曲がる？",
        sub="静岡県浜松市 ｜ 東海道新幹線",
        head="なぜS字に曲がる？",
        lines=[
            ("東海道新幹線は、なぜ、浜松駅の前後で、S字に曲がる？", "浜松駅の前後で|なぜS字に曲がる？", C_WATER),
            ("まっすぐな線路よりも、もとからある浜松駅に寄せることを、選んだからです。", "まっすぐよりも|浜松駅に寄せた", f"{C_SENRO} ／ {C_W2}"),
            ("国鉄の記録によると、線路の形だけなら、駅は、市街地の南の端が良い案でした。", "線路の形だけなら|市街地の南の端", f"{C_SENRO} ／ 模式図"),
            ("でも、それでは、在来線との乗り換えが、不便になります。", "南の端の駅では|乗り換えが不便", f"{C_SENRO} ／ 模式図"),
            ("そこで、まっすぐな形をあきらめて、浜松駅の海側に、並べました。", "まっすぐをあきらめ|浜松駅の海側へ", f"{C_SENRO} ／ 模式図"),
            ("天竜川から浜名湖までの、約20キロに、カーブは、大小あわせて14もあります。", "約20kmの間に|カーブは大小14", f"{C_TOYO} ／ {C_W2}"),
            ("あなたの町の新幹線の駅は、在来線の駅と、つながっていますか？", "新幹線と在来線|駅は同じ？ 別々？", "模式図"),
        ],
        basis=["1. 浜松", "1. 浜松 (土木学会誌「旅客サービスなどを重視して線形を犠牲にして現在駅の海側に併設した」)", "1. 浜松 (土木学会誌「線形を重視すれば市街地の南端に新設するのが良い」)",
               "1. 浜松 (土木学会誌「それでは現在線との連絡その他に不便があり」)", "1. 浜松 (土木学会誌「線形を犠牲にして現在駅の海側に併設した」)",
               "1. 浜松 (東洋経済「約20kmの区間には、大小14のカーブが連続しており」)", "見た人への問い"],
        note="誰が駅に寄せるよう押したか (市の要求、地元の陳情) は、資料で重みが違うので台詞では言わない。南の端の案の位置は資料に無く、模式図でだけ見せる。地図の点線は、曲がる前と後の線路を結んだ直線で、案の線ではない。",
        description=f"""東海道新幹線は、静岡県の浜松駅の前後で、S字に曲がります。

国鉄の担当者が開業の年に書いた記録によると、線路の形を重く見れば、駅は市街地の南の端に新しく造るのが良い案でした。しかし、それでは在来線との連絡などが不便です。そこで、乗る人の便利さなどを重く見て、線路の形を犠牲にして、もとからある浜松駅の海側に並べて造りました。駅を通すことは、浜松市も求めていました。天竜川から浜名湖までの約20kmには、大小14のカーブがあります。

地図の線路は、国土数値情報の線から描いた概算です。地図の点線は、曲がる前と後の線路をまっすぐ結んだ線で、当時の案の線ではありません。街と駅の図は模式図です。

出典・素材
{S_SENRO}
東洋経済オンライン（2016年） https://toyokeizai.net/articles/-/119697?page=2
{S_RAIL}
川と湖の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "yamazaki": dict(
        title="東海道新幹線は、なぜ山崎で阪急電車とぴったり並ぶ？",
        sub="京都府と大阪府の境 ｜ 東海道新幹線",
        head="なぜぴったり並ぶ？",
        lines=[
            ("東海道新幹線は、なぜ、山崎で、阪急電車とぴったり並ぶ？", "山崎で阪急電車と|なぜぴったり並ぶ？", C_WATER),
            ("天王山と淀川にはさまれた、狭い土地を通るしかなかったからです。", "天王山と淀川の間|狭い土地を通る", f"{C_SENRO} ／ {C_W2}"),
            ("そこには、東海道線や阪急、国道が、先に集まっていました。", "東海道線、阪急、国道|先に集まっていた", f"{C_SENRO} ／ {C_HANKYU}"),
            ("しかも地盤が悪く、新幹線だけ高架だと、阪急の線路が沈むおそれもありました。", "新幹線だけ高架だと|阪急が沈むおそれ", f"{C_HANKYU} ／ 模式図"),
            ("そこで、阪急も新幹線も高架にして、約3.8キロ、ならべて、造りました。", "どちらも高架にして|約3.8km並べた", f"{C_HANKYU} ／ {C_W2}"),
            ("工事の間、阪急電車は、約8か月、新幹線の線路を走りました。", "阪急電車が約8か月|新幹線の線路を走る", f"{C_HANKYU} ／ 模式図"),
            ("あなたの町に、違う会社の線路が並ぶ場所は、ありますか？", "違う会社の線路が|並ぶ場所はある？", "模式図"),
        ],
        basis=["2. 山崎", "2. 山崎 (土木学会誌「山崎の狭隘部は淀川と天王山に挟まれ」「阪急京都線と併行せざるを得ない」)", "2. 山崎 (土木学会誌「各種交通機関が集中しており」、阪急「すでに走っている東海道線、高速道路、国道の位置」)",
               "2. 山崎 (阪急「新幹線が高架化すると阪急線側の路盤が沈下する危険が考えられました」)", "2. 山崎 (阪急「どちらも高架化し、両線を並べて敷設」「約3.8キロメートル」)",
               "2. 山崎 (阪急「新幹線のレールの上を走った約8か月の間」)", "見た人への問い"],
        note="約 3.8 km は阪急の記事の値で、線から測ると、間が 40 m より狭い所が約 4 km。地図では、重なって見えないので、阪急の線を少し山側へずらしている。国道の線は描いていない。借りた時期は記事で食い違うので、年は言わない。",
        description=f"""東海道新幹線は、京都府と大阪府の境の山崎のあたりで、阪急京都線とぴったり並んで走ります。

国鉄の担当者の記録によると、山崎は天王山と淀川にはさまれた狭い所で、交通機関が集まっていたため、阪急京都線と並べるしかありませんでした。阪急電鉄によると、まわりは地盤が良くなく、新幹線を高架にすると、阪急の線路の土台が沈むおそれがありました。そこで、阪急も新幹線も高架にして、約3.8km並べて造りました。工事の間の約8か月、阪急電車は、先にできた新幹線の線路を走りました。レールの幅は、どちらも1435mmです。

地図の線路は、国土数値情報の線から描いた概算です。2本の線は近すぎて重なるので、阪急の線を少し山側へずらして描きました。高架の図は模式図です。

出典・素材
{S_SENRO}
阪急電鉄「阪急沿線おしらべ係」第21回（2021年） https://cdn.hankyu-app.com/content/article/2021/article_02.html
{S_RAIL}
川の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "nakaikemi": dict(
        title="北陸新幹線は、なぜ敦賀の手前で道すじを変えた？",
        sub="福井県敦賀市 ｜ 北陸新幹線",
        head="なぜ道すじを変えた？",
        lines=[
            ("北陸新幹線は、なぜ、敦賀の手前で、道すじを変えた？", "敦賀の手前で|なぜ道すじを変えた？", C_MAP),
            ("はじめに国が認めた線が、湿地を、横切っていたからです。", "国が認めた線が|湿地を横切っていた", f"{C_NIKKEI} ／ 模式図"),
            ("それは、敦賀市の、ナカイケミ、湿地。ラムサール条約に登録された、湿地です。", "敦賀の中池見湿地|ラムサール条約に登録", f"{C_NIKKEI} ／ {C_W2}"),
            ("はじめの線は、集落を分断しないことを、重く見て、決めた線でした。", "はじめの線は|集落の分断を避けた", f"{C_NIKKEI} ／ 模式図"),
            ("2015年、線を、約100メートル、湿地の外側へ動かすことが、認められました。", "2015年に変更|約100m外側へ", f"{C_NIKKEI} ／ 模式図"),
            ("トンネルも、金沢側で、十数メートル高くして、地下水への影響を減らしました。", "トンネルも高くして|地下水への影響を減らす", f"{C_NIKKEI} ／ 模式図"),
            ("あなたの町に、自然を守るために曲げた道は、ありますか？", "自然を守るために|曲げた道はある？", "模式図"),
        ],
        basis=["3. 中池見湿地", "3. 中池見湿地 (日経「「深山トンネル」が湿地を横切っていた」)", "3. 中池見湿地 (日経「ラムサール条約に登録されている中池見湿地（福井県敦賀市）」)",
               "3. 中池見湿地 (日経「従来のルートは集落の分断回避を重視」)", "3. 中池見湿地 (日経「約100メートル湿地の外側を通るようにした」、2015 年 5 月 8 日の発表)",
               "3. 中池見湿地 (日経「金沢側で認可ルートよりも十数メートル高くし、地下水に及ぼす影響を低減した」)", "見た人への問い"],
        note="「湿地を完全によけた」「影響が無くなった」とは言わない。はじめの線の位置は資料に無いので、地図には描かず、模式図でだけ見せる。地図の湿地は OpenStreetMap の面で、条約の登録範囲と同じかは確かめていない目安。",
        description=f"""北陸新幹線は、福井県の敦賀駅の手前で、計画の途中に道すじを変えました。

2012年に国の認可を受けた線は、集落の分断を避けることを重く見ていて、トンネルが中池見湿地を横切っていました。中池見湿地は、ラムサール条約に登録された湿地です。2015年、線を約100m湿地の外側へ動かす変更が認可されました。トンネルの高さも、金沢側で十数m高くして、地下水への影響を減らしました。日本自然保護協会は、影響のより小さい道すじになったと評価する一方、湿地のまわりの自然への影響は少なからず出るとして、長い間の見守りを求めました。

地図の線路は、国土数値情報の線から描いた、変更した後の線です。湿地の範囲は目安です。はじめの線、集落、トンネルの図は模式図で、実際の位置や大きさを表していません。

出典・素材
日本経済新聞（2015年5月9日） https://www.nikkei.com/article/DGXLZO86555320Y5A500C1LB0000/
日本自然保護協会（2015年5月8日） https://nacsj.or.jp/statement/50818
{S_RAIL}
湿地の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
}

relief("sk-hama", 137.50, 34.60, 137.95, 34.90, high=300)
relief("sk-yama", 135.55, 34.80, 135.78, 35.00, high=500)
relief("sk-naka", 136.03, 35.62, 136.16, 35.70, high=600)


def surface(a, cam, name, color=WATER, edge=None):
    """川、湖、湿地の面。中州は 1 枚の塗りから抜く。"""
    g = shape(name)
    p = [np.round(xy(cam, q) * 16).astype(np.int32) for q in g["rings"] + g["holes"]]
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, p, 255, cv2.LINE_AA, 4)
    q = m[:, :, None] / 255
    a[:] = np.round(a * (1 - q) + np.array(rgb(color)) * q).astype(np.uint8)
    if edge:
        cv2.polylines(a, p, True, rgb(edge), 5, cv2.LINE_AA, 4)


# ---- 浜松駅
def hamamatsu_map(u, j):
    wide = j == 5
    cam = drift(fit(137.605, 34.66, 137.835, 34.75, (50, 240, 930, 1010)) if wide else fit(137.672, 34.67, 137.80, 34.74, (40, 260, 940, 1000)), u, 0.04)
    a = ground("sk-hama", cam)
    surface(a, cam, "sk-hamamatsu-water")
    geo = rail("sk-hamamatsu")
    p, s = xy(cam, geo), xy(cam, stations("sk-hamamatsu")["浜松"])
    p = p[(p[:, 0] > -60) & (p[:, 0] < 1140)][::-1]
    if j == 1:
        w, e = (xy(cam, geo[np.argmin(abs(geo[:, 0] - x))]) for x in (137.62, 137.84))
        line(a, [w, e], WHITE, 14, 1, DASH, False)
        note(a, "点線は前後を結ぶ直線", 60, 1046)
    line(a, p, CORAL, 28, 1 if j == 0 else 0.05 + 0.95 * seg(u, 0.02, 0.55))
    if j == 0 or u > 0.55:
        run(a, p, u if j == 0 else (u - 0.55) / 0.45, WHITE)
    pulse(a, s, u, WHITE, 58)
    pin(a, s, "浜松駅", 0, -125, 120, WHITE, 1, 24)
    if wide:
        put(a, 30, 330, "浜名湖", 100, ICE, 1, "l")
        put(a, 940, 330, "天竜川", 100, ICE, 1, "r")
        top(a, "カーブが14", 190, CORAL, seg(u, 0.4, 0.55))
    else:
        top(a, *(("なぜS字に？", 180) if j == 0 else ("駅に寄せた", 180, CORAL, seg(u, 0.3, 0.45))))
    return a


FLAT = np.stack([np.linspace(-20, 1100, 160), np.full(160, 800.0)], 1)  # 南の端をまっすぐ抜ける案 (模式図)
HUMP = np.stack([FLAT[:, 0], 800 - 300 * np.exp(-(((FLAT[:, 0] - 490) / 210) ** 4))], 1)


def hamamatsu_sketch(u, j):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    box(a, 0, 930, 1080, 1080, WATER)
    waves(a, 930, u)
    box(a, 130, 300, 850, 730, mix(GREY, BG, 0.6))  # 市街地
    for i in range(8):
        building(a, 185 + 87 * i, 405, 60, 70 + 25 * (i * 5 % 4), HIGH)
    line(a, [(0, 440), (1080, 440)], MINT, 20, halo=False)
    box(a, 400, 415, 580, 465, WHITE)
    new = (490, 800)
    if j < 4:
        line(a, FLAT, WHITE, 26, 0.05 + 0.95 * seg(u, 0.02, 0.45) if j == 2 else 1, DASH, False)
        pin(a, new, "", 0, 0, 84, WHITE, seg(u, 0.2, 0.35) if j == 2 else 1, 34)
        put(a, 490, 885, "南の端の駅", 88, WHITE, seg(u, 0.25, 0.4) if j == 2 else 1)
    if j == 2:
        if u > 0.45:
            coach(a, *along(FLAT, (u - 0.45) / 0.55), 0.8, CORAL)
        put(a, 490, 580, "市街地", 100, GREY)
        top(a, "南の端がまっすぐ", 145)
    elif j == 3:
        f = seg(u, 0.05, 0.95)
        arrow(a, (490, 760), (490, 490), CORAL, 22, seg(u, 0.05, 0.4))
        for k in range(3):
            person(a, 320 + 20 * k - 60 * (k % 2), 770 - 200 * ((f + k / 3) % 1), 0.75, ICE)
        put(a, 600, 520, "在来線の駅", 66, WHITE, 1, "l")
        top(a, "乗り換えが不便", 160, CORAL, seg(u, 0.3, 0.45))
    else:
        k = seg(u, 0.05, 0.55)
        way = FLAT * (1 - k) + HUMP * k
        line(a, FLAT, GREY, 14, 1, DASH, False)
        line(a, way, CORAL, 30)
        if u > 0.55:
            coach(a, *along(way, (u - 0.55) / 0.45), 0.8, WHITE)
        put(a, 490, 895, "浜松駅の海側", 100, WHITE, seg(u, 0.35, 0.5))
        top(a, "駅へ曲げた", 180, CORAL, seg(u, 0.3, 0.45))
    note(a, "模式図。実際の位置ではない", 60, 1046)
    return a


def hamamatsu(j, u):
    if j in (0, 1, 5):
        return hamamatsu_map(u, j)
    if j < 5:
        return hamamatsu_sketch(u, j)
    a = blank()  # 見た人への問い。駅が同じか、別々か
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    f = (u * 1.4) % 1
    for y, gap, word in ((480, 80, "同じ駅"), (790, 170, "別々の駅")):
        for d, c in ((0, CORAL), (gap, MINT)):
            line(a, [(0, y + d), (1080, y + d)], c, 14, halo=False)
            coach(a, (-90 + 1260 * f, y + d - 10), (0 + 1260 * f, y + d - 10), 0.62, c)
        box(a, 600, y + 14, 800, y + (gap - 14 if gap < 100 else 50), WHITE)
        if gap > 100:
            box(a, 600, y + gap - 50, 800, y + gap - 14, WHITE)
        put(a, 60, y - 135, word, 110, WHITE, 1, "l")
    top(a, "駅はどちら？", 175)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 山崎
def yamazaki_map(u, j):
    cam = drift(fit(135.638, 34.856, 135.712, 34.918, (40, 240, 940, 1010)), u, 0.04)
    a = ground("sk-yama", cam)
    surface(a, cam, "sk-yamazaki-water")
    n, o = xy(cam, rail("sk-yamazaki")), xy(cam, rail("sk-yamazaki-old"))
    h = xy(cam, rail("sk-yamazaki-hankyu"))
    h = h + (-20, -17)  # 重なって見えないので、山側へずらす
    see = lambda p: p[(p[:, 0] > -40) & (p[:, 0] < 1120) & (p[:, 1] > -40) & (p[:, 1] < 1120)]  # noqa: E731
    n, o, h = see(n), see(o), see(h)
    if j == 0:
        line(a, h, MINT, 22)
        line(a, n, CORAL, 22)
        run(a, n[::-1], u, WHITE)
        run(a, h, 1 - u, WHITE, 0.001)
        put(a, 940, 330, "新幹線", 110, CORAL, 1, "r")
        put(a, 40, 900, "阪急", 110, MINT, 1, "l")
        top(a, "なぜ並ぶ？", 185)
    elif j == 1:
        line(a, n, CORAL, 22)
        put(a, 250, 400, "天王山", 130, WHITE)
        put(a, 800, 940, "淀川", 130, ICE)
        k = seg(u, 0.2, 0.5) * (0.9 + 0.1 * math.sin(u * 22))
        c = np.array(xy(cam, (135.672, 34.8825)))
        arrow(a, c + (-215, -190), c + (-215, -190) + np.array((155, 137)) * k, WHITE, 22)
        arrow(a, c + (225, 200), c + (225, 200) + np.array((-155, -137)) * k, ICE, 22)
        top(a, "土地が狭い", 180, CORAL, seg(u, 0.35, 0.5))
    elif j == 2:
        line(a, o, WHITE, 20, 0.03 + 0.97 * seg(u, 0.02, 0.35))
        if u > 0.3:
            line(a, h, MINT, 20, seg(u, 0.28, 0.65))
        run(a, o, (u * 1.4) % 1, CORAL)
        put(a, 60, 470, "東海道線", 110, WHITE, seg(u, 0.1, 0.22), "l")
        put(a, 940, 780, "阪急", 110, MINT, seg(u, 0.35, 0.47), "r")
        put(a, 940, 920, "国道も", 110, ICE, seg(u, 0.55, 0.67), "r")
        top(a, "先に集まっていた", 145)
    else:
        st = stations("sk-yamazaki-hankyu")
        i, k = (int(np.argmin(np.hypot(*(n - xy(cam, st[q])).T))) for q in ("大山崎", "上牧"))
        line(a, n, HIGH, 14)
        line(a, h, HIGH, 10)
        i, k = sorted((i, k))
        both = n[i : k + 1]
        line(a, both, CORAL, 24, max(0.03, seg(u, 0.5, 0.72)))
        line(a, both + (-20, -17), MINT, 18, max(0.03, seg(u, 0.5, 0.72)), halo=False)
        if u > 0.72:
            run(a, both, (u - 0.72) / 0.28, WHITE)
        pin(a, xy(cam, st["大山崎"]), "大山崎", 55, 60, 100, WHITE, 1, 22)
        pin(a, xy(cam, st["上牧"]), "上牧", 55, 45, 100, WHITE, 1, 22)
        top(a, "約3.8km", 200, CORAL)
    if j != 1:
        note(a, "阪急の線は少しずらしている", 60, 1046)
    return a


def bank(a, x, h, w, color, train_):
    """盛り土 (断面) の上の電車を、正面から見た形。h は高さ。"""
    y = 830 - h
    if h > 2:
        poly(a, [(x - w - 0.35 * h, 830), (x + w + 0.35 * h, 830), (x + w, y), (x - w, y)], BROWN)
    box(a, x - 95, y - 16, x + 95, y, GREY)
    box(a, x - 78, y - 190, x + 78, y - 26, color)
    box(a, x - 58, y - 165, x + 58, y - 100, BG)
    for d in (-48, 48):
        dot(a, x + d, y - 60, 13, WHITE, 0)
    put(a, x, y - 250, train_, 92, color)


def yamazaki_bank(u, j):
    a = blank()
    box(a, 0, 830, 1080, 1080, mix(BROWN, BG, 0.45))
    for i in range(24):  # 軟らかい地盤の印
        dot(a, 40 + 45 * i, 905 + 45 * (i % 3) + 4 * math.sin(u * 14 + i), 9, WATER, 0)
    if j == 3:
        h, sink = 170 * seg(u, 0.05, 0.4), 60 * seg(u, 0.5, 0.95)
        poly(a, [(110, 829), (510, 829), (430, 829 + sink), (190, 829 + sink)], BG)
        bank(a, 710, h, 130, CORAL, "新幹線")
        bank(a, 310, -sink, 130, MINT, "阪急")
        arrow(a, (90, 600), (90, 800), WHITE, 22, seg(u, 0.5, 0.7))
        top(a, "阪急が沈む？", 170, CORAL, seg(u, 0.45, 0.6))
    else:
        h = 170 * seg(u, 0.02, 0.3)
        bank(a, 310, h, 150, MINT, "阪急")
        bank(a, 640, h, 150, CORAL, "新幹線")
        top(a, "どちらも高架に", 160)
    note(a, SKETCH, 60, 1046)
    return a


def yamazaki(j, u):
    if j < 3:
        return yamazaki_map(u, j)
    if j == 3:
        return yamazaki_bank(u, j)
    if j == 4:
        return yamazaki_bank(u / 0.45 * 0.9, j) if u < 0.45 else yamazaki_map(u, j)
    a = blank()
    if j == 5:
        box(a, 0, 880, 1080, 1080, mix(GREEN, BG, 0.35))
        for x in range(70, 1080, 190):
            box(a, x - 20, 560, x + 20, 880, GREY)
        box(a, 0, 530, 1080, 572, HIGH)
        x = -160 + 1330 * ((u * 1.15 + 0.35) % 1)
        for k in (0, 1):
            coach(a, (x - 225 * k, 534), (x - 225 * k + 10, 534), 1.25, MINT)
        put(a, 490, 330, "新幹線の線路", 110, CORAL)
        line(a, [(0, 862), (1080, 862)], MINT, 10, 1, DASH, False)
        for i, x0 in enumerate((200, 420, 830)):  # 阪急の線路を直す人
            person(a, x0, 862 - 5 * abs(math.sin(u * 20 + i)), 1.0, WHITE)
        put(a, 490, 930, "阪急の線路は工事中", 84, WHITE)
        top(a, "約8か月", 200, MINT, seg(u, 0.35, 0.5))
        note(a, SKETCH, 60, 1046)
        return a
    box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.75))  # 見た人への問い。並んで走る 2 本の電車
    for i, (y, c, f) in enumerate(((560, CORAL, 1.5), (700, MINT, 1.1))):
        line(a, [(0, y), (1080, y)], HIGH, 14, halo=False)
        x = -200 + 1480 * ((u * f + 0.35) % 1)
        for k in (0, 1):
            coach(a, (x - 205 * k, y - 6), (x - 205 * k + 10, y - 6), 1.15, c)
    ask(a, 490, 880, 250, WHITE, 1, u)
    top(a, "並ぶ線路はある？", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 中池見湿地
def nakaikemi_map(u, j):
    cam = drift(fit(136.066, 35.640, 136.112, 35.676, (40, 240, 940, 1010)), u, 0.05)
    a = ground("sk-naka", cam)
    p, s = xy(cam, rail("sk-nakaikemi")), xy(cam, stations("sk-nakaikemi")["敦賀"])
    p = p[p[:, 1] > -60]
    m = xy(cam, (136.0885, 35.6600))
    if j == 2:
        surface(a, cam, "sk-nakaikemi-wetland", mix(ICE, WATER, 0.5), WHITE)
        line(a, p, CORAL, 24)
        run(a, p, u, WHITE)
        pulse(a, m, u, WHITE, 130)
        put(a, 40, 415, "中池見湿地", 125, ICE, seg(u, 0.1, 0.22), "l")
        top(a, "条約の湿地", 180, ICE, seg(u, 0.4, 0.52))
        note(a, "湿地の範囲は目安", 60, 275)
    else:
        line(a, p, CORAL, 28)
        run(a, p, u, WHITE)
        ask(a, *(m + (-150, -40)), 260, WHITE, 1, u)
        top(a, "なぜ変えた？", 180)
    pin(a, s, "敦賀駅", 60, 40, 115, WHITE, 1, 26)
    return a


POND = np.array([(150, 520), (260, 400), (430, 390), (540, 480), (530, 640), (560, 760), (430, 850), (270, 820), (140, 700)], float)
OLD = smooth([(560, 230), (455, 480), (455, 760), (560, 1080)])  # はじめの線 (模式図)
NEW = smooth([(560, 230), (655, 480), (655, 760), (560, 1080)])
HOMES = ((800, 420), (930, 520), (790, 640), (920, 760), (800, 880))


def nakaikemi_plan(u, j):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    poly(a, smooth(np.vstack([POND, POND[:1]])), mix(ICE, WATER, 0.5))
    for i, (x, y) in enumerate(((230, 560), (330, 470), (260, 700), (380, 780), (330, 630))):  # 湿地の草
        for d in (-14, 0, 14):
            line(a, [(x, y), (x + d + 5 * math.sin(u * 14 + i), y - 44)], GREEN, 7, halo=False)
    put(a, 60, 330, "湿地", 120, ICE, 1, "l")
    if j != 1:
        for x, y in HOMES:
            house(a, x, y, 0.72)
        put(a, 940, 960, "集落", 100, WHITE, 1, "r")
    if j == 4:
        k = seg(u, 0.1, 0.5)
        line(a, OLD, GREY, 16, 1, DASH, False)
        line(a, OLD * (1 - k) + NEW * k, CORAL, 32)
        arrow(a, (470, 620), (625, 620), WHITE, 22, seg(u, 0.4, 0.6))
        if u > 0.5:
            run(a, NEW, (u - 0.5) / 0.5, WHITE)
        top(a, "約100m 外側へ", 160, CORAL, seg(u, 0.3, 0.45))
    else:
        line(a, OLD, CORAL, 30, 0.05 + 0.95 * seg(u, 0.02, 0.45))
        if u > 0.45:
            run(a, OLD, (u - 0.45) / 0.55, WHITE)
        if j == 1:
            pulse(a, (455, 620), u, WHITE, 90)
            put(a, 580, 620, "はじめの線", 76, CORAL, seg(u, 0.2, 0.32), "l")
            top(a, "湿地を横切る", 165, CORAL, seg(u, 0.35, 0.5))
        else:
            for i, (x, y) in enumerate(HOMES):
                if u > 0.4 + 0.06 * i:
                    ring(a, x, y - 45, 70 + 5 * math.sin(u * 22), MINT, 8)
            top(a, "集落を分けない線", 145, MINT, seg(u, 0.3, 0.45))
    note(a, "模式図。実際の位置ではない", 60, 1046)
    return a


def nakaikemi_tunnel(u):
    a = blank()
    poly(a, [(0, 1080), (0, 560), (230, 400), (480, 270), (760, 420), (1080, 560), (1080, 1080)], mix(GREEN, BG, 0.3))
    box(a, 0, 800, 1080, 1080, WATER)
    waves(a, 800, u)
    y = 870 - 190 * seg(u, 0.15, 0.55)
    ring(a, 490, 870, 105, GREY, 10)
    dot(a, 490, y, 112, HIGH, 0)
    dot(a, 490, y, 92, BG, 0)
    box(a, 435, y - 45, 545, y + 50, CORAL)
    box(a, 452, y - 30, 528, y + 5, BG)
    arrow(a, (720, 900), (720, 660), WHITE, 24, seg(u, 0.2, 0.55))
    put(a, 30, 915, "地下水", 105, ICE, 1, "l")
    put(a, 30, 535, "トンネル", 84, WHITE, 1, "l")
    top(a, "十数m 高く", 180, CORAL, seg(u, 0.35, 0.5))
    note(a, "模式図。縮尺は実際と違う", 60, 1046)
    return a


def nakaikemi(j, u):
    if j in (0, 2):
        return nakaikemi_map(u, j)
    if j in (1, 3, 4):
        return nakaikemi_plan(u, j)
    if j == 5:
        return nakaikemi_tunnel(u)
    a = blank()  # 見た人への問い。大きな木をよけて曲がる道
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    t = np.linspace(0, 1, 90)
    road = np.stack([-20 + 1120 * t, 640 + 270 * np.exp(-(((t - 0.46) / 0.2) ** 4))], 1)
    line(a, road, HIGH, 70, halo=False)
    line(a, road, GREY, 7, 1, DASH, False)
    tree(a, 490, 790, 2.7)
    f = (u * 1.3) % 1
    car(a, *(cut(road, 0, max(f, 0.02))[-1] + (0, 12)), 0.95)
    top(a, "曲げた道はある？", 150)
    note(a, SKETCH, 60, 1046)
    return a
