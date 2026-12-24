"""造られなかった地下鉄。根拠は projects/_ideas/unbuilt-subways/research/findings.md。"""

import csv

from kit import *

C_KAWA = "川崎市「川崎縦貫高速鉄道線整備事業」の資料"
S_KAWA = "川崎市の資料　https://www.city.kawasaki.jp/500/page/0000111452.html"

WORKS = {
    "sendai-hiroshima": dict(
        title="仙台には地下鉄があるのに、もっと大きな広島にはなぜ無い？",
        sub="仙台市と広島市 ｜ 1975〜2014年",
        head="広島になぜ無い？",
        lines=[
            ("仙台には地下鉄があるのに、もっと大きな広島には、なぜ無いのでしょう？", "仙台にはある地下鉄|広島になぜ無い？", "模式図 ／ 県の形：国勢調査"),
            ("広島市は、地下の路線は、お金がかかりすぎると、考えたからです。", "広島市の判断は|お金がかかりすぎる", "広島市の資料"),
            ("国の審議会は、はじめ、2つの街の両方に、地下鉄をすすめました。", "はじめは|2つの街に計画", "国土交通省「日本鉄道史」・国会会議録"),
            ("開く前の人口は、仙台が70万人、広島は104万人でした。", "1985年の人口|広島が多かった", "国勢調査（1985年、当時の市の範囲）"),
            ("仙台は、地盤のよさも助けて、1キロ160億円で造れました。", "仙台は1km160億円|良い地盤が助けた", "仙台市交通局の市史 ／ 模式図"),
            ("では、広島では、地下鉄の代わりに、何が街の足になったでしょうか？", "広島の街の足は|何になった？", "模式図"),
        ],
        basis=["1、3", "2 の広島 (市の資料「膨大な事業費を要することから」、2014 年「投資効果は低いため」)", "1 (日本鉄道史)、4 (同じ年度に諮った)", "3 (1985 年、当時の市域。仙台 700,254 人、広島 1,044,118 人。いまの市域の仙台は 857,335 人)。2020 年は walk_share.csv (広島 1,201,229 人、仙台 1,093,933 人)", "4、5、6 (約 160 億円、「地盤が良かったこと」)", "問い。surviving-tram-cities の広島の回で答える"],
        note="1985 年の人口は、二次の表から取った数。公開の前に e-Stat の国勢調査で確かめる。仙台の 160 億円は開業のころの値段",
        description=f"""仙台市には、1987年に地下鉄が開きました。広島市にも、同じころ国の審議会が地下鉄をすすめましたが、市の地下鉄は造られていません。広島市は、地下を走る路線について、ばく大な事業費がかかることを、事業にしていない理由に挙げました。

1985年の国勢調査では、仙台市が70万人、広島市が104万人でした（当時の市の範囲。いまの範囲に組み替えると、仙台市は86万人です）。2020年の国勢調査でも、広島市は約120万人で、約109万人の仙台市より大きな街です。仙台市交通局は、南北線を1km約160億円で造れた理由の1つに、地盤が良かったことを挙げています。広島には、地下を走る駅がまったく無いわけではなく、アストラムラインの本通と県庁前のあいだは地下です。西広島から本通までの区間は、2014年の時点で、廃止にせず、あとで考え直すとされました。

出典・素材
広島市の資料 https://www.city.hiroshima.lg.jp/_res/projects/default_project/_page_/001/016/989/25538.pdf
国土交通省「日本鉄道史」 https://www.mlit.go.jp/common/000218983.pdf
国会会議録 https://kokkai.ndl.go.jp/txt/108705267X00319790301/87
仙台市交通局 https://www.kotsu.city.sendai.jp/
人口　国勢調査（総務省統計局）
{S_PREF}""",
    ),
    "kawasaki-permit": dict(
        title="川崎市の地下鉄は、国の許可が出たのになぜ造られなかった？",
        sub="神奈川県川崎市 ｜ 2001〜2018年",
        head="許可が出たのになぜ？",
        lines=[
            ("川崎市の地下鉄は、国の許可まで出たのに、なぜ、造られなかった？", "国の許可が出たのに|なぜ造られない？", "模式図"),
            ("川崎市が、市のお金の負担が大きいと、判断したからです。", "川崎市の判断は|市の負担が大きい", C_KAWA),
            ("計画は、新百合ヶ丘から元住吉まで、15.4キロの線でした。", "新百合ヶ丘と元住吉|15.4kmに10駅", f"川崎市の資料 ／ {OSM} ／ 市の形：国勢調査"),
            ("地下鉄を造るお金は、あわせて、5226億円の見込みでした。", "総額5226億円|1kmで約339億円", C_KAWA),
            ("市民に聞くと、延期が40パーセントで、いちばん多い答えでした。", "2003年の市民の声|最多は延期の40%", "川崎市の市民1万人アンケート（2003年）"),
            ("計画は、2018年に終わりました。あなたの街なら、造りますか？", "2018年に計画は終了|あなたの街なら？", C_KAWA),
        ],
        basis=["2 の川崎", "2 の川崎 (市「本市の財政の負担が大きい」)", "2 の川崎 (2001 年 5 月の許可、15.4 km、10 駅)", "2 の川崎 (5,226 億円、339 億円)", "2 の川崎 (延期 40.0、中止 32.9、推進 15.8、わからない 11.2)。親の点検で市のページと一致", "2 の川崎 (2018 年 3 月に廃止)"],
        note="横浜市営地下鉄 3 号線が川崎市内へ延びる計画が、別にある。公開のときに、開業や計画の状況を確かめる",
        description=f"""川崎市は、2001年5月に、新百合ヶ丘から元住吉までの地下鉄（川崎縦貫高速鉄道線）を造る許可を国から受けました。15.4km、10駅で、事業費は5,226億円でした。2003年の市民1万人アンケートでは、延期が40.0%、中止が32.9%、推進が15.8%でした。市は着工を延ばし、2018年3月に計画を廃止しました。市の財政の負担が大きいことなどが理由です。

地図の駅の位置は、市の図と、いまの交差点や施設から決めたおよその場所で、線は駅をまっすぐ結びました。2005年に、武蔵小杉を通る案へ変わっています。川崎市内へは、横浜市営地下鉄を新百合ヶ丘まで延ばす計画が別にあります。

出典・素材
{S_KAWA}
事業費と距離　https://www.city.kawasaki.jp/500/cmsfiles/contents/0000111/111452/taiouhoushinshiryo.pdf
市の財政の負担　https://www.city.kawasaki.jp/980/cmsfiles/contents/0000067/67733/270716machi1-1.pdf
駅のおよその位置　{S_OSM}
{S_PREF}""",
    ),
}


def tunnel(a, y0, y1, u, color=ICE, ground_color=BROWN):
    """地面の下の断面。y0 が地面、y1 がトンネルの真ん中。"""
    box(a, 0, y0, 1080, 1080, mix(ground_color, BG, 0.45))
    line(a, [(0, y0), (1080, y0)], GREEN, 16, halo=False)
    line(a, [(0, y1), (1080, y1)], BG, 150, halo=False)
    line(a, [(0, y1 + 56), (1080, y1 + 56)], GREY, 9, halo=False)
    if color:
        train(a, 1080 * u, y1 + 52, 0, 1.0, color)


def coins(a, x, y, n, q=1.0, w=62):
    """金貨の山。下から n 枚。"""
    for i in range(int(n * q)):
        cv2.ellipse(a, (int(x), int(y - 17 * i)), (w, 19), 0, 0, 360, rgb(mix(HIGH, BROWN, 0.35 if i % 2 else 0.05)), -1, cv2.LINE_AA)
        cv2.ellipse(a, (int(x), int(y - 17 * i)), (w, 19), 0, 0, 360, rgb(BROWN), 3, cv2.LINE_AA)


@lru_cache(1)
def plan():
    rows = csv.DictReader(open(IDEAS / "unbuilt-subways/trial/plan_stations.csv").readlines()[1:])
    return [(x["station"], float(x["lon"]), float(x["lat"])) for x in rows if x["city"] == "川崎市"]


def sendai_hiroshima(j, u):
    if j == 0:
        cam = drift(fit(130.6, 32.6, 142.4, 40.6, (40, 120, 950, 1000)), u, 0.05)
        a = land(cam, {"宮城県": MINT, "広島県": CORAL})
        s, h = xy(cam, (140.88, 38.26)), xy(cam, (132.46, 34.39))
        pin(a, s, "", 0, 0, q=1, r_=24)
        pin(a, h, "", 0, 0, q=1, r_=24)
        put(a, s[0] - 40, s[1] - 50, "仙台", 120, MINT, 1, "r")
        put(a, h[0] + 60, h[1] - 120, "広島", 120, CORAL)
        ask(a, h[0] + 60, h[1] - 330, 280, WHITE, seg(u, 0.35, 0.5), u)
        pulse(a, h, u, CORAL)
        return a
    a = blank()
    if j == 1:
        tunnel(a, 720, 880, u, None)
        for i in range(5):
            building(a, 110 + 190 * i, 712, 120, (220, 330, 260, 380, 240)[i], GREY)
        cross(a, 490, 880, 66, CORAL, seg(u, 0.3, 0.45))
        for i in range(5):
            coins(a, 110 + 190 * i, 700, 28, seg(u, 0.06 * i, 0.06 * i + 0.4))
        put(a, 490, 130, "お金がかかりすぎる", 98, CORAL)
        run(a, np.array([(40, 940), (930, 940)]), u, WHITE)
        return a
    if j == 2:
        for i, (n, c) in enumerate((("仙台", MINT), ("広島", CORAL))):
            y = 330 + 420 * i
            q = seg(u, 0.05 + 0.2 * i, 0.4 + 0.2 * i)
            put(a, 60, y - 90, n, 140, c, 1, "l")
            put(a, 930, y - 90, "計画", 110, WHITE, seg(q, 0.7, 1), "r")
            line(a, [(70, y + 60), (930, y + 60)], c, 18, max(q, 0.02), DASH)
            for k in range(7):
                if q > k / 6.2:
                    dot(a, 80 + 140 * k, y + 60, 22, WHITE)
            run(a, np.array([(70, y + 60), (930, y + 60)]), (u * 1.4) % 1, WHITE)
        put(a, 490, 100, "1975年", 130, WHITE)
        return a
    if j == 3:
        vbars(a, u, [("仙台", 70, "70万人", MINT), ("広島", 104, "104万人", CORAL)], top=340, size=130, word=120, width=280, end=0.45)
        put(a, 490, 110, "1985年", 150, WHITE)
        for k in range(6):
            person(a, (900 * u + 160 * k) % 920 + 30, 878, 0.6, WHITE)
        return a
    if j == 4:
        tunnel(a, 640, 800, u, ICE)
        for i in range(4):
            tree(a, 80 + 90 * i, 632, 0.9)
            building(a, 560 + 110 * i, 632, 84, (170, 240, 130, 200)[i], GREY)
        number(a, u, 160, "億円", 250, 300, MINT, end=0.45)
        put(a, 60, 85, "1kmあたり", 88, WHITE, 1, "l")
        put(a, 490, 960, "良い地盤", 120, WHITE, seg(u, 0.5, 0.65))
        return a
    for i in range(6):
        building(a, 90 + 160 * i, 760, 120, (260, 380, 200, 330, 290, 220)[i], LAND, mix(HIGH, BG, 0.5 + 0.35 * math.sin(u * 11 + i)))
    box(a, 0, 760, 1080, 900, mix(LAND, BG, 0.5))
    x = 100 + 800 * u
    for d in (1, 2, 3):
        dot(a, x - 150 * d + 150, 830, 58, mix(MINT, BG, 0.3 * d - 0.3), 0)
    ask(a, x, 830, 110, WHITE, 1, u)
    put(a, 490, 170, "広島の街の足は？", 112, WHITE)
    note(a)
    return a


def kawasaki_permit(j, u):
    a = blank()
    if j == 0:
        box(a, 190, 150, 790, 690, HIGH)
        for i in range(4):
            line(a, [(260, 260 + 70 * i), (720 - 90 * (i % 2), 260 + 70 * i)], GREY, 14, halo=False)
        q = seg(u, 0.1, 0.25)
        if q:
            ring(a, 640, 570, 90 + 60 * (1 - q), CORAL, 16)
            put(a, 640, 570, "許可", 76, CORAL, q)
        box(a, 0, 780, 1080, 1080, mix(BROWN, BG, 0.45))
        line(a, [(0, 780), (1080, 780)], GREEN, 16, halo=False)
        line(a, [(60, 920), (930, 920)], WHITE, 14, max(0.02, seg(u, 0.25, 0.8)), DASH)
        put(a, 490, 920, "地下鉄が無い", 110, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 1:
        # 天秤。右が下がる
        t = 0.24 * seg(u, 0.1, 0.45) + 0.02 * math.sin(u * 18)
        c, s = math.cos(t), math.sin(t)
        L, R = (490 - 330 * c, 420 - 330 * s), (490 + 330 * c, 420 + 330 * s)
        line(a, [(490, 400), (490, 960)], GREY, 24, halo=False)
        box(a, 330, 940, 650, 980, GREY)
        line(a, [L, R], WHITE, 20, halo=False)
        for x, y in (L, R):
            for d in (-110, 110):
                line(a, [(x, y), (x + d, y + 230)], GREY, 6, halo=False)
            box(a, x - 130, y + 228, x + 130, y + 250, HIGH)
        train(a, L[0] + 10, L[1] + 226, 0, 0.75, ICE)
        for d in (-65, 65):
            coins(a, R[0] + d, R[1] + 212, 11)
        put(a, 230, 130, "地下鉄", 120, ICE)
        put(a, 720, 130, "負担", 150, CORAL)
        return a
    if j == 2:
        cam = drift(fit(139.45, 35.46, 139.80, 35.65, (30, 230, 960, 900)), u, 0.05)
        a = land(cam)
        city(a, cam, "神奈川県", "川崎市", mix(ICE, LAND, 0.6), 1, WHITE)
        p = np.array([xy(cam, s[1:]) for s in plan()])
        q = seg(u, 0.1, 0.55)
        line(a, p, CORAL, 17, max(q, 0.02))
        for i, c in enumerate(p):
            if q >= i / 9 - 0.01:
                dot(a, *c, 20, WHITE)
        put(a, max(p[0][0], 260), p[0][1] - 85, "新百合ヶ丘", 88, WHITE)
        put(a, p[-1][0] + 90, p[-1][1] + 95, "元住吉", 88, WHITE, seg(u, 0.45, 0.6))
        put(a, 60, 110, "15.4km", 180, CORAL, seg(u, 0.3, 0.45), "l")
        run(a, p, seg(u, 0.55, 1), ICE) if u > 0.55 else None
        put(a, 60, 960, "川崎市", 110, ICE, 1, "l")
        return a
    if j == 3:
        number(a, u, 5226, "億円", 240, 330, CORAL)
        for i in range(15):
            coins(a, 80 + 59.5 * i, 860, 17, seg(u, 0.03 * i, 0.03 * i + 0.25), 27)
        put(a, 490, 470, "1kmで約339億円", 104, WHITE, seg(u, 0.45, 0.6))
        line(a, [(50, 890), (940, 890)], GREY, 10, halo=False)
        train(a, 100 + 780 * u, 990, 0, 0.8, ICE)
        return a
    if j == 4:
        hbars(a, u, [("延期", 40.0, "40%", CORAL), ("中止", 32.9, "33%", ICE), ("推進", 15.8, "16%", MINT)], 170, 280, h=120, size=110, word=92, end=0.55)
        for k in range(8):
            person(a, 90 + 112 * k, 1035 - 8 * max(0, math.sin(u * 24 - k)), 0.72, (WHITE, HIGH)[k % 2])
        return a
    tunnel(a, 560, 760, u, None)
    for i in range(6):
        house(a, 100 + 158 * i, 552, 0.85, HIGH, (CORAL, GREEN)[i % 2])
    line(a, [(0, 760), (1080, 760)], WHITE, 10, 1, DASH)
    for k in range(5):
        dot(a, 100 + (195 * k + 500 * u) % 860, 760, 15, MINT)
    put(a, 490, 170, "あなたの街なら？", 112, WHITE)
    quiz_y = 960
    for i, n in enumerate(("造る", "造らない")):
        on = int(u * 6) % 2 == i
        box(a, 60 + 440 * i, quiz_y - 80, 470 + 440 * i, quiz_y + 80, mix(MINT, BG, 0.35) if on else LAND)
        put(a, 265 + 440 * i, quiz_y, n, 96, WHITE)
    return a
