"""「台」と「谷」の付く地名の高さ。根拠は projects/_ideas/valley-place-names/research/findings.md。"""

from kit import *

C_NAME = f"町名：デジタル庁「アドレス・ベース・レジストリ」 ／ {C_GSI}"
S_NAME = """町の名前と場所　デジタル庁「アドレス・ベース・レジストリ」 https://www.digital.go.jp/policies/base_registry_address
標高　国土地理院の標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html"""
HOW = "町ごとに、国のデータにある代表の点を1つ取り、その点と周り1キロの円の中の土地の高さを比べました。代表の点は、名前のもとになった場所とは限りません。周りより低いことは、災害の危険が大きいという意味ではありません。"

WORKS = {
    "dai-names": dict(
        title="「台」の付く町は、何割が周りより高い所にある？",
        sub="全国の「台」の付く町 ｜ 1768の町",
        head="本当に高い所？",
        lines=[
            ("名前に台が付く町は、何割が、周りより高い所にあるのでしょう？", "「台」の付く町|何割が高い所？", C_NAME),
            ("3つに2つです。周り1キロの中で、高いほうの半分に入りました。", "3つに2つは|高いほうに入る", C_NAME),
            ("221の漢字で比べると、高い所にいちばん多い字が、台でした。", "221の漢字の中で|台が1位", C_NAME),
            ("2位は丘。丘の付く町も、3つに2つが、高いほうでした。", "2位は「丘」|やはり3つに2つ", C_NAME),
            ("ただし例外もあります。東京都足立区の小台は、標高1メートルです。", "例外もある|足立区小台は1m", C_NAME),
            ("では、名前に山が付く町は、何割が、周りより高いでしょう？", "「山」の付く町は|何割が高い？", C_NAME),
        ],
        basis=["結果", "結果 (下半分にある割合33.3％。relief.parquetから数え直して一致)", "結果 (件数300以上の221字で1位)", "結果 (丘は下半分35.0％)", "結果 (外れの例、小台1.0m)", "結果 (山は下半分50.4％、つまり半分)"],
        note="最後の問いの答えは、およそ5割。",
        description=f"""全国の約11万2千の町と大字のうち、名前に「台」の付く1768の町を調べました。周り1キロの円の中で、高いほうの半分に入ったのは約67％です。全部の町では約45％なので、「台」の付く町は、はっきり高い所にあります。「丘」の付く1433の町は約65％でした。漢字の順位は、300以上の町の名前に使われている221の字で比べました。

{HOW}

出典・素材
{S_NAME}""",
    ),
    "tani-names": dict(
        title="「谷」の付く町は、なぜ「台」の付く町より標高が高い？",
        sub="全国の「谷」と「台」の付く町",
        head="谷のほうが高い？",
        lines=[
            ("谷の付く町は、なぜ、台の付く町より、標高が高いのでしょう？", "谷の付く町は|台の町より高い", C_NAME),
            ("谷の付く町は山あいに多く、台の付く町は、平野のふちに多いからです。", "谷は山あいに|台は平野のふちに", C_NAME),
            ("真ん中の町の標高は、谷が97メートル、台が52メートルです。", "真ん中の町の標高|谷97m 台52m", C_NAME),
            ("でも、周り1キロと比べると、谷の町の6割は、低いほうです。", "周りと比べると|谷の6割は低い側", C_NAME),
            ("東京の四谷は反対で、谷なのに、周り1キロの中で高いほうです。", "東京の四谷は逆|周りより高い", C_NAME),
            ("では、あなたの町の名前は、土地の高さと、合っているでしょうか？", "あなたの町の名前|高さと合う？", SKETCH),
        ],
        basis=["結果 (海抜では谷のほうが高い)", "結果 (谷の地名は山あい、台の地名は平野の縁)", "結果 (中央値 96.7mと52.4m。数え直して一致)", "結果 (下半分58.8％)", "結果 (四谷の代表点は周り1kmの上位8％)", "次の問い"],
        note="",
        description=f"""全国の約11万2千の町と大字のうち、「谷」の付く3057と、「台」の付く1768を比べました。標高の中央値は、谷が約97メートル、台が約52メートルです。谷の字は「周りより低い」ことを言い、「海から見て低い」ことを言っているのではなさそうです。周り1キロの円の中で低いほうの半分に入ったのは、谷の付く町の約59％、台の付く町の約33％でした。

{HOW} 地形の絵は模式図です。

出典・素材
{S_NAME}""",
    ),
}


def plate(a, x, y, text, s=1.0, color=MINT, q=1.0):
    """町名の札 (電柱や塀に付いている縦長の札)。"""
    if q <= 0:
        return
    w, h = 105 * s, 40 * s + 98 * s * len(text)
    box(a, x - w / 2 - 7, y - h / 2 - 7, x + w / 2 + 7, y + h / 2 + 7, WHITE)
    box(a, x - w / 2, y - h / 2, x + w / 2, y + h / 2, mix(color, BG, 0.45))
    size = int(92 * s)
    for i, c in enumerate(text):
        put(a, x, y - h / 2 + 60 * s + (h - 120 * s) * (i / max(len(text) - 1, 1)) if len(text) > 1 else y, c, size, WHITE, q)


def hill_y(x):
    """なだらかな丘の高さ (画面の y)。"""
    return 860 - 330 * np.exp(-(((np.asarray(x, float) - 600) / 230) ** 2)) - 60 * np.exp(-(((np.asarray(x, float) - 120) / 160) ** 2))


def hill(a, color=GREEN):
    x = np.linspace(0, 1080, 200)
    poly(a, np.vstack([np.stack([x, hill_y(x)], 1), [(1080, 1080), (0, 1080)]]), color)


def big(a, x, y, c, s=1.0, color=MINT):
    """漢字 1 字の大きな札。"""
    box(a, x - 130 * s, y - 130 * s, x + 130 * s, y + 130 * s, mix(color, BG, 0.4))
    put(a, x, y, c, int(210 * s), WHITE)


def dai_names(j, u):
    a = blank()
    if j == 0:
        hill(a)
        big(a, 220, 190, "台", 1.15)
        put(a, 400, 250, "の付く町", 116, WHITE, 1, "l")
        for i, x in enumerate((90, 300, 480, 600, 720, 880)):
            house(a, x, float(hill_y(x)) + 14, 0.85 + 0.06 * math.sin(u * 16 + i))
        ask(a, 895, 440, 230, WHITE, seg(u, 0.2, 0.35), u)
        note(a)
        return a
    if j == 1:
        put(a, 490, 120, "3つに2つ", 200, MINT, seg(u, 0.3, 0.45))
        for i in range(3):
            q = seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i)
            x, up = 175 + 310 * i, i < 2
            top = 560 if up else 860
            top = 860 - (860 - top) * q
            poly(a, [(x - 150, 990), (x - 95, top), (x + 95, top), (x + 150, 990)], GREEN if up else HIGH)
            house(a, x, top, 1.0 + 0.05 * math.sin(u * 18 + i), WHITE if up else GREY, MINT if up else CORAL)
            if q >= 1:
                put(a, x, top - 190, "高い" if up else "低い", 108, MINT if up else CORAL)
        note(a, SKETCH, 60, 1024)
        return a
    if j == 2:
        kan = "緑丁赤出坂山岡高沢原田本中上野口谷川浜湯熊滝奥寒浦砂海島松竹梅西東南北大小新古下石木水金池平和森林宮寺神津崎"
        q = seg(u, 0.35, 0.5)
        for i in range(56):
            x, y = 80 + 116 * (i % 8), 330 + 112 * (i // 8)
            if q > 0 and 180 < x < 800 and 330 < y < 950:  # 札の下になる字は描かない
                continue
            c = kan[i % len(kan)]
            on = int(u * 40) % 56 == i
            put(a, x, y, c, 84, GREY if not on else WHITE, 1)
        put(a, 60, 120, "221の漢字で", 100, WHITE, 1 - q, "l")
        if q > 0:
            put(a, 60, 120, "高い所に多い字", 84, WHITE, q, "l")
            box(a, 230, 380, 750, 900, mix(MINT, BG, 0.45))
            put(a, 490, 570, "台", 330, WHITE, q)
            put(a, 490, 825, "1位", 120, WHITE, q)
        ring(a, 490, 570, 195 + 9 * math.sin(u * 22), MINT, 8) if q >= 1 else None
        return a
    if j == 3:
        put(a, 490, 110, "周りより高い町の割合", 84, WHITE)
        vbars(a, u, [("台", 66.7, "67％", MINT), ("丘", 65.0, "65％", GREEN), ("全部の町", 44.5, "45％", GREY)], top=330, size=130, word=100, end=0.55)
        for i in range(2):
            tree(a, 340 + 300 * i, 880, 0.62 + 0.05 * math.sin(u * 20 + i))
        return a
    if j == 4:
        waves(a, 830, u)
        poly(a, [(300, 1080), (330, 795), (1080, 795), (1080, 1080)], GREEN)
        plate(a, 590, 545, "小台", 1.6, CORAL)
        line(a, [(590, 745), (590, 795)], GREY, 22)
        for x in (760, 890):
            house(a, x, 797, 0.9)
        number(a, u, 1, "m", 190, 330, CORAL, end=0.3, x=250)
        arrow(a, (250, 360), (250, 790), CORAL, 18, seg(u, 0.3, 0.6))
        put(a, 800, 200, "足立区", 116, WHITE)
        note(a, SKETCH, 930, 1022, "r")
        return a
    mountain(a, 620, 1000, 860, 560, GREEN)
    big(a, 210, 210, "山", 1.25, CORAL)
    put(a, 400, 280, "の付く町", 116, WHITE, 1, "l")
    for i in range(5):
        f = (u * 0.7 + i / 5) % 1
        house(a, 230 + 380 * f, 1000 - 540 * f, 0.6)
    put(a, 640, 850, "何割？", 170, WHITE)
    ask(a, 850, 500, 260, WHITE, 1, u)
    return a


def slope_land(a):
    """左が平野、右が山。山あいに谷がある。"""
    x = np.array([0, 200, 260, 430, 470, 560, 640, 700, 760, 830, 900, 1080], float)
    y = np.array([940, 930, 850, 850, 905, 880, 700, 560, 690, 700, 420, 260], float)
    poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), GREEN)


def tani_names(j, u):
    a = blank()
    if j == 0:
        big(a, 215, 230, "谷", 1.35, CORAL)
        big(a, 760, 640, "台", 1.35, MINT)
        k = 14 * math.sin(u * 14)
        arrow(a, (215, 960), (215, 450 + k), CORAL, 26, max(seg(u, 0, 0.3), 0.3))
        arrow(a, (760, 1010), (760, 860 + k), MINT, 26, max(seg(u, 0, 0.3), 0.3))
        ask(a, 740, 260, 360, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        slope_land(a)
        house(a, 345, 850, 0.8)
        house(a, 795, 697, 0.7)
        q, r_ = seg(u, 0.5, 0.65), seg(u, 0.1, 0.25)
        put(a, 795, 200, "谷", 230, CORAL, r_)
        arrow(a, (795, 340), (795, 575), CORAL, 20, r_)
        put(a, 345, 430, "台", 230, MINT, q)
        arrow(a, (345, 560), (345, 720), MINT, 20, q)
        waves(a, 985, u)
        put(a, 60, 130, "山あい" if u < 0.5 else "平野のふち", 110, WHITE, 1, "l")
        note(a, SKETCH, 930, 1024, "r")
        return a
    if j == 2:
        put(a, 490, 110, "真ん中の町の標高", 100, WHITE)
        vbars(a, u, [("谷", 97, "97m", CORAL), ("台", 52, "52m", MINT)], top=390, size=170, word=130, width=280, end=0.5)
        ring(a, 265, 948, 80 + 6 * math.sin(u * 20), CORAL, 8)
        return a
    if j == 3:
        cells(a, u, 100, 59, CORAL, HIGH, 10, 40, 340, 690, 0.02, 0.4)
        number(a, u, 6, "割", 180, 330, CORAL, end=0.4, x=230, unit_size=170)
        put(a, 940, 190, "低いほう", 104, WHITE, 1, "r")
        x, y = 850, 700
        poly(a, [(740, 560), (800, 740), (900, 740), (965, 560), (965, 900), (740, 900)], GREEN)
        house(a, x, 742 + 6 * math.sin(u * 20), 0.55)
        put(a, 850, 830, "谷", 100, WHITE)
        return a
    if j == 4:
        x = np.linspace(0, 1080, 200)
        y = 900 - 330 * np.exp(-(((x - 420) / 260) ** 2))
        poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), GREEN)
        plate(a, 420, 330 + 6 * math.sin(u * 20), "四谷", 1.7, MINT)
        line(a, [(420, 540), (420, 572)], GREY, 20)
        put(a, 740, 160, "東京", 150, WHITE)
        put(a, 760, 420, "高い側", 140, MINT, seg(u, 0.4, 0.55))
        for i, p in enumerate((90, 640, 790, 900)):
            house(a, p, float(900 - 330 * math.exp(-(((p - 420) / 260) ** 2))) + 12, 0.65)
        arrow(a, (900, 800), (560, 640), MINT, 18, seg(u, 0.5, 0.8))
        note(a, SKETCH, 60, 1022)
        return a
    names = "台谷丘山窪沢"
    for i, c in enumerate(names):
        on = int(u * 12) % 6 == i
        x, y = 190 + 300 * (i % 3), 420 + 330 * (i // 3)
        big(a, x, y + 8 * math.sin(u * 14 + i), c, 1.0, MINT if on else GREY)
    put(a, 40, 130, "あなたの町は", 104, WHITE, 1, "l")
    ask(a, 860, 140, 230, WHITE, 1, u)
    return a
