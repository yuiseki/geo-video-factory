"""造られなかった群馬県の沼田ダム。根拠は projects/_ideas/if-numata-dam/research/findings.md。"""

from kit import *
from moving import numata_water

C_PLAN = "産業計画会議 第8次勧告（1959年）"
C_CALC = f"{C_PLAN}と地理院タイルの標高から計算"
S_PLAN = f"""計画の数字　産業計画会議 第8次勧告「東京の水は利根川から」（1959年） https://criepi.denken.or.jp/intro/recom/recom_08.pdf
標高　{S_GSI}（標高タイル）を加工"""
relief("numata", 138.94, 36.56, 139.13, 36.72, high=1300)

WORKS = {
    "numata-station-underwater": dict(
        title="もしも群馬県の沼田ダムができていたら、沼田駅は水の何メートル下？",
        sub="群馬県沼田市 ｜ 造られなかったダム",
        head="駅は何メートル下？",
        lines=[
            ("もしも、群馬の沼田ダムができていたら、沼田駅は水の何メートルした？", "沼田ダムがあったら|沼田駅は何m下？", C_CALC),
            ("およそ42メートルです。いまの地図に、計画の湖を重ねました。", "水面から駅まで|およそ42メートル", C_CALC),
            ("湖の広さは、長野県の諏訪湖の、2倍近くになる計算です。", "湖の広さは|諏訪湖の2倍近く", C_CALC + " ／ 国土地理院"),
            ("でも、台地の上の市役所は、水面より39メートルも上です。", "市役所は台地の上|水より39m高い", C_CALC),
            ("ためる水は、日本一の徳山ダムより、3割以上多い計画でした。", "水の量は日本一の|徳山ダムより上", C_PLAN + " ／ 水資源機構"),
            ("では、そんなに大きなダムは、なぜ造られなかったのでしょうか？", "大きな沼田ダム|なぜ造られない？", "模式図"),
        ],
        basis=["1 節 堤の位置と満水位", "2 節 駅 沼田 333 m、満水位 375 m (差 42 m)", "2 節 2,416 ha (12.81 km2 の諏訪湖の 1.89 倍。諏訪湖は lake-suwa-depth の lakes.csv)", "2 節 沼田市役所 414 m (差 39 m)", "3 節 沼田 9.0 億 m3、徳山 6.6 億 m3、1.36 倍", "もう 1 本で答える"],
        note="北海道沼田町の沼田ダムとは別。題に群馬県を残す。",
        description=f"""群馬県の利根川に計画され、造られなかった沼田ダムの話です。1959年の案では、満水の水面が標高375mでした。いまの地図に重ねると、標高およそ333mの沼田駅は42m下、414mの市役所は39m上になります。

堤の位置は計画の図から読んだおよその位置で、湖は標高のデータから計算しました。広さはおよそ24平方kmです。計画の文書には22平方kmと27平方kmの2つの数字があります。水の量は総貯水容量で、沼田ダムの計画が約9.0億立方m、徳山ダムが6.6億立方mです。いまの町の位置に重ねた比べ方で、ダムができていれば、駅や町は別の場所へ移る計画でした。

出典・素材
{S_PLAN}
徳山ダム　水資源機構
諏訪湖の広さ　国土地理院 湖沼調査 ／ 形　{S_OSM}""",
    ),
    "numata-why-not-built": dict(
        title="日本一になるはずだった沼田ダムは、なぜ造られなかった？",
        sub="群馬県沼田市 ｜ 1959〜1972年",
        head="なぜ造られない？",
        lines=[
            ("日本一になるはずだった沼田ダムは、なぜ、造られなかったのでしょうか？", "日本一の沼田ダム|なぜ造られない？", "模式図"),
            ("沈む家が多すぎて、とても無理だと、国の大臣が判断したからです。", "沈む家が多すぎて|大臣が無理と判断", "国会会議録 1972年10月9日 参議院建設委員会"),
            ("計画の文書でも、移る家は、2200軒から2500軒ありました。", "移る家は|2200〜2500軒", C_CALC),
            ("沈む土地の対策などのお金は、ダムの工事の、3倍を超える計算でした。", "土地の対策などは|工事費の3倍以上", C_PLAN),
            ("雨の中で開いた反対の大会には、2500人が集まったそうです。", "雨の中の大会に|2500人", "国会会議録 1959年11月25日"),
            ("では、東京の水のために、ほかの場所で移った家は、何軒でしょうか？", "東京の水のために|移った家は何軒？", "模式図"),
        ],
        basis=["前提。1 節 (9.0 億 m3) と 3 節 (徳山ダム 6.6 億 m3 が日本一)", "4 節 1972 年 木村武雄大臣。手元の会議録の本文で「二千六百戸」「不可能と判断」を読み直した", "1 節 2,200 戸 (p4、p5) と 2,500 戸程度 (p29)", "4 節 費用。親が紙面で確認 (109.59 億円と 380 億円)", "4 節 会議録 103304149X00319591125。手元の本文で「雨の中を二千五百人」を読み直した", "dam-submerged-homes で答える"],
        note="北海道沼田町の沼田ダムとは別。dam-submerged-homes の tokyo-water-homes の前に出すと、問いがつながる。",
        description=f"""群馬県の利根川に計画された沼田ダムは、水の量で日本一になるはずのダムでした（総貯水容量の計画が約9.0億立方m。いま日本一の徳山ダムは6.6億立方m）。1972年に、建設大臣の木村武雄が国会で、多くの家が沈むので「不可能と判断する」と答え、計画は止まりました。

移る家の数は、1959年の案の中に2,200戸と2,500戸の2つの数字があります。大臣は1972年に、2,600戸と聞き、あとで4,000戸以上と聞いたと話しています。380億円には、観光、用地と住宅、鉄道と道路の付け替えなどが入ります。地元には賛成の声もありました。大会の人数は、国会での議員の発言によります。湖の形は、計画の図から読んだおよその堤の位置と標高から計算しました。

出典・素材
{S_PLAN}
大臣の答弁と大会の人数　国会会議録検索システム https://kokkai.ndl.go.jp/txt/106914149X00319721009/65 https://kokkai.ndl.go.jp/txt/103304149X00319591125/2""",
    ),
}


@lru_cache(None)
def data():
    d = json.loads((HERE / "out/data/if-numata-dam-lake.json").read_text())
    return [np.array(g) for g in d["lake"]], d["sec"]


STATION, HALL = 139.0357, 139.0445


def section(u, water=1.0):
    """北緯 36.645 度の断面。横は東西約 7 km、縦は 270〜480 m (高さを強調)。"""
    a = blank()
    s = [(x, h) for x, h, _ in data()[1] if 139.018 <= x <= 139.070]
    X = lambda v: 1080 * (v - 139.018) / 0.052  # noqa: E731
    Y = lambda h: 940 - (h - 300) * 4.2  # noqa: E731
    if water > 0:
        lv = Y(310 + 65 * water)
        waves(a, lv, u, WATER, 8)
    poly(a, [(0, 1080)] + [(X(x), Y(h)) for x, h in s] + [(1080, 1080)], BROWN)
    return a, X, Y


def station(a, x, y, s=1.0):
    box(a, x - 95 * s, y - 80 * s, x + 95 * s, y, HIGH)
    poly(a, [(x - 120 * s, y - 78 * s), (x + 120 * s, y - 78 * s), (x + 80 * s, y - 125 * s), (x - 80 * s, y - 125 * s)], CORAL)
    box(a, x - 22 * s, y - 55 * s, x + 22 * s, y, BG)


def dam(a, u, color=GREY, ghost=False):
    """谷をせき止める堤を、正面から。"""
    poly(a, [(0, 330), (200, 420), (420, 960), (660, 960), (880, 420), (1080, 330), (1080, 1080), (0, 1080)], GREEN)
    p = [(205, 430), (875, 430), (660, 955), (420, 955)]
    if ghost:
        line(a, p + p[:1], WHITE, 12, dash=DASH, halo=False)
    else:
        poly(a, p, color)
        for y in range(500, 940, 70):
            k = (y - 430) / 525
            line(a, [(205 + 215 * k, y), (875 - 215 * k, y)], mix(color, BG, 0.3), 6, halo=False)


def numata_station_underwater(j, u):
    if j in (0, 1):  # 数字と地図の形が一緒に動く冒頭 (moving.py)
        return numata_water(j, u)
    if j in (0, 1, 3):
        a, X, Y = section(u, seg(u, 0, 0.5) if j == 0 else 1)
        top = Y(375)
        sx, sy = X(STATION), Y(333)
        station(a, sx, sy, 0.8)
        hx, hy = X(HALL), Y(414)
        if j != 1:
            building(a, hx + 60, hy + 4, 120, 130, HIGH)
        if j == 0:
            put(a, sx + 10, sy + 75, "沼田駅", 100, WHITE)
            put(a, 60, 120, "ダムができたら", 120, WHITE, 1, "l")
            ask(a, 150, 480, 300, WHITE, seg(u, 0.2, 0.35), u)
        elif j == 1:
            arrow(a, (sx - 130, top + 6), (sx - 130, sy), CORAL, 20, seg(u, 0.1, 0.4))
            number(a, u, 42, "m下", 210, 280, CORAL, pre="約", end=0.45)
            put(a, sx + 10, sy + 75, "沼田駅", 100, WHITE)
            put(a, 940, 1000, "水面は標高375m", 84, ICE, seg(u, 0.5, 0.62), "r")
        else:
            arrow(a, (hx - 50, top - 6), (hx - 50, hy + 8), MINT, 18, seg(u, 0.1, 0.35))
            put(a, hx + 60, hy - 200, "市役所", 116, WHITE)
            put(a, 60, 120, "水面より39m上", 126, MINT, seg(u, 0.25, 0.4), "l")
            put(a, sx + 10, sy + 75, "沼田駅", 92, GREY)
        note(a, "高さは強調", 60, 1040) if j != 1 else None
        return a
    if j == 2:
        a = blank()
        k = 1080 / 26.0  # 1 km あたりの画素
        def at(g, cx, cy, x, y):
            c = math.cos(math.radians(cy))
            return np.stack([x + (g[:, 0] - cx) * 111.32 * c * k, y - (g[:, 1] - cy) * 110.95 * k], 1)
        lake = data()[0][0]
        q = seg(u, 0.02, 0.35)
        poly(a, at(lake, (lake[:, 0].min() + lake[:, 0].max()) / 2, (lake[:, 1].min() + lake[:, 1].max()) / 2, 320, 560), MINT, q)
        suwa = max((g for n, g in lakes() if n == "諏訪湖"), key=len)
        poly(a, at(suwa, *suwa.mean(0), 760, 560), ICE, seg(u, 0.2, 0.45))
        put(a, 300, 120, "沼田ダム", 120, MINT)
        put(a, 770, 330, "諏訪湖", 110, ICE)
        put(a, 490, 970, "2倍近い広さ", 140, WHITE, seg(u, 0.45, 0.6))
        b = 60 + 200 * ((u * 2) % 1)
        line(a, [(620, 830), (620 + 5 * k, 830)], GREY, 10, halo=False)
        dot(a, 620 + 5 * k * (b - 60) / 200, 830, 13, WHITE, 0)
        put(a, 620 + 2.5 * k, 775, "5km", 72, GREY)
        return a
    if j == 4:
        a = blank()
        vbars(a, u, [("徳山ダム", 6.6, "6.6億トン", GREY), ("沼田ダム", 9.0, "9億トン", MINT)], 860, 300, 330, 104, 92, 0, 0.5)
        put(a, 490, 90, "ためる水の量", 100, WHITE)
        for x, v in ((265, 6.6), (715, 9.0)):
            h = 560 * v / 9 * seg(u, 0, 0.5)
            line(a, [(x - 150 + 30 * i, 860 - h * 0.55 + 12 * math.sin(i + u * 25)) for i in range(11)], WATER, 14, halo=False)
        note(a, "沼田ダムは計画の値", 60, 1020)
        return a
    a = blank()
    dam(a, u, ghost=True)
    ask(a, 540, 660, 380, WHITE, 1, u)
    put(a, 490, 150, "幻の沼田ダム", 144, WHITE)
    for i in range(3):
        f = (u * 0.8 + i / 3) % 1
        dot(a, 540 + 16 * math.sin(f * 9), 970 + 110 * f, 14, ICE, 0)
    return a


def numata_why_not_built(j, u):
    if j == 0:
        a = blank()
        q = 1 - seg(u, 0.35, 0.65)
        dam(a, u, ghost=True)
        if q > 0:
            b = a.copy()
            dam(b, u)
            cv2.addWeighted(b, q, a, 1 - q, 0, a)
        waves(a, 1000, u, WATER)
        put(a, 490, 130, "日本一の", 124, WHITE)
        put(a, 490, 275, "沼田ダム", 150, MINT)
        ask(a, 540, 690, 340, WHITE, seg(u, 0.5, 0.65), u)
        return a
    if j == 1:
        a = blank()
        lv = 960 - 560 * seg(u, 0, 0.5)
        for i in range(20):
            house(a, 120 + 185 * (i % 5), 500 + 150 * (i // 5), 0.85, HIGH, CORAL)
        b = a.copy()
        waves(b, lv, u, WATER)
        cv2.addWeighted(b, 0.62, a, 0.38, 0, a)
        put(a, 490, 110, "沈む家が多すぎる", 108, WHITE)
        put(a, 490, 270, "大臣「不可能」", 126, CORAL, seg(u, 0.45, 0.58))
        return a
    if j == 2:
        cam = drift(fit(138.965, 36.575, 139.10, 36.70, (20, 60, 960, 1050)), u, 0.06)
        a = ground("numata", cam)
        for g in data()[0]:
            poly(a, xy(cam, g), ICE, 0.85 * seg(u, 0, 0.35))
            line(a, xy(cam, g), WHITE, 5, seg(u, 0, 0.5), halo=False)
        put(a, 490, 120, "2200〜2500軒", 130, CORAL, seg(u, 0.3, 0.42))
        put(a, 490, 960, "計画の湖", 124, ICE, seg(u, 0.1, 0.25))
        return a
    if j == 3:
        a = blank()
        put(a, 60, 110, "計画の費用", 116, WHITE, 1, "l")
        hbars(a, u, [("ダムの工事", 110, "110億円", GREY), ("土地の対策など", 380, "380億円", CORAL)], 300, 330, h=130, size=88, word=70, end=0.5)
        x = 60 + 870 * ((u * 1.3) % 1)
        if u > 0.45:
            house(a, min(x, 860), 812, 0.75, HIGH, BG)
        return a
    if j == 4:
        a = blank()
        rng = np.random.default_rng(4)
        for x, y, v in rng.random((90, 3)):
            yy = (y + u * (2.2 + v)) % 1 * 1080
            line(a, [(x * 1080, yy), (x * 1080 - 8, yy + 42)], WATER, 5, halo=False)
        for r_ in range(3):
            for i in range(6 - r_ % 2):
                x, y = 110 + 170 * i + 85 * (r_ % 2), 700 + 165 * r_ - 7 * abs(math.sin(u * 12 + i + r_))
                person(a, x, y, 1.0, [GREY, HIGH, WHITE][r_])
                t = np.linspace(math.pi, 2 * math.pi, 30)
                poly(a, np.stack([x + 78 * np.cos(t), y - 135 + 62 * np.sin(t)], 1), [CORAL, MINT, ICE][(i + r_) % 3])
        number(a, u, 2500, "人", 280, 270, MINT, end=0.4)
        put(a, 490, 90, "反対の大会", 104, WHITE)
        return a
    a = blank()
    tap(a, u)
    put(a, 60, 120, "東京の水のために", 104, WHITE, 1, "l")
    for i in range(3):
        house(a, 560 + 150 * i, 930, 0.95, HIGH, CORAL if int(u * 9) % 3 == i else GREY)
    ask(a, 730, 580, 330, WHITE, seg(u, 0.05, 0.2), u)
    return a


def tap(a, u, x=250, y=420, s=1.0):
    """水道の蛇口と落ちるしずく。"""
    box(a, x - 190 * s, y - 45 * s, x + 90 * s, y + 45 * s, GREY)
    poly(a, [(x + 30 * s, y - 45 * s), (x + 110 * s, y - 45 * s), (x + 150 * s, y), (x + 150 * s, y + 130 * s), (x + 60 * s, y + 130 * s), (x + 60 * s, y + 45 * s)], GREY)
    box(a, x - 30 * s, y - 120 * s, x + 5 * s, y - 45 * s, GREY)
    box(a, x - 105 * s, y - 150 * s, x + 80 * s, y - 110 * s, CORAL)
    for i in range(3):
        f = (u * 2.4 + i / 3) % 1
        yy = y + (160 + 420 * f) * s
        dot(a, x + 105 * s, yy, 24 * s, ICE, 0)
        poly(a, [(x + 82 * s, yy - 8 * s), (x + 128 * s, yy - 8 * s), (x + 105 * s, yy - 52 * s)], ICE)
