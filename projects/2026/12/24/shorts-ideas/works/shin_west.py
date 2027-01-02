"""新幹線の駅と計画のショート。台本と根拠は projects/_ideas/shin-stations/tokaido-sanyo/。線は projects/_ideas/shin-stations/trial/01_maps.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape, top

C_LAND = "国土数値情報 ／ 地理院タイル"  # 帯が長くなる所の短い書き方
C_TOWN = f"国土数値情報 ／ {OSM}"
S_TOWN = f"建物、道、堀、石垣の形　{S_OSM}"

WORKS = {
    "lonely-three": dict(
        title="東海道・山陽新幹線で、ほかの鉄道が来ない駅はいくつ？",
        sub="静岡・広島 ｜ 東海道・山陽新幹線",
        head="ひとりぼっちの駅",
        lines=[
            ("東海道・山陽新幹線で、ほかの鉄道が来ない駅はいくつ？", "ほかの鉄道が|来ない駅は？", C_MAP),
            ("答えは3つ。3駅とも同じ日に生まれました。", "答えは 3つ|誕生日が同じ", f"国会会議録（1990年） ／ {C_LAND}"),
            ("新富士、新尾道、東広島。1988年3月13日です。", "新富士 新尾道|東広島", f"国会会議録（1990年） ／ {C_LAND}"),
            ("この日に増えた駅は5つ。地元がお金を出しました。", "1日で5駅増|地元が費用を負担", f"国会会議録（1990年） ／ 読売新聞 ／ {C_LAND}"),
            ("三河安城は、在来線の駅も同時に造りました。", "三河安城は|在来線の駅も新設", f"ニッポン旅マガジン ／ {C_LAND}"),
            ("近くの新幹線の駅には、何本の鉄道が来ますか？", "近くの駅には|何本来る？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "diet-1990.txt「東海道・山陽新幹線に新富士、掛川、三河安城、新尾道及び東広島、この合計五駅が設置をされまして、昭和六十三年の三月十三日から営業いたしておりま」 ／ five-fukatsu.md「その後開業した駅は新幹線しか停車しない駅という特徴を持つ」 ／ fuji-yomiuri.md「最寄りの富士駅とは約１・７キロ離れた」",
            "diet-1990.txt「新富士、掛川、三河安城、新尾道及び東広島、この合計五駅が設置をされまして、昭和六十三年の三月十三日から営業いたしております」",
            "diet-1990.txt「この合計五駅が設置をされまして」 ／ fuji-yomiuri.md「地元が建設費用を負担する請願駅として建設された」 ／ anjo-tabimag.md「工事費を愛知県、安城市など地元が負担して昭和63年3月13日」 ／ onomichi-merkmal.md「同じ山陽新幹線の東広島駅や、東海道新幹線の新富士駅、三河安城駅も請願駅として開業している」 ／ kakegawa-note.md「請願駅には建設費用や資金を地元が負担するという条件があり」",
            "anjo-tabimag.md「同時に乗り換え用に東海道本線にも駅を築いた」",
            "見た人への問い",
        ],
        note="数は国土数値情報 N02-2025 から制作側が数えた (駅の線の端から 1 km 以内に、ほかの鉄道の駅が無い)。新神戸は地下鉄、新岩国は錦川鉄道、岐阜羽島は名鉄の駅が 1 km 以内にある。バスはあるので「乗りかえられない」「孤立」「不便」「失敗」と言わない。新富士駅と富士駅をつなぐバスの計画は動いているので、公開の前に確かめ直す。つながらない理由は確かめられなかったので言わない。",
        description=f"""東海道新幹線と山陽新幹線の35駅のうち、ほかの鉄道の駅が1キロ以内に無いのは、新富士、新尾道、東広島の3つです。国土数値情報の2025年の鉄道データで、駅の位置の直線距離を測って、この動画の制作側が数えました。バスの路線は数えていません。新神戸駅には地下鉄、新岩国駅の近くには錦川鉄道、岐阜羽島駅の近くには名鉄の駅があります。1988年3月13日に増えた5駅は、新富士、掛川、三河安城、新尾道、東広島です。最後の駅と電車の絵は模式図です。

出典・素材
https://kokkai.ndl.go.jp/txt/111805268X00219900427/89
https://yomiuri.co.jp/national/20260613-GYT1T00297
https://jp.alongwalker.co/z/48409.html
https://tabi-mag.jp/mikawaanjost
https://kakegawa-city.note.jp/n/n4a6d3d88c8d4
http://geo.d51498.com/fukatsuyasuna20060301/topics2015_004.html
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "kakegawa-donation": dict(
        title="新幹線の掛川駅のために、市民は1戸いくら出した？",
        sub="静岡県掛川市 ｜ 東海道新幹線",
        head="駅のための寄付",
        lines=[
            ("新幹線の掛川駅のために、市民は1戸いくら出した？", "掛川駅のために|1戸いくら？", f"{C_TOWN}"),
            ("1戸10万円。企業も合わせ30億円集まりました。", "1戸 10万円|合計 30億円", "掛川市（公式 note） ／ 模式図"),
            ("静岡と浜松の間71.5キロに、新幹線の駅が無かったのです。", "71.5キロ|駅が1つも無い", f"早稲田大学の学生の論文（2014年） ／ {C_LAND}"),
            ("国鉄が駅を足す条件の1つは、地元の負担でした。", "駅を足す条件|地元の協力", "国会会議録（1984年） ／ 模式図"),
            ("運動から11年、1988年に新幹線の駅ができました。", "運動から11年|1988年に開業", f"掛川市（公式 note） ／ {C_TOWN}"),
            ("あなたなら地元の駅に10万円を出しますか？", "あなたなら|10万円出す？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "kakegawa-note.md「市民から1戸あたり10万円の寄付を募り、企業からの寄付も含めて合計30億円もの募金が集まりました」",
            "kakegawa-omuro.txt「当時の静岡――浜松駅間距離が71.5キロと最長間隔で」",
            "diet-1984.txt「新駅を設置いたします場合に、幾つかの条件を満たす必要がある」 ／ diet-1984.txt「地元の御協力が得られる。この御協力が得られるという意味は、工事費の御負担」",
            "kakegawa-note.md「昭和52年（1977年）に正式に誘致運動が始まり、10年以上にわたる粘り強い活動の末、昭和63年（1988年）に開業しました」",
            "見た人への問い",
        ],
        note="「全部の家が 10 万円を払った」と言わない。市は「1戸あたり10万円の寄付を募り」と書く。30 億円は企業の寄付も含む。論文は、募金の目標を 25 億円余りと書く。駅の工事費の総額は別の動画の題なので、台詞に入れない。市長の名前と是非は言わない。",
        description=f"""掛川市によると、新幹線の掛川駅の誘致運動は1977年に正式に始まり、1988年に駅が開業しました。市民から1戸あたり10万円の寄付を募り、企業からの寄付も含めて、合計30億円が集まりました。すべての家が10万円を出したという意味ではありません。71.5キロは、掛川駅ができる前の静岡駅と浜松駅の間の距離です。駅を足す条件は、1984年の国会で国鉄が答えたものです。街の地図の建物と道は、いまの形です。家、会社、お金の絵は模式図です。

出典・素材
https://kakegawa-city.note.jp/n/n4a6d3d88c8d4
https://urano-seminar.com/SR/S2013/S2013-omuro.pdf
https://kokkai.ndl.go.jp/txt/110104889X00619840405/133
{S_RAIL}
建物と道の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "mihara-castle": dict(
        title="新幹線の三原駅は、何の上に建っている？",
        sub="広島県三原市 ｜ 山陽新幹線",
        head="駅の下にある物",
        lines=[
            ("新幹線の三原駅は、何の上に建っている？", "三原駅の下に|何がある？", f"{C_TOWN}"),
            ("お城です。殿様の御殿があった、本丸の跡に駅があります。", "正体は お城|本丸の跡", f"三原市 ／ 市政（2022年5月号） ／ {OSM}"),
            ("三原城は、海に浮かんで見えた東西900メートルの城でした。", "海に浮かぶ城|東西 約900m", "三原市「城下町三原で城跡＆寺社めぐり」 ／ 模式図"),
            ("1894年、山陽鉄道が本丸の一部をこわし、駅を造りました。", "1894年|鉄道が本丸へ", f"文化庁 ／ 三原市 ／ {C_TOWN}"),
            ("新幹線も本丸の跡を通り、天主台へは駅の中から行けます。", "天主台の入口は|駅の中", f"文化庁 ／ 三原市 ／ {C_TOWN}"),
            ("あなたの町の駅は、昔は何でしたか？", "あなたの駅は|昔は何だった？", f"{C_TOWN}"),
        ],
        basis=[
            "見た人への問い",
            "mihara-toshikaikan.txt「三原駅は、三原城跡の本丸御殿の上に建てられており」 ／ mihara-city.md「なんと本丸跡に、JR三原駅があるんです」",
            "mihara-city.md「かつては東西約900ｍ、南北約700ｍ」 ／ mihara-city.md「満潮時には海に浮かんでいるように見えたことから」",
            "mihara-bunka.md「山陽鉄道が敷設せられて早く本丸の一部その他を破壊し」 ／ mihara-rekishi.txt「三原城本丸跡地に三原停車場が開業しました」",
            "mihara-bunka.md「昭和４６年、山陽新幹線建設に同意した個所である。この個所は本丸の北４分の１ほどの所である」 ／ mihara-city.md「天主台へのアクセスは駅のコンコースから」",
            "見た人への問い",
        ],
        note="「城をこわして新幹線を通した」と言わない。城の一部をこわしたのは明治の山陽鉄道で、新幹線が通ったのは、すでに削られていた本丸の北の部分。「国内で唯一」は市の職員の言葉なので言い切らない。城がある土地を選んだ理由は確かめられなかった。",
        description=f"""三原駅は、三原城の本丸の跡にあります。1894年に山陽鉄道が広島まで延び、本丸の跡に駅が開業しました。文化庁の資料は、山陽鉄道が本丸の一部などをこわしたと書いています。新幹線が通ったのは、本丸の北の4分の1ほどの、すでに削られていた所です。東西約900メートル、南北約700メートルは、三原市が書いている、かつての城の大きさです。絵の城の形と本丸の四角は模式図です。堀と石垣の跡は、OpenStreetMap にある形です。

出典・素材
https://www.toshikaikan.or.jp/shisei/2022/pdf/202205/2022_05_transition.pdf
https://www.city.mihara.hiroshima.jp/kankou/mihara.html
https://online.bunka.go.jp/db/heritages/detail/172995
https://www.city.mihara.hiroshima.jp/uploaded/life/165897_534375_misc.pdf
{S_RAIL}
{S_TOWN}""",
    ),
    "shin-yamaguchi-name": dict(
        title="新幹線の新山口駅は、なぜ28年も別の名前だった？",
        sub="山口県山口市 ｜ 山陽新幹線",
        head="28年、別の名前",
        lines=[
            ("新幹線の新山口駅は、なぜ28年も別の名前だった？", "新山口駅の|昔の名前は？", C_MAP),
            ("駅があった場所が、山口市ではなく、オゴオリチョウだったからです。", "駅の場所は|山口市ではない", "マイナビニュース ／ バスマガジン ／ 模式図"),
            ("山口市はしんやまぐちを望み、オゴオリチョウは反発したといわれています。", "新山口か 小郡か|割れた駅名", "バスマガジン ／ 模式図"),
            ("2003年、のぞみが止まるのに合わせて、名前が変わりました。", "2003年|のぞみと改名", "JR西日本の発表（2003年） ／ 模式図"),
            ("そして2年後の合併で、駅は本当に山口市の駅になりました。", "2年後に合併|本当に山口市へ", "マイナビニュース ／ 模式図"),
            ("あなたの町の駅は、町と同じ名前ですか？", "駅の名前は|町と同じ？", f"{C_RAIL} ／ 国勢調査の境界（2020年）"),
        ],
        basis=[
            "見た人への問い",
            "ogori-bus.md「ところが小郡駅があるのは当時の小郡町」 ／ ogori-mynavi.md「1975(昭和50)年の山陽新幹線岡山～博多間開業後も、長きにわたり駅名は小郡駅のままだった」",
            "ogori-bus.md「「新山口駅」に改名したいと考えていた」 ／ ogori-bus.md「所在地が小郡なのに何で山口市に関係する要素を入れる必要があるのかと反発」",
            "ogori-jrw.md「このダイヤ改正にあわせて、「小郡駅」を「新山口駅」に改称し、全国的にわかりやすい駅名といたします」 ／ ogori-jrw.md「「のぞみ」が、新たに姫路・福山・徳山・新山口（現 小郡）駅に停車」",
            "ogori-mynavi.md「2005(平成17)年、山口市や小郡町など旧1市4町の合併によって新しい山口市が誕生し、新山口駅も山口市内の駅に」",
            "見た人への問い",
        ],
        note="1975 年の名前の争いは記事だけの話なので「といわれています」を外さない。2003 年の改称をめぐっては国会に質問主意書が出ている。JR西日本や町の是非を言わない。改称の費用の話は二次資料だけなので入れない。「小郡」は「おごおり」と読む。",
        description=f"""新幹線の新山口駅は、1975年の新幹線の開業から2003年9月まで、小郡（おごおり）駅という名前でした。駅は当時、山口市ではなく小郡町にありました。JR西日本は2003年10月のダイヤ改正で「全国的にわかりやすい駅名」として新山口駅に変え、同じ時に「のぞみ」が止まり始めました。2005年の合併で、駅のある場所は山口市になりました。1975年ごろの駅名の話は、雑誌の記事によるものです。合併の前の市と町の絵は模式図で、正確な境ではありません。最後の地図の山口市は、2020年の形です。

出典・素材
https://web.archive.org/web/20040614002832/http://www.westjr.co.jp/news/newslist/article/030730b.html
https://news.mynavi.jp/article/20210505-1884112
https://busmagazine.bestcarweb.jp/feature/column/197784
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "shinagawa-turn": dict(
        title="東京駅から7キロの品川に、なぜ新幹線の駅を造った？",
        sub="東京都港区 ｜ 東海道新幹線",
        head="近すぎる2駅",
        lines=[
            ("東京駅から7キロの品川に、なぜ新幹線の駅を造った？", "東京から7キロ|なぜ駅がある？", f"ITmedia ビジネス ／ {C_LAND}"),
            ("新幹線の本数を増やすためです。でも、計画は変わります。", "本数を増やす駅|でも計画は…", "JR東海 ／ ダイヤモンド・オンライン ／ 模式図"),
            ("東京駅の折り返しは、1時間に15本が限界といわれています。", "東京駅の限界|1時間に15本", "ダイヤモンド・オンライン ／ 模式図"),
            ("そこで、品川でも折り返す案が生まれました。", "品川でも|折り返す案", "ダイヤモンド・オンライン ／ 模式図"),
            ("ところが東京駅を改良すると、東京駅だけで足りてしまいました。", "東京駅を改良|東京だけで足りた", "ダイヤモンド・オンライン ／ 模式図"),
            ("あなたの町にも、予定と違う使い方の駅がありますか？", "予定と違う駅|ありますか？", C_MAP),
        ],
        basis=[
            "shinagawa-itmedia.md「東京駅から品川駅まで、営業キロは6.8キロ」",
            "shinagawa-jrc.md「将来的に営業列車の本数を1時間あたり最大15本に増強することを目標に」 ／ shinagawa-diamond.md「品川駅の折返し設備を使わずとも、必要な本数を運行できるようになったからだ」",
            "shinagawa-diamond2.md「回送列車4本を含めた毎時15本の折返しが東京駅の折返し能力の限界で」",
            "shinagawa-diamond2.md「これより南側で折り返すことができれば増発が可能になる」",
            "shinagawa-diamond.md「2003年開業時に品川折返し列車は設定されず」 ／ shinagawa-diamond.md「設備改修により東京駅の折返し能力が向上した結果」",
            "見た人への問い",
        ],
        note="本数を増やすためという理由は JR東海の説明。折り返しの限界と、品川の折り返しが使われなかった話は、鉄道の記者の記事による。品川始発は朝の 1 本があるので「品川始発は無い」と言わない。「むだだった」と言わない。公開の前に、品川始発の列車とリニアの工事の書き方を確かめ直す。東京と上野の回とは続けて出さない。",
        description=f"""品川駅は2003年10月1日に開業しました。JR東海は、1時間に最大15本の営業列車を走らせる目標のために、品川駅の新設を位置付けたと説明しています。記事によると、回送列車を含めて1時間に15本という東京駅の折り返しの限界が課題で、品川で折り返す案が生まれました。その後、東京駅の設備の改良で、開業の時には品川で折り返す列車は設定されませんでした。朝の品川始発の列車は別にあります。東京駅から品川駅までは、営業キロで6.8キロです。線路と折り返しの図は模式図です。

出典・素材
https://market.jr-central.co.jp/shop/pages/shinagawa_introduction.aspx
https://www.itmedia.co.jp/business/articles/2310/26/news013.html
https://diamond.jp/articles/-/330303?page=2
https://diamond.jp/articles/-/330303?page=3
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}


BUILT = mix(LAND, EDGE, 0.55)  # 建物
TRACK = "#c9c7d1"  # 在来線


# ---- どの作品でも使う部品
@lru_cache(None)
def osm(place):
    """west_osm.py が取り出した建物、道、堀など。"""
    got = json.loads((HERE / f"out/data/shin-west-{place}.json").read_text())
    return {k: [np.array(p) for p in v] for k, v in got.items()}


@lru_cache(None)
def bullet(key, west, east):
    """新幹線の線のうち、経度が west から east の所。東から西の順。"""
    p = np.array(shape("ss-shinkansen")["routes"][key])
    return p[(p[:, 0] >= west) & (p[:, 0] <= east)]


def stop(key, name):
    return np.array(shape("ss-shinkansen")["stations"][key][name])


@lru_cache(None)
def local(place, name):
    """その場所の、ほかの鉄道の線。切れ切れのまま。"""
    return [np.array(p) for k, v in shape(f"ss-{place}")["lines"].items() if name in k for p in v]


def seen(q):
    return q[:, 0].max() > -20 and q[:, 0].min() < 1100 and q[:, 1].max() > -20 and q[:, 1].min() < 1100


@lru_cache(None)
def corners(place):
    """建物の最初の角。画面に入る建物だけを選ぶのに使う。"""
    return np.array([p[0] for p in osm(place)["buildings"]])


def unmerc(m):
    return math.degrees(math.atan(math.sinh(math.radians(m))))


def streets(cam, place, wide=12, thin=5, built=BUILT):
    """実在の街の地図。建物、道、水。"""
    a, g = blank(), osm(place)
    box(a, 0, 0, 1080, 1080, LAND)
    for key, w in (("streets", thin), ("roads", wide)):
        for p in g[key]:
            q = xy(cam, p)
            if seen(q):
                line(a, q, mix(LAND, BG, 0.6), w, halo=False)
    far = 760 / cam[2]
    at = corners(place)
    near = np.flatnonzero((abs(at[:, 0] - cam[0]) < far) & (abs(at[:, 1] - unmerc(cam[1])) < far))
    for key, c in (("buildings", built), ("sea", WATER), ("water", WATER)):
        for p in [g[key][i] for i in near] if key == "buildings" else g[key]:
            q = xy(cam, p)
            if seen(q):
                poly(a, q, c)
    return a


# ---- 三原駅と三原城
MIHARA = (133.0794, 34.3979, 133.0868, 34.4034)
HONMARU = [(133.08165, 34.39925), (133.0846, 34.39925), (133.0847, 34.40155), (133.0817, 34.40155)]  # 模式の四角


@lru_cache(1)
def sanyo_old():
    """山陽線を、東から西へ 1 本に並べた線 (三原駅のあたりは、ほぼ東西)。"""
    p = np.vstack(local("mihara", "山陽線"))
    p = p[(p[:, 0] > 133.070) & (p[:, 0] < 133.095)]
    return p[np.argsort(-p[:, 0])]


def remains(a, cam, u, q=1.0, glow=False):
    """OpenStreetMap にある、堀と石垣と天主台の跡。"""
    g = osm("mihara")
    for p in g["keep"]:
        poly(a, xy(cam, p), GREEN)
    for p in g["moat"]:
        poly(a, xy(cam, p), ICE, q)
    w = 11 + (4 * math.sin(u * 20) if glow else 0)
    for p in g["walls"] + g["keep"]:
        line(a, xy(cam, p), WHITE, round(w), halo=False)


def station(a, cam):
    for p in osm("mihara")["platforms"]:
        poly(a, xy(cam, p), HIGH)


def mihara_castle(j, u):
    if j == 2:
        return floating(u)
    cams = {
        0: drift(fit(133.0806, 34.3990, 133.0853, 34.4024, (20, 230, 960, 1060)), u, 0.06),
        1: drift(fit(133.0802, 34.3985, 133.0860, 34.4026, (20, 230, 960, 1060)), u, 0.05),
        3: drift(fit(133.0794, 34.3979, 133.0875, 34.4034, (20, 230, 960, 1060)), u, 0.04),
        4: drift(fit(133.0808, 34.3995, 133.0846, 34.4022, (20, 230, 960, 1060)), u, 0.05),
        5: move(fit(133.0806, 34.3988, 133.0856, 34.4024, (20, 230, 960, 1060)), fit(*MIHARA, (20, 230, 960, 1060)), seg(u, 0, 1)),
    }
    cam = cams[j]
    a = streets(cam, "mihara")
    old, new = xy(cam, sanyo_old()), xy(cam, bullet("sanyo", 133.070, 133.095))
    s = xy(cam, (133.0829, 34.4007))
    castle = xy(cam, HONMARU)
    if j in (0, 4, 5):
        remains(a, cam, u, 1, j == 0)
    if j == 3:
        poly(a, castle, MINT, 0.5)
        line(a, np.vstack([castle, castle[:1]]), WHITE, 12)
        f = seg(u, 0.1, 0.6)
        line(a, old, TRACK, 26, max(f, 0.02))
        if f < 1:
            dot(a, *cut(old, 0, max(f, 0.02))[-1], 26, WHITE)
        else:
            run(a, old, (u - 0.6) / 0.4, WHITE)
        put(a, *(castle[:2].mean(0) - (0, 80)), "本丸", 120, WHITE)
        k = seg(u, 0.55, 0.7)
        if k > 0:
            pin(a, xy(cam, (133.0831, 34.4005)), "", q=k, r_=34)
            put(a, 930, xy(cam, (0, 34.4005))[1] + 100, "鉄道", 120, TRACK, k, "r")
        top(a, "1894年", 210, WHITE)
        note(a, "本丸は模式図、街はいまの地図", 60, 1046)
        return a
    station(a, cam)
    line(a, old, TRACK, 14)
    line(a, new, CORAL, 24)
    run(a, new, (u * 1.15) % 1, WHITE, 0.12, 14)
    if j == 0:
        put(a, 60, s[1] + 175, "三原駅", 150, WHITE, 1, "l")
        top(a, "何の上にある？", 130)
        pulse(a, xy(cam, (133.0827, 34.4013)), u, MINT, 150)
        put(a, 905, 940, "？", 260, WHITE, 1, "r")
    elif j == 1:
        q = seg(u, 0.05, 0.35)
        remains(a, cam, u)
        poly(a, castle, MINT, 0.62 * q)
        line(a, np.vstack([castle, castle[:1]]), WHITE, 14, max(q, 0.02))
        line(a, new, CORAL, 24)
        put(a, 490, 120, "お城", 220, MINT)
        put(a, *(castle[:2].mean(0) - (0, 95)), "本丸の跡", 120, WHITE, seg(u, 0.55, 0.7))
        put(a, 60, 1046, "本丸の形は模式図", 46, GREY, 1, "l")
    elif j == 4:
        t = xy(cam, (133.0827, 34.4013))
        b = xy(cam, (133.0827, 34.40045))
        put(a, t[0], t[1] - 130, "天主台", 120, WHITE)
        arrow(a, b, t, MINT, 30, seg(u, 0.35, 0.6))
        pulse(a, t, u, MINT, 62) if u > 0.6 else None
        pin(a, b, "", r_=30)
        put(a, b[0], b[1] + 110, "駅の中", 130, MINT, seg(u, 0.3, 0.42))
        put(a, 490, 110, "新幹線も本丸の跡", 104, CORAL)
    else:
        poly(a, castle, MINT, 0.45)
        line(a, np.vstack([castle, castle[:1]]), WHITE, 10)
        line(a, new, CORAL, 24)
        put(a, 490, 110, "昔は何だった？", 130)
        ask(a, 800, 880, 300, WHITE, 1, u)
        note(a, "本丸の形は模式図", 60, 1046)
    return a


def turret(a, x, y, s=1.0):
    """櫓 (2 階建て)。三原城に天守があったとは描かない。"""
    for w, h, d in ((74, 62, 0), (54, 50, 84)):
        box(a, x - w * s, y - (d + h) * s, x + w * s, y - d * s, WHITE)
        box(a, x - 9 * s, y - (d + h - 14) * s, x + 9 * s, y - (d + h - 36) * s, BG)
        e = y - (d + h) * s
        poly(a, [(x - (w + 24) * s, e + 4), (x + (w + 24) * s, e + 4), (x + (w - 22) * s, e - 30 * s), (x - (w - 22) * s, e - 30 * s)], EDGE)


def floating(u):
    """海の側から見た城の模式図。潮が満ちて、石垣が海に囲まれる。"""
    a = blank()
    mountain(a, 250, 860, 1000, 520, mix(GREEN, BG, 0.55))
    mountain(a, 800, 860, 900, 430, mix(GREEN, BG, 0.65))
    poly(a, [(95, 850), (125, 610), (855, 610), (885, 850)], BROWN)
    for i in range(5):  # 石垣の目
        y = 640 + 46 * i
        for k in range(11):
            x = 125 + 72 * k + 36 * (i % 2)
            if x < 815:
                ring(a, x + 20, y + 10, 17, mix(BROWN, BG, 0.45), 5)
    box(a, 125, 568, 855, 612, WHITE)
    box(a, 115, 552, 865, 572, EDGE)
    for x, s in ((190, 1.05), (490, 1.3), (790, 1.05)):
        turret(a, x, 612, s)
    waves(a, 850 - 105 * seg(u, 0, 0.45), u, WATER, 13)
    ship(a, 80 + 300 * u, 985, 0.75, HIGH, GREY)
    k = seg(u, 0.4, 0.65)
    if k > 0:
        line(a, [(490 - 395 * k, 255), (490 + 395 * k, 255)], MINT, 14)
        for d in (-395, 395):
            line(a, [(490 + d * k, 225), (490 + d * k, 285)], MINT, 14)
    put(a, 490, 130, "約900m", 200, MINT, seg(u, 0.4, 0.55))
    if u < 0.4:
        put(a, 490, 130, "海に浮かぶ城", 140, WHITE, 1 - seg(u, 0.3, 0.4))
    note(a, SKETCH, 60, 1046)
    return a


# ---- ほかの鉄道が来ない 3 つの駅
relief("shin-west-long", 127.5, 29.0, 143.5, 41.5, high=2200)
relief("shin-west-fuji", 138.57, 35.06, 138.76, 35.24, high=500)
relief("shin-west-onomichi", 133.09, 34.32, 133.29, 34.52, high=500)
relief("shin-west-hiroshima", 132.64, 34.29, 132.88, 34.53, high=700)
relief("shin-west-anjo", 137.02, 34.93, 137.11, 35.01, high=120)
ROUTE = fit(130.3, 33.2, 139.9, 36.2, (40, 330, 950, 760))
LONELY = {  # 駅: 線、地形、線路の場所、となりの鉄道の駅、線の名前、距離 (README の値)
    "新富士": ("tokaido", "shin-west-fuji", "shin-fuji", "富士", "東海道線", "約1.2km"),
    "新尾道": ("sanyo", "shin-west-onomichi", "shin-onomichi", "尾道", "山陽線", "約2.7km"),
    "東広島": ("sanyo", "shin-west-hiroshima", "higashi-hiroshima", "西条", "山陽線", "約4.8km"),
}


@lru_cache(None)
def other(place, name):
    """ほかの鉄道の駅の真ん中。"""
    p = [s["path"] for s in shape(f"ss-{place}")["stations"][name] if "新幹線" not in s["line"]][0]
    return np.array(p[len(p) // 2])


@lru_cache(1)
def all_stops():
    """東京から博多までの 35 駅 (東から西)。"""
    d = shape("ss-shinkansen")["stations"]
    return sorted({**d["tokaido"], **d["sanyo"]}.items(), key=lambda x: -x[1][0])


def route_map(cam, w=16):
    a = ground("shin-west-long", cam)
    for k in ("tokaido", "sanyo"):
        line(a, xy(cam, np.array(shape("ss-shinkansen")["routes"][k])[::12]), CORAL, w)
    return a


def others(a, cam, place, w=14):
    """ほかの鉄道の線。切れ切れの端が見えないように、縁を先に描く。"""
    got = [xy(cam, p) for k, v in shape(f"ss-{place}")["lines"].items() if "新幹線" not in k for p in v]
    for c, k in ((BG, w + 8), (TRACK, w)):
        for q in got:
            if seen(q):
                line(a, q, c, k, halo=False)


def lonely_columns(u):
    """3 つの駅を、同じ縮尺の地図で左から並べる。"""
    out = blank()
    for i, (name, (key, base, place, near, _, km)) in enumerate(LONELY.items()):
        q = seg(u, 0.14 * i - 0.06, 0.14 * i + 0.05)
        s, t = stop(key, name), other(place, near)
        mid = (s + t) / 2
        cam = np.array([mid[0], merc(mid[1]), 9000, 162 + 325 * i, 580])
        cam = drift(cam, u, 0.03)
        a = ground(base, cam)
        others(a, cam, place)
        line(a, xy(cam, bullet(key, s[0] - 0.1, s[0] + 0.1)), CORAL, 22)
        ps, pt = xy(cam, s), xy(cam, t)
        line(a, [ps, pt], WHITE, 12, seg(u, 0.14 * i + 0.02, 0.14 * i + 0.16), DASH, False)
        dot(a, *pt, 20, TRACK)
        dot(a, *ps, 27, WHITE)
        if u > 0.45:
            pulse(a, ps, u, MINT, 46)
        x0, x1 = 325 * i, 325 * i + 319
        out[230:, x0:x1] = np.round(a[230:, x0:x1] * (0.35 + 0.65 * q)).astype(np.uint8)
        up = ps[1] < pt[1]
        put(out, x0 + 160, ps[1] + (-85 if up else 88), name, 92, WHITE, q)
        put(out, x0 + 160, pt[1] + (80 if up else -80), near + "駅", 76, TRACK, q)
        put(out, x0 + 160, 1010, km, 66, MINT, seg(u, 0.14 * i + 0.1, 0.14 * i + 0.2))
    for i in (1, 2):
        box(out, 325 * i - 6, 230, 325 * i, 1080, BG)
    put(out, 490, 115, "1988年3月13日", 124, MINT, seg(u, 0.42, 0.52))
    if u < 0.42:
        put(out, 490, 115, "この3駅", 150, WHITE)
    return out


def lonely_three(j, u):
    if j == 0:
        cam = drift(fit(132.715, 34.372, 132.805, 34.452, (20, 230, 960, 1050)), u, 0.05)
        a = ground("shin-west-hiroshima", cam)
        others(a, cam, "higashi-hiroshima", 20)
        m = xy(cam, bullet("sanyo", 132.65, 132.87))
        line(a, m, CORAL, 28)
        run(a, m, 0.2 + 0.65 * u, WHITE, 0.08, 16)
        s, t = xy(cam, stop("sanyo", "東広島")), xy(cam, other("higashi-hiroshima", "西条"))
        line(a, [s, t], WHITE, 16, 0.3 + 0.7 * seg(u, 0, 0.5), DASH, False)
        dot(a, *t, 28, TRACK)
        dot(a, *s, 36, WHITE)
        pulse(a, s, u, MINT, 62)
        put(a, s[0] + 75, s[1] + 95, "新幹線の駅", 100, CORAL, 1, "l")
        put(a, t[0] + 60, t[1] - 90, "ほかの鉄道", 100, TRACK, 1, "l")
        top(a, "この形、いくつ？", 112)
        return a
    if j == 1:
        cam = drift(ROUTE, u, 0.04)
        a = route_map(cam)
        rows = all_stops()
        f = 35 * seg(u, 0.02, 0.45)
        for i, (name, p) in enumerate(rows):
            if name not in LONELY:
                dot(a, *xy(cam, p), 13 if i > f else 7, WHITE if i > f else GREY)
        for i, (name, p) in enumerate(rows):
            if name in LONELY:
                q = xy(cam, p)
                lit = i <= f
                dot(a, *q, 24 if lit else 13, MINT if lit else WHITE)
                if lit:
                    pulse(a, q, u, MINT, 44)
        put(a, 490, 170, "3つ", 290, MINT, seg(u, 0.05, 0.2))
        put(a, 490, 920, "3駅とも同じ誕生日", 100, WHITE, seg(u, 0.5, 0.65))
        return a
    if j == 2:
        return lonely_columns(u)
    if j == 3:
        cam = drift(ROUTE, u, 0.03)
        a = route_map(cam)
        y = {"新富士": (235, -85, "l"), "掛川": (345, 35, "r"), "三河安城": (455, 30, "r"), "新尾道": (235, -30, "l"), "東広島": (345, 30, "r")}
        for i, (name, (h, dx, side)) in enumerate(y.items()):
            p = xy(cam, dict(all_stops())[name])
            q = seg(u, 0.03 * i, 0.25 + 0.03 * i)
            line(a, [p, (p[0], p[1] - (p[1] - h - 40) * max(q, 0.02))], WHITE, 10)
            dot(a, *p, 19, MINT)
            put(a, p[0] + dx, h, name, 84, MINT, seg(q, 0.6, 1), side)
            for k in range(3):  # 地元から集まるお金
                t = (u * 2.2 + k / 3 + 0.17 * i) % 1
                if u > 0.45:
                    c = (p[0] + (1 - t) * 60 * (k - 1), 860 - (860 - p[1] - 20) * t)
                    dot(a, *c, 21, ICE)
                    ring(a, *c, 12, BG, 4)
        put(a, 490, 95, "5駅", 170, WHITE)
        put(a, 490, 945, "お金は 地元から", 118, ICE, seg(u, 0.45, 0.58))
        return a
    if j == 4:
        cam = drift(fit(137.0575, 34.9638, 137.0675, 34.9730, (20, 230, 960, 1060)), u, 0.05)
        a = ground("shin-west-anjo", cam)
        others(a, cam, "mikawa-anjo", 24)
        m = xy(cam, bullet("tokaido", 137.02, 137.11))
        line(a, m, CORAL, 30)
        s, t = xy(cam, stop("tokaido", "三河安城")), xy(cam, other("mikawa-anjo", "三河安城"))
        k = seg(u, 0.1, 0.35)
        line(a, [s, t], MINT, 26, seg(u, 0.55, 0.8))
        for p in (s, t):
            if k > 0:
                dot(a, *p, 46 * k + 4, WHITE)
            if 0.35 < u:
                pulse(a, p, u, MINT, 68)
        run(a, m, u, WHITE, 0.08, 16)
        top(a, "三河安城駅", 150)
        put(a, 60, s[1] + 170, "新幹線の駅", 104, CORAL, seg(u, 0.15, 0.3), "l")
        put(a, 930, t[1] - 130, "在来線の駅", 104, TRACK, seg(u, 0.15, 0.3), "r")
        put(a, 490, 985, "同時に造った", 130, MINT, seg(u, 0.35, 0.5))
        return a
    a = blank()  # 駅に集まる線を 1 本ずつ足していく
    c = np.array([490, 610])
    for i, deg in enumerate((180, 28, -38, -142, -90)):
        d = np.array([math.cos(math.radians(deg)), -math.sin(math.radians(deg))])
        q = seg(u, 0.17 * i - 0.1, 0.17 * i + 0.08)
        if q > 0:
            e = c + d * 800
            line(a, [e, e + (c - e) * q], CORAL if i == 0 else TRACK, 34)
            if q >= 1:
                dot(a, *(c + d * (650 - 560 * ((u * 1.4 + 0.2 * i) % 1))), 26, WHITE)
    box(a, c[0] - 170, c[1] - 85, c[0] + 170, c[1] + 85, WHITE)
    box(a, c[0] - 158, c[1] - 73, c[0] + 158, c[1] + 73, LAND)
    put(a, *c, "駅", 130, WHITE)
    put(a, 40, 480, "新幹線", 100, CORAL, 1, "l")
    put(a, 490, 170, "何本 来る？", 165, WHITE)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 掛川駅の寄付
relief("shin-west-shizuoka", 137.3, 34.1, 138.9, 35.6, high=1600)
KAKEGAWA = (138.0105, 34.7635, 138.0245, 34.7755)


def coin(a, x, y, s=1.0):
    dot(a, x, y, 34 * s, ICE)
    ring(a, x, y, 23 * s, BG, max(2, round(5 * s)))


def kakegawa_town(j, u):
    cam = drift(fit(*KAKEGAWA, (20, 200, 960, 1060)), u, 0.05)
    a = streets(cam, "kakegawa", 11, 5, mix(HIGH, LAND, 0.45) if j == 0 else BUILT)
    for q in local("kakegawa", "東海道線"):
        q = xy(cam, q)
        if seen(q):
            line(a, q, TRACK, 12)
    m, s = xy(cam, bullet("tokaido", 137.99, 138.045)), xy(cam, stop("tokaido", "掛川"))
    line(a, m, CORAL, 26)
    if j == 0:
        for t in (0.35, 0.95):  # 止まらずに通り過ぎる
            run(a, m, (u * 1.5 + t) % 1.3, WHITE, 0.16, 16)
        for k in range(12):
            t = 2 * math.pi * k / 12 + u * 2
            dot(a, s[0] + 92 * math.cos(t), s[1] + 92 * math.sin(t), 11, MINT)
        put(a, 490, 125, "1戸いくら？", 160, WHITE)
        put(a, 60, 815, "掛川", 190, WHITE, 1, "l")
        put(a, 60, 985, "新幹線の駅は まだ無い", 84, MINT, 1, "l")
        return a
    k = seg(u, 0.5, 0.62)
    if k > 0:
        for p in osm("kakegawa")["platforms"]:
            poly(a, xy(cam, p), HIGH)
        line(a, m, CORAL, 26)
        dot(a, *s, 50 * k, WHITE)
        pulse(a, s, u, MINT, 82)
    run(a, m, (u * 2) % 1 if u < 0.5 else min(0.5, (u - 0.5) * 1.6) / 0.5 * part(m, s), WHITE, 0.14, 16)
    year = 1977 + int(round(11 * min(1, u / 0.5)))
    put(a, 490, 140, f"{year}年", 230, MINT if year == 1988 else WHITE)
    put(a, 60, 955, "運動から11年", 130, WHITE, seg(u, 0.35, 0.48), "l")
    put(a, s[0], s[1] + 145, "掛川", 120, WHITE, max(k, 0.0))
    return a


def part(m, s):
    """線 m の上で、点 s にいちばん近い所の割合。"""
    i = int(np.argmin(np.hypot(*(m - s).T)))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]
    return d[i] / d[-1]


def kakegawa_donation(j, u):
    if j in (0, 4):
        return kakegawa_town(j, u)
    if j == 2:
        cam = drift(fit(137.66, 34.55, 138.47, 35.1, (30, 270, 950, 1000)), u, 0.04)
        a = ground("shin-west-shizuoka", cam)
        whole = bullet("tokaido", 137.3, 138.9)
        e, w = stop("tokaido", "静岡"), stop("tokaido", "浜松")
        line(a, xy(cam, whole), CORAL, 14)
        part_ = xy(cam, bullet("tokaido", w[0], e[0]))
        line(a, part_, MINT, 32, 0.03 + 0.97 * seg(u, 0.03, 0.42))
        for p, name, dx, dy in ((e, "静岡", -40, -100), (w, "浜松", 20, -110)):
            pin(a, xy(cam, p), "", r_=28)
            q = xy(cam, p)
            put(a, q[0] + dx, q[1] + dy, name, 120, WHITE)
        number(a, u, 71.5, "km", 145, 230, MINT, ".1f", start=0.03, end=0.42)
        k = seg(u, 0.5, 0.62)
        if k > 0:
            c = xy(cam, stop("tokaido", "掛川"))
            ring(a, *c, 48 * k, WHITE, 12)
            cross(a, *c, 34, CORAL, k, 14)
            put(a, 490, 985, "新幹線の駅が無い", 112, WHITE, k)
        if u > 0.45:
            run(a, part_, (u - 0.45) / 0.55, WHITE, 0.1, 14)
        return a
    a = blank()
    if j == 1:
        for i in range(4):
            house(a, 120 + 165 * i, 990, 1.05)
        building(a, 820, 990, 170, 330, GREY)
        for i in range(30):  # 家と会社から集まるお金
            t = (u * 2.1 + i * 0.377) % 1
            x0 = (120, 285, 450, 615, 820)[i % 5]
            y0 = 860 if i % 5 < 4 else 670
            if u * 2.1 > 0.2 * (i % 5) * 0.5:
                coin(a, x0 + (490 - x0) * t, y0 + (500 - y0) * t, 0.9)
        box(a, 190, 420, 790, 560, BG)
        if u < 0.38:
            put(a, 490, 130, "1戸", 150, WHITE)
            put(a, 490, 350, "10万円", 270, ICE, seg(u, -0.05, 0.03))
        else:
            put(a, 490, 130, "企業も合わせ", 130, WHITE)
            number(a, u, 30, "億円", 370, 330, MINT, start=0.38, end=0.62)
        note(a, SKETCH, 60, 1046)
    elif j == 3:
        put(a, 490, 110, "駅を足す条件", 140, WHITE)
        for i, (name, color) in enumerate((("技術", LAND), ("ダイヤ", LAND), ("国鉄の収支", LAND), ("地元の負担", MINT))):
            y = 300 + 205 * i
            q = seg(u, 0.09 * i - 0.07, 0.09 * i + 0.03)
            last = i == 3
            k = seg(u, 0.42, 0.55) if last else 0
            box(a, 60, y - 86, 60 + 860 * max(q, 0.03), y + 86, mix(LAND, mix(MINT, BG, 0.45), k))
            put(a, 110, y, name, 112, WHITE, q, "l")
            if last and k > 0:
                for m in range(3):
                    coin(a, 775 + 58 * m, y - 8 * abs(math.sin(u * 16 + m)), 1.0)
        if u > 0.5:
            x = 8 * math.sin(u * 20)
            for p0, p1 in (((48 - x, 817), (932 + x, 817)), ((48 - x, 1013), (932 + x, 1013))):
                line(a, [p0, p1], MINT, 12)
    else:
        for i in range(10):  # 1 万円ずつ、10 枚
            q = seg(u, 0.03 * i - 0.06, 0.03 * i + 0.06)
            if q > 0:
                x, y = 85 + 62 * i, 330 + 90 * (1 - q)
                box(a, x - 6, y - 76, x + 296, y + 76, BG)
                box(a, x, y - 70, x + 290, y + 70, ICE)
                box(a, x + 14, y - 56, x + 276, y + 56, mix(ICE, BG, 0.25))
                dot(a, x + 145, y, 34, ICE, 0)
        put(a, 490, 125, "10万円", 200, ICE)
        quiz(a, u, ["出す", "出さない"], 600, 235, 130, 620)
        note(a, SKETCH, 60, 1046)
    return a


# ---- 新山口駅の名前 (山口市は ICE、小郡町は MINT)
relief("shin-west-yamaguchi", 131.25, 33.95, 131.56, 34.25, high=600)
CITY = [(330, 250), (560, 205), (800, 250), (945, 400), (925, 640), (760, 760), (600, 640), (470, 560), (330, 450)]
TOWN = [(330, 450), (470, 560), (600, 640), (610, 800), (480, 935), (250, 950), (90, 830), (80, 640), (180, 500)]


def plate(a, x, y, msg, color, q=1.0, w=620, h=210, size=150):
    """駅の名前の札。q は裏返しの開き具合 (0 で横から見た形)。"""
    k = max(q, 0.03)
    box(a, x - w / 2 * k - 8, y - h / 2 - 8, x + w / 2 * k + 8, y + h / 2 + 8, BG)
    box(a, x - w / 2 * k, y - h / 2, x + w / 2 * k, y + h / 2, color)
    box(a, x - (w / 2 - 14) * k, y - h / 2 + 14, x + (w / 2 - 14) * k, y + h / 2 - 14, LAND)
    if q > 0.93:
        put(a, x, y, msg, size, WHITE)


def express(a, x, y, s=1.0, color=CORAL):
    """左を向いた新幹線。x は先頭。"""
    poly(a, [(x, y), (x + 45 * s, y - 45 * s), (x + 190 * s, y - 120 * s), (x + 1300 * s, y - 120 * s), (x + 1300 * s, y)], WHITE)
    box(a, x + 30 * s, y - 34 * s, x + 1300 * s, y - 18 * s, color)
    poly(a, [(x + 120 * s, y - 78 * s), (x + 185 * s, y - 108 * s), (x + 215 * s, y - 108 * s), (x + 215 * s, y - 78 * s)], BG)
    for i in range(12):
        box(a, x + (260 + 85 * i) * s, y - 98 * s, x + (305 + 85 * i) * s, y - 62 * s, BG)


def towns(a, u, one=0.0):
    """市と町の模式図。one で 1 つの市になる。"""
    poly(a, CITY, mix(ICE, BG, 0.45))
    poly(a, TOWN, mix(mix(MINT, BG, 0.45), mix(ICE, BG, 0.45), one))
    if one < 1:
        line(a, TOWN[:4][:3], WHITE, 14, 1 - one, None, False)
    line(a, [(-20, 900), (250, 780), (640, 840), (1100, 860)], CORAL, 26)


def shin_yamaguchi_name(j, u):
    a = blank()
    if j in (0, 5):
        st = stop("sanyo", "新山口")
        if j == 0:
            cam = drift(fit(131.335, 34.040, 131.465, 34.150, (20, 200, 960, 1060)), u, 0.06)
            a = ground("shin-west-yamaguchi", cam)
        else:
            cam = drift(fit(*bounds(town("山口県", "山口市")), (40, 230, 940, 1050)), u, 0.04)
            a = land(cam)
            city(a, cam, "山口県", "山口市", mix(ICE, BG, 0.45), 1, WHITE)
        others(a, cam, "shin-yamaguchi", 12 if j == 0 else 7)
        m, p = xy(cam, bullet("sanyo", 130.9, 132.2)), xy(cam, st)
        line(a, m, CORAL, 26 if j == 0 else 18)
        run(a, m, u if j else 0.3 + 0.4 * u, WHITE, 0.06, 14)
        dot(a, *p, 32 if j == 0 else 24, WHITE)
        pulse(a, p, u, MINT if j == 0 else WHITE, 62)
        if j == 0:
            put(a, 490, 125, "昔の名前は？", 150, WHITE)
            t = math.cos(math.pi * seg(u, 0.35, 0.6))  # 札が裏返る
            plate(a, 490, 400, "新山口駅" if t > 0 else "？", WHITE if t > 0 else CORAL, abs(t), 700, 230, 165 if t > 0 else 210)
        else:
            put(a, 490, 120, "駅と町、同じ名前？", 100, WHITE)
            c = xy(cam, (131.56, 34.25))
            put(a, *c, "山口市", 150, ICE)
            put(a, p[0] + 60, p[1] + 110, "新山口駅", 110, WHITE, 1, "l")
        return a
    if j in (1, 4):
        one = seg(u, 0.35, 0.6) if j == 4 else 0
        towns(a, u, one)
        s = (330, 790)
        dot(a, *s, 34, WHITE)
        pulse(a, s, u, WHITE, 64)
        run(a, [(1100, 860), (640, 840), (250, 780), (-20, 900)], u, WHITE, 0.1, 14)
        put(a, 655, 400, "山口市", 170, ICE)
        if j == 1:
            put(a, 490, 110, "駅は 小郡町に", 135, MINT, seg(u, 0.0, 0.12))
            put(a, 345, 640, "小郡町", 130, MINT)
            put(a, 60, 905, "駅", 130, WHITE, 1, "l")
        else:
            put(a, 490, 110, "2年後に合併", 150, WHITE)
            put(a, 345, 640, "小郡町", 130, MINT, 1 - seg(u, 0.3, 0.42))
            put(a, 60, 910, "山口市の駅", 130, WHITE, seg(u, 0.6, 0.72), "l")
    elif j == 2:
        put(a, 490, 115, "駅の名前は？", 150, WHITE)
        d = 10 * math.sin(u * 30)
        for x, name, word, c, t0 in ((250, "山口市", "新山口", ICE, 0.0), (730, "小郡町", "小郡", MINT, 0.42)):
            q = seg(u, t0 - 0.05, t0 + 0.1)
            for k in range(3):
                person(a, x - 130 + 130 * k, 830 - (12 * abs(math.sin(u * 18 + k)) if q == 1 else 0), 1.6, c)
            line(a, [(x, 630), (x, 470)], GREY, 16)
            put(a, x, 920, name, 125, c)
            plate(a, x + (d if q == 1 else 0) * (1 if x < 490 else -1), 410, word, c, q, 440, 200, 125)
    else:
        put(a, 490, 125, "2003年", 220, WHITE)
        t = math.cos(math.pi * seg(u, 0.5, 0.72))
        plate(a, 490, 440, "小郡駅" if t > 0 else "新山口駅", MINT if t > 0 else ICE, abs(t), 740, 240, 170)
        box(a, 0, 905, 1080, 930, GREY)
        x = 1080 - 960 * seg(u, -0.1, 0.5)
        express(a, x, 900, 1.25)
        put(a, 490, 680, "のぞみが止まる", 120, CORAL, seg(u, 0.15, 0.3))
        for k in range(8):
            box(a, 130 * k + 10, 930, 130 * k + 80, 952, mix(GREY, BG, 0.5))
        if u > 0.72:
            k = (u - 0.72) / 0.28
            for i in range(10):
                t = 2 * math.pi * i / 10
                dot(a, 490 + (400 + 50 * k) * math.cos(t), 440 + (150 + 50 * k) * math.sin(t), 13 * (1 - k) + 2, ICE, 0)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 品川駅の折り返し
relief("shin-west-tokyo", 139.62, 35.53, 139.88, 35.77, high=120)
STEP = 15  # 東京駅の折り返しの限界 (1 時間の本数)


def bay_map(j, u):
    near, wide = fit(139.716, 35.620, 139.790, 35.688, (20, 220, 960, 1050)), fit(139.700, 35.605, 139.806, 35.703, (20, 220, 960, 1050))
    cam = drift(near, u, 0.05) if j == 0 else move(near, wide, seg(u, 0, 1))
    a = ground("shin-west-tokyo", cam)
    for p in local("tokyo-shinagawa", "山手線"):
        line(a, xy(cam, p), TRACK, 9, halo=False)
    m = xy(cam, bullet("tokaido", 139.62, 139.80))
    e, s = xy(cam, stop("tokaido", "東京")), xy(cam, stop("tokaido", "品川"))
    line(a, m, CORAL, 26)
    gap = cut(m, 0, part(m, s))
    if j == 0:
        line(a, gap, MINT, 34, 0.25 + 0.75 * seg(u, 0, 0.35))
        run(a, gap, (u * 1.6) % 1, WHITE, 0.14, 15)
        put(a, 490, 125, "近いのに なぜ？", 125, WHITE)
        put(a, 40, 560, "7km", 195, MINT, 1, "l")
    else:
        for k in range(4):
            run(a, m, (u * 0.9 + k / 4) % 1, WHITE, 0.05, 14)
        put(a, 490, 125, "予定と違う駅", 150, WHITE)
        ask(a, 820, 530, 300, WHITE, 1, u)
    for p, name, dx, dy in ((e, "東京", -50, 20), (s, "品川", 65, 60)):
        dot(a, *p, 32, WHITE)
        pulse(a, p, u, MINT if name == "品川" else WHITE, 58)
        put(a, p[0] + dx, p[1] + dy, name, 135, WHITE, 1, "l" if dx > 0 else "r")
    return a


def loop(x1, y0=520, y1=700):
    """左から入り、x1 で折り返して、左へ出る道。"""
    t = np.linspace(-math.pi / 2, math.pi / 2, 30)
    r_ = (y1 - y0) / 2
    return np.vstack([[(-140, y0)], np.stack([x1 + 0.8 * r_ * np.cos(t), (y0 + y1) / 2 + r_ * np.sin(t)], 1), [(-140, y1)]])


def shuttle(a, path, f, color, s=0.85):
    x, y = cut(path, 0, min(max(f, 0.001), 1))[-1]
    coach(a, (x, y), (x + 10, y), s, color)


def yard(a, name_q=1.0):
    """東京駅と品川駅の線路の模式図。右の端が東京駅。"""
    for x, name, w in ((800, "東京", 250), (330, "品川", 250)):
        if name == "東京" or name_q > 0:
            c = mix(BG, LAND, 1 if name == "東京" else name_q)
            box(a, x - w / 2, 400, x + w / 2, 800, c)
            put(a, x, 330, name, 125, WHITE, 1 if name == "東京" else name_q)
    line(a, loop(800), TRACK, 16, halo=False)


def shinagawa_turn(j, u):
    if j in (0, 5):
        return bay_map(j, u)
    a = blank()
    if j == 1:
        yard(a)
        n = 2 + 5 * seg(u, 0.05, 0.5)  # 走る列車が増えていく
        for k in range(7):
            if k < n:
                shuttle(a, loop(800), (u * 0.9 + k / 7) % 1, CORAL, 0.82)
        put(a, 490, 120, "本数を増やす", 145, CORAL)
        put(a, 490, 905, "でも、計画は…", 130, WHITE, seg(u, 0.6, 0.72))
    elif j == 2:
        yard(a, 0)
        done = min(STEP, int(u / 0.5 * STEP) + 1)
        for k in range(4):
            shuttle(a, loop(800), (u * 1.3 + k / 4) % 1, CORAL)
        put(a, 60, 150, "1時間に", 100, WHITE, 1, "l")
        put(a, 930, 140, f"{done}本", 210, MINT if done == STEP else WHITE, 1, "r")
        for i in range(STEP):
            x = 65 + 58.5 * i
            box(a, x, 860, x + 46, 960, CORAL if i < done else LAND)
        if done == STEP:
            k = 5 * math.sin(u * 30)
            line(a, [(948 + k, 840), (948 + k, 980)], WHITE, 14)
            put(a, 60, 790, "ここが限界", 104, MINT, seg(u, 0.55, 0.65), "l")
    elif j == 3:
        yard(a)
        line(a, loop(330, 560, 660), MINT, 20, 0.05 + 0.95 * seg(u, 0.05, 0.35), None, False)
        for k in range(3):
            shuttle(a, loop(800), (u * 0.8 + k / 3) % 1, CORAL, 0.82)
        if u > 0.3:
            for k in range(2):
                shuttle(a, loop(330, 560, 660), (u * 1.5 + k / 2) % 1, MINT, 0.82)
        put(a, 490, 120, "品川でも折り返す", 114, MINT)
        pulse(a, (370, 610), u, MINT, 110)
        put(a, 490, 905, "2つの駅で 増やす", 110, WHITE, seg(u, 0.4, 0.55))
    else:
        yard(a)
        k = seg(u, 0.35, 0.55)
        if k < 1:
            line(a, loop(330, 560, 660), mix(MINT, LAND, k), 20, 1, None, False)
            shuttle(a, loop(330, 560, 660), (u * 1.5) % 1, mix(MINT, LAND, k), 0.82)
        for i in range(6):
            if i < 3 + 3 * k:
                shuttle(a, loop(800), (u * 1.5 + i / 6) % 1, CORAL, 0.82)
        pulse(a, (800, 610), u, MINT, 160)
        put(a, 490, 120, "東京駅を改良", 145, MINT)
        cross(a, 330, 600, 90, CORAL, seg(u, 0.45, 0.6), 24)
        put(a, 490, 905, "東京駅だけで足りた", 100, WHITE, seg(u, 0.55, 0.68))
    note(a, SKETCH, 60, 1046)
    return a
