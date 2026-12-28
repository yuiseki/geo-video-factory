"""高速道路の入口からの遠さ。根拠は projects/_ideas/farthest-from-expressway/research/findings.md。"""

from kit import *
from moving import gates_km

C_CALC = f"{OSM}・国土数値情報から計算"
C_MAP = f"{OSM}・国土数値情報から計算 ／ 県の形：国勢調査"
C_POP = f"{OSM}・国土数値情報・国勢調査から計算"
C_A = f"高速自動車国道の入口まで ／ {C_CALC}"
C_POPA = f"高速自動車国道の入口まで ／ {C_POP}"
C_LAW = "国土開発縦貫自動車道建設法（1957年）別表"
S_CALC = f"""道路の線と道のり　{S_OSM}
高速道路の種類　国土数値情報（高速道路時系列データ、2025年12月31日時点、国土交通省）を加工"""

WORKS = {
    "farthest-town": dict(
        title="高速道路の入口からいちばん遠い市町村は、何キロ離れている？",
        sub="全国の市町村 ｜ 入口までの道のり",
        head="何キロ離れている？",
        lines=[
            ("高速道路の入口から、いちばん遠い市町村は、何キロ離れている？", "高速の入口から|いちばん遠い町は", C_MAP),
            ("全国へつながる入口なら、稚内市。およそ180キロです。", "全国への入口なら|稚内市 180キロ", C_MAP),
            ("無料の離れた区間も入れると、羅臼ちょう。およそ120キロです。", "無料の区間も入れ|羅臼町 120キロ", C_MAP),
            ("1957年の法律で、稚内市は予定の終点の1つでした。", "1957年の法律で|予定の終点の1つ", C_LAW),
            ("高速自動車国道の入口からだと、本州の1位は青森県佐井村です。", "本州の1位は|青森県の佐井村", C_A),
            ("では、人口の半分は、高速道路の入口から、何キロ以内でしょう？", "日本の人の半分は|何キロ以内？", SKETCH),
        ],
        basis=["計算", "定義ごとの答え E と A (稚内市 180 km)、towns.csv 180.2 km", "定義 C と D (羅臼町 117 km。国道だけなら約130 kmなので、語りは約120)", "稚内市 (1957年の法律の別表。日本初の名神の尼崎〜栗東は1963年。予定路線の基準で、着工の決定ではない)",
               "地方ごとの1位 A (高速自動車国道の入口で佐井村 140 km)。towns.csv では、全国につながる網の E なら 114 km なので、条件を言う", "そのほかの数 (別の回で答える)"],
        note="道路の線は2026年8月31日の時点。その後の開通で順位が変わっていないかを、公開の前に見る",
        description=f"""市町村の役所から、高速道路のいちばん近い入口までの道のりを計算しました。1位は、数え方で変わります。全国につながる高速道路の入口なら、北海道の稚内市で約180km。ほかとつながっていない無料の区間の入口も数えると、北海道の羅臼町で約117kmです（国道だけを通る道のりなら約130km）。本州でいちばん遠いのは、高速自動車国道の入口で数えて、青森県の佐井村（約140km）です。

道路は2026年8月31日の地図です。橋で本土とつながらない島の市町村は、船が要るので入れていません。1957年の法律の表は、稚内市と釧路市を北海道の終点に挙げています（日本初の高速道路の開通は1963年）。表は、高速道路の予定の基準で、工事を決めた物ではありません。

出典・素材
{S_CALC}
法律　国土開発縦貫自動車道建設法（昭和32年）別表
{S_PREF}""",
    ),
    "half-of-people": dict(
        title="日本の人口の半分は、高速道路の入口から何キロ以内に住んでいる？",
        sub="全国の人口 ｜ 高速道路の入口",
        head="半分は何キロ以内？",
        lines=[
            ("日本の人口の半分は、高速道路の入口から、何キロ以内に住んでいる？", "人口の半分は|入口から何キロ？", C_POPA),
            ("答えは、およそ6キロ。高速自動車国道の入口までで、測りました。", "答えは約6キロ|道のりで測った", C_POP),
            ("都市高速や、無料の区間も入れると、およそ3.5キロに縮みます。", "都市高速も入れて|約3.5キロ", C_POP),
            ("20キロまで広げると、人口の9割以上が、その中に入ります。", "20キロ以内に|人口の9割以上", C_POPA),
            ("高速自動車国道の入口から100キロより遠い人も、約20万人です。", "100キロより遠い|約20万人", C_POPA),
            ("あなたの家から、いちばん近い高速道路の入口は、何キロ先ですか？", "あなたの家から|入口は何キロ？", SKETCH),
        ],
        basis=["そのほかの数", "そのほかの数 (A で 6.1 km)", "そのほかの数 (D で 3.5 km)", "rank.pkl のメッシュから計算し直した (A で 20 km 以内 92.3%)", "そのほかの数 (A で約20万人。D なら約4,700人なので、条件を言う)", "問い"],
        note="20キロ以内 92.3％は、企画の計算の結果 (1 km メッシュ) から、この担当が足し直した数",
        description=f"""日本の人口の半分は、高速道路の入口から、道のりで約6km以内に住んでいます。令和2年国勢調査の1kmメッシュの人口を使い、マスの真ん中から、いちばん近い入口までの道のりを計算しました。

約6km、20km以内の9割以上（約92％）、100kmより遠い約20万人は、高速自動車国道の入口で数えた値です。都市高速、本州四国の橋の道、無料の自動車専用道路なども入れると、半分の人は約3.5km以内に入ります。橋で本土とつながらない島の人は、人口の合計には入れ、入口までの距離は「届かない」としました。道路は2026年8月31日の地図です。

出典・素材
{S_CALC}
人口　令和2年国勢調査 1kmメッシュ（総務省統計局、e-Stat）を加工
{S_PREF}""",
    ),
}
WAKKANAI, RAUSU, SHIBETSU, MEMANBETSU = (141.673, 45.416), (145.19, 44.022), (142.397, 44.143), (144.157, 43.883)
HOKKAI = fit(139.4, 41.4, 145.9, 45.6, (40, 220, 950, 1010))


@lru_cache(1)
def net():
    return [np.array(p) for p in json.loads((HERE / "out/data/farthest-from-expressway-net.json").read_text())]


def ways(a, cam, color=GREY, w=6, q=1.0):
    for p in net():
        x = xy(cam, p)
        if x[:, 0].max() > 0 and x[:, 0].min() < 1080 and x[:, 1].max() > 0 and x[:, 1].min() < 1080:
            line(a, x, color, w, q, halo=False)


def gate(a, x, y, s=1.0, color=MINT, name=True):
    """高速道路の入口: 緑の案内板と、上り坂の道。"""
    for k in (-105, 105):
        box(a, x + (k - 9) * s, y - 250 * s, x + (k + 9) * s, y, GREY)
    box(a, x - 150 * s, y - 330 * s, x + 150 * s, y - 190 * s, "#2f8f78")
    if name:
        put(a, x, y - 260 * s, "入口", max(int(96 * s), 56), WHITE)


def ground_line(a, y=880):
    box(a, 0, y, 1080, 1080, LAND)
    box(a, 0, y + 45, 1080, y + 125, GREY)


def farthest_town(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        ways(a, cam, MINT, 6, max(seg(u, -0.4, 0.4), 0.02))
        put(a, 60, 130, "高速道路から", 116, MINT, 1, "l")
        put(a, 60, 280, "遠い町は？", 130, WHITE, 1, "l")
        ask(a, 790, 850, 330, WHITE, 1, u)
        return a
    if j in (1, 2):
        cam = drift(HOKKAI, u + j - 1, 0.03)
        a = land(cam)
        ways(a, cam, GREY, 8)
        c0, c1, n, v = ((WAKKANAI, SHIBETSU, "稚内市", 180), (RAUSU, MEMANBETSU, "羅臼町", 120))[j - 1]
        p, q = xy(cam, c0), xy(cam, c1)
        k = seg(u, 0.05, 0.45)
        line(a, [p, p + (q - p) * max(k, 0.01)], CORAL, 14, 1, DASH)
        dot(a, *q, 20, MINT)
        pulse(a, p, u, CORAL, 34)
        dot(a, *p, 18, CORAL)
        if j == 1:
            put(a, p[0] + 60, p[1] + 25, n, 112, CORAL, 1, "l")
            number(a, u, v, "km", 95, 170, WHITE, pre="約", end=0.45, x=370)
            put(a, q[0] + 45, q[1] + 10, "入口", 84, MINT, k, "l")
        else:
            put(a, p[0] - 60, p[1] - 135, n, 116, CORAL)
            number(a, u, v, "km", 95, 170, WHITE, pre="約", end=0.45, x=370)
            put(a, q[0] - 60, q[1] + 90, "入口", 84, MINT, k)
        note(a, "点線は目安。船が要る島は除く", 60, 1018)
        return a
    if j == 3:
        a = blank()
        box(a, 130, 60, 850, 1010, HIGH)
        put(a, 490, 175, "1957年の法律", 112, WHITE)
        for i in range(8):
            q = seg(u, 0.02 + 0.04 * i, 0.1 + 0.04 * i)
            line(a, [(200, 310 + 62 * i), (200 + (530 + 40 * (i % 2)) * max(q, 0.01), 310 + 62 * i)], GREY, 18, halo=False)
        q = seg(u, 0.4, 0.55)
        if q > 0:
            box(a, 170, 790 - 115 * q, 810, 790 + 115 * q, "#2f8f78")
        put(a, 490, 735, "高速の予定の終点", 74, WHITE, seg(u, 0.5, 0.6))
        put(a, 490, 840, "稚内市", 124, WHITE, seg(u, 0.55, 0.66))
        dot(a, 200 + 560 * seg(u, 0.6, 1), 950, 14, CORAL, 0)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "それぞれの1位", 116, WHITE)
        hbars(a, u, [("北海道 稚内市", 180, "180km", GREY), ("本州 青森県佐井村", 140, "140km", MINT), ("九州 熊本県苓北町", 90, "90km", GREY),
                     ("四国 高知県東洋町", 84, "84km", GREY)], 235, 205, h=72, size=88, word=58, end=0.8)
        note(a, "高速自動車国道の入口までの道のり", 490, 1015, "m")
        return a
    a = blank()
    ground_line(a, 840)
    gate(a, 800, 840, 1.0)
    for i in range(10):
        x = 60 + 62 * i
        person(a, x, 838 - 9 * abs(math.sin(u * 16 + i)), 1.05, MINT if i % 2 == 0 else GREY)
    put(a, 490, 130, "半分の人は", 130, WHITE)
    put(a, 440, 350, "何キロ以内？", 146, MINT)
    car(a, -60 + 900 * u, 945, 1.0)
    return a


def half_of_people(j, u):
    if j in (0, 1):  # 数字と地図の形が一緒に動く冒頭 (moving.py)
        return gates_km(j, u)
    if j == 0:
        a = blank()
        ground_line(a)
        gate(a, 820, 880, 1.0)
        for i in range(10):
            person(a, 70 + 64 * i, 878, 1.1, MINT if i < 5 else GREY)
        car(a, -60 + 1000 * u, 985, 1.1)
        put(a, 490, 120, "日本の人口の半分", 114, WHITE)
        put(a, 440, 330, "何キロ以内？", 150, MINT)
        ask(a, 480, 590, 200, WHITE, 1, u)
        return a
    if j in (1, 2):
        a = blank()
        ground_line(a)
        v = 6 if j == 1 else 3.5
        k = seg(u, 0.05, 0.45) if j == 1 else 1 - (2.5 / 6) * seg(u, 0.1, 0.45)
        x0, far = 130, 130 + 640
        x1 = x0 + 640 * k if j == 2 else far
        house(a, x0, 880, 1.2)
        gate(a, x1 + 70, 880, 0.85, name=False)
        line(a, [(x0, 800), (x0 + (x1 - x0) * (k if j == 1 else 1), 800)], CORAL, 20)
        if j == 1:
            number(a, u, 6, "km", 400, 380, MINT, pre="約")
            put(a, 490, 110, "人口の半分", 124, WHITE)
        else:
            now = 6 - 2.5 * seg(u, 0.1, 0.45)
            put(a, 690, 400, f"約{now:.1f}", 250, MINT, 1, "r")
            put(a, 715, 440, "km", 130, WHITE, 1, "l")
            put(a, 490, 110, "都市高速なども入れて", 90, WHITE)
        car(a, x0 + 60 + (x1 - x0 - 60) * (0.5 + 0.5 * math.sin(u * 8)), 985, 1.0)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 110, "入口から20キロ以内", 96, WHITE, 1, "l")
        for i in range(100):
            q = i < 92 * seg(u, 0.05, 0.6)
            person(a, 95 + 87 * (i % 10), 285 + 66 * (i // 10), 0.42, MINT if q else GREY)
        put(a, 490, 985, "人口の約92％", 136, MINT, seg(u, 0.55, 0.68))
        dot(a, 60 + 860 * u, 185, 9, WHITE)
        return a
    if j == 4:
        cam = drift(HOKKAI, u, 0.05)
        a = land(cam)
        ways(a, cam, GREY, 8)
        for i, (n, c) in enumerate((("稚内市", WAKKANAI), ("羅臼町", RAUSU))):
            p = xy(cam, c)
            pulse(a, p, u + i, CORAL, 34)
            dot(a, *p, 18, CORAL)
            put(a, p[0] + (60 if i == 0 else -30), p[1] + (0 if i == 0 else -100), n, 92, CORAL, 1, "l" if i == 0 else "m")
        put(a, 60, 90, "100キロより遠い", 104, WHITE, 1, "l")
        number(a, u, 20, "万人", 915, 230, CORAL, pre="約", x=440)
        return a
    a = blank()
    ground_line(a)
    house(a, 170, 880, 1.7)
    gate(a, 800, 880, 1.0)
    x = 290 + 380 * u
    car(a, x, 985, 1.15)
    put(a, 490, 130, "あなたの家から", 120, WHITE)
    put(a, 490, 320, "何キロ？", 190, MINT)
    ask(a, 460, 640, 260, WHITE, 1, u)
    return a
