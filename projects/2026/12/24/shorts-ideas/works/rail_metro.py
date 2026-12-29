"""東京の地下鉄とゆりかもめの「なぜ、その道すじになった？」3 本。根拠は projects/_ideas/rail-metro/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape
from route_curves import along, smooth
from why_shapes import rail, stations, top

C_NIKKEI = "日本経済新聞（2014年）"
C_SHINCHO = "デイリー新潮（2021年）"
C_TOYO = "東洋経済オンライン（2014年）"
C_BOOK = "営団「半蔵門線建設史」"
C_NORI = "乗りものニュース（2024年）"
C_YOMI = "読売新聞（2023年）"
C_WITH = "withnews（2022年）"
C_BASE = "地図：国土数値情報、地理院タイル"

WORKS = {
    "hibiya-curves": dict(
        title="日比谷線は、なぜ急なカーブだらけ？",
        sub="東京都 ｜ 地下鉄 日比谷線",
        head="なぜカーブだらけ？",
        lines=[
            ("東京の地下鉄、日比谷線は、なぜ、急なカーブだらけ？", "地下鉄 日比谷線|なぜ急カーブだらけ？", C_MAP),
            ("地上の道路に沿って、トンネルを造ったからです。", "地上の道路に沿って|トンネルを造った", f"{C_NIKKEI} ／ {C_SHINCHO} ／ 模式図"),
            ("東京メトロによると、地面を上から掘る方法では、道路に沿わないと、工事が進みません。", "上から掘る工事は|道路に沿って進む", f"{C_NIKKEI} ／ 模式図"),
            ("カーブの理由に、土地を買う難しさを挙げる記事もあります。", "土地を買う難しさを|挙げる記事もある", f"{C_TOYO} ／ 模式図"),
            ("交差点の下を、ほぼ直角に曲がる区間は、6か所。", "ほぼ直角に曲がる|区間は6か所", f"{C_SHINCHO} ／ {C_BASE}"),
            ("半径200メートル未満の急カーブは、全部で18回、出てきます。", "半径200m未満の|急カーブが18回", f"{C_SHINCHO} ／ {C_BASE}"),
            ("あなたの街の地下鉄は、どの道路の下を、走っていますか？", "あなたの街の地下鉄|どの道の下を走る？", "模式図"),
        ],
        basis=["1. 日比谷線", "1. 日比谷線 (デイリー新潮「急カーブは地上の道路に忠実に添って進むためだ」、日経「道路に沿わないと工事が進められない」)",
               "1. 日比谷線 (日経「地面から穴を掘り下げていく手法」「この方法だと道路に沿わないと工事が進められない」)", "1. 日比谷線 (東洋経済「用地買収の難しさから」)",
               "1. 日比谷線 (デイリー新潮「交差点の下をほぼ直角に曲がる区間は…計6カ所」)", "1. 日比谷線 (デイリー新潮「半径200m未満と…急カーブが18回も出現する」)", "見た人への問い"],
        note="理由は「道路に沿う工事」を主にし、「用地買収の難しさ」は別の記事の説明として分けて言う。いちばんきつい半径は 126 m と 130 m の 2 つの書き方があるので言わない。急カーブと事故を結びつけない。",
        description=f"""東京の地下鉄、日比谷線は、北千住駅と中目黒駅を結ぶ20.3kmの路線です。半径200m未満の急カーブが18回あり、交差点の下をほぼ直角に曲がる区間が6か所あります。

日比谷線のトンネルは、地面から穴を掘り下げる方法で造られました。東京メトロによると、この方法では、道路に沿わないと工事が進められません。このため、線路は道路に沿い、交差点の所で大きく曲がります。急カーブの理由に、用地買収の難しさを挙げる記事もあります。直角に近いカーブでは、線路が道路から少し外れて、建物や公園の下を通る所もあります。

地図の線路は、国土数値情報の線から描いた概算です。6か所の印は、記事に書かれた区間の中で、線がいちばん大きく曲がる所に付けました。道路と工事の図は模式図です。

出典・素材
日本経済新聞 電子版（2014年） https://www.nikkei.com/article/DGXLASFK05H37_W4A101C1000000/
デイリー新潮（2021年） https://www.dailyshincho.jp/article/2021/06181102/?all=1&page=2
東洋経済オンライン（2014年） https://toyokeizai.net/articles/-/43759?page=2
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "hanzomon-north": dict(
        title="半蔵門線は、なぜ皇居の北側をぐるっと回る？",
        sub="東京都 ｜ 地下鉄 半蔵門線",
        head="なぜ北側を回る？",
        lines=[
            ("半蔵門線は、なぜ、皇居の北側を、ぐるっと回る？", "地下鉄 半蔵門線|なぜ皇居の北を回る？", C_MAP),
            ("皇居の西や、九段下、神保町にも、地下鉄を通すためです。", "皇居の西や九段下へ|地下鉄を通すため", f"{C_BOOK} ／ {C_NORI} ／ {C_BASE}"),
            ("半蔵門線は、混雑した銀座線を助ける線として、造られました。", "混雑した銀座線を|助けるための線", f"{C_BOOK} ／ 模式図"),
            ("その銀座線は、皇居の南側の、虎ノ門や新橋を通ります。", "銀座線が通るのは|皇居の南側", f"{C_NORI} ／ {C_BASE}"),
            ("半蔵門線は、皇居の北側の、九段下と神保町を通ります。", "半蔵門線が通るのは|皇居の北側", f"{C_BOOK} ／ {C_BASE}"),
            ("2つの線は、三越前駅で、また出会います。渋谷からは、どちらも10キロ足らず。", "三越前でまた出会う|どちらも10km足らず", f"{C_NORI} ／ {C_RAIL}から計算"),
            ("南は銀座線、北は半蔵門線。2本で、両側を受け持ちます。", "南は銀座線|北は半蔵門線", f"{C_NORI} ／ {C_BASE}"),
        ],
        basis=["2. 半蔵門線", "2. 半蔵門線 (建設史「皇居西北地域の三番町，九段下を通り神保町，大手町を経て」、乗りものニュース「皇居西側の地下鉄整備も目的のひとつだった」)",
               "2. 半蔵門線 (建設史「銀座線の混雑緩和を目的としたバイパス線」)", "2. 半蔵門線 (乗りものニュース「銀座線は皇居南側の虎ノ門や新橋」)",
               "2. 半蔵門線 (建設史「九段下を通り神保町，大手町を経て」)", "2. 半蔵門線 (乗りものニュース「三越前駅で交差します」、線の形から 9.2 km と 9.8 km)",
               "2. 半蔵門線 (乗りものニュース「バイパス路線としての機能を維持した上で、地下鉄空白地域だった皇居西側を埋めた形」)"],
        note="「皇居の下を断られた」は都市伝説として資料が退けているので言わない。「皇居を避けた」「皇居の下を通る地下鉄は無い」とも言わない。最後は問いかけでなく、答えの念押しで終える。",
        description=f"""東京の地下鉄、半蔵門線は、永田町駅から大手町駅まで、皇居の北側を大きく回ります。

半蔵門線は、混雑した銀座線を助ける線として計画されました。渋谷から永田町まで銀座線と並んで進み、そこから、皇居の西北の三番町、九段下を通り、神保町、大手町へ向かいます。銀座線が皇居の南側の虎ノ門や新橋を通るのに対して、半蔵門線は、地下鉄の無かった皇居の西側を埋める形になりました。2つの線は、三越前駅でまた出会います。

渋谷駅から三越前駅までの長さは、国土数値情報の線路の形から測ると、銀座線が約9.2km、半蔵門線が約9.8kmです。線の形から測った値で、営業キロとは違います。混雑の図は模式図です。

出典・素材
帝都高速度交通営団「半蔵門線建設史（渋谷〜水天宮前）」 https://metroarchive.jp/ebook8/data/21/src/wisebook_0000002.json
乗りものニュース（2024年） https://trafficnews.jp/post/132555/2
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "yurikamome-loop": dict(
        title="ゆりかもめは、なぜレインボーブリッジの手前で海の上を1周する？",
        sub="東京都港区 ｜ ゆりかもめ",
        head="なぜ1周する？",
        lines=[
            ("ゆりかもめは、なぜ、レインボーブリッジの手前で、海の上を、1周する？", "橋の手前の海の上|なぜ1周する？", C_MAP),
            ("高い橋まで、ゆるい坂で上るためです。", "高い橋まで|ゆるい坂で上る", f"{C_YOMI} ／ {C_WITH} ／ 模式図"),
            ("ゆりかもめは、高さ約50メートルの橋へ、30メートルほど上ります。", "高さ約50mの橋へ|30mほど上る", f"{C_YOMI} ／ {C_WITH} ／ 模式図"),
            ("まっすぐ上ると、坂が急になります。だから、回って、坂を長くしました。", "まっすぐでは急な坂|回って坂を長く", f"{C_YOMI} ／ {C_WITH} ／ 模式図"),
            ("海の上に造った輪は、直径が、約270メートルあります。", "海の上の輪は|直径約270m", f"{C_WITH} ／ {C_BASE}"),
            ("同じ橋を通る首都高速は、もともと高い所を走るので、回りません。", "首都高速は回らない|もともと高い所を走る", f"{C_WITH} ／ 模式図"),
            ("あなたの街に、ぐるっと回って上る道は、ありますか？", "ぐるっと回って|上る道はある？", "模式図"),
        ],
        basis=["3. ゆりかもめ", "3. ゆりかもめ (読売「極力なだらかにするため、芝浦側の海上に巨大なループ状の橋を設ける」)", "3. ゆりかもめ (読売「約５０メートル」「３０メートル以上高い位置まで」、withnews「約52m」「高低差約30m」)",
               "3. ゆりかもめ (読売「一直線の坂だと勾配がきつくなる」、withnews「ループしながら上る」)", "3. ゆりかもめ (withnews「円の直径が約270m」、線の形から東西 268 m、南北 264 m)",
               "3. ゆりかもめ (withnews「もともと高架を走っているため、高低差が大きくない」)", "見た人への問い"],
        note="橋の高さは約 50 m と約 52 m、上る高さは約 30 m と 30 m 以上に分かれるので「約50m」「30mほど」と丸める。橋が高い理由は、資料で確かめていないので言わない。",
        description=f"""東京の新橋と豊洲を結ぶ「ゆりかもめ」は、芝浦ふ頭駅の先で、レインボーブリッジに入る前に、海の上で大きな輪を描きます。

ゆりかもめの線路は、地上の部分では高さ約10〜15mの高架です。レインボーブリッジの高さは、海面から約50mあります。橋へつなぐには30mほど上る必要があり、まっすぐでは坂が急になります。坂をなだらかにするため、回りながら上る形になりました。輪の直径は約270mで、一般道も一緒に回ります。首都高速は、もともと高い所を走っているため、回らずに橋へ入ります。

高さの数字は、資料によって少し違います（橋は約50mと約52m）。地図の線路は、国土数値情報の線から描いた概算です。坂と橋の図は模式図で、輪の回り方や高さの比は実物と違います。

出典・素材
読売新聞オンライン（2023年） https://www.yomiuri.co.jp/economy/20230105-OYT1T50051/
withnews（2022年） https://withnews.jp/article/f0220307003qq000000000000000W0bx10201qq000024408A
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("rm-tokyo", 139.58, 35.60, 139.92, 35.80, high=130, up=2.5, width=3400)
relief("rm-bay", 139.735, 35.615, 139.80, 35.655, zoom=14, high=60)


def grow(u, a=0.03, b=0.6):
    return 0.05 + 0.95 * seg(u, a, b)


# ---- 日比谷線
def hibiya_map(u, j):
    near = j != 5
    box_ = (139.696, 35.6425, 139.790, 35.6905) if near else (139.696, 35.642, 139.809, 35.753)
    cam = drift(fit(*box_, (50, 330, 940, 960) if near else (60, 250, 930, 1020)), u, 0.04)
    a = ground("rm-tokyo", cam)
    p, st = xy(cam, rail("rm-hibiya")), stations("rm-hibiya")
    line(a, p, CORAL, 26)
    if j == 0:
        coach(a, *along(p, 0.42 + 0.55 * u), 0.62, WHITE)
        top(a, "なぜカーブだらけ？", 150)
    elif j == 4:
        spots = [xy(cam, b) for b in shape("rm-hibiya")["bends"]]
        k = 0
        for i, s in enumerate(spots):
            q = seg(u, 0.05 + 0.1 * i, 0.13 + 0.1 * i)
            k += q > 0
            if q > 0:
                ring(a, *s, (46 + 6 * math.sin(u * 22 + i)) * q, WHITE, 12)
        top(a, f"ほぼ直角 {k}か所", 165, CORAL)
    else:
        run(a, p, u, WHITE)
        number(a, u, 18, "回", 520, 250, CORAL, x=270)
        top(a, "急カーブの数", 160)
    names = (("銀座", 40, 80), ("六本木", -20, -85), ("中目黒", 40, 75)) if near else (("北千住", -45, 0), ("上野", 45, 0), ("中目黒", 45, 25))
    for n, dx, dy in names:
        pin(a, xy(cam, st[n]), n, dx, dy, 90, WHITE, 1, 20)
    return a


STREET = smooth([(-40, 905), (520, 905), (520, 415), (1120, 415)])  # 模式図。角を少し切って曲がる線路


def blocks(a, houses=False):
    """上から見た街。道路が 2 回、直角に曲がる。"""
    box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.45))
    for x0, y0, x1, y1 in ((-10, 230, 450, 340), (-10, 340, 450, 835), (590, 490, 1090, 1090), (450, 230, 1090, 345), (-10, 975, 590, 1090)):
        box(a, x0, y0, x1, y1, mix(GREEN, BG, 0.4))
    for x0, y0 in ((90, 450), (250, 450), (380, 450), (90, 640), (250, 640), (380, 640), (690, 610), (850, 610), (1000, 610), (690, 790), (850, 790), (1000, 790)):
        box(a, x0 - 50, y0 - 60, x0 + 50, y0 + 60, HIGH if houses else mix(HIGH, BG, 0.3))


def hibiya_curves(j, u):
    if j in (0, 4, 5):
        return hibiya_map(u, j)
    a = blank()
    if j == 1:
        blocks(a)
        line(a, STREET, CORAL, 40, grow(u, 0, 0.55))
        if u > 0.55:
            coach(a, *along(STREET, 0.05 + 0.85 * (u - 0.55) / 0.45), 0.7, WHITE)
        top(a, "道路に沿った", 170, CORAL, seg(u, 0.2, 0.35))
        put(a, 235, 545, "街", 130, WHITE)
        put(a, 235, 905, "道路", 90, WHITE, 1 - seg(u, 0.0, 0.1))
        note(a, "上から見た模式図", 60, 1046)
    elif j == 2:  # 断面。道路の真上から掘り下げる
        box(a, 0, 560, 1080, 1080, BROWN)
        building(a, 130, 560, 210, 260, HIGH)
        building(a, 850, 560, 210, 260, HIGH)
        box(a, 290, 545, 690, 562, GREY)
        d = 400 * seg(u, 0.05, 0.6)
        box(a, 320, 540, 660, 562 + d, BG)
        for x0 in (320, 660):
            box(a, x0 - 12, 540, x0 + 12, 562 + d, GREY)
        if u < 0.62:
            for i in range(3):
                t = (u * 7 + i / 3) % 1
                box(a, 460 + 14 * i, 540 + d - (150 + d) * t, 510 + 14 * i, 580 + d - (150 + d) * t, BROWN)
            arrow(a, (580, 330), (580, 540), WHITE, 26)
        else:
            q = seg(u, 0.62, 0.74)
            box(a, 340, 962 - 250 * q, 640, 962, HIGH)
            box(a, 362, 940 - 206 * q, 618, 940, BG)
            if q >= 1:
                box(a, 400, 770, 580, 930, CORAL)
                box(a, 425, 795, 555, 860, WHITE)
                dot(a, 430, 900, 10 + 5 * math.sin(u * 60), WHITE, 0)
                dot(a, 550, 900, 10 + 5 * math.sin(u * 60), WHITE, 0)
        top(a, "上から掘り下げる", 160, CORAL, seg(u, 0.05, 0.2))
        put(a, 490, 285, "道路", 96, WHITE)
        note(a, "模式図", 60, 1046)
    elif j == 3:
        blocks(a, True)
        straight = [(40, 960), (1040, 350)]
        line(a, STREET, CORAL, 24)
        line(a, straight, WHITE, 26, grow(u, 0, 0.4), DASH, False)
        for i, (x0, y0) in enumerate(((250, 832), (380, 752), (700, 557), (850, 466))):
            cross(a, x0, y0, 48, CORAL, seg(u, 0.35 + 0.08 * i, 0.43 + 0.08 * i), 20)
        run(a, STREET, (u * 1.5) % 1, WHITE)
        top(a, "土地を買う難しさ", 160, WHITE, seg(u, 0.1, 0.25))
        note(a, "上から見た模式図", 60, 1046)
    else:  # 見た人への問い
        box(a, 0, 600, 1080, 1080, BROWN)
        box(a, 0, 560, 1080, 610, GREY)
        for i, h in enumerate((200, 250, 170, 230)):
            building(a, 130 + 250 * i, 560, 150, h, HIGH)
        car(a, -80 + 1240 * ((u * 1.6) % 1), 575, 0.9, MINT)
        box(a, 0, 780, 1080, 965, BG)
        line(a, [(0, 955), (1080, 955)], HIGH, 14, halo=False)
        f = (u * 1.2 + 0.2) % 1
        coach(a, (-120 + 1320 * f, 940), (-110 + 1320 * f, 940), 1.4, CORAL)
        put(a, 490, 695, "この上は何通り？", 100, WHITE)
        top(a, "どの道の下？", 175)
        note(a, SKETCH, 60, 1046)
    return a


# ---- 半蔵門線
PALACE = (139.7525, 35.6835)


def inner(p, st, a_, b_):
    """線のうち、駅 a_ から駅 b_ まで。"""
    i, k = (int(np.argmin(np.hypot(*(p - np.array(st[n])).T))) for n in (a_, b_))
    return p[i : k + 1]


def hanzomon_map(u, j):
    near = j in (0, 1, 4, 6)
    cam = drift(fit(139.733, 35.6635, 139.778, 35.699, (110, 380, 870, 920) if j == 6 else (50, 250, 930, 1010)) if near else fit(139.700, 35.656, 139.776, 35.698, (60, 330, 920, 960)), u, 0.04)
    a = ground("rm-tokyo", cam)
    h_, g_, hs, gs = rail("rm-hanzomon"), rail("rm-ginza"), stations("rm-hanzomon"), stations("rm-ginza")
    h, g = xy(cam, h_), xy(cam, g_)
    at_ = lambda n, s=hs: xy(cam, s[n])  # noqa: E731
    core = xy(cam, inner(h_, hs, "永田町", "三越前"))
    put(a, *(xy(cam, PALACE) + (0, 90 if near else 20)), "皇居", 130 if near else 100, HIGH)
    if j == 0:
        line(a, h, CORAL, 30)
        coach(a, *along(core, 0.03 + 0.93 * u), 0.7, WHITE)
        top(a, "なぜ北側を回る？", 160)
    elif j == 1:
        line(a, h, CORAL, 12)
        line(a, core, CORAL, 32, grow(u))
        for i, (n, dx, dy) in enumerate((("半蔵門", 45, -10), ("九段下", -45, -45), ("神保町", 20, 80))):
            pin(a, at_(n), n, dx, dy, 100, WHITE, seg(u, 0.15 + 0.13 * i, 0.27 + 0.13 * i), 26)
        if u > 0.6:
            run(a, core, (u - 0.6) / 0.4, WHITE)
        top(a, "西や九段下へ通す", 160, CORAL, seg(u, 0.1, 0.25))
    elif j == 3:
        line(a, h, CORAL, 12)
        line(a, g, MINT, 30, grow(u))
        if u > 0.6:
            run(a, g, (u - 0.6) / 0.4, WHITE)
        pin(a, at_("虎ノ門", gs), "虎ノ門", -30, 70, 92, WHITE, seg(u, 0.3, 0.42), 24)
        pin(a, at_("新橋", gs), "新橋", 30, 75, 92, WHITE, seg(u, 0.4, 0.52), 24)
        top(a, "銀座線は南側", 170, MINT, seg(u, 0.1, 0.25))
    elif j == 4:
        line(a, g, MINT, 14)
        line(a, h, CORAL, 14)
        line(a, core, CORAL, 32, grow(u))
        for i, (n, dx, dy) in enumerate((("九段下", -45, -45), ("神保町", 20, 80), ("大手町", 20, 90))):
            pin(a, at_(n), n, dx, dy, 100, WHITE, seg(u, 0.2 + 0.13 * i, 0.32 + 0.13 * i), 26)
        if u > 0.6:
            run(a, core, (u - 0.6) / 0.4, WHITE)
        top(a, "半蔵門線は北側", 165, CORAL, seg(u, 0.1, 0.25))
    elif j == 5:
        line(a, g, MINT, 24, grow(u, 0, 0.55))
        line(a, h, CORAL, 24, grow(u, 0, 0.55))
        if u > 0.55:
            run(a, g, (u - 0.55) / 0.45, WHITE)
            run(a, h, (u - 0.55) / 0.45, WHITE)
        pulse(a, at_("三越前"), u, WHITE, 50)
        pin(a, at_("三越前"), "三越前", -10, -95, 96, WHITE, 1, 24)
        pin(a, h[0], "渋谷", 20, 85, 96, WHITE, 1, 24)
        top(a, "どちらも10km足らず", 150, WHITE, seg(u, 0.5, 0.62))
    else:
        south = xy(cam, inner(g_, gs, "赤坂見附", "三越前"))
        line(a, g, MINT, 28)
        line(a, h, CORAL, 28)
        run(a, south, (u * 1.4) % 1, WHITE)
        run(a, core, (u * 1.4) % 1, WHITE)
        put(a, 490, 280, "北は半蔵門線", 100, CORAL, seg(u, 0.3, 0.42))
        put(a, 490, 995, "南は銀座線", 100, MINT, seg(u, 0.02, 0.14))
        top(a, "両側を受け持つ", 165, WHITE, seg(u, 0.5, 0.65))
    return a


def hanzomon_north(j, u):
    if j != 2:
        return hanzomon_map(u, j)
    a = blank()  # 混んだ銀座線の横に、もう 1 本
    q = seg(u, 0.3, 0.55)
    for y, c, name, x in ((560, MINT, "銀座線", 60), (960, CORAL, "半蔵門線", 60 - 1000 * (1 - q))):
        line(a, [(0, y + 10), (1080, y + 10)], GREY if y < 900 else mix(CORAL, BG, 0.5), 14, halo=False)
        box(a, x, y - 220, x + 860, y - 10, c)
        for k in range(4):
            box(a, x + 30 + 205 * k, y - 190, x + 205 + 205 * k, y - 70, BG)
        if y < 900 or q >= 1:
            put(a, 60, y - 275, name, 92, c, 1, "l")
    move_ = seg(u, 0.58, 0.9)
    for i in range(16):  # 半分の人が、新しい線へ移る
        x0, y0 = 115 + 50 * i + 7 * math.sin(i * 5), 490 + 3 * math.sin(u * 40 + i)
        if i % 2:
            y0 += 400 * seg(move_, i / 32, i / 32 + 0.5)
        person(a, x0, y0, 0.72, WHITE)
    top(a, "混んだ線を助ける", 160, WHITE, seg(u, 0.1, 0.25))
    note(a, SKETCH, 60, 1046)
    return a


# ---- ゆりかもめ
def spiral(cx=430, r_=250, base=880, lift=300, sq=0.32):
    """横から見た輪の模式図。左から来て、手前から 1 周して、上の段で右へ抜ける。画面の点と、真下の海面の点を返す。"""
    w = [(x, 0.0, 0.10 * (x + 60) / (cx + 60)) for x in np.linspace(-60, cx, 30)]
    w += [(cx + r_ * math.sin(t), 1 - math.cos(t), 0.10 + 0.90 * t / (2 * math.pi)) for t in np.linspace(0, 2 * math.pi, 100)[1:]]
    w += [(x, 0.0, 1.0) for x in np.linspace(cx, 1140, 40)[1:]]
    w = np.array(w)
    sea = base - w[:, 1] * r_ * sq
    return np.stack([w[:, 0], sea - 40 - lift * w[:, 2]], 1), np.stack([w[:, 0], sea], 1)


def spiral_scene(a, u, f=1.0):
    waves(a, 760, u)
    p, s = spiral()
    n = len(p)
    for i in sorted(range(4, n, 9), key=lambda i: s[i][1]):  # 支える柱
        if i <= f * n:
            line(a, [p[i], s[i]], GREY, 12, halo=False)
    line(a, p, CORAL, 34, f)
    return p


def yurikamome_map(u, j):
    near = j == 4
    area = (139.7515, 35.6342, 139.7612, 35.6405) if near else (139.7505, 35.6290, 139.7745, 35.6455)
    cam = drift(fit(*area, (60, 260, 930, 1000)), u, 0.04)
    a = ground("rm-bay", cam)
    p, st, g = xy(cam, rail("rm-yurikamome")), stations("rm-yurikamome"), xy(cam, shape("rm-yurikamome")["ring"])
    line(a, p, CORAL, 34 if near else 26)
    if j == 0:
        way = p[(p[:, 1] > 230) & (p[:, 0] < 1000)]
        coach(a, *along(way, 0.03 + 0.93 * u), 0.62, WHITE)
        pin(a, xy(cam, st["芝浦ふ頭"]), "芝浦ふ頭駅", 45, 0, 92, WHITE, 1, 24)
        put(a, 660, 830, "レインボー", 90, WHITE)
        put(a, 660, 925, "ブリッジ", 90, WHITE)
        put(a, 300, 890, "海", 130, ICE)
        pulse(a, g.mean(0), u, WHITE, 100)
        top(a, "なぜ1周する？", 175)
    else:
        lo, hi = g.min(0), g.max(0)
        y = (lo[1] + hi[1]) / 2
        q = seg(u, 0.08, 0.4)
        c = (lo[0] + hi[0]) / 2
        w = (hi[0] - lo[0]) / 2 - 24
        arrow(a, (c, y), (c - w, y), WHITE, 16, q)
        arrow(a, (c, y), (c + w, y), WHITE, 16, q)
        run(a, g, (u * 1.3) % 1, WHITE)
        number(a, u, 270, "m", 120, 200, CORAL, pre="約", end=0.4)
        put(a, 170, 930, "海", 130, ICE)
        put(a, c, y - 95, "直径", 110, WHITE)
    return a


def yurikamome_loop(j, u):
    if j in (0, 4):
        return yurikamome_map(u, j)
    a = blank()
    if j == 1:
        p = spiral_scene(a, u, grow(u, 0, 0.5))
        if u > 0.5:
            coach(a, *along(p, 0.03 + 0.9 * (u - 0.5) / 0.5), 0.6, WHITE)
        top(a, "ゆるい坂で上る", 165, CORAL, seg(u, 0.15, 0.3))
    elif j == 2:  # 高さは 1 m を 9 px で描く
        waves(a, 930, u)
        z = lambda m: 930 - 9 * m  # noqa: E731
        for x0 in (640, 940):
            box(a, x0 - 24, z(66), x0 + 24, 960, GREY)
        t = np.linspace(0, 1, 40)
        line(a, np.stack([640 + 300 * t, z(64) + 90 * np.sin(np.pi * t)], 1), GREY, 10, halo=False)
        box(a, 540, z(51), 1080, z(48), HIGH)
        for x0 in (60, 250):
            box(a, x0 - 14, z(19), x0 + 14, 960, GREY)
        box(a, 0, z(20), 330, z(17.5), CORAL)
        coach(a, (40 + 190 * u, z(20) - 6), (50 + 190 * u, z(20) - 6), 0.9, WHITE)
        q = seg(u, 0.35, 0.65)
        line(a, [(330, z(50)), (540, z(50))], WHITE, 8, 1, DASH, False)
        arrow(a, (430, z(20)), (430, z(50.5)), WHITE, 24, q)
        put(a, 330, z(62), "30mほど", 130, CORAL, seg(u, 0.45, 0.58))
        top(a, "橋の高さ 約50m", 160, HIGH)
    elif j == 3:
        box(a, 0, 1000, 1080, 1080, mix(GREEN, BG, 0.35))
        k = seg(u, 0.42, 0.6)
        line(a, [(0, 420), (1080, 420)], GREY, 8, 1, DASH, False)
        steep, soft = np.array([(80, 985), (420, 420)], float), np.array([(80, 985), (960, 420)], float)
        line(a, steep, CORAL if k <= 0 else mix(CORAL, BG, 0.45), 30, grow(u, 0, 0.2))
        put(a, 60, 310, "まっすぐ", 100, CORAL if k <= 0 else GREY, 1, "l")
        if k <= 0:
            coach(a, *along(steep, 0.12 + 0.45 * abs(math.sin(u * 9))), 0.9, WHITE)
        else:
            line(a, soft, MINT, 30, max(k, 0.03))
            put(a, 930, 830, "回る", 130, MINT, seg(u, 0.5, 0.6), "r")
            if k >= 1:
                coach(a, *along(soft, 0.08 + 0.8 * (u - 0.6) / 0.4), 0.9, WHITE)
        top(a, "まっすぐでは急な坂" if u < 0.42 else "回って坂を長く", 150, CORAL if u < 0.42 else MINT)
    elif j == 5:
        p = spiral_scene(a, u)
        y = 430
        for x0 in (150, 760, 960):
            line(a, [(x0, y), (x0, 800)], GREY, 14, halo=False)
        line(a, [(0, y), (1080, y)], HIGH, 34, halo=False)
        for i in range(3):
            car(a, -100 + 1280 * ((u * 1.5 + i / 3) % 1), y - 10, 0.8, WHITE)
        run(a, p, (u * 1.2) % 1, WHITE)
        put(a, 60, 285, "首都高速", 100, HIGH, 1, "l")
        put(a, 640, 960, "ゆりかもめ", 100, CORAL)
        top(a, "首都高速は回らない", 150, WHITE, seg(u, 0.35, 0.5))
    else:  # 見た人への問い。らせんの坂を上る車
        t = np.linspace(0, 6 * math.pi, 260)
        p = np.stack([360 + 270 * np.cos(t), 940 - 540 * t / t[-1] + 75 * np.sin(t)], 1)
        box(a, 0, 980, 1080, 1080, mix(GREEN, BG, 0.35))
        box(a, 325, 330, 395, 985, GREY)
        line(a, p, HIGH, 34)
        g = cut(p, 0, max(0.02, min(u, 0.98)))[-1]
        car(a, g[0], g[1] + 4, 0.8, CORAL)
        ask(a, 830, 640, 330, WHITE, 1, u)
        top(a, "回って上る道は？", 160)
    note(a, SKETCH, 60, 1046)
    return a
