"""戦争のために止められた鉄道。根拠は projects/_ideas/wartime-removed-railways/research/findings.md。"""

import csv

from kit import *

C_MIKI = "三木理史の論文（奈良大学紀要50号、2022年）"
C_YAMA = "山崎志郎の論文（東京都立大学、2022年改訂）"
S_MIKI = "三木理史「第二次世界大戦末期の資材転用と鉄軌道休廃止」 https://nara-u.repo.nii.ac.jp/record/708/"
S_YAMA = "山崎志郎「戦時交通動員計画と鉄道事業」 https://www.biz.tmu.ac.jp/wp-content/uploads/sites/9/2021/10/RP-31_Yamazaki_ver.2.pdf"

WORKS = {
    "takao-cable": dict(
        probe="",
        title="東京の高尾山のケーブルカーは、なぜ5年以上も止まった？",
        sub="東京都の高尾山 ｜ 1944年〜1949年",
        head="なぜ5年以上も？",
        lines=[
            ("東京の高尾山のケーブルカーは、なぜ、5年以上も止まった？", "高尾山のケーブルカー|なぜ5年以上も？", "模式図"),
            ("戦争のために、線路や設備の鉄を、集めることになったからです。", "戦争のために|鉄を集めた", C_MIKI),
            ("高尾山だけではなく、全国で22のケーブルカーが止まりました。", "全国で22の|ケーブルカーが停止", f"{C_MIKI} ／ {C_PREF}"),
            ("天橋立の会社は、世の中が落ち着いたら、また走らせたいと書きました。", "天橋立の会社の願い|また走らせたい", "国立公文書館の資料 ／ 模式図"),
            ("22のうち18は、戦争のあとに戻りました。高尾山もその1つです。", "22のうち18が|戦争のあとに戻る", f"{C_MIKI} ほか"),
            ("戻らなかった4つの山は、どこにあったか、分かりますか？", "戻らなかった4つ|どこの山？", "模式図"),
        ],
        basis=["research/lines.csv 70 行 (1944-02-11 から 1949-10-16)", "国の決まり / ケーブルカー", "ケーブルカー (21 区間と比叡山で 22)", "trivia.md 5 章 (天橋立の申請書)", "答え (ケーブルカー 22 件、戻った 18)", "ケーブルカー (愛宕山、朝熊山、中国稲荷山、箸蔵。答えは概要欄)"],
        note="",
        description=f"""高尾山のケーブルカーは、1944年2月に止まり、1949年10月に戻りました。戦争のために、線路や設備の鉄が集められた時期です。全国では22の区間が止まり、18が戻りました（1つは一部だけ）。戻らなかった4つは、愛宕山（京都府）、朝熊山（三重県）、中国稲荷山（岡山県）、箸蔵（徳島県）です。

22には、線路をはがす前に戦争が終わった所や、線路が残った所も含みます。天橋立の会社の申請書には「将来時局安定シ運輸営業ヲ開始シ得ベキ時期」が来たら免許を、と書かれています。戻った日の一部は、二次資料によります。

出典・素材
{S_MIKI}
天橋立の申請書　国立公文書館 https://www.digital.archives.go.jp/file/3374643
{S_PREF}""",
    ),
    "rails-melted": dict(
        probe="",
        title="戦争中に国鉄が止めた線の線路、溶かす鉄になったのは何パーセント？",
        sub="国鉄の止めた線 ｜ 1943年度",
        head="溶かされた？",
        lines=[
            ("戦争中に国鉄が止めた線の線路。溶かす鉄になったのは、何パーセント？", "国鉄が止めた線の線路|溶かされたのは？", "模式図"),
            ("1943年度は、2パーセントほど。ほとんどは使い直しです。", "くず鉄は約2％|ほとんどは再利用", f"{C_YAMA} ／ 止めた線の分"),
            ("兵庫県の有馬線の線路は、近くの篠山線を造るのに使う計画でした。", "有馬線の線路は|篠山線に使う計画", f"{C_MIKI} ／ 位置は目安 ／ {C_PREF}"),
            ("北海道の札沼線の線路は、樺太へ運ばれたと国会で語られました。", "北海道の札沼線は|樺太へ", "国会会議録（1951年3月26日 参議院） ／ 模式図"),
            ("南の島の鉄道のために、私鉄の鉄も7400トン集められました。", "私鉄からは7400トン|南の島の鉄道のため", C_MIKI),
            ("あなたが乗る電車の線路は、どこから来たと、思いますか？", "あなたの街の線路は|どこから来た？", "模式図"),
        ],
        basis=["はがしたレールの行き先 (9,961 t のうちくず鉄 181 t、1.8 %)", "はがしたレールの行き先", "はがしたレールの行き先 (有馬線は篠山線へ)", "国会の声 (1951-03-26)", "はがしたレールの行き先 (セレベス向け約 7,400 t)", "問いかけ"],
        note="島や樺太へ着いたとは言わない。",
        description=f"""1943年度に、国鉄が止めた線から集めた9,961トンのうち、くず鉄になったのは181トン（1.8%）でした。残りの9,780トンは、別の線路などに使うために回されました。駅の側線などを含めた国鉄全体では、123,130トンのうち28.8%がくず鉄です。1944年度と、私鉄の割合は分かりません。

有馬線（三田〜有馬）は、当時の国の内部の表で、篠山線の建設に回すとされています。南の島は、セレベス島（いまのインドネシアのスラウェシ島）です。集めた線路が島や樺太に着いたかどうかは、確かめられていません。

出典・素材
{S_YAMA}
{S_MIKI}
国会会議録検索システム https://kokkai.ndl.go.jp/txt/101015261X03219510326/55
{S_PREF}""",
    ),
}


@lru_cache(1)
def cable():
    p = IDEAS / "wartime-removed-railways/research/lines.csv"
    return [((float(x["lon1"]), float(x["lat1"])), x["戻り"] != "戻らない") for x in csv.DictReader(open(p)) if x["種類"] == "ケーブルカー"]


def cablecar(a, x, y, s=1.0, color=CORAL, deg=30):
    """坂にいるケーブルカー。(x, y) は線路の上の真ん中。"""
    t = math.radians(-deg)
    co, si = math.cos(t), math.sin(t)
    f = lambda *p: np.array([(x + s * (u * co - v * si), y + s * (u * si + v * co)) for u, v in p])  # noqa: E731
    poly(a, f((-110, -18), (110, -18), (110, -110), (-110, -110)), color)
    for k in (-1, 0, 1):
        poly(a, f((k * 68 - 24, -92), (k * 68 + 24, -92), (k * 68 + 24, -52), (k * 68 - 24, -52)), BG)
    for k in (-66, 66):
        dot(a, *f((k, -10))[0], 14 * s, WHITE, 0)


def rail(a, x, y, w=300, color=GREY, deg=0.0, s=1.0):
    """線路の鉄を 1 本。横から見た形。"""
    t = math.radians(deg)
    co, si = math.cos(t), math.sin(t)
    for v, h, k in ((-22, 14, 1.0), (0, 30, 0.985), (22, 12, 1.0)):
        p = [(-w / 2 * k, v - h / 2), (w / 2 * k, v - h / 2), (w / 2 * k, v + h / 2), (-w / 2 * k, v + h / 2)]
        c = mix(color, BG, 0.35) if v == 0 else color
        poly(a, [(x + s * (p0 * co - q * si), y + s * (p0 * si + q * co)) for p0, q in p], c)


def slope(a, color=GREEN):
    poly(a, [(0, 960), (260, 900), (900, 420), (1080, 330), (1080, 1080), (0, 1080)], color)
    line(a, [(200, 905), (900, 412)], GREY, 14, halo=False)
    for x, y, s in ((960, 420, 1.3), (840, 620, 1.0), (640, 760, 1.2), (420, 930, 1.0), (930, 720, 1.2)):
        tree(a, x, y, s, mix(GREEN, BG, 0.35))


def takao_cable(j, u):
    if j == 0:
        a = blank()
        slope(a)
        q = seg(u, 0, 0.3)
        x = 330 + 250 * q
        cablecar(a, x, 905 - (x - 200) * 0.704 - 2, 1.15, CORAL, 35)
        put(a, 60, 110, "東京の高尾山", 116, WHITE, 1, "l")
        ask(a, 230, 480, 380, WHITE, 1, u)
        put(a, 700, 960, "5年以上も停止", 88, WHITE, seg(u, 0.3, 0.45))
        return a
    if j == 1:
        a = blank()
        put(a, 490, 110, "鉄を集める", 160, WHITE)
        for i in range(9):
            q = seg(u, 0.06 * i, 0.06 * i + 0.2)
            c, k = i % 3, i // 3
            x1, y1 = 180 + 300 * c, 930 - 80 * k
            if q > 0:
                rail(a, x1, -80 + (y1 + 80) * q + 260 * (1 - q), 275, GREY if i % 2 else HIGH, 18 * (1 - q))
        dot_y = 560 + 12 * math.sin(u * 20)
        put(a, 490, dot_y, "戦争のために", 128, CORAL, seg(u, 0.3, 0.45))
        return a
    if j == 2:
        cam = drift(fit(130.6, 32.4, 140.9, 37.2, (0, 200, 980, 960)), u, 0.05)
        a = land(cam)
        for i, (p, back) in enumerate(cable()):
            q = seg(u, 0.02 + 0.018 * i, 0.08 + 0.018 * i)
            dot(a, *xy(cam, p), 19 * max(q, 0.05), CORAL)
        t = xy(cam, (139.267, 35.631))
        pulse(a, t, u, WHITE, 44)
        put(a, 940, t[1] - 130, "高尾山", 104, WHITE, 1, "r")
        put(a, 60, 150, f"{round(22 * seg(u, 0.02, 0.45))}", 270, CORAL, 1, "l")
        put(a, 60, 990, "ケーブルカーが止まる", 90, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        box(a, 90, 70, 890, 1010, HIGH)
        put(a, 490, 180, "天橋立の会社", 116, WHITE)
        line(a, [(180, 270), (800, 270)], GREY, 9, halo=False)
        for i, (t, s) in enumerate((("世の中が", 118), ("落ち着いたら", 118), ("また走らせたい", 108))):
            put(a, 490, 380 + 150 * i, t, s, MINT if i == 2 else WHITE, seg(u, 0.08 + 0.12 * i, 0.2 + 0.12 * i))
        x = 230 + 460 * (0.5 + 0.5 * math.sin(u * 7 - 1.5))
        line(a, [(150, 985), (830, 800)], GREY, 12, halo=False)
        cablecar(a, x, 985 - (x - 150) * 0.272 - 3, 0.8, CORAL, 15.2)
        return a
    if j == 4:
        a = blank()
        n = 18 * seg(u, 0.05, 0.48)
        for i in range(22):
            x, y = 120 + 148 * (i % 6), 400 + 155 * (i // 6)
            c = MINT if i < n else LAND
            cablecar(a, x, y + 35, 0.52, c, 20)
        put(a, 60, 160, f"{round(n)}", 280, MINT, 1, "l")
        put(a, 940, 110, "22のうち", 110, WHITE, 1, "r")
        put(a, 940, 250, "戻った", 110, MINT, 1, "r")
        k = int(u * 26) % 18
        ring(a, 120 + 148 * (k % 6), 400 + 155 * (k // 6), 74, WHITE, 6)
        return a
    a = blank()
    for i in range(4):
        x, y = 260 + 450 * (i % 2), 470 + 400 * (i // 2)
        on = int(u * 12) % 4 == i
        mountain(a, x, y, 400, 270, mix(GREEN, WHITE, 0.25) if on else GREEN)
        put(a, x, y - 105, "？", 200 if on else 170, WHITE)
    put(a, 490, 110, "戻らなかった4つ", 114, WHITE)
    put(a, 490, 965, "どこの山？", 150, CORAL)
    return a


def ship2(a, x, y, s=1.0):
    ship(a, x, y, s, WHITE, CORAL)
    for i in range(3):
        rail(a, x - 5 * s, y - 60 * s - 16 * s * i, 150, GREY, 0, s * 0.5)


def rails_melted(j, u):
    if j == 0:
        a = blank()
        box(a, 560, 330, 900, 900, BROWN)
        poly(a, [(560, 335), (900, 335), (830, 200), (630, 200)], BROWN)
        box(a, 630, 620, 830, 900, BG)
        for i in range(5):
            h = 120 + 60 * abs(math.sin(u * 20 + i * 1.3))
            poly(a, [(640 + 38 * i, 895), (680 + 38 * i, 895), (660 + 38 * i, 895 - h)], CORAL)
        for i in range(4):
            rail(a, 270, 880 - 82 * i, 400, GREY if i % 2 else HIGH)
        q = seg(u, 0.1, 0.8)
        rail(a, 230 + 260 * q, 520 + 190 * q, 380, GREY, 24 * q)
        line(a, [(0, 912), (1080, 912)], GREY, 12, halo=False)
        put(a, 60, 150, "？％", 220, WHITE, 1, "l")
        put(a, 490, 1000, "溶かされた鉄は？", 100, WHITE)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.4)
        for i in range(100):
            x, y = 75 + 44 * (i % 20), 430 + 82 * (i // 20)
            c = CORAL if i < 2 else mix(LAND, MINT, min(max(q * 120 - i, 0) / 20, 1))
            box(a, x - 17, y - 33, x + 17, y + 33, c)
        put(a, 60, 160, "約2％", 230, CORAL, 1, "l")
        put(a, 60, 325, "くず鉄", 84, CORAL, 1, "l")
        put(a, 490, 900, "ほとんどは使い直し", 100, MINT, seg(u, 0.35, 0.5))
        k = 2 + int(u * 40) % 98
        box(a, 75 + 44 * (k % 20) - 17, 430 + 82 * (k // 20) - 33, 75 + 44 * (k % 20) + 17, 430 + 82 * (k // 20) + 33, WHITE)
        return a
    if j == 2:
        cam = drift(fit(134.85, 34.66, 135.55, 35.16, (0, 60, 980, 1020)), u, 0.05)
        a = land(cam, {"兵庫県": mix(LAND, MINT, 0.25)})
        p, q = xy(cam, [(135.228, 34.886), (135.247, 34.797)]), xy(cam, [(135.178, 35.055), (135.34, 35.07)])
        g = seg(u, 0.1, 0.45)
        line(a, p, GREY, 20, 1, DASH if g > 0.3 else None)
        line(a, q, MINT, 20, max(g, 0.01))
        s, e = p.mean(0) + [40, -40], q.mean(0) + [40, 50]
        arrow(a, s, e, WHITE, 18, g)
        f = (u * 1.8) % 1
        c = s + (e - s) * f
        rail(a, c[0] + 60, c[1], 110, HIGH)
        put(a, p.mean(0)[0] - 50, p.mean(0)[1] + 20, "有馬線", 120, WHITE, 1, "r")
        put(a, 490, q.mean(0)[1] - 100, "篠山線", 120, MINT, seg(u, 0.2, 0.35))
        put(a, 60, 960, "兵庫県", 110, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        waves(a, 690, u, WATER, 14)
        poly(a, [(-20, 700), (0, 610), (170, 590), (260, 700), (300, 1080), (-20, 1080)], GREEN)
        poly(a, [(800, 1080), (830, 700), (900, 600), (1080, 580), (1080, 1080)], GREEN)
        ship2(a, 330 + 330 * u, 700 + 8 * math.sin(u * 20), 1.35)
        put(a, 60, 470, "北海道", 120, WHITE, 1, "l")
        put(a, 940, 470, "樺太", 120, WHITE, 1, "r")
        put(a, 490, 130, "札沼線の線路", 140, MINT)
        put(a, 490, 920, "国会での話", 112, WHITE)
        note(a, y=1040)
        return a
    if j == 4:
        a = blank()
        number(a, u, 7400, "トン", 190, 250, CORAL)
        n = 15 * seg(u, 0.05, 0.5)
        for i in range(15):
            if i < n:
                k = 0 if i < 5 else 1 if i < 9 else 2 if i < 12 else 3 if i < 14 else 4
                c = i - (0, 5, 9, 12, 14)[k]
                rail(a, 170 + 160 * c + 80 * k, 760 - 78 * k + 3 * math.sin(u * 24 + i), 150, GREY if (c + k) % 2 else HIGH)
        line(a, [(40, 806), (940, 806)], GREY, 12, halo=False)
        put(a, 490, 930, "南の島の鉄道のため", 100, WHITE)
        return a
    a = blank()
    poly(a, [(430, 380), (550, 380), (1000, 1080), (-20, 1080)], LAND)
    for i in range(11):
        t = ((i + u * 5) % 11) / 11
        y = 380 + 700 * t**2
        w = 55 + 390 * (y - 380) / 700
        line(a, [(490 - w, y), (490 + w, y)], BROWN, max(4, int(28 * t)), halo=False)
    for d in (-1, 1):
        line(a, [(490 + 38 * d, 380), (490 + 300 * d, 1080)], HIGH, 24, halo=False)
    for x, h in ((90, 200), (220, 130), (770, 150), (890, 230)):
        building(a, x, 480, 110, h, GREY, MINT)
    put(a, 490, 110, "この線路は", 130, WHITE)
    put(a, 490, 720, "どこから？", 180, MINT)
    return a
