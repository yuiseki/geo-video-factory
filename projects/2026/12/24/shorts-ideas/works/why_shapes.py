"""鉄道と道の「なぜこの形？」。根拠は projects/_ideas/why-shapes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, C_ROAD, S_RAIL, S_ROAD, coach, frame_of, shape

C_INO = "井野俊介（2012年）"
C_NIKKEI = "日本経済新聞（2011年10月12日）"
C_DOBO = "小野田滋「ドボ鉄169」"
C_JRW = "JR西日本「沿線点描」"
C_ENGARU = "遠軽町「旧遠軽町の沿革」"
C_KIN = "近畿日本鉄道「近鉄の歴史」"
C_MAIDO = "まいどなニュース"
C_KURU = "KURU KURA（2025年）"

WORKS = {
    "usui": dict(
        title="北陸新幹線は、なぜ高崎から軽井沢まで北へ大きく回る？",
        sub="群馬県と長野県 ｜ 北陸新幹線",
        head="なぜ北へ回る？",
        lines=[
            ("北陸新幹線は、なぜ、高崎から軽井沢まで、北へ大きく回る？", "高崎から軽井沢まで|なぜ北へ回る？", C_MAP),
            ("答えは、軽井沢へ登る坂を、尾根を使って、ゆるくするためです。", "答えは坂のため|尾根でゆるくする", f"{C_INO} ／ {C_GSI}"),
            ("まっすぐなら34キロ。線路は、42キロあります。", "まっすぐなら約34km|線路は約42km", f"{C_RAIL}から計測"),
            ("昔の線路は、谷ぞい。最後に、1キロで67メートル登る坂がありました。", "昔の線路は谷ぞい|最後に急な坂", f"{C_INO} ／ 模式図"),
            ("新幹線は、高崎の近くで尾根に上がり、長く、少しずつ登ります。", "新幹線は尾根へ|長く少しずつ登る", f"{C_INO} ／ 模式図"),
            ("それでも、1キロで30メートルの坂。車体を軽くして、登っています。", "それでも30mの坂|車体を軽くした", f"{C_INO} ／ 模式図"),
            ("では、新神戸駅が、トンネルとトンネルの間にあるのは、なぜ？", "では、新神戸駅は|なぜトンネルの間？", "模式図"),
        ],
        basis=["1. 北陸新幹線 (線路 42.0 km、直線 34.1 km)", "1. 北陸新幹線 (井野 p.22-23「高崎方面まで緩やかに高度を下げる稜線に鉄道を通す」)", "1. 北陸新幹線 (trial/01_paths.py)",
               "1. 北陸新幹線 (井野 p.23「横川から66.7‰という急勾配」)", "1. 北陸新幹線 (井野 p.23「稜線に沿って標高を稼ぎ」)", "1. 北陸新幹線 (井野 p.23「30‰までならば車体を軽くすることで実現が可能」)", "why-shapes/shinkobe が答える"],
        note="「それまでの最急の 2 倍」とは言わない (12‰は資料によって扱いがちがう)。軽井沢に駅を置いた政治の話はしない。",
        description=f"""北陸新幹線は、高崎駅を出ると北へふくらみ、安中榛名駅を通って軽井沢駅へ向かいます。2つの駅をまっすぐ結ぶと約34.1km、線路の形から測ると約42.0kmです。

谷にそって進む昔の信越本線は、横川駅から軽井沢駅まで、1kmで66.7m登る急な坂でした。新幹線は谷をさけ、高崎のほうへゆるやかに下る尾根を使います。尾根の線路で少しずつ高さをかせぎ、1kmで30mの坂におさえました。その坂を登るために、車体の軽い車両が開発されました。

坂の図は、高さを大きく描いた模式図です。まっすぐの線は、2つの駅を結んだ線です。

出典・素材
井野俊介「空間統合の高速化がもたらす不均等発展」空間・社会・地理思想15号（2012年） https://doi.org/10.24544/ocu.20180105-026
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "shinkobe": dict(
        title="新神戸駅は、なぜ三ノ宮ではなく、トンネルとトンネルの間にある？",
        sub="兵庫県神戸市 ｜ 山陽新幹線",
        head="なぜ山のふもと？",
        lines=[
            ("新神戸駅は、なぜ、三ノ宮でなく、トンネルの間にある？", "新神戸駅は|なぜトンネルの間？", C_MAP),
            ("答えは、三ノ宮のまわりに、新幹線を通す場所が、無かったからです。", "答えは三ノ宮に|通す場所が無い", f"{C_NIKKEI} ／ {C_GSI}"),
            ("山と海の間の、せまい平地に、鉄道や高速道路が、集まっています。", "山と海の間に|鉄道と高速道路", f"{C_NIKKEI} ／ 模式図"),
            ("そこで新幹線は、六甲山を、16キロのトンネルで抜けました。", "六甲山の中を|16kmのトンネル", f"{C_DOBO} ／ {C_MAP}"),
            ("駅を置いたのは、2本のトンネルの、500メートルほどのすき間です。", "トンネルのすき間|約500mに駅", f"{C_NIKKEI} ／ 模式図"),
            ("三ノ宮駅から新神戸駅までは、まっすぐ1.5キロ、離れています。", "三ノ宮駅から|まっすぐ約1.5km", f"{C_RAIL}から計測"),
            ("では、1キロあまり先の駅まで、6キロも走るのは、何線でしょう？", "1kmあまり先へ|6kmも走るのは？", "模式図"),
        ],
        basis=["2. 新神戸駅", "2. 新神戸駅 (日経「山陽新幹線を新設する余地はなく」)", "2. 新神戸駅 (日経「六甲山と瀬戸内海に挟まれた、狭い平野部。JR・私鉄各線や高速道路が集中」)",
               "2. 新神戸駅 (六甲トンネル 16,250 m、ドボ鉄169)", "2. 新神戸駅 (日経「はざま（約500メートル）に設けられた」)", "2. 新神戸駅 (2 駅の座標の間 1.51 km)", "why-shapes/sakane が答える"],
        note="usui の最後の問いに答える。断層や地震の話はしない。",
        description=f"""新神戸駅は、在来線の三ノ宮駅から約1.5km離れた、六甲山のふもとにあります。

三ノ宮駅のまわりは、六甲山と瀬戸内海にはさまれた、せまい平地です。JRや私鉄の線路、高速道路が集まり、新幹線を新しく通す余地がありませんでした。騒音への対策もあり、山陽新幹線は六甲山をトンネルで抜けました。大阪側の六甲トンネルは長さ16,250m、西側の神戸トンネルは7,970mです。新神戸駅は、2本のトンネルの間の約500mに、1972年に開業しました。

街とトンネルの図は模式図です。

出典・素材
日本経済新聞「新大阪・新神戸駅なぜできた？」（大阪夕刊、2011年10月12日） https://www.nikkei.com/article/DGXNASIH04007_V01C11A0AA2P00/
小野田滋「ドボ鉄169」土木学会 土木広報センターほか https://dobohaku.com/dobotetsu/2025/11/07/169
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "sakane": dict(
        title="島根県の木次線は、なぜ1キロあまり先の隣の駅まで6キロも走る？",
        sub="島根県奥出雲町 ｜ 木次線",
        head="なぜ6kmも？",
        lines=[
            ("島根県の木次線は、なぜ、1キロあまり先の駅まで、6キロも走る？", "1kmあまり先の駅へ|なぜ6kmも走る？", C_MAP),
            ("答えは、2つの駅の高さが、160メートルほど、ちがうからです。", "2つの駅の高さが|約160mちがうから", f"{C_JRW} ／ 模式図"),
            ("列車は、出雲坂根駅に入ると、向きを変えて、坂を登ります。", "出雲坂根駅で|向きを変える", f"{C_JRW} ／ {C_MAP}"),
            ("少し登ると、もう一度、向きを変えます。Zの字の形です。", "もう一度変えて|Zの字に登る", f"木次線ポータルサイト ／ {C_RAIL}"),
            ("そのあと、山を大きく回って、やっと、三井野原駅に着きます。", "山を大きく回って|三井野原駅へ", C_MAP),
            ("着いた所は、726メートル。JR西日本で、いちばん高い駅です。", "標高726m|JR西日本で最高", f"{C_JRW} ／ 模式図"),
            ("では、山でもないのに、列車が向きを変える、北海道の駅は？", "山でもないのに|向きを変える駅は？", "模式図"),
        ],
        basis=["3. 木次線 (線路 6.35 km、直線 1.35 km、4.7 倍)", "3. 木次線 (木次線ポータルは約 162 m、JR 西日本は 167 m)", "3. 木次線 (JR西日本「出雲坂根駅で進行方向の切り換え」)",
               "3. 木次線 (木次線ポータル「Ｚ型を描くように方向転換」)", "3. 木次線 (N02-25 の線)", "3. 木次線 (JR西日本「標高726メートル」「JR西日本では最高地点の駅」)", "why-shapes/engaru が答える"],
        note="shinkobe の最後の問いに答える。この区間は存廃の協議中 (2026-12)。出す前に、列車が走っていることを確かめる。",
        description=f"""島根県の木次線は、出雲坂根駅と三井野原駅の間で、山を登ります。2つの駅は、まっすぐなら約1.35kmですが、線路の形から測ると約6.35kmあります。約4.7倍です。

2つの駅の高さは、約160mちがいます。列車は出雲坂根駅で向きを変え、少し登ってもう一度向きを変えます。Zの字を描くこの登り方は、三段式スイッチバックと呼ばれます。そのあと、山を大きく回って、標高726mの三井野原駅に着きます。JR西日本で、いちばん高い所にある駅です。

坂の図は、高さを大きく描いた模式図です。

出典・素材
JR西日本「沿線点描」（木次線） https://www.westjr.co.jp/company/info/issue/bsignal/12_vol_143/area/index.html
木次線ポータルサイト https://kisuki-line.jp/6266/
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "engaru": dict(
        title="北海道の遠軽駅は、山でもないのに、なぜ列車が向きを変える？",
        sub="北海道遠軽町 ｜ 石北本線",
        head="なぜ向きを変える？",
        lines=[
            ("北海道の遠軽駅では、なぜ、山でもないのに、列車が向きを変える？", "北海道の遠軽駅|なぜ向きを変える？", C_MAP),
            ("答えは、先にあった線路へ、あとから、同じ側でつないだからです。", "先にあった線路に|同じ側でつないだ", f"{C_ENGARU} ／ {C_MAP}"),
            ("1916年、北見から来た線路は、駅を通り、北の湧別まで、のびました。", "1916年|北見から湧別まで", f"{C_ENGARU} ／ 模式図"),
            ("1932年、旭川からの線路もつながります。入口は、同じ南側でした。", "1932年 旭川から|入口は同じ南側", f"{C_ENGARU} ／ {C_RAIL}"),
            ("だから、旭川と北見を結ぶ列車は、駅に入ると、逆向きに出ます。", "旭川から北見へは|逆向きに出る", C_MAP),
            ("北へ続く線路は、1989年に廃止。駅は、行き止まりになりました。", "1989年 北は廃止|行き止まりの駅に", f"{C_ENGARU} ／ 模式図"),
            ("では、近鉄には、なぜ、三角の線路があるのでしょうか？", "では、近鉄には|なぜ三角の線路？", "模式図"),
        ],
        basis=["4. 石北本線 (瀬戸瀬と安国の間、線路 19.4 km、直線 9.4 km)", "4. 石北本線", "4. 石北本線 (沿革 大正5年「社名淵～下湧別間開通し、全線開通」)",
               "4. 石北本線 (沿革 昭和7年「石北線全線開通」、N02-25 で両方の線が駅の南で合う)", "4. 石北本線 (N02-25 の線)", "4. 石北本線 (沿革 平成元年「ＪＲ名寄線廃止代替バス運行」)", "why-shapes/nakagawa が答える"],
        note="sakane の最後の問いに答える。廃止で向きを変えるようになった、とは言わない (1932 年から変えていた)。",
        description=f"""北海道の遠軽駅では、旭川と北見を結ぶ列車が、駅に入ったあと、向きを変えて出ていきます。山を登るためではありません。

遠軽駅には、先に、北見のほうから線路が来ました。この線路は駅を通って北へのび、1916年に湧別まで全線が開通しました。旭川からの石北線は、あとから造られ、1932年に全線が開通しました。どちらの線路も、駅の南側から入ります。北へ続いた名寄本線は1989年に廃止され、駅は行き止まりの形になりました。

北へ続いた線路は、向きだけを示した模式図です。

出典・素材
遠軽町「旧遠軽町の沿革」 https://engaru.jp/information/page.php?id=283
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "nakagawa": dict(
        title="近鉄の伊勢中川駅の北には、なぜ三角の線路がある？",
        sub="三重県松阪市 ｜ 近鉄",
        head="なぜ三角の線路？",
        lines=[
            ("近鉄の伊勢中川駅の北には、なぜ、三角の線路があるのでしょうか？", "近鉄の伊勢中川駅|なぜ三角の線路？", C_MAP),
            ("答えは、大阪と名古屋を結ぶ特急が、駅に入らずに、曲がるためです。", "大阪と名古屋の特急が|駅に入らず曲がる", f"{C_MAIDO} ／ {C_RAIL}"),
            ("はじめ、直通の特急は、駅で向きを変えて、出ていました。", "はじめの特急は|駅で向きを変えた", f"{C_KIN} ／ {C_RAIL}"),
            ("そこで1961年、2本の線路の間に、短い近道を、造りました。", "1961年に近道|三角の線路に", f"{C_KIN} ／ {C_RAIL}"),
            ("もっと昔は、2本の線路の幅もちがい、乗りかえが必要でした。", "もっと昔は|線路の幅もちがう", f"{C_MAIDO} ／ 模式図"),
            ("三角の中の空き地には、乗客に見せる、広告の看板が並びます。", "三角の中には|広告の看板が並ぶ", f"{C_MAIDO} ／ 模式図"),
            ("では、中央自動車道が、北の諏訪まで回るのは、なぜでしょう？", "では、中央道は|なぜ諏訪へ回る？", C_ROAD),
        ],
        basis=["5. 近鉄 伊勢中川", "5. 近鉄 伊勢中川 (まいどな「名阪間の完全ノンストップ運転が実現」)", "5. 近鉄 伊勢中川 (近鉄「伊勢中川駅におけるスイッチバック運転を解消」)",
               "5. 近鉄 伊勢中川 (近鉄「36年3月、伊勢中川駅付近に単線の短絡線を竣工」)", "5. 近鉄 伊勢中川 (まいどな「大阪線と名古屋線で線路の幅が異なり、伊勢中川駅での乗り換えが必要」)", "5. 近鉄 伊勢中川 (まいどな、2024 年の記事)", "why-shapes/chuo が答える"],
        note="engaru の最後の問いに答える。台風と洪水の話はしない。",
        description=f"""三重県松阪市の伊勢中川駅の北では、近鉄の大阪線、名古屋線、そして2本を結ぶ中川短絡線が、三角形を作っています。

大阪から来る線路も、名古屋から来る線路も、伊勢中川駅には北から入ります。1959年に始まった直通の特急は、この駅で向きを変えていました。1961年3月に短絡線ができ、特急は駅に入らずに、大阪と名古屋の間を進めるようになりました。1959年までは2本の線路の幅がちがい、この駅で乗りかえが必要でした。

線路の幅と看板の図は模式図です。

出典・素材
近畿日本鉄道「昭和26年〜35年」 https://www.kintetsu.jp/kouhou/History/story05.html
まいどなニュース「近鉄『三角地帯』の謎」（2024年2月11日） https://maidonanews.jp/article/15138240
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "chuo": dict(
        title="中央自動車道は、なぜ諏訪まで北へ大きく遠回りする？",
        sub="山梨県と長野県 ｜ 中央自動車道",
        head="なぜ諏訪へ回る？",
        lines=[
            ("中央自動車道は、なぜ、諏訪まで、北へ大きく回るのでしょうか？", "中央自動車道は|なぜ諏訪へ回る？", C_ROAD),
            ("答えは、南アルプスを、トンネルで抜ける計画を、やめたからです。", "答えは南アルプスを|抜けるのをやめた", f"{C_KURU} ／ {C_GSI}"),
            ("1957年の計画は、山を横切る、まっすぐに近い道でした。", "1957年の計画は|山を横切る道", f"{C_KURU} ／ 模式図"),
            ("でも、長いトンネルをいくつも掘ると、時間もお金も、かかります。", "長いトンネルは|時間もお金もかかる", f"{C_KURU} ／ 模式図"),
            ("1963年、甲府や諏訪の街を通る、北回りに、決まりました。", "1963年に変更|甲府と諏訪を通る", f"{C_KURU} ／ {C_ROAD}"),
            ("河口湖へ向かう枝の道は、はじめの計画で、造り始めた部分です。", "河口湖への枝道は|はじめの計画の跡", f"{C_KURU} ／ {C_ROAD}"),
            ("では、北陸新幹線が、軽井沢の手前で北へ回るのは、なぜ？", "では、北陸新幹線は|なぜ北へ回る？", C_MAP),
        ],
        basis=["6. 中央自動車道 (大月 JCT から飯田 IC まで)", "6. 中央自動車道 (KURU KURA「南アルプスに長大トンネルをいくつも建設する」計画)", "6. 中央自動車道 (「1957年に先行法定」)",
               "6. 中央自動車道 (「長期の工事と多額の工費」)", "6. 中央自動車道 (「翌1963年の中央自動車道推進委員会で」)", "6. 中央自動車道 (「富士吉田線（大月～河口湖）が誕生」)", "why-shapes/usui が答える"],
        note="nakagawa の最後の問いに答える。はじめの計画の線は、富士吉田と飯田を結んだ模式図。法律の改正は 1964 年なので、「法律で 1963 年に」とは言わない。リニアの話はしない。",
        description="""中央自動車道は、山梨県の大月から長野県の飯田へ向かう途中で、北の諏訪まで大きく回ります。大月ジャンクションと飯田インターチェンジの間は、まっすぐなら約100km、道の形から測ると約177kmです。

1957年に法律で定められたはじめの計画は、富士吉田から南アルプスを横切って飯田へ向かう道でした。長いトンネルをいくつも造る必要があり、長い工事と多くの費用がかかります。1963年に、甲府や諏訪を通る北回りへ変えることが決まり、1982年に全線が開通しました。大月と河口湖を結ぶ道は、変更の前に造り始めていた部分です。

はじめの計画の線は、富士吉田と飯田の間を結んだ模式図です。

出典・素材
KURU KURA「中央道『幻の南回りルート』とは？」（2025年1月27日） https://kurukura.jp/article/59571-20250127-50
""" + f"""{S_ROAD}
土地の高さ　{S_GSI}""",
    ),
}

relief("usui-tall", 138.50, 36.02, 139.16, 36.66, high=1900)
relief("shinkobe", 134.90, 34.55, 135.56, 34.88, high=900)
relief("shinkobe-tall", 134.86, 34.38, 135.62, 35.10, high=900)
relief("sakane", 133.05, 35.05, 133.18, 35.17, high=1200)
relief("engaru-tall", 143.20, 43.80, 143.90, 44.42, high=900)
relief("nakagawa", 136.42, 34.61, 136.52, 34.69, high=200)
relief("chuo-tall", 137.45, 34.85, 139.25, 36.55, high=3000)


def top(a, msg, size=150, color=WHITE, q=1.0):
    """見出し。幅に入る大きさまで縮める。"""
    while r.sprite(msg, size, color).shape[1] > 945:
        size -= 2
    put(a, 490, 120, msg, size, color, q)


def rail(name, part="line"):
    return np.array(shape(name)[part]["path"])


def stations(name, part="line"):
    return shape(name)[part]["stations"]


# ---- 北陸新幹線
def usui_map(u, j=0):
    p, st = rail("usui"), stations("usui")
    cam = drift(frame_of(p, rail("usui-old"), area=(110, 330, 870, 860)), u, 0.04)
    a = ground("usui-tall", cam)
    m = xy(cam, p)
    line(a, [m[0], m[-1]], WHITE, 12, 1, DASH, False)
    if j == 0:
        line(a, m, CORAL, 28)
        top(a, "なぜ北へ？", 180)
        run(a, m, u, WHITE)
    elif j == 1:
        line(a, m, CORAL, 28, 0.08 + 0.92 * seg(u, 0.05, 0.6))
        top(a, "尾根を登る", 175, CORAL, seg(u, 0.1, 0.25))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
    else:
        line(a, m, CORAL, 28)
        run(a, m, u, WHITE)
        put(a, 60, 120, "約34km", 108, WHITE, 1, "l")
        put(a, 930, 120, "約42km", 108, CORAL, seg(u, 0.25, 0.4), "r")
    pin(a, m[0], "高崎", 0, 105, 110, WHITE, 1, 24)
    pin(a, m[-1], "軽井沢", 0, 105, 110, WHITE, 1, 24)
    if j == 1:
        pin(a, xy(cam, st["安中榛名"]), "安中榛名", 0, 100, 84, WHITE, 1, 20)
    return a


VALLEY = np.array([(60, 940), (560, 860), (700, 780), (930, 300)], float)
RIDGE = np.array([(60, 940), (930, 300)], float)


def usui(j, u):
    if j < 3:
        return usui_map(u, j)
    if j == 6:
        return tunnels(u, True)
    a = blank()
    poly(a, [(0, 1080), (0, 950), *(VALLEY if j == 3 else RIDGE), (1080, 300), (1080, 1080)], mix(GREEN, BG, 0.35))
    way = VALLEY if j == 3 else RIDGE
    if j == 3:
        line(a, way, GREY, 24)
        line(a, way[2:], CORAL, 30, seg(u, 0.35, 0.6))
        top(a, "1kmで67m", 170, CORAL, seg(u, 0.4, 0.52))
        put(a, 730, 930, "谷ぞい", 110, WHITE)
    else:
        line(a, VALLEY, GREY, 14, 1, DASH, False)
        line(a, way, MINT, 30, 0.1 + 0.9 * seg(u, 0.05, 0.5) if j == 4 else 1)
        if j == 4:
            top(a, "尾根で少しずつ", 130, MINT, seg(u, 0.15, 0.3))
        else:
            top(a, "1kmで30m", 170, MINT, seg(u, 0.1, 0.25))
            put(a, 60, 390, "軽い車体", 104, WHITE, seg(u, 0.45, 0.6), "l")
    f = 0.08 + 0.64 * u
    c, d = cut(way, 0, f)[-1], cut(way, 0, f + 0.02)[-1]
    coach(a, c, d, 1.25 if j == 5 else 1.0, CORAL if j == 3 else WHITE)
    put(a, 950, 250, "軽井沢", 84, WHITE, 1, "r")
    note(a, "坂の傾きは大きく描いた", 60, 1046)
    return a


# ---- 新神戸
def tunnels(u, question=False):
    """山のすき間の駅を、横から見た図。"""
    a = blank()
    box(a, 0, 800, 1080, 1080, mix(GREEN, BG, 0.5))
    for x0, x1, h in ((-160, 380, 470), (650, 1240, 500)):
        t = np.linspace(0, math.pi, 60)
        poly(a, [(x0, 800), *[(x0 + (x1 - x0) * k / 59, 800 - (800 - h) * math.sin(t[k]) ** 0.55) for k in range(60)], (x1, 800)], GREEN)
    line(a, [(0, 770), (1080, 770)], GREY, 16)
    x = -260 + 1300 * u
    for i in range(3):
        coach(a, (x + 176 * i, 778), (x + 176 * i + 10, 778), 1.0, WHITE)
    for x0, x1 in ((0, 360), (670, 1080)):  # トンネルの中では隠れる
        box(a, x0, 672, x1, 766, GREEN)
        line(a, [(x0, 770), (x1, 770)], CORAL, 16, 1, DASH, False)
    box(a, 360, 792, 670, 850, HIGH)
    if question:
        top(a, "なぜこの間？", 160)
        put(a, 515, 920, "新神戸駅", 110, WHITE)
    else:
        top(a, "約500m", 200, MINT, seg(u, 0.35, 0.5))
        q = seg(u, 0.3, 0.5)
        arrow(a, (515, 620), (515 - 145 * q, 620), MINT, 13)
        arrow(a, (515, 620), (515 + 145 * q, 620), MINT, 13)
        put(a, 515, 920, "新神戸駅", 110, WHITE)
    note(a, SKETCH, 60, 1036)
    return a


def shinkobe(j, u):
    if j == 4:
        return tunnels(u)
    if j == 6:
        return near_far(u)
    if j == 2:
        a = blank()
        poly(a, [(0, 0), (1080, 0), (1080, 330), (820, 270), (560, 340), (260, 280), (0, 350)], GREEN)
        box(a, 0, 880, 1080, 1080, WATER)
        rng = np.random.default_rng(5)
        for i in range(26):
            building(a, 40 + 40 * i, 878 - 14 * (i % 3), 34, 70 + 60 * rng.random(), HIGH)
        for i, (y, w, c) in enumerate(((470, 26, CORAL), (560, 26, MINT), (650, 26, WHITE), (740, 38, GREY))):
            line(a, [(0, y), (1080, y - 20)], c, w, seg(u, 0.05 + 0.12 * i, 0.2 + 0.12 * i))
        run(a, [(0, 470), (1080, 450)], u, WHITE)
        run(a, [(1080, 540), (0, 560)], u, WHITE)
        top(a, "すき間が無い", 155, WHITE, seg(u, 0.5, 0.62))
        put(a, 300, 960, "海", 100, WHITE, 1, "l")
        put(a, 60, 260, "山", 100, WHITE, 1, "l")
        note(a, SKETCH, 60, 1036)
        return a
    p, old, st, so = rail("shinkobe"), rail("shinkobe-old"), stations("shinkobe"), stations("shinkobe-old")
    near = j in (0, 1, 5)
    s, t = st["新神戸"], so["三ノ宮"]
    cam = drift(fit(135.165, 34.678, 135.232, 34.728, (60, 240, 960, 1030)) if near else frame_of(p, area=(60, 330, 930, 860)), u, 0.04)
    a = ground("shinkobe" if near else "shinkobe-tall", cam)
    m, o = xy(cam, p), xy(cam, old)
    line(a, o, GREY, 18)
    line(a, m, CORAL, 26 if near else 20)
    ps, pt = xy(cam, s), xy(cam, t)
    if j == 3:
        k = int(np.argmin(np.hypot(*(p - s).T)))  # 駅のすぐ東から、トンネルの長さ 16.25 km だけさかのぼる
        back = np.r_[0, np.cumsum(np.hypot(*(np.diff(p[k::-1], axis=0) * (91.6, 111.0)).T))]
        i = k - int(np.searchsorted(back, 16.4))
        line(a, m[i:k + 1], MINT, 32, seg(u, 0.1, 0.55))
        top(a, "約16km", 200, MINT, seg(u, 0.3, 0.45))
        run(a, m, u, WHITE)
        pin(a, ps, "新神戸", 0, 105, 100, WHITE, 1, 24)
        pin(a, xy(cam, st["新大阪"]), "新大阪", 0, 105, 100, WHITE, 1, 24)
        note(a, "トンネルの東の端はおよその位置", 60, 1036)
        return a
    if j == 0:
        top(a, "なぜここ？", 180)
        run(a, m, 0.55 + 0.2 * u if m[0][0] < m[-1][0] else 0.35 + 0.3 * u, WHITE)
        pulse(a, ps, u, WHITE, 60)
    elif j == 1:
        run(a, o, u, WHITE)
        cross(a, pt[0], pt[1], 80, CORAL, seg(u, 0.35, 0.5), 24)
        top(a, "場所が無い", 175, CORAL, seg(u, 0.35, 0.5))
    else:
        line(a, [pt, ps], MINT, 20, seg(u, 0.1, 0.5))
        top(a, "約1.5km", 200, MINT, seg(u, 0.35, 0.5))
        run(a, [pt, ps], (u * 2) % 1, WHITE)
    pin(a, ps, "新神戸", 45, -40, 110, WHITE, 1, 26)
    pin(a, pt, "三ノ宮", 45, 75, 110, WHITE, 1, 26)
    return a


def near_far(u):
    a = blank()
    p = rail("sakane", "up")
    m = xy(frame_of(p, area=(130, 330, 850, 900)), p)
    line(a, [m[0], m[-1]], MINT, 18, 1, DASH, False)
    line(a, m, CORAL, 24)
    run(a, m, u, WHITE)
    for q in (m[0], m[-1]):
        dot(a, *q, 26, WHITE)
    put(a, 490, 150, "何線？", 220, WHITE)
    note(a, "線路の形は実物、向きも地図のとおり", 60, 1036)
    return a


# ---- 木次線
def sakane(j, u):
    if j in (1, 5):
        a = blank()
        poly(a, [(0, 1080), (0, 790), (330, 790), (640, 400), (1080, 400), (1080, 1080)], mix(GREEN, BG, 0.3))
        pin(a, (200, 790), "出雲坂根", 0, 90, 100, WHITE, 1, 26)
        pin(a, (820, 400), "三井野原", 0, 90, 100, WHITE, 1, 26)
        if j == 1:
            line(a, [(60, 790), (560, 790)], GREY, 8, 1, DASH, False)
            arrow(a, (510, 790), (510, 400), MINT, 18, seg(u, 0.1, 0.45))
            top(a, "約160m", 200, MINT, seg(u, 0.3, 0.45))
            run(a, [(200, 790), (330, 790), (640, 400), (820, 400)], u, WHITE)
        else:
            number(a, u, 726, "m", 170, 230, MINT, end=0.4)
            coach(a, (560 + 260 * u, 402), (900, 402), 1.2)
        note(a, "坂の傾きは大きく描いた", 60, 1046)
        return a
    if j == 6:
        return switchback(u)
    p, whole = rail("sakane", "up"), rail("sakane")
    turn = int(np.argmin(p[: len(p) // 2, 0]))
    zoom = j in (2, 3)
    cam = drift(fit(133.1095, 35.0985, 133.1255, 35.1105, (60, 240, 940, 1020)) if zoom else frame_of(p, area=(130, 330, 850, 900)), u, 0.04)
    a = ground("sakane", cam)
    m, w = xy(cam, p), xy(cam, whole)
    line(a, w, HIGH, 14)
    into = w[: int(np.argmin(np.hypot(*(whole - p[0]).T))) + 1]
    if j == 0:
        line(a, [m[0], m[-1]], MINT, 18, 1, DASH, False)
        line(a, m, CORAL, 26)
        run(a, m, u, WHITE)
        top(a, "なぜ6kmも？", 170)
    elif j == 2:
        line(a, into[-120:], WHITE, 22)
        line(a, m[: turn + 1], CORAL, 26, seg(u, 0.5, 0.95))
        top(a, "向きを変える", 155, CORAL, seg(u, 0.4, 0.52))
        run(a, into[-120:] if u < 0.45 else m[: turn + 1], u / 0.45 if u < 0.45 else (u - 0.45) / 0.55, WHITE, w=18)
    elif j == 3:
        line(a, into[-120:], WHITE, 22)
        line(a, m[: turn + 1], CORAL, 26)
        line(a, m[turn:], MINT, 26, seg(u, 0.25, 0.8))
        for i, (q, c) in enumerate(((m[0], CORAL), (m[turn], MINT))):
            pulse(a, q, u + i, c, 52)
        top(a, "Zの字", 210, WHITE, seg(u, 0.25, 0.4))
        run(a, m[turn:], u * 0.4, WHITE, w=18)
    else:
        line(a, m, CORAL, 28, 0.15 + 0.85 * seg(u, 0.02, 0.8))
        top(a, "山をぐるり", 180, CORAL, seg(u, 0.15, 0.3))
        run(a, m, 0.15 + 0.85 * u, WHITE)
    if zoom:
        pin(a, m[0], "出雲坂根", 0, 105, 110, WHITE, 1, 26)
    else:
        pin(a, m[0], "出雲坂根", 0, -65, 100, WHITE, 1, 26)
        pin(a, m[-1], "三井野原", 0, 100, 100, WHITE, 1, 26)
    return a


def switchback(u):
    """平らな所で、1 本の線路に入って、逆向きに出る図。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, LAND)
    stop, left, right = (490, 400), (120, 960), (860, 960)
    ways = [np.array([left, (400, 640), (490, 540), stop], float), np.array([stop, (490, 540), (580, 640), right], float)]
    for w in ways:
        line(a, w, GREY, 26)
    k = 0 if u < 0.5 else 1
    run(a, ways[k], (u - 0.5 * k) * 2, CORAL if k == 0 else MINT, 0.3, 26)
    box(a, 410, 330, 570, 372, WHITE)
    top(a, "北海道の駅は？", 125)
    note(a, SKETCH, 60, 1036)
    return a


# ---- 遠軽
def engaru(j, u):
    if j == 6:
        return triangle(u)
    p, st = rail("engaru"), stations("engaru")
    i = int(np.argmin(np.hypot(*(p - st["遠軽"]).T)))
    wide = j in (2, 5)
    cam = drift(fit(143.40, 43.97, 143.66, 44.20, (60, 260, 940, 1010)) if wide else frame_of(p, area=(120, 330, 860, 930)), u, 0.04)
    a = ground("engaru-tall", cam)
    m = xy(cam, p)
    west, east = m[: i + 1], m[i:]
    c = m[i]
    north = np.array([c, xy(cam, (143.56, 44.12)), xy(cam, (143.60, 44.185))])
    if j == 2:
        line(a, east, CORAL, 26)
        line(a, north, CORAL, 26, seg(u, 0.4, 0.75))
        way = np.vstack([east[::-1], north])
        run(a, way, u, WHITE)
        top(a, "1916年", 200, CORAL, seg(u, 0.1, 0.25))
        put(a, *(north[-1] + (-60, 10)), "湧別へ", 110, WHITE, seg(u, 0.55, 0.7), "r")
    elif j == 5:
        line(a, west, WHITE, 18)
        line(a, east, WHITE, 18)
        q = seg(u, 0.2, 0.5)
        line(a, north, GREY, 18, 1, DASH, False)
        cross(a, *north[1], 80, CORAL, q, 24)
        top(a, "1989年 廃止", 155, CORAL, q)
        run(a, np.vstack([west[::-1][:1], west[::-1]]) if u < 0.5 else east, (u * 2) % 1, WHITE)
    else:
        line(a, east, MINT if j != 3 else GREY, 24)
        line(a, west, CORAL, 24, seg(u, 0.05, 0.6) if j == 3 else 1)
        if j == 0:
            top(a, "なぜ逆向き？", 160)
        elif j == 1:
            top(a, "入口が同じ側", 155, WHITE, seg(u, 0.25, 0.4))
            pulse(a, c + (0, 60), u, WHITE, 90)
        elif j == 3:
            top(a, "1932年", 200, CORAL, seg(u, 0.1, 0.25))
        else:
            top(a, "駅で逆向きに", 155, WHITE, seg(u, 0.35, 0.5))
        run(a, west if u < 0.5 else east, u * 2 if u < 0.5 else u * 2 - 1, WHITE, w=18)
        put(a, 60, 990, "旭川へ", 100, CORAL, 1, "l")
        put(a, 930, 990, "北見へ", 100, MINT if j != 3 else WHITE, 1, "r")
    if wide:
        note(a, "北へのびた線路は模式図", 60, 1036)
    pin(a, c, "遠軽", -45, -10, 125, WHITE, 1, 28)
    return a


# ---- 近鉄 伊勢中川
def nakagawa_lines():
    o, n = rail("nakagawa-osaka"), rail("nakagawa-nagoya")
    cut_ = next(np.array(q) for q in shape("nakagawa-osaka")["pieces"] if len(q) == 11 and q[0] == [136.47703, 34.64037])
    return o, n, cut_


def triangle(u):
    a = blank()
    t = np.array([(490, 860), (250, 430), (730, 430)], float)
    for i in range(3):
        d = (t[(i + 1) % 3] - t[i]) * 0.22
        line(a, [t[i] - d, t[(i + 1) % 3] + d], (CORAL, WHITE, MINT)[i], 26)
    run(a, np.vstack([t, t[:1]]), u, WHITE, w=18)
    top(a, "なぜ三角？", 180)
    put(a, *t.mean(0), "？", 200, WHITE)
    note(a, SKETCH, 60, 1036)
    return a


def nakagawa(j, u):
    if j == 6:
        return chuo_map(u, 0, False)
    if j == 4:
        a = blank()
        top(a, "幅がちがう", 180, WHITE)
        for y, w, c, name in ((460, 1067, CORAL, "名古屋線"), (810, 1435, MINT, "大阪線")):
            h = w / 1435 * 190
            for i in range(-1, 12):
                x = i * 100 - (u * 300) % 100
                box(a, x, y - 125, x + 40, y + 125, BROWN)
            for k in (-1, 1):
                box(a, 0, y + k * h / 2 - 10, 1080, y + k * h / 2 + 10, c)
            put(a, 490, y, name, 110, WHITE)
        note(a, "幅の割合は実物、枕木は模式図", 60, 1036)
        return a
    if j == 5:
        a = blank()
        t = np.array([(490, 1000), (90, 330), (890, 330)], float)
        poly(a, t, mix(GREEN, BG, 0.4))
        for i in range(3):
            line(a, [t[i], t[(i + 1) % 3]], (CORAL, WHITE, MINT)[i], 26)
        for i, (x, y) in enumerate(((270, 480), (490, 480), (710, 480), (390, 660), (600, 660))):
            q = seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i)
            if q > 0:
                box(a, x - 8, y, x + 8, y + 90, GREY)
                box(a, x - 85 * q, y - 55, x + 85 * q, y + 30, (CORAL, WHITE, MINT, WHITE, CORAL)[i])
        run(a, [t[1], t[2]], u, WHITE, w=18)
        top(a, "看板の三角", 170, WHITE)
        note(a, "看板の数と場所は模式図", 60, 1046)
        return a
    o, n, s = nakagawa_lines()
    cam = drift(fit(136.4695, 34.6335, 136.4825, 34.6435, (60, 250, 940, 1020)), u, 0.04)
    a = ground("nakagawa", cam)
    mo, mn, ms = xy(cam, o), xy(cam, n), xy(cam, s)
    line(a, mo, CORAL, 24)
    line(a, mn, MINT, 24)
    if j != 2:
        line(a, ms, WHITE, 28, seg(u, 0.2, 0.6) if j == 3 else 1)
    i, k = int(np.argmin(np.hypot(*(o - s[-1]).T))), int(np.argmin(np.hypot(*(n - s[0]).T)))
    past = np.vstack([mo[max(0, i - 6) : i + 1], ms[::-1], mn[k:k + 9]])
    if j == 0:
        top(a, "なぜ三角？", 180)
        run(a, past, u, WHITE, w=18)
    elif j == 1:
        top(a, "止まらず曲がる", 135, WHITE, seg(u, 0.1, 0.25))
        run(a, past, (u * 2) % 1, WHITE, w=18)
    elif j == 2:
        top(a, "駅で逆向きに", 155, WHITE, seg(u, 0.3, 0.45))
        run(a, mo[max(0, i - 6) :] if u < 0.5 else mn[: k + 9], (u * 2) % 1 if u < 1 else 1, WHITE, w=18)
    else:
        top(a, "1961年", 200, WHITE, seg(u, 0.1, 0.25))
        if u > 0.6:
            run(a, past, (u - 0.6) / 0.4, WHITE, w=18)
    put(a, 60, 420, "大阪へ", 105, CORAL, 1, "l")
    put(a, 930, 300, "名古屋へ", 105, MINT, 1, "r")
    pin(a, mo[-1], "伊勢中川", -45, 0, 105, WHITE, 1, 28)
    return a


# ---- 中央自動車道
OTSUKI, IIDA, KAWAGUCHI = (138.8997782, 35.603706), (137.8009817, 35.5095245), (138.7685, 35.4870)


def chuo_map(u, j, names=True):
    p = rail("chuo-road", "road")
    lo, hi = (int(np.argmin(np.hypot(*(p - q).T))) for q in (OTSUKI, IIDA))
    p = p[lo : hi + 1]
    cam = drift(frame_of(p, np.array([(137.80, 35.40)]), area=(120, 330, 880, 900)), u, 0.04)
    a = ground("chuo-tall", cam)
    m = xy(cam, p)
    old = np.array([m[0], xy(cam, KAWAGUCHI), m[-1]])
    alps = xy(cam, (138.22, 35.56))
    suwa = m[int(np.argmin(m[:, 1]))]
    kofu = xy(cam, (138.57, 35.63))
    if j in (0, 1, 4):
        line(a, old[1:], WHITE, 12, 1, DASH, False)
    if j == 0:
        line(a, m, CORAL, 26)
        run(a, m, u, WHITE)
        top(a, "なぜ北へ？" if names else "なぜ諏訪へ？", 165)
    elif j == 1:
        line(a, m, HIGH, 16)
        cross(a, *old[1:].mean(0), 80, CORAL, seg(u, 0.4, 0.55), 24)
        put(a, *(alps + (0, -100)), "南アルプス", 105, WHITE)
        top(a, "抜けるのをやめた", 118, CORAL, seg(u, 0.4, 0.55))
        run(a, old[1:], min(0.45, u), WHITE)
    elif j == 2:
        line(a, old, MINT, 28, 0.08 + 0.92 * seg(u, 0.1, 0.6))
        top(a, "1957年", 200, MINT, seg(u, 0.05, 0.2))
        put(a, *(alps + (0, -100)), "南アルプス", 105, WHITE)
        if u > 0.6:
            run(a, old, (u - 0.6) / 0.4, WHITE)
    elif j == 4:
        line(a, m, CORAL, 28, 0.08 + 0.92 * seg(u, 0.1, 0.65))
        top(a, "1963年", 200, CORAL, seg(u, 0.05, 0.2))
        pin(a, kofu, "甲府", 0, 80, 100, WHITE, seg(u, 0.25, 0.35), 22)
        if u > 0.65:
            run(a, m, (u - 0.65) / 0.35, WHITE)
    if names or j == 4:
        pin(a, suwa, "諏訪", 50, 0, 105, WHITE, 1, 24)
    if j != 1 or names:
        pin(a, m[-1], "飯田", 0, 95, 100, WHITE, 1, 24)
        pin(a, m[0], "大月", 0, -70, 100, WHITE, 1, 24)
    if j in (1, 2, 4):
        note(a, "はじめの計画の線は模式図", 60, 1036)
    return a


def chuo(j, u):
    if j == 6:
        return usui_map(u, 0)
    if j == 3:
        a = blank()
        poly(a, [(0, 900), (150, 560), (290, 700), (480, 330), (650, 620), (800, 400), (1080, 900)], GREEN)
        box(a, 0, 900, 1080, 1080, mix(GREEN, BG, 0.5))
        for i, (x0, x1) in enumerate(((130, 330), (380, 620), (670, 900))):
            q = seg(u, 0.03 + 0.3 * i, 0.36 + 0.3 * i)
            line(a, [(x0, 850), (x1, 850)], GREY, 10, 1, DASH, False)
            line(a, [(x0, 850), (x1, 850)], CORAL, 44, max(q, 0.01))
            dot(a, x0 + (x1 - x0) * q, 850, 34, WHITE)
        top(a, "長いトンネル", 160, CORAL)
        put(a, 640, 975, "時間とお金", 120, WHITE, seg(u, 0.5, 0.62))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 5:
        p = rail("chuo-road", "road")
        cam = drift(fit(138.66, 35.44, 138.99, 35.68, (60, 260, 940, 990)), u, 0.04)
        a = ground("chuo-tall", cam)
        line(a, xy(cam, p), WHITE, 22)
        b = xy(cam, rail("chuo-road", "branch"))
        line(a, b, CORAL, 30, 0.08 + 0.92 * seg(u, 0.05, 0.5))
        top(a, "計画の跡", 190, CORAL, seg(u, 0.3, 0.45))
        if u > 0.5:
            run(a, b, (u - 0.5) / 0.5, WHITE)
        put(a, 60, 330, "諏訪へ", 100, WHITE, 1, "l")
        pin(a, b[0], "大月", 0, -75, 105, WHITE, 1, 26)
        pin(a, b[-1], "河口湖", 0, 100, 105, WHITE, 1, 26)
        return a
    return chuo_map(u, j)
