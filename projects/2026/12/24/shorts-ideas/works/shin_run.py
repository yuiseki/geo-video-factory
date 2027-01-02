"""新幹線の駅と計画のショート。台本と根拠は projects/_ideas/shin-stations/operation/。線は projects/_ideas/shin-stations/trial/01_maps.py で取り出す。"""

from kit import *
from line_shapes import C_RAIL, S_RAIL, shape, top

C_KEN = f"{C_RAIL} ／ 国勢調査の境界"
C_STA = f"線路とホーム：{OSM}"
C_NIKKEI = "日本経済新聞（2015年）"

WORKS = {
    "tokyo-tracks-gap": dict(
        title="東京駅で並ぶ2つの新幹線は、なぜ線路がつながっていない？",
        sub="東京駅 ｜ 東海道・東北新幹線",
        head="隣なのに行き止まり",
        lines=[
            ("東京駅で並ぶ2つの新幹線は、なぜ線路がつながっていない？", "並んでいるのに|つながらない線路", C_STA),
            ("国鉄は、2つの新幹線を直通させる方向で考えていました。", "国鉄の案は|直通だった", f"東洋経済オンライン ／ {C_KEN}"),
            ("東海道の14番と15番のホームは、東北へ延ばせる造りです。", "14番と15番は|延ばせる造り", f"乗りものニュース ／ {C_STA}"),
            ("でも東海道の列車が増え、そのホームも使い切りました。", "列車が増えて|ホームが満員", "東洋経済オンライン ／ 模式図"),
            ("つなげば遅れも広がり、電気の種類も違います。", "遅れも広がる|電気も違う", f"東洋経済、乗りものニュース ／ {C_KEN}"),
            ("もしつながっていたら、乗り換えなしでどこへ行きますか？", "つながったら|どこへ行く？", C_KEN),
        ],
        basis=[
            "traffic_tokyo.md「東京駅で常に顔を合わせている東海道新幹線と東北新幹線。しかし線路はつながっておらず、直通運転もできません。」",
            "toyokeizai_tokyo.md「設備、旅客サービス上もメリットが大きいので直通運転を進める方向で検討されていた」",
            "traffic_tokyo.md「第7ホーム（現在の14番線・15番線）は、将来の東北新幹線との直通を可能な構造とした上で、東海道新幹線への転用を決定。」 ／ toyokeizai_tokyo.md「北側はJR東日本の新幹線ホームに沿うように曲がっており」",
            "toyokeizai_tokyo.md「2面4線ではまかないきれず東海道新幹線だけで3面6線をフルに使うようになったためだ。」",
            "toyokeizai_tokyo.md「ダイヤの乱れが相互に波及し、運転管理面に多くの問題が予想されること」 ／ traffic_tokyo.md「そもそも電源周波数が東海道系は全線60Hz、東北系（北陸新幹線一部区間除く）は50Hzと異なります。」",
            "見た人への問い",
        ],
        note="「JR どうしの仲が悪いから」とは言わない。直通をやめる方向は国鉄の時代に決まっている。理由を電気の違い 1 つに絞らない。14・15 番線を図にする時は、線の曲がり方を空中写真か OpenStreetMap で確かめてから描く。",
        description=f"""東京駅では、東海道新幹線と、東北新幹線などのホームがとなり合っていますが、線路はつながっていません。国鉄は1970年代に、2つの新幹線の直通を考えていました。東海道新幹線の14番線と15番線のホームは、将来の直通ができる造りで、先に東海道新幹線が使い始めました (15番線は1975年、14番線は1979年)。その後、列車の本数が増えたこと、ダイヤの乱れがたがいに広がること、電気の周波数が違うこと (東海道は60ヘルツ、東北は50ヘルツ) などから、ふだんの直通は行わないことになりました。東京駅の線路とホームの形はOpenStreetMapのものです。14番線と15番線から東北へ延ばす点線と、ホームに列車が並ぶ図は模式図です。

出典・素材
https://trafficnews.jp/post/728711
https://toyokeizai.net/articles/-/226894?page=2
東京駅の線路とホームの形　{S_OSM}
{S_RAIL}
{S_PREF}""",
    ),
    "hokuriku-three-switches": dict(
        title="北陸新幹線は、東京から金沢までに電気が何回切り替わる？",
        sub="東京〜金沢 ｜ 北陸新幹線",
        head="途中で電気が変わる",
        lines=[
            ("北陸新幹線は、東京から金沢までに電気が何回切り替わる？", "走る間に|電気が変わる", C_KEN),
            ("答えは3回。東と西の電気の境目を縫うように走ります。", "答えは3回|境目を縫う", f"{C_NIKKEI} ／ {C_KEN}"),
            ("軽井沢を出ると西の電気、新潟県で東の電気に戻ります。", "軽井沢の先は西|新潟で東に戻る", f"日本経済新聞、長野県 ／ {C_KEN}"),
            ("糸魚川を出ると、また西の電気になります。", "糸魚川の先で|また西の電気", f"長野県 ／ {C_KEN}"),
            ("東海道新幹線は0回。東京でも西の電気に直して走ります。", "東海道は0回|東京も西の電気", f"JR東海（2021年） ／ {C_KEN}"),
            ("あなたの町のコンセントは、東と西、どちらの電気？", "あなたの町は|東？ 西？", C_PREF),
        ],
        basis=[
            "見た人への問い",
            "nikkei_hokuriku.md「4つの電力会社の管轄エリアを通り、3回も周波数が変わる。」 ／ nikkei_hokuriku.md「北陸新幹線はちょうどその境界を縫うように走っているのだ。」",
            "nikkei_hokuriku.md「「北陸新幹線は、『軽井沢―佐久平』間、『上越妙高―糸魚川』間、『糸魚川―黒部宇奈月温泉』間でそれぞれ周波数が切り替わります」」 ／ nagano_e7.md「新潟は東北電力管内のため上越妙高－糸魚川間で再度50Hzに切り替わり」",
            "nagano_e7.md「富山、石川は北陸電力管内のため糸魚川－黒部宇奈月温泉間で再度60Hzに切り替わるのです。」",
            "jrc_fc2021.txt「東海道新幹線では、全線にわたって周波数６０Ｈｚ(ヘルツ)の電気によって列車を走行させているため、周波数が５０Ｈｚである富士川以東の地域では、」",
            "見た人への問い",
        ],
        note="切り替わる所の正確な点は出さず、駅と駅の間を塗る。3 回は、ふだんの運転の時の数 (変電所が止まった時は新潟県の区間にも 60 ヘルツを送る)。コンセントの周波数の境目の回 (themes.tsv の 35Eaw7f06CM) と近い日に並べない。",
        description=f"""北陸新幹線は、東日本の50ヘルツと西日本の60ヘルツの境目を、縫うように走ります。切り替わるのは、軽井沢と佐久平の間、上越妙高と糸魚川の間、糸魚川と黒部宇奈月温泉の間の3か所です。数は、東京から金沢までを走る時の、ふだんの切り替えの回数です。東海道新幹線は、富士川より東でも、電力会社から受けた50ヘルツの電気を60ヘルツに直して使っています。「東の電気」「西の電気」は、50ヘルツと60ヘルツを短く言い表した言葉です。地図の線は、切り替わる駅と駅の間を2色の縞で塗ったもので、切り替わる地点を正確に示すものではありません。県の色も、およその色分けです。

出典・素材
https://www.nikkei.com/article/DGXMZO83651200V20C15A2000000/
https://blog.nagano-ken.jp/josho/shokan/124.html
https://jr-central.co.jp/news/release/_pdf/000041081.pdf
{S_RAIL}
{S_PREF}""",
    ),
    "seikan-slow-tunnel": dict(
        title="北海道新幹線は、なぜ青函トンネルの中でスピードを落とす？",
        sub="青函トンネル ｜ 北海道新幹線",
        head="トンネルでなぜ減速",
        lines=[
            ("北海道新幹線は、なぜ青函トンネルの中でスピードを落とす？", "海の底で|速さを落とす", C_KEN),
            ("同じトンネルの中で、貨物列車とすれ違うからです。", "貨物列車と|すれ違うから", "国土交通省 ／ 模式図"),
            ("時速260キロの新幹線が、ふだんは160キロで走ります。", "260キロを|160キロに", "JR北海道（2026年10月の時点）"),
            ("レールも3本。新幹線と貨物列車で、幅が違うからです。", "レールは3本|幅が違うから", "JR北海道、国土交通省 ／ 模式図"),
            ("貨物が少ない年末年始などは、時間を分けて260キロです。", "年末やお盆は|260キロ", "JR北海道 ／ 模式図"),
            ("あなたの町の線路を、貨物列車は走っていますか？", "あなたの町に|貨物列車は？", C_KEN),
        ],
        basis=[
            "見た人への問い",
            "mlit_seikan.txt「青函トンネルを含む在来線との共用走行区間では、新幹線と貨物列車のすれ違い時の安全を確保するため、通常、新幹線の走行速度を落として運行している」",
            "jrh_seikan.md「北海道新幹線は最高速度260km/hで運行していますが、貨物列車とのすれ違い時の安全確保の観点から、青函トンネル内については160km/h」",
            "jrh_seikan.md「新幹線が使用するレールに加え貨物列車のみが使用する在来線専用レールの３本のレールを敷設した「三線軌条」という特別な線路構造」 ／ mlit_seikan.txt「1435mm1067mm狭軌用レール標準軌用レール」",
            "jrh_seikan.md「新幹線のみが走行する高速走行時間帯を設定し、青函トンネル内を新幹線が260km/hで走行します。貨物列車の運行が少ない特定時期（ゴールデンウ」 ／ jrh2026.txt「2026年度の年末年始期間も北海道新幹線共用走行区間において、時間帯区分方式による高速走行を実施します。」",
            "見た人への問い",
        ],
        note="公開の前に、速さと高速走行の期間を JR 北海道の発表で確かめ直す (トンネルの前後も 260 キロにする計画があり、令和 10 年度を目指している)。トンネルの前後の同じ線路を使う区間は 140 キロで、減速はトンネルの中だけではない。「貨物がじゃま」とは言わない。",
        description=f"""青函トンネルでは、北海道新幹線と貨物列車が同じトンネルを走ります。すれ違う時の安全のため、新幹線はトンネルの中では時速160キロ、その前後の貨物列車と一緒に使う区間では時速140キロに抑えています (2026年10月の時点のふだんの速さ)。貨物列車が少ない年末年始、ゴールデンウィーク、お盆には、一部の時間帯だけ、走る時間を分けて、トンネルの中を時速260キロで走ります。レールが3本あるのは、新幹線と在来線でレールの幅が違うためです。レール、トンネル、速度計の図は模式図です。地図の点線は、線路が海の下を通る区間で、トンネルはその前後の陸の下まで続きます。

出典・素材
https://www.mlit.go.jp/policy/shingikai/content/001879822.pdf
https://www.jrhokkaido.co.jp/corporate/shinkansen/specificity.html
https://www.jrhokkaido.co.jp/CM/Info/press/pdf/20261022_KO_seikan260.pdf
{S_RAIL}
{S_PREF}""",
    ),
    "nozomi-nagoya-pass": dict(
        title="1992年の「のぞみ」は、なぜ名古屋と京都を通過した？",
        sub="名古屋・京都 ｜ 東海道新幹線",
        head="名古屋を通過した朝",
        lines=[
            ("1992年の、のぞみは、なぜ名古屋と京都を通過した？", "名古屋も京都も|止まらない", C_KEN),
            ("夜に直した線路のせいで、朝は飛ばせなかったといわれています。", "夜に直した線路|朝は飛ばせない", "中日スポーツ（2022年） ／ 模式図"),
            ("時速270キロの列車が、170キロに抑える区間がありました。", "270キロが|170キロに", "中日スポーツ、AERA dot.（2022年） ／ 模式図"),
            ("売りは新大阪まで2時間半。止まると間に合いません。", "売りは2時間半|止まると遅れる", "AERA dot.（2022年） ／ 模式図"),
            ("通過は朝の1本だけで、5年あまりで終わりました。", "朝の1本だけ|5年あまりで終了", "中日スポーツ、AERA dot.（2022年） ／ 模式図"),
            ("あなたの町の駅を、どの列車が通過しますか？", "あなたの駅を|通過するのは？", "模式図"),
        ],
        basis=[
            "chunichi_nozomi.md「下りの一番列車「のぞみ301号」が新横浜に停車する代わりに名古屋と京都の2駅を通過するという設定になっていた。」",
            "chunichi_nozomi.md「早朝に通る列車はバラストが安定するまでスピードが出せなかった」",
            "chunichi_nozomi.md「使用された新幹線300系電車は最高時速270キロで」 ／ asahi_nozomi.md「数本の営業列車を対象に当該エリアの速度を時速170kmに制限していた。」",
            "asahi_nozomi.md「名古屋、京都に停車すると、2時間30分で新大阪に到着することができなかったのだ。」",
            "asahi_nozomi.md「下り東京6時00分発の301号新大阪行きに限り」 ／ chunichi_nozomi.md「名古屋、京都を停車しないのぞみの編成がなくなったのは97年11月29日。松沼さんは「道床安定作業車と呼ばれるバラストを踏み固める車両が本格導」",
            "見た人への問い",
        ],
        note="理由は記事だけが根拠なので「といわれています」を外さない。中日スポーツは「さまざまな指摘がある」と書き、鉄道コムは「大きく減速しての通過で、所要時間への影響はそれほど大きくはなかった」と書く。会社が名古屋を軽く見た、とは言わない。通過したのは朝の下り 1 本だけで、全部の「のぞみ」ではない。駅を通過した写真は権利を確かめずに使わない。",
        description=f"""1992年3月14日に走り始めた「のぞみ」のうち、東京を朝6時に出る下りの301号だけは、新横浜に止まり、名古屋と京都を通過しました。東海道新幹線では夜の間に線路を直し、線路の下の石が落ち着くまで、朝の数本は一部の区間で時速170キロに抑えていたとされます。名古屋と京都に止まると、東京から新大阪まで2時間30分に間に合わなかった、といわれています。理由にはほかの見方もあります。1997年11月29日から、すべての「のぞみ」が名古屋と京都に止まるようになりました。線路の石、速さ、時間の帯、駅の図は模式図です。

出典・素材
https://chunichi.co.jp/article/497163
https://dot.asahi.com/articles/-/41692?page=3
{S_RAIL}
{S_PREF}""",
    ),
}


# ---- 東京駅: 線路は projects/_ideas/shin-stations/trial/shin_run_tokyo.py (OpenStreetMap)。東海道は CORAL、東北は ICE、つなぐ線は MINT
@lru_cache(1)
def station():
    return json.loads((HERE / "out/data/shin-run-tokyo.json").read_text())


TOKAI_REFS, TOHOKU_REFS = ("14", "15", "16", "17", "18", "19"), ("20", "21", "22", "23")


def station_map(cam, w=11):
    """東京駅の地上の線路と、新幹線のホーム。"""
    a, d = blank(), station()
    for p in d["other"]:
        q = xy(cam, p)
        if q[:, 1].max() > -50 and q[:, 1].min() < 1130:
            line(a, q, LAND, max(4, w // 2), halo=False)
    for ref, p in d["platforms"].items():
        if ref[0] != "総":  # 総武線のホームは地下
            poly(a, xy(cam, p), mix(HIGH, BG, 0.45) if int(ref.split(";")[0]) >= 14 else LAND)
    for hz, c in (("50", ICE), ("60", CORAL)):
        for p in d["shin"][hz]:
            line(a, xy(cam, p), c, w, halo=False)
    for refs, c in ((TOHOKU_REFS, ICE), (TOKAI_REFS, CORAL)):
        for ref in refs:
            line(a, xy(cam, d["tracks"][ref]), c, w, halo=False)
    return a


def stopper(a, p, q, w=11, color=WHITE):
    """線路の終わりの印。q から p へ来て止まる。"""
    d = np.subtract(p, q) / np.hypot(*np.subtract(p, q))
    n = np.array([-d[1], d[0]]) * w * 1.1
    line(a, [p - n, p + n], color, w, halo=False)


def both_lines():
    """東海道新幹線 (新大阪から東京) と東北新幹線 (東京から新青森)。"""
    d = shape("ss-shinkansen")["routes"]
    return np.array(d["tokaido"])[::-1], np.array(d["tohoku"])


def tokyo_tracks_gap(j, u):
    d = station()
    if j == 0:
        cam = drift(fit(139.7677, 35.68245, 139.7689, 35.68445, (290, 200, 590, 1060)), u, 0.06)
        a = station_map(cam, 20)
        for ref in TOKAI_REFS:
            m = xy(cam, d["tracks"][ref])
            stopper(a, m[-1], m[-2], 22, WHITE if math.sin(u * 30) > -0.3 else CORAL)
        n = xy(cam, d["tracks"]["22"])
        run(a, np.vstack([n, xy(cam, (139.7685142, 35.6849581))[None]]), 0.55 + 0.45 * ((u * 1.5) % 1), WHITE, 0.12, 12)
        m = xy(cam, d["tracks"]["17"])
        run(a, m, 0.6 + 0.4 * min(1, u * 1.6), WHITE, 0.12, 12)
        put(a, 490, 110, "つながらない", 150)
        pulse(a, xy(cam, d["tracks"]["15"][-1]), u, MINT, 78)
        put(a, 960, 300, "東京駅", 120, WHITE, 1, "r")
        put(a, 45, 480, "東北", 130, ICE, 1, "l")
        put(a, 960, 560, "東海道", 130, CORAL, 1, "r")
        return a
    if j == 2:
        cam = drift(fit(139.76655, 35.6806, 139.7699, 35.6848, (40, 220, 950, 1040)), u, 0.05)
        a = station_map(cam, 11)
        glow = 0.5 + 0.5 * math.sin(u * 20)
        for ref in ("14", "15"):
            line(a, xy(cam, d["tracks"][ref]), mix(CORAL, WHITE, glow), 15, halo=False)
        end = np.array(d["tracks"]["15"])
        to = np.array([(139.768212, 35.6834485), (139.76834, 35.6839), (139.76852, 35.68443), (139.76872, 35.68503), (139.76905, 35.68595)])
        line(a, xy(cam, smooth_line(to)), MINT, 16, seg(u, 0.35, 0.7), DASH)
        p = xy(cam, end[-1])
        pulse(a, p, u, MINT, 44)
        put(a, 950, 430, "14番", 130, WHITE, 1, "r")
        put(a, 950, 580, "15番", 130, WHITE, 1, "r")
        arrow(a, (655, 505), (p[0] + 75, p[1] + 5), WHITE, 13, seg(u, 0.0, 0.15) if u else 0)
        put(a, 60, 300, "東北へ", 130, MINT, seg(u, 0.45, 0.6), "l")
        note(a, "点線は模式図")
        return a
    if j == 3:
        a = blank()
        for i in range(6):
            x = 130 + 145 * i
            late = i < 2
            t = 0.42 - 0.12 * i if late else 0.0  # 15番線が先 (1975年)、14番線が後 (1979年)
            line(a, [(x, 1080), (x, 330)], CORAL if not late or u > t else GREY, 16, halo=False)
            line(a, [(x - 40, 330), (x + 40, 330)], WHITE, 18, halo=False)
            q = seg(u, t, t + 0.18) if late else 1
            y = 365 + 800 * (1 - q) + (0 if late else 10 * (1 + math.sin(u * 9 + i * 2)))
            if q > 0:
                poly(a, [(x - 46, 1080), (x - 46, y + 75), (x - 22, y), (x + 22, y), (x + 46, y + 75), (x + 46, 1080)], WHITE)
                poly(a, [(x - 38, y + 72), (x - 20, y + 22), (x + 20, y + 22), (x + 38, y + 72)], CORAL)
                for w in range(6):
                    for e in (-36, 22):
                        yy = y + 120 + 105 * w
                        box(a, x + e, yy, x + e + 14, yy + 62, BG)
            put(a, x, 275, 14 + i, 84, WHITE if not late or u > t else GREY)
        box(a, 0, 975, 1080, 1080, BG)
        put(a, 490, 125, "6本とも満員" if u > 0.62 else "列車が増えた", 150, CORAL)
        note(a, y=1028)
        return a
    if j == 5:
        cam = drift(fit(129.2, 31.0, 145.7, 45.6, (60, 90, 940, 1010)), u, 0.03)
        a = land(cam)
        r_ = shape("ss-shinkansen")["routes"]
        main = np.vstack([np.array(r_[n])[::o] for n, o in (("kyushu", -1), ("sanyo", -1), ("tokaido", -1), ("tohoku", 1), ("hokkaido", 1))])
        for n in ("joetsu", "hokuriku"):
            line(a, xy(cam, r_[n]), MINT, 12)
        m = xy(cam, main)
        line(a, m, MINT, 17)
        f = (0.12 + u * 0.8) % 1
        runner(a, m, f, WHITE, 17)
        pulse(a, xy(cam, r_["tohoku"][0]), u, WHITE, 40)
        put(a, 60, 150, "どこへ", 170, WHITE, 1, "l")
        put(a, 60, 345, "行く？", 170, WHITE, 1, "l")
        return a
    t, n = both_lines()
    cam = drift(fit(135.2, 34.5, 141.9, 41.0, (50, 235, 930, 905)), u, 0.03)
    a = land(cam)
    mt, mn = xy(cam, t), xy(cam, n)
    c = mn[0]
    line(a, mt, CORAL, 20)
    line(a, mn, ICE, 20)
    whole = np.vstack([mt, mn])
    if j == 1:
        line(a, whole, MINT, 26, seg(u, 0.12, 0.6))
        pulse(a, c, u, WHITE, 42)
        runner(a, whole, 0.08 + 0.88 * u, WHITE, 20)
        put(a, 60, 115, "直通の案", 170, MINT, 1, "l")
        pin(a, c, "東京", 50, 40, 110, WHITE, 1, 24)
        put(a, 350, 1000, "東海道", 120, CORAL)
        put(a, 530, 430, "東北", 120, ICE, 1, "r")
        return a
    at = 0.27  # 遅れが出た所 (全体の線の中の割合)
    q = seg(u, 0.03, 0.42)
    if u < 0.5 and math.sin(u * 40) > -0.5:
        line(a, cut(whole, at * (1 - q), at + (0.85 - at) * q + 0.01), WHITE, 30)
    b = cut(whole, 0, at)[-1]
    dot(a, *c, 24, WHITE)
    if u < 0.5:
        cross(a, *b, 40, WHITE, 1, 18)
        put(a, 60, 115, "遅れも広がる", 140, WHITE, 1, "l")
        return a
    k = seg(u, 0.5, 0.58)
    run(a, mt, (u * 2) % 1, WHITE)
    run(a, mn[::-1], (u * 2) % 1, WHITE)
    put(a, 60, 115, "電気も違う", 150, WHITE, 1, "l")
    put(a, 660, 985, "60", 200, CORAL, k)
    put(a, 540, 440, "50", 200, ICE, k, "r")
    return a


def smooth_line(p, n=80):
    p = np.array(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(40):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


# ---- 北陸新幹線: 東の電気 (50 ヘルツ) は ICE、西の電気 (60 ヘルツ) は CORAL。切り替わる点は分からないので、駅と駅の間を 2 色の縞にする
EAST50 = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 山梨県".split()
SWITCH = (("軽井沢", "佐久平"), ("上越妙高", "糸魚川"), ("糸魚川", "黒部宇奈月温泉"))


@lru_cache(1)
def hokuriku_line():
    """東京から金沢までの 1 本の線と、駅の番号。"""
    d = shape("ss-shinkansen")
    parts, at, n = [], {}, 0
    for name, last in (("tohoku", "大宮"), ("joetsu", "高崎"), ("hokuriku", "金沢")):
        p = np.array(d["routes"][name])
        ids = {s: int(np.hypot(*(p - q).T).argmin()) for s, q in d["stations"][name].items()}
        for s, i in ids.items():
            if i <= ids[last]:
                at.setdefault(s, n + i)
        parts.append(p[: ids[last] + 1])
        n += ids[last] + 1
    return np.vstack(parts), at


def km(p):
    """線の始まりからの、地図の上の長さ (割合を出すのに使う)。"""
    q = np.stack([p[:, 0], merc(p[:, 1])], 1)
    return np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]


def power_line(a, cam, done=1.0, w=26):
    """電気の色で塗った線。done (長さの割合) まで塗る。残りは細い白っぽい線。"""
    p, at = hokuriku_line()
    s, m = km(p), xy(cam, p)
    f = s / s[-1]
    line(a, m, HIGH, 12)
    line(a, cut(m, 0, done), BG, w + 10, halo=False)
    marks = [("東京", "軽井沢", 0), ("軽井沢", "佐久平", 2), ("佐久平", "上越妙高", 1), ("上越妙高", "糸魚川", 2), ("糸魚川", "黒部宇奈月温泉", 2), ("黒部宇奈月温泉", "金沢", 1)]
    for b, e, kind in marks:
        f0, f1 = f[at[b]], min(f[at[e]], done)
        if f1 <= f0 + 1e-5:
            continue
        if kind < 2:
            line(a, cut(m, f0, f1), (ICE, CORAL)[kind], w, halo=False)
            continue
        step = 20 / np.hypot(*np.diff(m, axis=0).T).sum()
        for i, g in enumerate(np.arange(f0, f1, step)):
            line(a, cut(m, g, min(g + step, f1)), (ICE, CORAL)[i % 2], w, halo=False)
    i = at["糸魚川"]
    if f[i] <= done:  # 糸魚川は東の電気
        dot(a, *m[i], w * 0.75, ICE)
    return m, f, at


def runner(a, m, f, color=WHITE, r_=26, long=120):
    """線の上の列車。先頭の点と、後ろに続く車両。"""
    total = np.hypot(*np.diff(m, axis=0).T).sum()
    f = min(max(f, (long + 10) / total), 0.998)
    line(a, cut(m, f - (long + 5) / total, f), BG, r_ * 2 + 12, halo=False)
    line(a, cut(m, f - long / total, f), color, r_ * 2, halo=False)
    q = cut(m, f - long / total, f)
    for g in (0.25, 0.5, 0.75):
        dot(a, *cut(q, 0, g)[-1], 7, BG, 0)
    dot(a, *q[-1], r_ + 6, color, 4)


def bolt(a, x, y, s, color):
    """電気の印。"""
    p = np.array([(12, -60), (-34, 10), (-4, 10), (-14, 60), (34, -14), (4, -14)], float)
    poly(a, p * s + [x, y], color)


def power_now(a, x, y, west, size=110, q=1.0):
    """いまの電気。"""
    if q > 0:
        c = CORAL if west else ICE
        bolt(a, x + 40, y, size / 84, c)
        put(a, x + 95, y, "西の電気" if west else "東の電気", size, c, q, "l")


def count(a, x, y, n, q=1.0, size=100):
    """何回目の切り替えかの印。"""
    if q > 0:
        dot(a, x, y, size * 0.66 * q, MINT, 8)
        put(a, x, y, n, size, WHITE, q)


def outlet(a, x, y, s, color):
    """壁のコンセント。"""
    box(a, x - 105 * s, y - 150 * s, x + 105 * s, y + 150 * s, HIGH)
    box(a, x - 82 * s, y - 125 * s, x + 82 * s, y + 125 * s, WHITE)
    for d in (-36, 36):
        box(a, x + (d - 11) * s, y - 62 * s, x + (d + 11) * s, y + 38 * s, BG)
    bolt(a, x, y + 86 * s, 0.5 * s, color)


def hokuriku_three_switches(j, u):
    p, at = hokuriku_line()
    s = km(p) / km(p)[-1]
    if j == 4:
        d = shape("ss-shinkansen")
        t = np.array(d["routes"]["tokaido"])
        cam = drift(fit(135.3, 34.4, 139.95, 35.9, (50, 330, 940, 900)), u, 0.03)
        tint = {x: mix(LAND, ICE, 0.33) for x in EAST50} | {x: mix(LAND, CORAL, 0.28) for x in "愛知県 岐阜県 滋賀県 京都府 大阪府 奈良県 三重県 兵庫県 長野県 富山県 石川県 福井県 和歌山県".split()}
        a = land(cam, tint)
        m = xy(cam, t)
        line(a, m, CORAL, 28)
        runner(a, m, 0.03 + 0.92 * u)
        e, o = xy(cam, d["stations"]["tokaido"]["東京"]), xy(cam, d["stations"]["tokaido"]["新大阪"])
        pin(a, e, "東京", 0, -80, 100, WHITE, 1, 24)
        pin(a, o, "新大阪", 0, 90, 100, WHITE, 1, 24)
        put(a, 490, 150, "0回", 260, MINT, 1)
        q = seg(u, 0.42, 0.56)  # 東京でも 60 に直す
        if q > 0:
            put(a, 40, 940, "東京でも", 80, WHITE, q, "l")
            bolt(a, 440, 940, 1.2, ICE)
            put(a, 480, 940, "50", 140, ICE, q, "l")
            arrow(a, (668, 940), (742, 940), WHITE, 11, seg(u, 0.5, 0.6))
            put(a, 765, 940, "60", 140, CORAL, seg(u, 0.54, 0.66), "l")
        return a
    if j == 5:
        cam = drift(fit(129.2, 31.0, 145.7, 45.6, (60, 90, 940, 1010)), u, 0.03)
        k = 0.5 + 0.5 * math.sin(u * 20)
        c50, c60 = mix(ICE, LAND, 0.25 + 0.5 * k), mix(CORAL, LAND, 0.25 + 0.5 * (1 - k))
        a = land(cam, {x: c50 if x in EAST50 else c60 for x in shapes("prefs")})
        b = a.copy()  # 静岡県は富士川のあたりで分かれる
        pref(b, cam, "静岡県", c50)
        x = int(xy(cam, (138.63, 35.1))[0])
        a[:, x:] = b[:, x:]
        put(a, 65, 140, "東？", 200, ICE, 1, "l")
        put(a, 65, 370, "西？", 200, CORAL, 1, "l")
        outlet(a, 800, 830, 1.0, ICE if k > 0.5 else CORAL)
        note(a, "県ごとの、およその色分け", 60, 1020)
        return a
    if j == 2:
        cam = drift(fit(137.72, 36.16, 138.78, 37.22, (70, 350, 910, 1040)), u, 0.02)
    elif j == 3:
        cam = drift(fit(137.05, 36.45, 138.35, 37.25, (60, 330, 940, 960)), u, 0.03)
    else:
        cam = drift(fit(136.5, 35.62, 139.95, 37.3, (60, 270, 930, 960)), u, 0.03)
    tint = {}
    if j:
        tint = {x: mix(LAND, ICE, 0.33) for x in "東京都 埼玉県 群馬県 新潟県".split()} | {x: mix(LAND, CORAL, 0.28) for x in "長野県 富山県 石川県".split()}
    a = land(cam, tint)
    if j == 0:
        g = 0.24 + 0.34 * u
        m, f, _ = power_line(a, cam, g)
        runner(a, m, g)
        pin(a, m[0], "東京", 0, 90, 110, WHITE, 1, 26)
        pin(a, m[-1], "金沢", 40, 85, 110, WHITE, 1, 26)
        put(a, 490, 140, "何回変わる？", 150)
        power_now(a, 90, 940, g > (s[at["軽井沢"]] + s[at["佐久平"]]) / 2, 120)
        return a
    if j == 1:
        m, f, _ = power_line(a, cam)
        runner(a, m, 0.06 + 0.93 * u, WHITE, 20)
        pin(a, m[0], "東京", 0, 90, 100, WHITE, 1, 24)
        pin(a, m[-1], "金沢", 40, 85, 100, WHITE, 1, 24)
        put(a, 300, 145, "3回", 260, MINT, 1)
        for i, (b, e) in enumerate(SWITCH):
            c = cut(m, 0, (s[at[b]] + s[at[e]]) / 2)[-1]
            dx, dy = ((40, -115), (95, -65), (45, 95))[i]
            count(a, c[0] + dx, c[1] + dy, i + 1, seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i), 84)
        put(a, 60, 885, "東の電気", 90, ICE, 1, "l")
        put(a, 60, 1005, "西の電気", 90, CORAL, 1, "l")
        return a
    f0, f1 = (s[at["安中榛名"]], s[at["糸魚川"]]) if j == 2 else (s[at["上越妙高"]], s[at["富山"]])
    g = f0 + (f1 - f0) * (0.12 + 0.88 * u)
    m, f, _ = power_line(a, cam, g, 32)
    runner(a, m, g, WHITE, 28)
    mid = [(s[at[b]] + s[at[e]]) / 2 for b, e in SWITCH]
    here = [cut(m, 0, x)[-1] for x in mid]
    if j == 2:
        pin(a, m[at["軽井沢"]], "軽井沢", 0, 95, 100, WHITE, 1, 24)
        pin(a, m[at["上越妙高"]], "上越妙高", 45, -35, 96, WHITE, 1, 24)
        pin(a, m[at["糸魚川"]], "糸魚川", 0, 95, 100, WHITE, 1, 24)
        count(a, here[0][0], here[0][1] - 125, 1, seg(g, mid[0], mid[0] + 0.02))
        count(a, here[1][0], here[1][1] - 105, 2, seg(g, mid[1], mid[1] + 0.02))
        power_now(a, 180, 125, mid[0] < g < mid[1], 150)
        return a
    pin(a, m[at["糸魚川"]], "糸魚川", 0, -130, 110, WHITE, 1, 26)
    pin(a, m[at["富山"]], "富山", 0, 105, 110, WHITE, 1, 26)
    count(a, here[2][0] + 60, here[2][1] + 140, 3, seg(g, mid[2], mid[2] + 0.02), 120)
    power_now(a, 180, 125, g > mid[2], 150)
    return a


# ---- 青函トンネル: 新幹線と速い時は MINT、遅い時は CORAL、貨物列車は ICE
def bullet(a, x, y, s=1.0, way=1, cars=3, stripe=MINT):
    """横から見た新幹線。x は先頭の先、y はレール。way が 1 なら右向き。"""
    f = lambda q: [(x + way * px * s, y + py * s) for px, py in q]  # noqa: E731
    nose = [(0, -28), (-30, -52), (-120, -112), (-190, -128), (-330, -128), (-330, -18), (-20, -18)]
    poly(a, f(nose), WHITE)
    poly(a, f([(-4, -34), (-20, -18), (-330, -18), (-330, -44), (-14, -44)]), stripe)
    poly(a, f([(-112, -106), (-92, -92), (-150, -92), (-165, -112)]), BG)
    for w in range(3):
        poly(a, f([(-205 - 42 * w, -102), (-180 - 42 * w, -102), (-180 - 42 * w, -74), (-205 - 42 * w, -74)]), BG)
    for c in range(1, cars):
        o = -336 * c
        poly(a, f([(o, -128), (o - 330, -128), (o - 330, -18), (o, -18)]), WHITE)
        poly(a, f([(o, -44), (o - 330, -44), (o - 330, -18), (o, -18)]), stripe)
        for w in range(7):
            poly(a, f([(o - 25 - 43 * w, -102), (o - 50 - 43 * w, -102), (o - 50 - 43 * w, -74), (o - 25 - 43 * w, -74)]), BG)
    for c in range(cars):
        for w in (-70, -270):
            dot(a, x + way * (w - 336 * c) * s, y - 12 * s, 13 * s, GREY, 0)


def freight(a, x, y, s=1.0, way=-1, cars=4):
    """横から見た貨物列車。x は先頭の先、y はレール。"""
    f = lambda x0, y0, x1, y1, c: poly(a, [(x - way * p * s, y + q * s) for p, q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], c)  # noqa: E731
    f(0, -118, 250, -22, GREY)
    f(16, -100, 60, -66, BG)
    f(100, -100, 220, -66, BG)
    for c in range(cars):
        o = 264 + 300 * c
        f(o, -32, o + 286, -20, GREY)
        for k in range(2):
            f(o + 6 + 142 * k, -118, o + 138 + 142 * k, -32, ICE if (c + k) % 2 == 0 else WATER)
    for c in range(cars + 1):
        o = 0 if c == 0 else 264 + 300 * (c - 1)
        for w in (55, 205):
            dot(a, x - way * (o + w) * s, y - 11 * s, 13 * s, WHITE, 0)


@lru_cache(1)
def seikan_line():
    """新青森から新函館北斗の線と、海の下にある所の割合。"""
    p = np.array(shape("ss-shinkansen")["routes"]["hokkaido"])
    lands = [np.float32(g) for n in ("青森県", "北海道") for g in shapes("prefs-fine")[n]]
    wet = np.array([not any(cv2.pointPolygonTest(g, (float(x), float(y)), False) >= 0 for g in lands) for x, y in p])
    s = km(p) / km(p)[-1]
    q = (p[:, 1] > 41.1) & (p[:, 1] < 41.6) & wet
    return p, s[q].min(), s[q].max()


def rail3(a, x, y, s=1.0, color=HIGH):
    """正面から見た 1 本のレール。"""
    poly(a, [(x - 46 * s, y), (x + 46 * s, y), (x + 46 * s, y - 12 * s), (x + 12 * s, y - 26 * s), (x + 12 * s, y - 74 * s), (x + 30 * s, y - 84 * s), (x + 30 * s, y - 110 * s),
             (x - 30 * s, y - 110 * s), (x - 30 * s, y - 84 * s), (x - 12 * s, y - 74 * s), (x - 12 * s, y - 26 * s), (x - 46 * s, y - 12 * s)], color)  # fmt: skip


@lru_cache(1)
def all_rails():
    q = [np.array(p) for p in json.loads((HERE / "out/data/shin-run-rail.json").read_text())]
    return q, np.array([p.mean(0) for p in q])


def seikan_slow_tunnel(j, u):
    if j == 0:
        p, w0, w1 = seikan_line()
        cam = drift(fit(140.02, 41.02, 141.0, 41.74, (40, 240, 960, 1040)), u, 0.04)
        a = land(cam)
        m = xy(cam, p)
        line(a, m[m[:, 1] > 225], HIGH, 14)
        line(a, cut(m, w0, w1), MINT, 22, 1, DASH, False)
        go = lambda t: w0 + 0.55 * t if t < 0 else w0 + (w1 - w0) * 0.62 * t + 0.05 * (1 - math.exp(-7 * t))  # noqa: E731
        t = u * 0.93 - 0.02
        for b in np.arange(-0.5, t, 0.055):  # 同じ時間ごとの位置。間が詰まると遅い
            dot(a, *cut(m, 0, go(b))[-1], 14, CORAL if b > 0 else WHITE, 3)
        runner(a, m, go(t), WHITE, 21, 62)
        put(a, 490, 120, "なぜ減速？", 180, CORAL)
        put(a, 940, 560, "青函トンネル", 84, MINT, 1, "r")
        note(a, "点線は海の下の区間", 935, 645, "r")
        put(a, 60, 960, "青森県", 90, WHITE, 1, "l")
        put(a, 120, 330, "北海道", 90, WHITE, 1, "l")
        return a
    a = blank()
    if j in (1, 4):
        waves(a, 285, u, WATER, 10, 445)
        poly(a, [(0, 395), (200, 420), (480, 405), (760, 430), (1080, 400), (1080, 1080), (0, 1080)], BROWN)
        box(a, 0, 505, 1080, 965, HIGH)
        box(a, 0, 527, 1080, 943, BG)
        for y in (725, 915):
            box(a, 0, y, 1080, y + 12, GREY)
    if j == 1:
        put(a, 490, 125, "すれ違う", 200)
        freight(a, 1000 - 1000 * u, 725, 1.05, -1, 5)
        bullet(a, 330 + 620 * u, 915, 1.18, 1, 4)
        put(a, 60, 470, "海の底", 84, WHITE, 1, "l")
        note(a, y=1025)
        return a
    if j == 4:
        own = u > 0.45
        if not own:
            freight(a, 620 - 2600 * u, 725, 1.05, -1, 5)
            put(a, 490, 125, "年末年始など", 145)
            put(a, 490, 1020, "貨物の時間", 100, ICE)
        else:
            v = (u - 0.45) / 0.55
            bullet(a, -100 + 1700 * ((v * 1.6) % 1), 915, 1.18, 1, 2)
            for i in range(4):
                x = (i * 330 + 200 - u * 5200) % 1500 - 200
                line(a, [(x, 585 + 40 * i), (x + 190, 585 + 40 * i)], MINT, 8, halo=False)
            put(a, 490, 125, "260キロ", 210, MINT)
            put(a, 490, 1020, "新幹線だけの時間", 100, MINT)
        put(a, 60, 470, SKETCH, 46, WHITE, 1, "l")
        return a
    if j == 2:
        v = 260 - 100 * seg(u, 0.42, 0.72)
        c = np.array([490, 640.0])
        ang = lambda x: math.pi * (1 - x / 300)  # noqa: E731
        at = lambda x, r_: c + r_ * np.array([math.cos(ang(x)), -math.sin(ang(x))])  # noqa: E731
        line(a, [at(x, 385) for x in np.linspace(0, 300, 80)], LAND, 60, halo=False)
        col = CORAL if u > 0.55 else MINT
        line(a, [at(x, 385) for x in np.linspace(0, v, 80)], col, 60, halo=False)
        for x in range(0, 301, 20):
            line(a, [at(x, 300), at(x, 335)], GREY, 8, halo=False)
        v += 2.5 * math.sin(u * 60)
        line(a, [c, at(v, 300)], WHITE, 22)
        dot(a, *c, 38, WHITE)
        put(a, 490, 815, f"{round(260 - 100 * seg(u, 0.42, 0.72))}キロ", 230, col)
        put(a, 490, 1000, "ふだんの速さ", 110, WHITE, seg(u, 0.55, 0.65))
        put(a, 490, 110, "トンネルの中" if u > 0.42 else "新幹線", 130)
        return a
    if j == 3:
        put(a, 490, 110, "レールは3本", 155)
        x0, y = 125, 740
        k = 700 / 1435
        xs = (x0, x0 + 1067 * k, x0 + 1435 * k)
        box(a, 30, y, 950, y + 80, BROWN)
        cs = (HIGH, ICE, MINT)
        t = u * 2 if u < 0.5 else u * 2 - 1
        high = u < 0.5
        wide = 1435 if high else 1067
        col = MINT if high else ICE
        drop = 75 * (1 - seg(t, 0, 0.3)) + 5 * math.sin(u * 50)
        for x, c in zip(xs, cs):
            rail3(a, x, y, 1.0, c)
        yy = y - 110 - 95 - drop
        line(a, [(x0, yy), (x0 + wide * k, yy)], GREY, 30, halo=False)
        for x in (x0, x0 + wide * k):
            box(a, x - 26, yy - 95, x + 26, yy + 95, WHITE)
            box(a, x + (26 if x == x0 else -48), yy - 95, x + (48 if x == x0 else -26), yy + 115, WHITE)
        put(a, x0 + wide * k / 2, 285, "新幹線" if high else "貨物列車", 120, col)
        e = seg(t, 0.1, 0.4)
        arrow(a, (x0 + wide * k / 2, 905), (x0 + 20, 905), col, 12, e)
        arrow(a, (x0 + wide * k / 2, 905), (x0 + wide * k - 20, 905), col, 12, e)
        put(a, x0 + wide * k / 2, 990, f"{wide} mm", 110, col)
        note(a, x=950, y=1020, anchor="r")
        return a
    cam = drift(fit(129.2, 31.0, 145.7, 45.6, (60, 40, 940, 890)), u, 0.03)
    a = land(cam)
    rails, mid = all_rails()
    d = np.hypot((mid[:, 0] - 139.7) * 0.82, mid[:, 1] - 35.7)
    wave = (u * 2.2 % 1) * 13
    for p, q in zip(rails, d):
        g = max(0.0, 1 - abs(q - wave) / 2.0)
        line(a, xy(cam, p), mix(GREY, WHITE, g), 3 if g < 0.3 else 6, halo=False)
    put(a, 60, 130, "あなたの", 140, WHITE, 1, "l")
    put(a, 60, 300, "町は？", 190, WHITE, 1, "l")
    box(a, 0, 1010, 1080, 1022, GREY)
    freight(a, 1000 - 900 * u, 1010, 1.0, -1, 5)
    return a


# ---- のぞみ: 通過と遅い所は CORAL、停車と速い所は MINT
def nozomi_map(u):
    d = shape("ss-shinkansen")
    t, st = np.array(d["routes"]["tokaido"]), d["stations"]["tokaido"]
    cam = drift(fit(135.35, 34.5, 137.5, 35.55, (70, 330, 930, 960)), u, 0.03)
    a = land(cam)
    m = xy(cam, t)
    line(a, m, HIGH, 22)
    s = km(t) / km(t)[-1]
    at = {n: s[int(np.hypot(*(t - st[n]).T).argmin())] for n in ("名古屋", "京都")}
    g = at["名古屋"] - 0.03 + (1.0 - at["名古屋"] + 0.02) * u
    for n, (dx, dy) in {"名古屋": (120, -115), "京都": (10, -125)}.items():
        p = xy(cam, st[n])
        passed = seg(g, at[n] + 0.005, at[n] + 0.05)
        pin(a, p, "", r_=34, color=CORAL if passed > 0.5 else WHITE)
        ring(a, *p, 60 + 130 * passed if 0 < passed < 1 else 60 + 6 * math.sin(u * 22), CORAL, 11)
        put(a, p[0] + dx, p[1] + dy, n, 130, WHITE)
        put(a, p[0] + 185, p[1] + (15 if n == "名古屋" else 90), "通過", 110, CORAL, passed)
    pin(a, xy(cam, st["新大阪"]), "新大阪", -10, 100, 84, WHITE, 1, 22)
    runner(a, m, g, WHITE, 25, 130)
    top(a, "なぜ通過？", 180, WHITE)
    return a


def ballast(a, y, lift=0.0, seed=3):
    """線路の下の石と、枕木、レール。lift は石が落ち着いていない所の盛り上がり (px)。"""
    rng = np.random.default_rng(seed)
    for k in range(5):
        for x in np.arange(-20, 1100, 46):
            ex, ey, r_ = x + 23 * (k % 2) + rng.uniform(-8, 8), y + 46 + 34 * k + rng.uniform(-6, 6), rng.uniform(20, 27)
            ey -= lift * rng.uniform(0, 1) * (k == 0)
            n = rng.integers(5, 8)
            w = np.sort(rng.uniform(0, 2 * math.pi, n))
            poly(a, np.stack([ex + r_ * np.cos(w), ey + r_ * np.sin(w)], 1), (GREY, EDGE, BROWN)[rng.integers(0, 3)])
    for x in range(30, 1080, 120):
        box(a, x, y + 14, x + 64, y + 42, HIGH)
    box(a, 0, y, 1080, y + 14, WHITE)


def worker(a, x, y, s, u, k):
    """石を突き固める人。棒が上下に動く。"""
    person(a, x, y, s, HIGH)
    box(a, x - 30 * s, y - 150 * s, x + 30 * s, y - 130 * s, MINT)  # ヘルメット
    h = 28 * abs(math.sin(u * 26 + k))
    line(a, [(x + 58 * s, y - 95 * s - h), (x + 58 * s, y + 18 - h)], GREY, 13)
    line(a, [(x + 20 * s, y - 72 * s), (x + 58 * s, y - 75 * s - h)], HIGH, 13)


def nozomi_nagoya_pass(j, u):
    if j == 0:
        return nozomi_map(u)
    a = blank()
    if j == 1:
        day = seg(u, 0.42, 0.62)
        box(a, 0, 0, 1080, 800, mix(BG, WATER, day))
        if day < 0.95:
            dot(a, 830, 330 + 260 * day, 62 * (1 - day), HIGH, 0)
            dot(a, 800, 312 + 260 * day, 54 * (1 - day), BG, 0)
        if day > 0:
            dot(a, 800, 640 - 260 * day, 80 * day, WHITE, 0)
        ballast(a, 800, 16 * (1 - seg(u, 0, 0.9)))
        if u < 0.5:
            for k in range(3):
                worker(a, 190 + 250 * k, 800, 1.75, u, k * 2)
            put(a, 490, 125, "夜に直す", 190, WHITE)
        else:
            bullet(a, 120 + 760 * (u - 0.5) / 0.5, 800, 1.55, 1, 3, CORAL)
            put(a, 490, 125, "朝はゆっくり", 150, CORAL)
        note(a, y=1040)
        return a
    if j == 2:
        y = lambda v: 950 - 2.1 * v  # noqa: E731
        line(a, [(40, y(0)), (940, y(0))], GREY, 8, halo=False)
        xs = np.linspace(40, 940, 300)
        v = 270 - 100 * (1 / (1 + np.exp(-(xs - 400) / 16)) - 1 / (1 + np.exp(-(xs - 800) / 16)))
        p = np.stack([xs, y(v)], 1)
        k = int(75 + 225 * min(1, 0.02 + u / 0.9))
        slow = (v < 220) & (np.arange(300) < k)
        poly(a, np.vstack([p[:k], [(p[k - 1, 0], y(0)), (40, y(0))]]), mix(MINT, BG, 0.72))
        if slow.any():
            q = p[slow]
            poly(a, np.vstack([q, [(q[-1, 0], y(0)), (q[0, 0], y(0))]]), mix(CORAL, BG, 0.55))
        line(a, p[:k], WHITE, 18)
        e = p[k - 1]
        bullet(a, min(e[0] + 40, 960), y(0), 0.62, 1, 1, CORAL if slow[k - 1] else MINT)
        dot(a, *e, 24, WHITE)
        put(a, 40, 290, "270キロ", 150, MINT, 1, "l")
        put(a, 605, 690, "170", 190, CORAL, seg(u, 0.42, 0.55))
        put(a, 605, 815, "キロ", 100, CORAL, seg(u, 0.42, 0.55))
        put(a, 490, 110, "一部の区間で減速", 110, WHITE, 1)
        note(a, y=1020)
        return a
    if j == 3:
        put(a, 490, 125, "2時間半", 210, MINT)
        x0, goal = 60, 760
        put(a, x0, 320, "東京", 96, WHITE, 1, "l")
        put(a, goal - 20, 320, "新大阪", 84, WHITE, 1, "r")
        f = seg(u, 0.0, 0.4)
        box(a, x0, 400, goal, 520, LAND)
        box(a, x0, 400, x0 + (goal - x0) * max(f, 0.05), 520, MINT)
        bullet(a, x0 + (goal - x0) * max(f, 0.28), 590, 0.55, 1, 1)
        q = seg(u, 0.45, 0.85)
        if q > 0:  # 止まる時間を足すと、はみ出す
            total = (goal - x0) + 190
            e = x0 + total * q
            box(a, x0, 645, e, 755, LAND)
            for b, c, col in ((0, 430, MINT), (430, 525, CORAL), (525, 620, MINT), (620, 715, CORAL), (715, 890, MINT)):
                box(a, x0 + b, 645, min(x0 + c, max(e, x0 + b)), 755, col)
            put(a, x0 + 420, 812, "名古屋", 84, CORAL, seg(q, 0.5, 0.65))
            put(a, x0 + 677, 812, "京都", 84, CORAL, seg(q, 0.7, 0.85))
            if e > goal:
                box(a, goal, 645, e, 755, CORAL if math.sin(u * 50) > -0.4 else WHITE)
            put(a, 490, 960, "間に合わない", 140, CORAL, seg(u, 0.72, 0.82))
        line(a, [(goal, 360), (goal, 765)], WHITE, 10, 1, DASH, False)
        note(a, x=950, y=605, anchor="r")
        return a
    if j == 4:
        put(a, 490, 120, "5年あまり", 190, CORAL if u < 0.55 else MINT)
        q = seg(u, 0.0, 0.5)
        line(a, [(90, 420), (890, 420)], LAND, 46, halo=False)
        line(a, [(90, 420), (90 + 800 * max(q, 0.03), 420)], CORAL, 46, halo=False)
        put(a, 60, 300, "1992年", 110, WHITE, 1, "l")
        put(a, 930, 300, "1997年", 110, WHITE, seg(u, 0.35, 0.5), "r")
        y, stop = 900, seg(u, 0.52, 0.66)
        box(a, 0, y, 1080, y + 14, HIGH)
        for x, n in ((290, "名古屋"), (730, "京都")):
            box(a, x - 190, y + 14, x + 190, y + 50, mix(CORAL, MINT, stop))
            put(a, x, 1000, n, 110, WHITE)
            put(a, x, 565, "停車" if stop > 0 else "通過", 150, MINT if stop > 0 else CORAL, stop if stop > 0 else 1)
        if u < 0.52:
            bullet(a, -50 + 2000 * ((u * 2.6) % 1), y, 1.3, 1, 1, CORAL)
        else:
            bullet(a, -50 + 540 * seg(u, 0.52, 0.7) + 440 * seg(u, 0.78, 1.0), y, 1.3, 1, 3, MINT)
        return a
    box(a, 0, 790, 1080, 1080, LAND)  # 駅のホームに立つ人の前を、列車が通り過ぎる
    box(a, 0, 790, 1080, 808, HIGH)
    f = (u * 2.4 + 0.3) % 1
    way = 1 if int(u * 2.4 + 0.3) % 2 == 0 else -1
    x = -200 + 3000 * f
    bullet(a, x if way == 1 else 1080 - x, 790, 2.0, way, 3, MINT)
    for i in range(3):
        w = ((i * 410 + way * u * 6200) % 1500) - 200
        line(a, [(w, 440 + 32 * i), (w + 210, 440 + 32 * i)], GREY, 8, halo=False)
    box(a, 0, 890, 1080, 902, WHITE)
    for k, x in enumerate((210, 420, 760)):
        person(a, x, 1050 + 4 * math.sin(u * 12 + k), 1.5 if k != 1 else 1.15, (HIGH, ICE, HIGH)[k])
    put(a, 490, 115, "あなたの駅は？", 130)
    put(a, 490, 305, "どの列車？", 170, CORAL)
    return a
