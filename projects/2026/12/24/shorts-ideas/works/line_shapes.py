"""道すじの形。根拠は projects/_ideas/line-shapes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *

C_RAIL = "線路：国土数値情報（鉄道）"
C_MAP = f"{C_RAIL} ／ {C_GSI}"
C_DIET = "帝国議会会議録（1926年2月19日、衆議院）"
C_WARD = f"{C_RAIL} ／ 国勢調査の境界"
C_JCCA = "建設コンサルタンツ協会「丸ノ内線」講演録"
C_YAMA = "小野田滋「山手線環状運転100年」"
C_NORI = "乗りものニュース"
S_RAIL = "線路の形　国土数値情報（鉄道、国土交通省）を加工、CC BY 4.0 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html"

WORKS = {
    "ofunato": dict(
        title="岩手県の大船渡線は、なぜまっすぐの3.2倍も遠回りする？",
        sub="岩手県 ｜ 大船渡線",
        head="なぜ3.2倍も？",
        lines=[
            ("岩手県の大船渡線には、なぜ、3.2倍も遠回りする所がある？", "岩手県の大船渡線|なぜ3.2倍遠回り？", C_MAP),
            ("答えは、北にある、いくつもの町や村を、回ったからです。", "答えは北の町や村|順に回ったから", f"{C_DIET} ／ {C_GSI}"),
            ("千厩まで、まっすぐなら8キロ。線路は、26キロあります。", "まっすぐなら約8km|線路は約26km", f"{C_RAIL}から計測"),
            ("もとの計画は、まっすぐ。でも、客と荷物の多い道すじを選びました。", "元の計画はまっすぐ|客と荷物の多い道へ", f"{C_DIET} ／ {C_GSI}"),
            ("鉄道省も国会で、四角の三辺を回る形だと、説明しました。", "1926年の国会の記録|「四角ノ三邊」", C_DIET),
            ("では、東京で、3.9倍も遠回りする地下鉄は、何線でしょう？", "3.9倍遠回りする|東京の地下鉄は？", C_WARD),
        ],
        basis=["1. 大船渡線 (trial/01_paths.py で 3.21 倍)", "1. 大船渡線 (八田嘉明の答弁「他ノ幾多ノ町村ニ關係ノアル地點ヲ迂囘シタ方ガ、利益デアル」)", "1. 大船渡線 (直線 8.1 km、線路 26.1 km)",
               "1. 大船渡線 (答弁「眞直グニ四角ノ一邊ヲ通過シテ行ク」「旅客貨物ノ數計ガ多イ」)", "1. 大船渡線 (答弁「丁度四角ノ三邊ヲ廻ッテ」)", "5. 丸ノ内線 (同じ日の丸ノ内線が答える)"],
        note="丸ノ内線の回より先に出す。政治家が曲げた、とは言わない。",
        description=f"""岩手県の大船渡線は、陸中門崎駅から北の摺沢駅へ回り、千厩駅へ南下します。まっすぐ結ぶと約8.1kmの2つの駅の間に、線路は約26.1kmあります。3.2倍は、この2つの駅の間の値です。

1926年の国会で、鉄道省の八田嘉明は、もとは千厩をまっすぐ通る予定の線だったこと、距離は遠くなり工事の費用も高くなるが、旅客と貨物が多いので、ほかの町や村を回るほうが利益になると判断したことを説明しました。このとき、線の形を「四角ノ三邊ヲ廻ッテ」と表しています。選んだときの完全な書類は、焼けて残っていないとも話しています。

元の計画の線は、2つの駅をまっすぐ結んだ模式図です。

出典・素材
第51回帝国議会 衆議院 予算委員第七分科 第6号（1926年2月19日） https://teikokugikai-i.ndl.go.jp/txt/005113618X00619260219/45
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "marunouchi": dict(
        title="丸ノ内線は、なぜ池袋から新宿まで3.9倍も遠回りする？",
        sub="東京都 ｜ 地下鉄丸ノ内線",
        head="なぜ3.9倍も？",
        lines=[
            ("池袋から新宿まで、丸ノ内線は、なぜ3.9倍も遠回りする？", "丸ノ内線は池袋〜新宿|なぜ3.9倍遠回り？", C_WARD),
            ("答えは、2つの駅から、それぞれ都心へ、人を運ぶ線だからです。", "答えは2つの駅から|都心へ人を運ぶから", f"{C_JCCA} ／ {C_RAIL}"),
            ("まっすぐ結ぶと、4.3キロ。線路は、16.7キロあります。", "まっすぐなら4.3km|線路は16.7km", f"{C_RAIL}から計測"),
            ("戦後の山手線は、池袋の近くで、定員の3倍の混雑でした。", "1940年代の山手線|混雑は定員の3倍", f"{C_JCCA} ／ 模式図"),
            ("1925年の計画では、終点は、池袋でなく大塚でした。", "1925年の計画では|終点は大塚だった", f"{C_JCCA} ／ {C_RAIL}"),
            ("では、山手線が、丸くなく、縦に長いのは、なぜでしょうか？", "では、山手線は|なぜ縦に長い？", C_WARD),
        ],
        basis=["5. 丸ノ内線 (trial/01_paths.py で 3.89 倍)", "5. 丸ノ内線 (講演録 図4「郊外私鉄・国鉄のターミナル駅から都心方向への輸送力増強が課題」)", "5. 丸ノ内線 (直線 4.3 km、線路 16.7 km)",
               "5. 丸ノ内線 (講演録 1.(4)「山手線池袋駅〜大塚駅間の混雑率は300%」)", "5. 丸ノ内線 (講演録 1.(1) 1925 年の内務省告示第 56 号)", "6. 山手線 (次の日の山手線が答える)"],
        note="大船渡線の回の後に出す。最後の問いは山手線の回が答える。",
        description=f"""東京の地下鉄丸ノ内線は、池袋駅と新宿駅の間で、東京駅や銀座駅を通るUの字の形をしています。まっすぐ結ぶと約4.3km、線路の形から測ると約16.7kmです。東京地下鉄の公表では、この区間は16.9kmです。

郊外の電車が集まる池袋駅と新宿駅から、それぞれ都心へ向かう人を運ぶことが、この線の役目でした。1940年代、池袋駅から都心へ向かう鉄道は山手線だけで、池袋駅と大塚駅の間の混雑率は300%に達していました。もとになった1925年の計画は、新宿から都心を通り、大塚で終わる線でした。1946年の計画で、池袋を通る形に変わりました。

1925年の計画の線は、いまの丸ノ内線の形を使った模式図です。混雑の図も模式図です。

出典・素材
野焼計史ほか「戦後の苦難の中で建設され、東京都心の大発展を導いた地下鉄丸ノ内線」建設コンサルタンツ協会 https://www.jcca.or.jp/infra70n/files/PJNO_02.pdf
{S_RAIL}
{S_PREF}""",
    ),
    "kyushu": dict(
        title="九州新幹線は、福岡県を出て佐賀県に入り、なぜまた福岡県に戻る？",
        sub="福岡県と佐賀県 ｜ 九州新幹線",
        head="なぜ佐賀県へ？",
        lines=[
            ("九州新幹線は、なぜ、佐賀県に入って、また福岡県に戻る？", "九州新幹線は|なぜ佐賀県に入る？", C_WARD),
            ("答えは、佐賀県のほうが、福岡県の側へ、出っ張っているからです。", "答えは県の形|佐賀県が出っ張る", C_PREF),
            ("博多と久留米を、まっすぐ結んでも、12キロほどは佐賀県です。", "まっすぐ結んでも|約12kmは佐賀県", f"{C_WARD}から計測"),
            ("福岡県の中だけを通ると、まっすぐより、4キロほど長くなります。", "福岡県だけを通ると|約4km長くなる", f"{C_WARD}から計測"),
            ("しかも、佐賀県へ入る境目は、長さ12キロの、トンネルの中です。", "佐賀県への入口は|トンネルの中", "九州地方計画協会「九計」 ／ 模式図"),
            ("では、東北新幹線は、新青森まで、けんざかいを何回越える？", "東北新幹線は県境を|何回越える？", C_WARD),
        ],
        basis=["2. 九州新幹線 (線路 32.1 km のうち佐賀県 11.6 km)", "2. 九州新幹線 (鳥栖市のあたりの出っ張り)", "2. 九州新幹線 (直線 30.9 km のうち佐賀県 12.2 km)",
               "2. 九州新幹線 (福岡県の中だけの最短 35.0 km、直線 30.9 km)", "2. 九州新幹線 (筑紫トンネル 12,115 m、那珂川から鳥栖)", "shinkansen-detours/tohoku-borders が答える"],
        note="佐賀県を通る理由を、国鉄や国が書いた文書は見ていない。西九州新幹線の話はしない。最後の問いは tohoku-borders が答える。",
        description=f"""九州新幹線は、福岡県の博多駅を出て、佐賀県の新鳥栖駅に停まり、福岡県の久留米駅へ進みます。博多駅と久留米駅の間の線路は約32kmで、そのうち約12kmが佐賀県です。

2つの駅をまっすぐ結んだ約31kmの線も、約12kmは佐賀県を通ります。福岡県の中だけを通る線は、いちばん短くても約35kmです。この長さは、山や街や川を考えない、地図の上の計算です。県の形から読んだ理由で、線路を決めた時の文書は確かめていません。

佐賀県へ入る境目は、那珂川市と鳥栖市を結ぶ筑紫トンネル（約12.1km）の中にあります。トンネルの図は模式図です。

出典・素材
筑紫トンネル　九州地方計画協会「九州新幹線（博多・新八代間）の工事概況」 https://k-keikaku.or.jp/
{S_RAIL}
{S_PREF}""",
    ),
    "yamanote": dict(
        title="山手線は、なぜ丸くなく、縦に長い？",
        sub="東京都 ｜ 山手線",
        head="なぜ縦に長い？",
        lines=[
            ("東京の山手線は、なぜ、丸くなく、縦に長いのでしょうか？", "東京の山手線は|なぜ縦に長い？", C_WARD),
            ("南と北の鉄道を結ぶ、縦の線として、始まったからのようです。", "南と北の鉄道を|結ぶ線が始まり", f"{C_YAMA} ／ {C_RAIL}"),
            ("南北に14キロ、東西に7キロ。2倍近い、縦長です。", "南北は約14km|東西は約7km", f"{C_RAIL}から計測"),
            ("東側は、もう街の中。そこで、西の丘に、線路を通しました。", "東側はもう街の中|西の丘に線路を", "朝日新聞（2025年11月1日） ／ 模式図"),
            ("東側もつながって、輪になったのは、1925年です。", "東側もつながり|1925年に輪になる", f"{C_YAMA} ／ {C_RAIL}"),
            ("では、明治のはじめ、町の外だった山手線の駅は、いくつでしょう？", "明治のはじめに|町の外は何駅？", C_WARD),
        ],
        basis=["6. 山手線 (南北 13.7 km、東西 7.3 km)", "6. 山手線 (小野田滋「東海道と東北方面を短絡する目的で敷設された路線」)", "6. 山手線 (1.89 倍)",
               "6. 山手線 (朝日新聞「東側はすでに市街地で、土地の買収が難しく」「西側の丘陵地帯に」)", "6. 山手線 (小野田滋 1925 年 11 月 1 日、東京と上野の間が開業)", "yamanote-stations-in-fields/yamanote-outside が答える"],
        note="丸ノ内線の回の最後の問いに答える。縦長の理由として直接書いた資料は無いので「ようです」を外さない。最後の問いは yamanote-outside が答える。",
        description=f"""山手線は1周34.5kmで、南北に約13.7km、東西に約7.3kmの、縦に長い形をしています。

始まりは1885年の日本鉄道品川線です。南の東海道の鉄道と、上野から北へ向かう鉄道を、品川と赤羽の間で結びました。東側はすでに街になっていて土地を買うのが難しく、線路は西の丘陵を通りました。1903年に池袋と田端の間、1925年11月1日に東京と上野の間がつながり、輪になりました。はじめから輪を目指して造った線ではありません。

縦に長くなった理由をそのまま書いた資料は見つかっていません。南北の鉄道を結ぶ線が始まりだったから、というのは、これらの資料から読んだ考えです。昔の線路の図は、いまの線路の形を使った模式図です。

出典・素材
小野田滋「山手線環状運転100年」東京都立図書館の講演資料 https://www.library.metro.tokyo.lg.jp/guide/event/uploads/yamanotesen_kanzyounten_100nen.pdf
朝日新聞「山手線、丸くなって100年」（2025年11月1日） https://www.asahi.com/articles/ASTBK0QL3TBKUTIL02XM.html
{S_RAIL}
{S_PREF}""",
    ),
    "hakodate": dict(
        title="北海道の函館本線は、なぜ「8の字」になっている？",
        sub="北海道 ｜ 函館本線",
        head="なぜ8の字？",
        lines=[
            ("北海道の函館本線は、なぜ、8の字になっているのでしょうか？", "北海道の函館本線|なぜ8の字？", C_MAP),
            ("急な坂をさけるため、あとから線路を、2回足したからです。", "急な坂をさけて|線路を2回足した", f"七飯町歴史館 ／ {C_NORI}"),
            ("1945年、北に、海ぞいの線路ができました。", "1945年 北の輪|海ぞいの線路", f"JR北海道 ／ {C_NORI}"),
            ("1966年、南にも、坂のゆるい線路ができました。", "1966年 南の輪|坂のゆるい線路", f"七飯町歴史館 ／ {C_NORI}"),
            ("海ぞいの線路は35キロ。元の線路より、13キロも長いのです。", "海ぞいは約35km|元の線は約22km", f"{C_RAIL}から計測"),
            ("では、日本でいちばん長いまっすぐな線路は、何キロ続くでしょう？", "まっすぐな線路|最長は何キロ？", "模式図"),
        ],
        basis=["3. 函館本線", "3. 函館本線 (七飯町歴史館「勾配がきつい難所」、乗りものニュース「西回りは急勾配だったため」)", "3. 函館本線 (JR 北海道の営業エリア、大沼と森の間は昭和 20 年 6 月 1 日)",
               "3. 函館本線 (七飯町歴史館「昭和41年に」「藤城線が開通し」)", "3. 函館本線 (海ぞい 35.0 km、元の線 22.2 km)", "longest-straight-rails/muroran が答える"],
        note="勾配の数字は公的な資料で確かめていないので言わない。南の輪は、線路を 2 本に増やす工事でもあった。最後の問いは muroran が答える。",
        description=f"""北海道の函館本線は、七飯駅から大沼駅を通って森駅までの間に、線路が2本ずつあり、地図では8の字に見えます。元の線路は、大沼公園駅を通る西側の線です。

北の輪は、1945年6月1日に開業した、海ぞいの砂原駅を通る線路でできました。南の輪は、1966年に開業した藤城線と呼ばれる線路でできました。どちらも、元の線路の急な坂をさける道すじです。藤城線は、線路を2本に増やすための工事でもありました。

大沼駅と森駅の間は、海ぞいの線路が約35.0km、元の線路が約22.2kmです。動画の砂原駅は、正しくは渡島砂原駅です。

出典・素材
開業の日　JR北海道「営業エリア」 https://jrhokkaido.co.jp/corporate/company/com_02.html
南の坂と藤城線　七飯町歴史館「ピチャリ」第145号 http://www2.town.nanae.hokkaido.jp/rekisikan/pichari/backnumber/R2/dayori145.pdf
2つの輪の理由　乗りものニュース https://trafficnews.jp/post/124880
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
}

relief("ofunato-wide", 141.12, 38.83, 141.48, 39.09, high=900)
relief("hakodate-eight", 140.38, 41.78, 141.02, 42.24, high=1100)
OFUNATO = fit(141.222, 38.912, 141.362, 39.001, (90, 350, 900, 850))
TOKYO = fit(139.688, 35.668, 139.782, 35.738, (90, 200, 900, 960))
WARDS = "千代田区 中央区 港区 新宿区 文京区 台東区 墨田区 江東区 品川区 目黒区 渋谷区 中野区 豊島区 北区 荒川区 板橋区 練馬区 杉並区 世田谷区 大田区".split()


@lru_cache(None)
def data(name):
    got = json.loads((HERE / f"out/data/line-shapes-{name}.json").read_text())
    return np.array(got["path"]), got.get("stations")


def unrolled(p, q, x, y, length):
    """線を、長さを変えずに、q が 1 へ進むほど横一線に伸ばす。p は画面の座標、length は伸びきった長さ。"""
    n = 400
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    p = np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1) * length / s[-1]
    d = np.diff(p, axis=0)
    turn = np.unwrap(np.arctan2(d[:, 1], d[:, 0])) * (1 - q)
    step = np.hypot(d[:, 0], d[:, 1]) * (1 - q) + length / (n - 1) * q
    out = np.vstack([[(0, 0)], np.cumsum(np.stack([np.cos(turn), np.sin(turn)], 1) * step[:, None], 0)])
    lo, hi = out.min(0), out.max(0)
    return out - [(lo[0] + hi[0]) / 2 - x, (lo[1] + hi[1]) / 2 - y]


def lengths(name, u, line_km, straight_km, texts):
    """線路をほどいて、まっすぐな距離と同じ縮尺で並べる。"""
    a = blank()
    p = data(name)[0]
    m = xy(OFUNATO if name == "ofunato" else TOKYO, p)
    q = seg(u, 0.12, 0.55)
    w = 860
    put(a, 60, 110, "まっすぐ", 84, MINT, 1, "l")
    put(a, 930, 110, texts[0], 130, MINT, 1, "r")
    line(a, [(60, 230), (60 + w * straight_km / line_km, 230)], MINT, 34)
    put(a, 60, 400, "線路", 84, CORAL, 1, "l")
    put(a, 930, 400, texts[1], 150, CORAL, seg(u, 0.35, 0.5), "r")
    k = unrolled(m, q, 490, 740, w)
    line(a, k, CORAL, 26)
    dot(a, *k[0], 24, WHITE)
    dot(a, *k[-1], 24, WHITE)
    if u > 0.55:
        run(a, k, (u - 0.55) / 0.45, WHITE)
    note(a, "2本の線は同じ縮尺")
    return a


def ofunato(j, u):
    p, st = data("ofunato")
    if j == 2:
        return lengths("ofunato", u, 26.1, 8.1, ("約8km", "約26km"))
    if j == 5:
        return tokyo_question(u)
    cam = drift(OFUNATO, u, 0.04)
    m = xy(cam, p)
    if j == 4:
        a = ground("ofunato-wide", cam)
        a = np.round(a * 0.45 + blank() * 0.55).astype(np.uint8)
        line(a, m, CORAL, 16)
        s = np.array([m[0], (m[0][0], 420), (m[-1][0], 420), m[-1]])
        line(a, [s[0], s[3]], GREY, 10, 1, DASH, False)
        line(a, s, WHITE, 26, seg(u, 0.08, 0.55))
        for i, t in enumerate((0.2, 0.36, 0.5)):
            c = (s[i] + s[i + 1]) / 2
            put(a, c[0] + (85, 0, -85)[i], c[1] + (0, 90, 0)[i], str(i + 1), 130, WHITE, seg(u, t, t + 0.1))
        put(a, 490, 170, "四角の三辺", 170, WHITE, seg(u, 0.35, 0.5))
        if u > 0.55:
            run(a, s, (u - 0.55) / 0.45, CORAL)
        return a
    a = ground("ofunato-wide", cam)
    if j in (0, 3):
        line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
    if j == 0:
        line(a, m, CORAL, 22, seg(u, 0.0, 0.6) * 0.75 + 0.25)
        put(a, 490, 150, "3.2倍？", 230, CORAL)
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
    elif j == 1:
        line(a, m, CORAL, 22)
        put(a, 490, 150, "町や村を回る", 150, WHITE, seg(u, 0.15, 0.3))
        for i, (n, dx, dy) in enumerate((("陸中松川", 0, 0), ("猊鼻渓", 0, 0), ("柴宿", 0, 0), ("摺沢", 30, -70))):
            q = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
            if q > 0:
                c = xy(cam, st[n])
                pin(a, c, n if dy else "", dx, dy, 120, WHITE, q, 24)
                pulse(a, c, u + 0.1 * i, WHITE, 44)
        if u > 0.55:
            run(a, m, (u - 0.55) / 0.45, WHITE)
    else:
        mid = (m[0] + m[-1]) / 2
        put(a, mid[0], mid[1] - 80, "元の計画", 84, MINT)
        line(a, m, CORAL, 24, seg(u, 0.3, 0.75))
        put(a, 490, 150, "客と荷物が多い", 130, CORAL, seg(u, 0.45, 0.6))
        run(a, [m[0], m[-1]], u / 0.3 if u < 0.3 else 1, WHITE)
        if u > 0.75:
            run(a, m, (u - 0.75) / 0.25, WHITE)
    pin(a, m[0], "陸中門崎", 0, 90, 90, WHITE, 1, 26)
    pin(a, m[-1], "千厩", 0, 95, 120, WHITE, 1, 26)
    if j == 3:
        note(a, "元の計画の線は模式図", 60, 1022)
    return a


def city_map(cam, ring_color=GREY, w=12):
    a = blank()
    for n in WARDS:
        rings_on(a, cam, town("東京都", n), LAND, 1, EDGE, 3)
    if ring_color:
        line(a, xy(cam, data("yamanote")[0]), ring_color, w, halo=False)
    return a


def tokyo_question(u):
    cam = drift(TOKYO, u, 0.05)
    a = city_map(cam, None)
    m = xy(cam, data("marunouchi")[0])
    line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
    line(a, m, CORAL, 24, 0.2 + 0.8 * seg(u, 0, 0.8))
    dot(a, *m[0], 26, WHITE)
    dot(a, *m[-1], 26, WHITE)
    put(a, 560, 130, "何線？", 220, WHITE)
    pulse(a, m[0], u, WHITE, 50)
    pulse(a, m[-1], u, WHITE, 50)
    return a


def ends(a, m):
    pin(a, m[0], "池袋", -40, 0, 104, WHITE, 1, 26)
    pin(a, m[-1], "新宿", 0, 100, 120, WHITE, 1, 26)


def marunouchi(j, u):
    p, st = data("marunouchi")
    if j == 2:
        return lengths("marunouchi", u, 16.7, 4.3, ("4.3km", "16.7km"))
    if j == 3:
        a = blank()
        box(a, 50, 330, 930, 850, LAND)
        box(a, 80, 370, 900, 800, mix(LAND, WHITE, 0.12))
        for x in (190, 330, 650, 790):
            dot(a, x, 880, 42, GREY, 6)
        line(a, [(0, 928), (1080, 928)], GREY, 12, halo=False)
        n = 12 + round(24 * seg(u, 0.1, 0.5))
        for i in range(n):
            row, c = divmod(i, 12)
            s = 6 * math.sin(u * 30 + i * 1.7)
            person(a, 125 + 66 * c + 22 * (row % 2) + s, 545 + 122 * row, 0.86, (MINT, CORAL, CORAL)[row])
        put(a, 490, 165, f"定員の{1 + round(2 * seg(u, 0.1, 0.5))}倍", 200, CORAL)
        note(a, "池袋〜大塚の混雑を表す模式図")
        return a
    if j == 5:
        ring_ = data("yamanote")[0]
        cam = drift(fit(*ring_.min(0), *ring_.max(0), (120, 250, 860, 1000)), u, 0.04)
        a = city_map(cam, MINT, 26)
        m = xy(cam, ring_)
        c, r0 = (m.min(0) + m.max(0)) / 2, np.ptp(m[:, 1]) / 2
        t = np.linspace(0, 2 * math.pi, 120)
        line(a, np.stack([c[0] + r0 * np.cos(t), c[1] + r0 * np.sin(t)], 1), WHITE, 9, 1, DASH, False)
        run(a, m, u, WHITE)
        put(a, 490, 130, "なぜ縦長？", 180, WHITE)
        return a
    cam = drift(TOKYO, u, 0.04)
    a = city_map(cam)
    m = xy(cam, p)
    if j == 0:
        line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
        line(a, m, CORAL, 24, seg(u, 0, 0.6) * 0.75 + 0.25)
        put(a, 600, 110, "3.9倍？", 200, CORAL)
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        ends(a, m)
    elif j == 1:
        k = int(np.argmin(np.hypot(*(p - st["東京"]).T)))
        line(a, m, CORAL, 24)
        c = m[k]
        q = seg(u, 0.05, 0.2)
        dot(a, *c, 26 + 40 * q, WHITE)
        put(a, c[0] - 70, c[1] - 100, "都心", 130, WHITE, q, "r")
        for d in (m[: k + 1], m[k:][::-1]):
            for i in range(5):
                f = (u * 1.3 + i / 5) % 1
                dot(a, *cut(d, 0, max(f, 0.001))[-1], 16, WHITE)
        ends(a, m)
    else:
        i = int(np.argmin(np.hypot(*(p - st["新大塚"]).T)))
        o = xy(cam, (139.7289, 35.7315))
        old = np.vstack([m[i:][::-1], [o]])
        line(a, m[: i + 1], CORAL, 14, 1, DASH, False)
        line(a, old, MINT, 26, seg(u, 0.05, 0.6))
        pin(a, m[-1], "新宿", 0, 100, 120, WHITE, 1, 26)
        pin(a, m[0], "池袋", -40, 0, 96, GREY, 1, 20)
        put(a, 500, 590, "1925年の計画", 84, MINT, seg(u, 0.1, 0.25))
        q = seg(u, 0.5, 0.62)
        pin(a, o, "大塚", 40, -70, 140, WHITE, q, 28)
        if u > 0.6:
            pulse(a, o, u, WHITE, 54)
            run(a, old, (u - 0.6) / 0.4, WHITE)
        note(a, "計画の線は模式図", 60, 1036)
    return a


KYUSHU = fit(130.36, 33.29, 130.66, 33.615, (60, 260, 930, 990))


@lru_cache(None)
def raw(name):
    return {k: np.array(v) for k, v in json.loads((HERE / f"out/data/line-shapes-{name}.json").read_text()).items() if k != "stations"}


@lru_cache(1)
def around():
    return np.array(json.loads((HERE / "out/data/line-shapes-kyushu-around.json").read_text()))


def inside(p, name):
    """線の点のうち、県の中にある、ひとつながりの部分。"""
    t = np.linspace(0, len(p) - 1, 600)
    q = np.stack([np.interp(t, range(len(p)), p[:, k]) for k in (0, 1)], 1)
    g = max(shapes("prefs-fine")[name], key=len).astype(np.float32)
    on = np.array([cv2.pointPolygonTest(g, (float(x), float(y)), False) >= 0 for x, y in q])
    i = np.flatnonzero(on)
    return q[i[0] : i[-1] + 1]


def kyushu(j, u):
    if j == 4:
        a = blank()
        x = np.array([0, 90, 230, 380, 520, 690, 850, 960, 1080])
        y = np.array([760, 740, 560, 470, 400, 480, 600, 750, 770])
        t = np.linspace(0, 1080, 200)
        g = np.interp(t, x, y)
        k = t <= 520
        poly(a, np.vstack([np.stack([t[k], g[k]], 1), [(520, 1080), (0, 1080)]]), LAND)
        poly(a, np.vstack([[(520, 1080)], [(520, 400)], np.stack([t[~k], g[~k]], 1), [(1080, 1080)]]), GREEN)
        box(a, 90, 735, 960, 865, BG)
        line(a, [(0, 860), (1080, 860)], GREY, 12, halo=False)
        f = -150 + 1250 * u
        box(a, f - 330, 768, f, 850, CORAL)
        poly(a, [(f, 768), (f + 70, 850), (f, 850)], CORAL)
        for i in range(5):
            box(a, f - 310 + 62 * i, 786, f - 272 + 62 * i, 812, BG)
        line(a, [(520, 330), (520, 1000)], WHITE, 10, 1, DASH, False)
        put(a, 250, 940, "福岡県", 110, WHITE)
        put(a, 760, 940, "佐賀県", 110, WHITE)
        put(a, 490, 110, "トンネルの中", 150, WHITE, seg(u, 0.1, 0.25))
        put(a, 490, 270, "約12km", 130, CORAL, seg(u, 0.35, 0.5))
        note(a, x=60, y=330)
        return a
    if j == 5:
        cam = drift(EAST, u, 0.05)
        a = land(cam)
        m = xy(cam, data("tohoku")[0])
        line(a, m, CORAL, 20)
        run(a, m, u, WHITE)
        pin(a, m[0], "東京", 40, 40, 110, WHITE, 1, 24)
        pin(a, m[-1], "新青森", -40, -20, 100, WHITE, 1, 24)
        put(a, 290, 470, "何回？", 170, WHITE)
        return a
    p, st = data("kyushu")
    cam = drift(move(look("福岡県", "佐賀県"), KYUSHU, seg(u, 0.1, 0.45)) if j == 1 else KYUSHU, u, 0.04)
    a = land(cam, {"佐賀県": GREEN})
    m = xy(cam, p)
    if j in (0, 1):
        line(a, m, CORAL, 24, seg(u, 0, 0.5) * 0.6 + 0.4 if j == 0 else 1)
        if u > 0.5:
            run(a, m, (u - 0.5) / 0.5, WHITE)
    if j == 0:
        put(a, 490, 110, "なぜ佐賀県へ？", 130, WHITE)
        put(a, *xy(cam, (130.385, 33.36)), "佐賀県", 104, WHITE)
        put(a, *xy(cam, (130.60, 33.51)), "福岡県", 110, WHITE)
        pin(a, xy(cam, st["新鳥栖"]), "", 0, 0, 84, WHITE, 1, 20)
    elif j == 1:
        q = seg(u, 0.45, 0.6)
        pref(a, cam, "佐賀県", GREEN, 0.01, WHITE)
        line(a, m, CORAL, 24)
        arrow(a, xy(cam, (130.40, 33.40)), xy(cam, (130.555, 33.415)), WHITE, 22, seg(u, 0.45, 0.7))
        put(a, 490, 110, "佐賀県が出っ張る", 108, MINT, q)
        put(a, *xy(cam, (130.39, 33.35)), "佐賀県", 100, WHITE, q)
    elif j == 2:
        d = np.array([p[0], p[-1]])
        line(a, m, CORAL, 14, halo=False)
        line(a, xy(cam, d), WHITE, 16, seg(u, 0, 0.3), DASH)
        k = xy(cam, inside(d, "佐賀県"))
        line(a, k, MINT, 34, seg(u, 0.3, 0.55))
        put(a, 490, 120, "約12kmは佐賀県", 110, MINT, seg(u, 0.35, 0.5))
        if u > 0.55:
            run(a, xy(cam, d), (u - 0.55) / 0.45, CORAL)
    elif j == 3:
        d = xy(cam, np.array([p[0], p[-1]]))
        w = xy(cam, around())
        line(a, d, WHITE, 14, 1, DASH)
        line(a, w, ICE, 28, seg(u, 0.05, 0.5))
        put(a, 490, 120, "約4km長い", 170, ICE, seg(u, 0.35, 0.5))
        if u > 0.5:
            run(a, w, (u - 0.5) / 0.5, CORAL)
        note(a, "地図の上の計算", 60, 1036)
    if j in (0, 2, 3) or u > 0.45:
        pin(a, m[0], "博多", 40, 0, 110, WHITE, 1, 24)
        pin(a, m[-1], "久留米", 45, 10, 110, WHITE, 1, 24)
    return a


NORTH_SOUTH = fit(139.62, 35.545, 139.84, 35.85, (120, 210, 900, 1010))


def yamanote(j, u):
    ring_, st = data("yamanote")
    cam = drift(fit(*ring_.min(0), *ring_.max(0), (150, 270, 830, 1000)), u, 0.04)
    if j == 1:
        cam = drift(NORTH_SOUTH, u, 0.04)
        a = land(cam)
        g = raw("yamanote-1885")
        for k in ("south", "north"):
            line(a, xy(cam, g[k]), GREY, 20)
        l = xy(cam, g["link"])  # noqa: E741
        line(a, l, CORAL, 28, seg(u, 0.2, 0.6))
        put(a, *xy(cam, (139.79, 35.575)), "横浜へ", 120, WHITE)
        put(a, *xy(cam, (139.775, 35.825)), "東北へ", 120, WHITE)
        put(a, 470, 110, "南と北を結ぶ", 150, CORAL, seg(u, 0.3, 0.45))
        pin(a, l[0], "品川", 40, 30, 100, WHITE, 1, 22)
        pin(a, l[-1], "赤羽", -40, 0, 100, WHITE, 1, 22)
        if u > 0.6:
            run(a, l, (u - 0.6) / 0.4, WHITE)
        note(a, "線路の形は模式図", 60, 1036)
        return a
    a = city_map(cam, None)
    m = xy(cam, ring_)
    lo, hi = m.min(0), m.max(0)
    if j == 0:
        c, r0 = (lo + hi) / 2, (hi - lo)[1] / 2
        t = np.linspace(0, 2 * math.pi, 120)
        line(a, np.stack([c[0] + r0 * np.cos(t), c[1] + r0 * np.sin(t)], 1), GREY, 10, 1, DASH, False)
        line(a, m, CORAL, 30)
        run(a, m, u, WHITE)
        put(a, 490, 130, "なぜ縦長？", 180, WHITE)
        put(a, c[0], c[1], "山手線", 120, CORAL)
    elif j == 2:
        line(a, m, CORAL, 24)
        x, y = hi[0] + 60, (lo[1] + hi[1]) / 2
        q = seg(u, 0.05, 0.3)
        arrow(a, (x, y), (x, y - (y - lo[1]) * q), WHITE, 13)
        arrow(a, (x, y), (x, y + (hi[1] - y) * q), WHITE, 13)
        x2 = (lo[0] + hi[0]) / 2
        q = seg(u, 0.3, 0.55)
        arrow(a, (x2, y - 60), (x2 - (x2 - lo[0]) * q, y - 60), MINT, 13)
        arrow(a, (x2, y - 60), (x2 + (hi[0] - x2) * q, y - 60), MINT, 13)
        put(a, 940, 130, "南北 約14km", 130, WHITE, seg(u, 0.1, 0.25), "r")
        put(a, x2, y + 40, "約7km", 120, MINT, seg(u, 0.35, 0.5))
        if u > 0.55:
            run(a, m, (u - 0.55) / 0.45, WHITE)
    elif j == 3:
        link = xy(cam, raw("yamanote-1885")["link"])
        e = xy(cam, np.array([st["東京"], st["上野"]])).mean(0)
        rng = np.random.default_rng(3)
        for i in range(34):
            x, y = e[0] + rng.uniform(-150, 160), e[1] + 40 + rng.uniform(-190, 260)
            house(a, x, y, 0.36, HIGH, mix(BROWN, BG, 0.1))
        line(a, link, CORAL, 30, seg(u, 0.35, 0.75))
        put(a, 940, 120, "1885年", 135, CORAL, seg(u, 0.4, 0.52), "r")
        put(a, e[0], e[1] + 330, "もう街の中", 92, WHITE)
        put(a, 60, 690, "西の丘", 116, CORAL, seg(u, 0.5, 0.62), "l")
        if u > 0.75:
            run(a, link, (u - 0.75) / 0.25, WHITE)
        note(a, "家の数と場所は模式図", 60, 1036)
    elif j == 4:
        last = xy(cam, raw("yamanote-1885")["last"])
        line(a, m, CORAL, 24)
        line(a, last, BG, 40, halo=False)
        for i in (0, -1):
            dot(a, *last[i], 22, WHITE)
        line(a, last, MINT, 30, seg(u, 0.15, 0.5))
        put(a, last[0][0] - 45, last[0][1] + 10, "東京", 100, WHITE, 1, "r")
        put(a, last[-1][0] - 45, last[-1][1], "上野", 100, WHITE, 1, "r")
        put(a, 490, 130, "1925年に輪", 160, MINT, seg(u, 0.4, 0.52))
        if u > 0.5:
            run(a, m, (u - 0.5) / 0.5, WHITE)
    else:
        line(a, m, GREY, 18)
        pts = sorted(st.values(), key=lambda s: int(np.argmin(np.hypot(*(ring_ - s).T))))
        for i, s in enumerate(pts):
            on = int(u * 34) >= i
            dot(a, *xy(cam, s), 22 if on else 14, MINT if on else GREY)
        put(a, 490, 130, "町の外は？", 180, WHITE)
        ask(a, (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 300, WHITE, 1, u)
    return a


EIGHT = fit(140.565, 41.886, 140.80, 42.137, (110, 230, 880, 1010))


def hakodate(j, u):
    if j == 5:
        a = blank()
        box(a, 0, 640, 1080, 1080, LAND)
        for i in range(-1, 14):
            x = i * 90 - (u * 360) % 90
            box(a, x, 690, x + 44, 760, BROWN)
        box(a, 0, 680, 1080, 700, GREY)
        box(a, 0, 744, 1080, 764, GREY)
        x = 120 + 420 * u
        box(a, x, 540, x + 420, 676, CORAL)
        for i in range(6):
            box(a, x + 26 + 64 * i, 572, x + 66 + 64 * i, 616, BG)
        put(a, 490, 210, "何キロ？", 220, WHITE)
        arrow(a, (490, 900), (490 - 400 * seg(u, 0.1, 0.6), 900), WHITE, 16)
        arrow(a, (490, 900), (490 + 400 * seg(u, 0.1, 0.6), 900), WHITE, 16)
        note(a, x=60, y=1030)
        return a
    g = raw("hakodate")
    cam = drift(EIGHT, u, 0.04)
    a = ground("hakodate-eight", cam)
    m = {k: xy(cam, v) for k, v in g.items()}
    new = {1: ("north-new", "south-new"), 2: ("north-new",), 3: ("south-new",)}.get(j, ())
    for k in m:
        done = k == "north-new" and j == 3
        if j == 4 and k not in ("north-old", "north-new"):
            line(a, m[k], GREY, 12)
        elif k not in new and not (j == 2 and k == "south-new"):
            line(a, m[k], CORAL if j in (0, 4) and k != "north-old" or done or j == 0 else WHITE, 20)
    if j == 0:
        way = np.vstack([m["south-old"], m["north-new"], m["north-old"][::-1], m["south-new"][::-1]])
        run(a, way, u, WHITE)
        put(a, 490, 130, "なぜ8の字？", 150, WHITE)
    elif j == 1:
        line(a, m["north-new"], CORAL, 26, seg(u, 0.1, 0.45))
        line(a, m["south-new"], CORAL, 26, seg(u, 0.5, 0.8))
        put(a, 490, 130, "線路を2回足す", 130, CORAL, seg(u, 0.2, 0.35))
    elif j == 2:
        line(a, m["north-new"], CORAL, 28, seg(u, 0.05, 0.55))
        put(a, 490, 130, "1945年", 180, CORAL, seg(u, 0.1, 0.25))
        if u > 0.55:
            run(a, m["north-new"], (u - 0.55) / 0.45, WHITE)
    elif j == 3:
        line(a, m["south-new"], MINT, 30, seg(u, 0.05, 0.5))
        put(a, 490, 130, "1966年", 180, MINT, seg(u, 0.1, 0.25))
        if u > 0.5:
            run(a, m["south-new"], (u - 0.5) / 0.5, WHITE)
    else:
        run(a, m["north-new"], u, WHITE)
        run(a, m["north-old"], min(1, u * 35 / 22.2), CORAL)
        put(a, 60, 120, "約22km", 108, WHITE, 1, "l")
        put(a, 940, 120, "約35km", 108, CORAL, seg(u, 0.2, 0.35), "r")
    pin(a, m["north-old"][-1], "森", -40, 20, 110, WHITE, 1, 24)
    pin(a, m["north-old"][0], "大沼", -45, 0, 110, WHITE, 1, 24)
    pin(a, m["south-old"][0], "七飯", 45, -10, 110, WHITE, 1, 24)
    return a
