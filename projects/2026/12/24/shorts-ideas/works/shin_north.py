"""「なぜ、その道すじになった？」の新幹線の続き (青函、筑紫、札幌)。根拠は projects/_ideas/shin-north/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape
from why_shapes import rail, stations, top

C_JSCE64 = "土木学会誌（1964年7月）"
C_TOPCON = "トプコン"
C_JRTT = "鉄道・運輸機構の報告書"
C_NIKKEI = "日経BP「土木のチカラ2012」"
C_JSCE09 = "土木学会（2009年）"
C_NDL = "国立国会図書館「レファレンス」907号"
C_RESPONSE = "レスポンス（2017年）"
C_XTECH = "日経クロステック（2017年）"
ALONG = "線の位置は目安（函館線の形）"

WORKS = {
    "seikan": dict(
        title="青函トンネルは、なぜ津軽海峡のいちばん狭い所を通らない？",
        sub="青森県と北海道 ｜ 青函トンネル",
        head="なぜ狭い所を外した？",
        lines=[
            ("青函トンネルは、なぜ、津軽海峡のいちばん狭い所を、通らない？", "津軽海峡の狭い所|なぜ通らない？", C_MAP),
            ("狭い東側は、海が深く、トンネルが、かえって長くなるからです。", "狭い東側は深い|トンネルは長くなる", f"{C_JSCE64} ／ 模式図"),
            ("東側で通る海の底は、深さ260メートル以上。西側は、深くても140メートルです。", "東は260m以上|西は140m", f"{C_JSCE64} ／ 模式図"),
            ("鉄道は、急な坂が苦手なので、深い海へは、遠くから下り始めます。", "急な坂は苦手|遠くから下り始める", f"{C_TOPCON} ／ 模式図"),
            ("鉄道建設公団の、当時の説明では、東が41キロ、西は、およそ36キロ。", "トンネルの長さ|東41km 西約36km", C_JSCE64),
            ("あなたなら、せまくて深い海と、広くて浅い海、どちらを掘りますか？", "せまくて深い海か|広くて浅い海か", "模式図"),
        ],
        basis=["1. 青函トンネル", "1. 青函トンネル (土木学会誌「東線は陸地部のアプローチ トンネルを合わせると…トンネル総延長がいちじるしく長くなる」)",
               "1. 青函トンネル (土木学会誌「どうしても260m以上の深さの海底を通らなければならない」「最も深い所で水深140mである」)",
               "1. 青函トンネル (トプコン「鉄道は急勾配を走ることができないため…距離を長く取らなければなりません」)",
               "1. 青函トンネル (土木学会誌 表-1、西ルート 36.4 km、東ルート 41 km、20‰ の場合)", "見た人への問い"],
        note="why-routes/seikan (青函トンネルは、なぜ大間のある東側を通らなかった？) と、問いも答えもほぼ同じ。両方を出すなら間を空ける。41 km と約 36 km は 1964 年に比べた値で、できたトンネルの 53.85 km ではない。船の事故の話はしない。",
        description=f"""青函トンネルは、津軽海峡の西側、青森県の竜飛崎と北海道の吉岡の間を通ります。海峡がいちばん狭いのは東側の、大間崎と汐首岬の間です。

1964年の土木学会誌で、日本鉄道建設公団の計画部長が、2つの道すじを比べています。東側は深さ260m以上の海の底を通る必要があり、西側はいちばん深い所で140mでした。鉄道は急な坂を走れないので、海が深いほど、陸の遠くから下り始めます。陸の部分も合わせたトンネルの長さは、東が41km、西が36.4kmと説明されました。東側には断層を思わせる地形があり、火山の影響も予想されていました。

41kmと36.4kmは、坂を1000mで20mとして比べた、1964年の値です。できあがったトンネルの長さは53.85kmです。東側の海の深さは、資料によって違います。東と西の案の線と断面の図は模式図です。

出典・素材
土木学会誌49巻7号「青函トンネルについて」（1964年） http://library.jsce.or.jp/jsce/open/00034/49-07/49-7-14944.pdf
トプコン「世界で絶賛された青函トンネルの測量技術とは？」 https://www.topcon.co.jp/media/infrastructure/seikantunnel/
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "chikushi": dict(
        title="九州新幹線は、なぜ博多を出てすぐ急な坂を登る？",
        sub="福岡県と佐賀県 ｜ 九州新幹線 筑紫トンネル",
        head="なぜ急な坂を登る？",
        lines=[
            ("九州新幹線は、なぜ、博多を出てすぐ、急な坂を登る？", "博多を出てすぐ|なぜ急な坂？", f"{C_JRTT}の図から作図 ／ {C_GSI}"),
            ("トンネルを、浅い所に通して、地下水への影響を、小さくするためです。", "浅い所を通して|地下水への影響を減らす", f"{C_JRTT} ／ 模式図"),
            ("トンネルを造るとき、まわりには、水道や農業に使う、4つのダムがありました。", "まわりに4つのダム|水道や農業の水", f"{C_JSCE09} ／ ダム：{OSM} ／ {C_RAIL}"),
            ("もとの計画の坂は、最大でも、1000メートルで16メートル。これを、35メートルにしました。", "1000mで16mの坂を|35mの坂に変更", f"{C_NIKKEI} ／ 模式図"),
            ("坂を急にして、トンネルは、最大で、およそ100メートル高くなりました。", "トンネルの高さが|最大で約100m上に", f"{C_NIKKEI} ／ {C_GSI}"),
            ("あなたの町の水道の水は、どこの山から、流れてきますか？", "あなたの町の水は|どこの山から？", "模式図"),
        ],
        basis=["3. 筑紫トンネル (機構の報告書 図1-3 の縦断の図)", "3. 筑紫トンネル (機構「本線標高をできるだけ高く設定することで、影響範囲を可能な限り小さく計画した」)",
               "3. 筑紫トンネル (土木学会「福岡都市圏および佐賀県東部に生活・農業用水を供給する4か所のダム」)",
               "3. 筑紫トンネル (日経BP「最大で16‰だったトンネル内の縦断勾配を最大で35‰にして」)",
               "3. 筑紫トンネル (日経BP「トンネルの標高が最大で約100ｍ高くなるように縦断勾配を見直した」)", "見た人への問い"],
        note="line-shapes/kyushu (なぜ佐賀県に入ってまた福岡県に戻る？) と同じ場所だが、中身は坂と水だけで、県境の話はしない。水が減らなかったとは言わない (日経BPに、川の流量が減った所があると書いてある)。五ケ山ダムは資料の4つに入っていないので描かない。",
        description=f"""九州新幹線は、博多駅を出ると、筑紫トンネルに向かって、1000mで35mほどの急な坂を登ります。

トンネルが通る脊振山地のまわりには、福岡都市圏と佐賀県東部の水道や農業に使う、牛頸、山神、南畑、河内の4つのダムがありました。トンネルが深いほど、まわりの地下水に影響する範囲は広くなります。そこで、もとは最大で1000mに16mだったトンネルの坂を、最大で35mに変え、トンネルを浅い所に通しました。トンネルは最大で約100m高くなりました。線路は、ダムと、ダムに流れ込む川から離れるように、S字にも曲がっています。

影響をまったく無くせたわけではなく、工事のあとに水の量が減った川もありました。横から見た図は、高さを強調しています。線路の高さは報告書の図から読んだ目安、もとの計画の線と地下水の図は模式図です。

出典・素材
鉄道・運輸機構「九州新幹線（博多・新八代間）事業に関する事後評価報告書」 https://www.jrtt.go.jp/construction/committee/asset/jk27-06-2.pdf
日経BP「土木のチカラ2012」 https://tech.nikkeibp.co.jp/kn/article/const/column/20130726/625709
土木学会の論文（2009年） http://library.jsce.or.jp/jsce/open/00984/2009/2009-0029.pdf
ダムの水面の形　{S_OSM}
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "sapporo": dict(
        title="北海道新幹線は、なぜ平らな札幌の街でも地下を走る？",
        sub="北海道札幌市 ｜ 北海道新幹線の計画",
        head="平らなのになぜ地下？",
        lines=[
            ("北海道新幹線は、なぜ、平らな札幌の街でも、地下を走る？", "平らな札幌の街で|なぜ地下を走る？", f"{C_RAIL} ／ {C_GSI}"),
            ("北海道と札幌市が、沿線の生活への影響を、小さくするよう、求めたからです。", "沿線の生活への|影響を小さく", f"{C_NDL} ／ 模式図"),
            ("もとの計画では、手稲区から札幌駅まで、およそ8.5キロを、高架橋で走るはずでした。", "もとの計画は|約8.5kmの高架橋", f"{C_XTECH} ／ {C_RAIL}"),
            ("2017年、計画が変わり、高架橋の大半を、地下のトンネルにすることになりました。", "2017年に計画変更|高架の大半を地下へ", f"{C_RESPONSE} ／ {C_RAIL}"),
            ("計画のトンネルの長さは、およそ19キロから、26キロに、延びました。", "計画のトンネルは|約19kmから約26km", f"{C_RESPONSE} ／ {C_NDL}"),
            ("あなたの町に新幹線が来るなら、高架と地下、どちらがいいですか？", "あなたの町なら|高架か地下か", "模式図"),
        ],
        basis=["4. 札幌", "4. 札幌 (レファレンス「北海道及び札幌市から沿線地域住民の生活環境に対する影響を小さくするよう要望を受けて」)",
               "4. 札幌 (日経クロステック「約8.5kmにわたって高架橋を通り、札幌駅に着く計画だった」)", "4. 札幌 (レスポンス「高架橋の大半を地下トンネルに変更する」)",
               "4. 札幌 (レファレンス「当初延長18.75km」、レスポンス「7480m長い2万6230m」)", "見た人への問い"],
        note="影響の中身 (騒音、雪など) は資料に無いので言わない。開業の時期と工事の進み具合には触れない。線路のデータは無いので、並走する計画だった函館線の形を借りた目安の線。",
        description=f"""北海道新幹線の計画では、新小樽と札幌の間の大半を、札樽トンネルで通ります。山を抜けたあとも、平らな札幌の街の地下を走り、札幌駅の手前で地上に出ます。

もとの計画では、手稲区でトンネルを出て、約8.5kmの高架橋で札幌駅へ向かうはずでした。北海道と札幌市から、沿線に住む人の生活環境への影響を小さくするよう要望があり、2017年に、高架橋の大半がトンネルに変わりました。計画のトンネルの長さは、18.75kmから約26.2kmになりました。

地図の線は、並んで走る計画だった函館線の形を借りた目安で、新幹線の線そのものではありません。トンネルの出入口の位置も目安です。街と高架橋の絵は模式図です。

出典・素材
国立国会図書館「レファレンス」907号「JR北海道の現状と課題」（2026年） https://dl.ndl.go.jp/view/prepareDownload?itemId=info:ndljp/pid/14975752
レスポンス（2017年6月） https://response.jp/article/2017/06/30/296851.html
日経クロステック（2017年） https://xtech.nikkei.com/kn/atcl/cntnews/15/00880/
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("sn-seikan", 139.55, 40.65, 141.65, 42.25, high=1100)
relief("sn-chikushi", 130.28, 33.28, 130.64, 33.62, high=900)
relief("sn-sapporo", 141.10, 42.96, 141.50, 43.24, high=900)


# ---- 青函トンネル
TAPPI, YOSHIOKA = (140.342646, 41.261033), (140.235, 41.447)
OMA, SHIOKUBI = (140.912947, 41.546473), (140.967953, 41.710333)


def beyond(p, q, d):
    """2 点を結ぶ線を、両側へ d 倍ずつ延ばす。"""
    p, q = np.array(p, float), np.array(q, float)
    return np.stack([p - (q - p) * d, q + (q - p) * d])


def seikan_map(u, j):
    wide = fit(139.98, 41.08, 141.22, 41.86, (40, 250, 960, 1000))
    cam = drift(move(fit(140.62, 41.42, 141.20, 41.80, (40, 250, 960, 1000)), wide, seg(u, 0.25, 0.6)) if j == 0 else wide, u, 0.03)
    a = ground("sn-seikan", cam)
    m, e = xy(cam, rail("sn-seikan")), xy(cam, np.array([OMA, SHIOKUBI]))
    if j == 0:
        line(a, m, CORAL, 28)
        line(a, e, WHITE, 18, 1, DASH, False)
        pulse(a, e.mean(0), u, WHITE, 80)
        run(a, m, u, WHITE)
        put(a, *(e.mean(0) + (-95, 0)), "狭い", 104, WHITE, 1, "r")
        put(a, *(xy(cam, np.array([TAPPI, YOSHIOKA])).mean(0) + (60, 40)), "青函", 105, CORAL, seg(u, 0.55, 0.65), "l")
        top(a, "なぜ通らない？", 160)
    else:  # 両側の陸の中まで延びる
        line(a, m, HIGH, 12)
        line(a, e, WHITE, 24)
        k = seg(u, 0.2, 0.6)
        if k > 0.02:
            line(a, xy(cam, beyond(OMA, SHIOKUBI, 0.55 * k)), MINT, 26)
        line(a, e, WHITE, 24)
        if u > 0.6:
            run(a, xy(cam, beyond(OMA, SHIOKUBI, 0.55)), (u - 0.6) / 0.4, CORAL)
        put(a, *(e.mean(0) + (-60, 0)), "深い海", 105, ICE, seg(u, 0.05, 0.18), "r")
        top(a, "かえって長くなる", 145, MINT, seg(u, 0.4, 0.55))
        note(a, "東の案の線は模式図", 60, 1046)
    pin(a, e[0], "大間", 55, 40, 100, WHITE, 1, 24)
    return a


def floor_line(x0, x1, sea, deep):
    """海の底の線。両側は陸。"""
    t = np.linspace(0, 1, 90)
    k = np.clip((t - 0.12) / 0.76, 0, 1)
    return np.stack([x0 + (x1 - x0) * t, sea - 60 + (deep - sea + 60) * np.sin(np.pi * k) ** 0.6], 1)


def seikan(j, u):
    if j in (0, 1):
        return seikan_map(u, j)
    a = blank()
    if j == 2:  # 同じ縮尺の深さ。1 m = 1.5 px
        sea = 380
        for x0, x1, m, c, name, t0, word in ((20, 480, 140, CORAL, "西", 0.5, "140m"), (510, 970, 260, MINT, "東", 0.05, "260m")):
            deep = sea + 1.5 * m
            b = floor_line(x0, x1, sea, deep)
            box(a, x0, sea, x1, deep, WATER)
            poly(a, np.vstack([b, [(x1, 1080), (x0, 1080)]]), mix(BROWN, BG, 0.45))
            x = (x0 + x1) / 2
            q = seg(u, t0, t0 + 0.25)
            arrow(a, (x, sea), (x, deep), c, 18, q)
            put(a, x, 262, name, 120, WHITE)
            put(a, x, deep + 90, word, 150, c, q)
            ship(a, x - 95 + 20 * math.sin(u * 9 + x), sea - 2, 0.4)
        put(a, 740, 985, "以上", 96, MINT, seg(u, 0.25, 0.35))
        top(a, "海の深さ", 130)
        note(a, SKETCH, 60, 1046)
        return a
    if j == 3:  # 海が深くなると、同じ坂のトンネルは長くなる
        k = seg(u, 0.3, 0.7)
        deep = 500 + 190 * k
        sea = 400
        x = np.linspace(0, 1080, 160)
        g = np.clip((x - 390) / 300, 0, 1)
        b = np.stack([x, 340 + (deep - 340) * np.sin(np.pi * g) ** 0.6], 1)
        box(a, 380, sea, 700, deep, WATER)
        poly(a, np.vstack([b, [(1080, 1080), (0, 1080)]]), mix(BROWN, BG, 0.45))
        d = deep + 70 - 340
        way = np.array([(490 - d * 1.05, 340), (490, deep + 70), (590, deep + 70), (590 + d * 1.05, 340)], float)
        line(a, way, CORAL, 26)
        f = 0.04 + 0.9 * u
        coach(a, cut(way, 0, f)[-1], cut(way, 0, f + 0.01)[-1], 0.6, WHITE)
        y = 960
        arrow(a, (540, y), (way[0, 0], y), MINT, 16)
        arrow(a, (540, y), (way[-1, 0], y), MINT, 16)
        top(a, "深いほど長い", 165, MINT, seg(u, 0.45, 0.6))
        note(a, "模式図、坂は強調している", 60, 1046)
        return a
    if j == 4:
        hbars(a, u, [("東の案", 41, "41km", MINT), ("西の案", 36.4, "約36km", CORAL)], y0=340, step=310, h=120, size=100, word=90)
        top(a, "東のほうが長い", 145, MINT, seg(u, 0.55, 0.65))
        y = 960
        line(a, [(60, y), (930, y)], GREY, 10, halo=False)
        run(a, [(60, y), (930, y)], (u * 1.5) % 1, WHITE)
        note(a, "陸の部分も合わせた長さ、1964年", 60, 1046)
        return a
    on = int(u * 4) % 2  # 見た人への問い
    for i, (y0, x0, x1, deep, name) in enumerate(((470, 330, 610, 230, "せまくて深い"), (840, 130, 820, 90, "広くて浅い"))):
        x = np.linspace(0, 1080, 160)
        g = np.clip((x - x0) / (x1 - x0), 0, 1)
        b = np.stack([x, y0 - 40 + (deep + 40) * np.sin(np.pi * g) ** 0.5], 1)
        box(a, x0, y0, x1, y0 + deep, WATER)
        poly(a, np.vstack([b, [(1080, y0 + 250), (0, y0 + 250)]]), mix(BROWN, BG, 0.3 if on == i else 0.65))
        ship(a, (x0 + x1) / 2 + 30 * math.sin(u * 9), y0 + 2, 0.45)
    put(a, 60, 300, "せまくて深い", 100, MINT if on == 0 else WHITE, 1, "l")
    put(a, 60, 1000, "広くて浅い", 100, MINT if on == 1 else WHITE, 1, "l")
    ask(a, 860, 330, 230, WHITE, 1, u)
    top(a, "どちらを掘る？", 150)
    return a


# ---- 筑紫トンネル
# 線路の (博多からの km, 高さ m)。機構の報告書の図 1-3 と、土木学会の論文の図-4 から読んだ目安
TRACK = np.array([(0, 12), (1.4, 19), (6, 19), (7.9, 38), (9.3, 38), (13, 165), (19.7, 199), (23.4, 66), (24.5, 42), (26.3, 35), (28, 30)], float)
OLD = np.array([(9.3, 30), (11.6, 50), (19.7, 99), (26.4, 35)], float)  # もとの計画の模式図 (最大で 100 m 低く、坂がゆるい)


@lru_cache
def ground_line():
    g = np.array(shape("sn-chikushi-ground")["ground"])
    return g[g[:, 0] <= 28]


def side(p, x0=0.0, x1=28.0, high=1.0):
    """(km, m) を画面へ。高さは強調する。"""
    p = np.asarray(p, float)
    return np.stack([30 + (p[..., 0] - x0) / (x1 - x0) * 1000, 960 - p[..., 1] * high], -1)


def mountain_side(a, x0=0.0, x1=28.0, high=1.0):
    g = side(ground_line(), x0, x1, high)
    poly(a, np.vstack([g, [(g[-1, 0], 1080), (g[0, 0], 1080)]]), mix(GREEN, BG, 0.35))
    line(a, g, GREEN, 8, halo=False)


def chikushi_map(u):
    cam = drift(fit(130.385, 33.365, 130.525, 33.525, (40, 250, 960, 1040)), u, 0.03)
    a = ground("sn-chikushi", cam)
    m = xy(cam, rail("sn-chikushi"))
    line(a, m, CORAL, 24)
    spots = shape("sn-chikushi-dams")["rings"]
    for i, (name, dx, dy) in enumerate((("牛頸", 60, 0), ("山神", 60, 0), ("南畑", -75, 0), ("河内", 60, 20))):
        q = seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i)
        ring_ = xy(cam, np.array(spots[name]))
        c = ring_.mean(0)
        poly(a, ring_, ICE)
        if q > 0:
            ring(a, *c, 52 * q + 5 * math.sin(u * 20 + i), ICE, 12)
            put(a, c[0] + dx, c[1] + dy, name, 100, ICE, q, "l" if dx > 0 else "r")
    run(a, m, u, WHITE)
    top(a, "4つのダム", 165, ICE, seg(u, 0.3, 0.45))
    note(a, "赤い線が九州新幹線", 60, 1046)
    return a


def chikushi(j, u):
    if j == 2:
        return chikushi_map(u)
    a = blank()
    if j == 0:
        mountain_side(a)
        t = side(TRACK)
        line(a, t, HIGH, 16)
        line(a, side(TRACK[4:6]), CORAL, 30)
        f = 0.02 + 0.66 * u
        coach(a, cut(t, 0, f)[-1] - (0, 6), cut(t, 0, f + 0.01)[-1] - (0, 6), 0.7, WHITE)
        pulse(a, side(np.array([11.2, 101])), u, CORAL, 85)
        put(a, 40, 800, "博多", 105, WHITE, 1, "l")
        put(a, 300, 640, "急な坂", 125, CORAL, 1)
        top(a, "なぜ急に登る？", 160)
        note(a, "高さは強調、線路の高さは目安", 60, 1046)
        return a
    if j == 1:  # トンネルが上がると、影響する範囲が小さくなる
        poly(a, [(0, 1080), (0, 640), (170, 520), (330, 560), (560, 260), (760, 450), (900, 420), (1080, 600), (1080, 1080)], mix(GREEN, BG, 0.35))
        poly(a, [(0, 1080), (0, 760), (170, 670), (330, 690), (560, 480), (760, 600), (900, 590), (1080, 730), (1080, 1080)], WATER)
        k = seg(u, 0.2, 0.6)
        y = 900 - 200 * k
        w = 430 - 230 * k
        t = np.linspace(-1, 1, 81)  # トンネルのまわりで、地下水の面が下がる所
        up = np.interp(540 + w * t, [0, 170, 330, 560, 760, 900, 1080], [760, 670, 690, 480, 600, 590, 730])
        low = up + (y - up) * (1 - abs(t)) ** 1.6
        poly(a, np.vstack([np.stack([540 + w * t, up], 1), np.stack([540 + w * t, low], 1)[::-1]]), mix(BROWN, BG, 0.35))
        dot(a, 540, y, 78, CORAL)
        dot(a, 540, y, 56, BG, 0)
        train_y = y + 36
        box(a, 508, train_y - 60, 572, train_y - 6, WHITE)
        for i in range(8):  # トンネルへ集まる水
            s = -1 if i % 2 else 1
            f = (u * 2.5 + i / 8) % 1
            dot(a, 540 + s * (w * 0.75 * (1 - f) + 85 * f), y - (150 - 25 * k) * (1 - f), 13, ICE, 0)
        arrow(a, (830, 940), (830, 720), WHITE, 22, seg(u, 0.25, 0.6))
        put(a, 60, 895, "地下水", 115, ICE, 1, "l")
        top(a, "浅い所を通す", 165, CORAL, seg(u, 0.4, 0.55))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 3:  # 同じ縮尺の坂。高さは 8 倍に強調
        for h, y, c, t0, name in ((16, 520, GREY, 0.03, "もとの計画"), (35, 895, CORAL, 0.45, "変えた坂")):
            q = seg(u, t0, t0 + 0.3)
            x0, x1 = 60, 640
            rise = h * 580 / 1000 * 8
            poly(a, [(x0, y), (x1, y), (x1, y - rise)], mix(c, BG, 0.6))
            line(a, [(x0, y), (x1, y - rise)], c, 24, max(q, 0.03))
            p, p2 = np.array([x0 + 580 * max(q, 0.12) * 0.86, y - rise * max(q, 0.12) * 0.86]), np.array([x1, y - rise])
            coach(a, p - (0, 12), p2 - (0, 12), 0.7, WHITE)
            put(a, 690, y - rise / 2, f"{h}m", 135, WHITE if h == 16 else CORAL, seg(q, 0.5, 1), "l")
            put(a, x0, y - rise - (120 if h == 16 else 75), name, 88, WHITE, 1, "l")
        line(a, [(60, 950), (640, 950)], GREY, 8, halo=False)
        run(a, [(60, 950), (640, 950)], (u * 1.5) % 1, WHITE)
        put(a, 690, 955, "1000m", 80, WHITE, 1, "l")
        top(a, "坂を2倍以上に", 150, CORAL, seg(u, 0.6, 0.72))
        note(a, "模式図、高さは8倍に強調", 60, 1046)
        return a
    if j == 4:
        x0, x1, high = 8.0, 28.0, 1.0
        mountain_side(a, x0, x1, high)
        o, n = side(OLD, x0, x1, high), side(TRACK[3:], x0, x1, high)
        line(a, o, WHITE, 14, 1, DASH, False)
        t = np.linspace(9.3, 26.3, 90)
        k = seg(u, 0.1, 0.5)
        lo, hi = (np.interp(t, q[:, 0], q[:, 1]) for q in (OLD, TRACK))
        line(a, side(np.stack([t, lo + (hi - lo) * k], 1), x0, x1, high), CORAL, 28)
        if u > 0.5:
            run(a, side(TRACK[4:10], x0, x1, high), (u - 0.5) / 0.5, WHITE)
        top(a, "最大 約100m", 180, CORAL, seg(u, 0.3, 0.45))
        put(a, 470, 938, "もとの計画", 84, WHITE)
        arrow(a, (615, 861), (615, 765), WHITE, 13, k)
        note(a, "高さは強調、もとの計画は模式図", 60, 1046)
        return a
    box(a, 0, 230, 1080, 1080, mix(ICE, BG, 0.85))  # 見た人への問い。山の水がダムを通って町へ
    mountain(a, 260, 760, 640, 470, GREEN, True)
    mountain(a, 560, 760, 420, 300, mix(GREEN, BG, 0.3))
    box(a, 0, 760, 1080, 1080, mix(BROWN, BG, 0.5))
    poly(a, [(330, 690), (640, 690), (640, 800), (420, 800)], WATER)
    poly(a, [(640, 660), (670, 660), (720, 830), (640, 830)], HIGH)
    way = np.array([(270, 420), (300, 560), (390, 690), (640, 780), (720, 900), (980, 900)], float)
    line(a, way, WATER, 24, halo=False)
    for i in range(6):
        dot(a, *cut(way, 0, max((u * 1.2 + i / 6) % 1, 0.01))[-1], 15, ICE, 0)
    for x in (780, 930):
        house(a, x, 860, 0.9)
    ask(a, 820, 480, 300, WHITE, 1, u)
    top(a, "どこの山の水？", 160)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 札幌
MOUTH = 0.2069  # 手稲駅から測った割合。札幌駅から線に沿って 8.5 km の所 (もとの計画の出口の目安)


@lru_cache
def sapporo_lines():
    p, st = rail("sn-sapporo"), stations("sn-sapporo")
    s = cut(p, MOUTH, 1)
    d = np.hypot(*(s - np.array(st["桑園"])).T)
    i = int(np.argmin(d))
    mid = (s[i] + s[-1]) / 2
    k = i + int(np.argmin(np.hypot(*(s[i:] - mid).T)))
    return np.vstack([[(141.13, 43.105)], s[:1]]), s, k, st


def sapporo_map(u, j):
    hill, s, k, st = sapporo_lines()
    cam = drift(fit(141.195, 43.02, 141.385, 43.15, (30, 260, 960, 1000)), u, 0.03)
    a = ground("sn-sapporo", cam)
    h, m = xy(cam, hill), xy(cam, s)
    line(a, h, GREY, 20, 1, DASH, False)
    if j == 0:
        line(a, m[: k + 1], CORAL, 28, 1, DASH, False)
        line(a, m[k:], CORAL, 28)
        run(a, np.vstack([h, m[1:]]), u, WHITE)
        put(a, *xy(cam, (141.325, 43.125)), "平らな街", 125, WHITE)
        top(a, "なぜ地下を走る？", 145)
    elif j == 2:
        line(a, m, MINT, 32, 0.05 + 0.95 * seg(u, 0.05, 0.5))
        if u > 0.5:
            run(a, m, (u - 0.5) / 0.5, WHITE)
        put(a, *xy(cam, (141.325, 43.125)), "高架橋", 125, MINT, seg(u, 0.2, 0.35))
        number(a, u, 8.5, "km", 120, 190, MINT, ".1f", "約", 0.05, 0.45)
    else:
        q = seg(u, 0.15, 0.65)
        line(a, m, MINT, 26)
        if q > 0.03:
            c = cut(m[: k + 1], 0, q)
            line(a, c, BG, 32, halo=False)
            line(a, c, CORAL, 28, 1, DASH, False)
            dot(a, *c[-1], 26, WHITE)
        if u > 0.65:
            run(a, m[: k + 1], (u - 0.65) / 0.35, WHITE)
        put(a, *xy(cam, (141.325, 43.125)), "地下へ", 135, CORAL, seg(u, 0.3, 0.45))
        top(a, "2017年", 190, WHITE)
    pin(a, m[-1], "札幌駅", 0, 95, 105, WHITE, 1, 26)
    put(a, *(m[0] + (-60, 110)), "手稲区", 90, WHITE)
    note(a, ALONG, 60, 1046)
    return a


def viaduct(a, y, u, base, color=GREY):
    for x in range(60, 1080, 190):
        box(a, x - 18, y, x + 18, base, mix(color, BG, 0.3))
    box(a, 0, y, 1080, y + 34, color)
    x = -150 + 1300 * u
    coach(a, (x, y + 8), (x + 10, y + 8), 1.1, WHITE)


def underground(a, y, u):
    box(a, 0, y - 70, 1080, y + 70, BG)
    for d in (-70, 70):
        line(a, [(0, y + d), (1080, y + d)], GREY, 12, halo=False)
    x = -150 + 1300 * u
    coach(a, (x, y + 56), (x + 10, y + 56), 1.0, WHITE)


def sapporo(j, u):
    if j in (0, 2, 3):
        return sapporo_map(u, j)
    a = blank()
    if j == 1:  # 高架橋が地下へ下りる
        k = seg(u, 0.4, 0.75)
        box(a, 0, 760, 1080, 1080, mix(BROWN, BG, 0.45))
        for i, x in enumerate((90, 270, 450, 630, 810, 950)):
            house(a, x, 760, 0.8 + 0.08 * (i % 2))
        for x in (180, 540, 880):
            person(a, x, 762, 0.6)
        if k < 0.5:
            viaduct(a, 520 + 400 * k, u, 760)
        else:
            underground(a, 760 + 150 * (k - 0.5) * 2 + 20, u)
        for i, (name, x) in enumerate((("北海道", 60), ("札幌市", 545))):
            q = seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i)
            if q > 0:
                box(a, x, 290, x + 385, 420, mix(MINT, BG, 0.45))
                put(a, x + 192, 355, name, 104, WHITE, q)
        top(a, "影響を小さく", 165, MINT, seg(u, 0.25, 0.4))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 4:
        hbars(a, u, [("もと", 18.75, "約19km", GREY), ("変更後", 26.23, "約26km", CORAL)], y0=340, step=310, h=120, size=100, word=90)
        top(a, "計画のトンネル", 145)
        line(a, [(60, 960), (930, 960)], GREY, 10, halo=False)
        run(a, [(60, 960), (930, 960)], (u * 1.5) % 1, WHITE)
        return a
    on = int(u * 4) % 2  # 見た人への問い
    box(a, 0, 660, 1080, 1080, mix(BROWN, BG, 0.45))
    for i in range(6):
        building(a, 80 + 175 * i, 660, 100, 90 + 45 * (i % 3), mix(HIGH, BG, 0.3))
    viaduct(a, 480, u, 660, MINT if on == 0 else GREY)
    underground(a, 850, u)
    put(a, 60, 300, "高架", 120, MINT if on == 0 else WHITE, 1, "l")
    put(a, 60, 1000, "地下", 120, MINT if on == 1 else WHITE, 1, "l")
    top(a, "どちらがいい？", 160)
    ask(a, 850, 300, 190, WHITE, 1, u)
    note(a, SKETCH, 930, 1046, "r")
    return a
