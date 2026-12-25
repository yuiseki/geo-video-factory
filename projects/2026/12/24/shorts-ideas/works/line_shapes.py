"""道すじの形。根拠は projects/_ideas/line-shapes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *

C_RAIL = "線路：国土数値情報（鉄道）"
C_MAP = f"{C_RAIL} ／ {C_GSI}"
C_DIET = "帝国議会会議録（1926年2月19日、衆議院）"
C_WARD = f"{C_RAIL} ／ 国勢調査の境界"
C_JCCA = "建設コンサルタンツ協会「丸ノ内線」講演録"
C_YAMA = "小野田滋「山手線環状運転100年」"
C_NORI = "乗りものニュース"
C_ROAD = f"道：{OSM} ／ {C_GSI}"
C_CITY = f"道：{OSM} ／ 国勢調査の境界"
C_TOMEI = "建設コンサルタンツ協会誌294号"
C_HAKONE = "箱根ナビ"
C_SHUTO = "道路行政セミナー（2012年）"
C_NAGANO = "長野県のブログ"
C_TOCHIGI = "栃木県 日光土木事務所"
S_ROAD = f"道の形　{S_OSM}"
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
    "tomei": dict(
        title="東名高速の下り線は、なぜ右ルートと左ルートに分かれる？",
        sub="神奈川県と静岡県 ｜ 東名高速道路",
        head="なぜ2つに分かれる？",
        lines=[
            ("東名高速の下り線には、なぜ、右と左の、2つのルートがある？", "東名高速の下り線|なぜ右と左がある？", C_ROAD),
            ("昔の上り線を、下り線に変えて、使っているからです。", "昔の上り線を|下り線に変えた", f"{C_TOMEI} ／ {C_ROAD}"),
            ("分かれるのは、神奈川県の大井松田と、静岡県の御殿場の間です。", "大井松田と|御殿場の間", C_ROAD),
            ("車がふえても、山の中の橋とトンネルは、広げるのが大変でした。", "山の橋とトンネルは|広げるのが大変", f"{C_TOMEI} ／ 模式図"),
            ("上り線を別に造って、古い上り線を、下りに回しました。", "1991年に完成|上り線を別に造った", f"{C_TOMEI} ／ {C_ROAD}"),
            ("では、昔の東海道線は、なぜ、御殿場を回っていたのでしょう？", "昔の東海道線は|なぜ御殿場回り？", C_MAP),
        ],
        basis=["9. 東名高速"] * 5 + ["12. 御殿場線 (gotemba が答える)"],
        note="左右のどちらが早いかは言わない。gotemba より先に出す。",
        description=f"""東名高速道路の下り線は、大井松田ICと御殿場ICの間で、左ルートと右ルートに分かれます。左ルートは元の下り線の2車線、右ルートは元の上り線の2車線です。

1969年に開通したときは、片側2車線でした。車がふえて渋滞が続いたので、片側3車線に広げることになりました。山の中は曲線、橋、トンネルが多く、両側へ広げる工事は難しいと考えられました。そこで、3車線の上り線を新しく造り、元の上り線を下り線に転用しました。工事は1991年12月に終わりました。

山と道路の断面の絵は、模式図です。

出典・素材
髙橋真弓「ルート選択のある『東名高速道路（大井松田IC〜御殿場IC）』」、建設コンサルタンツ協会誌294号（2022年） https://www.jcca.or.jp/kaishi/294/294_toku6.pdf
{S_ROAD}
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "oedo": dict(
        title="都営大江戸線は、輪の形なのになぜぐるぐる回らない？",
        sub="東京都 ｜ 都営地下鉄 大江戸線",
        head="なぜ回らない？",
        lines=[
            ("東京の大江戸線は、輪の形なのに、なぜ、ぐるぐる回らないのでしょうか？", "大江戸線は輪なのに|なぜ回らない？", C_WARD),
            ("新宿で輪をつなぐと、お金がかかりすぎるため、とされています。", "新宿で輪をつなぐと|お金がかかりすぎる", f"{C_NORI} ／ {C_WARD}"),
            ("線路は、数字の6の形です。電車は、都庁前駅で折り返します。", "線路は数字の「6」|都庁前で折り返し", f"{C_NORI} ／ {C_WARD}"),
            ("大江戸線の新宿駅は、地下7階。つなぐには、もっと深く掘ります。", "新宿駅は地下7階|つなぐならもっと深く", f"{C_NORI} ／ 模式図"),
            ("都庁前から、ぐるりと回って、また都庁前まで、29キロです。", "ぐるりと回って|約29km", f"{C_RAIL}から計測"),
            ("では、首都高速は、なぜ、都心をぐるりと囲む輪なのでしょう？", "首都高は|なぜ輪の形？", C_CITY),
        ],
        basis=["10. 大江戸線"] * 5 + ["7. 首都高 (shutoko が答える)"],
        note="回らない理由は、都市交通史の研究者の記事が根拠。都の文書は見つかっていないので「とされています」を外さない。shutoko より先に出す。",
        description=f"""都営大江戸線は、都庁前駅からひと回りして都庁前駅へ戻る輪と、光が丘駅へのびる線でできています。電車は、光が丘駅から都庁前駅を通って都心をひと回りし、また都庁前駅に着いて折り返します。

輪の線路をつないで回り続ける案も、検討されました。新宿のまわりは道が狭く、もう1段深いトンネルが要るので、費用と技術の面から見送られたとされています。この理由は、都市交通史の研究者の記事によります。東京都の当時の文書では、確かめられていません。

地下の駅の絵は、模式図です。

出典・素材
枝久保達也「都営大江戸線が環状運転にならなかったワケ」、乗りものニュース（2018年） https://trafficnews.jp/post/81685
{S_RAIL}
{S_ROAD}
{S_PREF}""",
    ),
    "tatsuno": dict(
        title="中央本線は、なぜ岡谷から塩尻まで16キロも遠回りしていた？",
        sub="長野県 ｜ 中央本線",
        head="なぜ遠回り？",
        lines=[
            ("長野県の中央本線は、なぜ、16キロも遠回りしていたのでしょうか？", "長野県の中央本線|なぜ16kmも遠回り？", C_MAP),
            ("間に峠の山があり、昔は、長いトンネルが無かったからです。", "間に塩尻峠の山|長いトンネルが無い", f"国会会議録 ／ {C_MAP}"),
            ("南の辰野を回る、元の線路は、およそ28キロあります。", "辰野を回る線路|約28km", f"{C_RAIL}から計測"),
            ("山を抜けるトンネルができて、12キロに縮みました。", "トンネルの線路|約12km", f"国会会議録 ／ {C_RAIL}から計測"),
            ("1926年の近道の案は、国会で否決されました。", "1926年の近道の案|衆議院で否決", "帝国議会会議録（1926年3月3日、衆議院）"),
            ("では、電車で6.4キロ、歩けば2キロの線路は、何線でしょう？", "電車で6.4km|歩けば2kmの線は？", C_MAP),
        ],
        basis=["4. 中央本線"] * 5 + ["13. 飯田線 (iida が答える)"],
        note="伊藤大八が曲げた、とは言わない。最初に辰野を選んだ理由は諸説。iida より先に出す。",
        description=f"""中央本線の岡谷駅と塩尻駅の間は、1983年まで、南の辰野駅を回る線路だけでした。辰野回りは約27.8km、1983年に開業した塩嶺トンネルの線路は約11.7kmです。

最初に辰野を回った理由には、いくつかの説があります。地元の政治家、伊藤大八が線路を曲げたとも伝わり、「大八まわり」とも呼ばれます。確かめられる当時の資料は、見つけられませんでした。

1926年には、下諏訪と塩尻を結ぶ近道の案が国会に出ましたが、衆議院で否決されました。辰野を回る線路には、いまも列車が走っています。

出典・素材
塩嶺トンネルの長さと短縮　第91回国会 参議院（1980年3月29日） https://kokkai.ndl.go.jp/txt/109115268X00119800329/208
近道の案の否決　第51回帝国議会 衆議院（1926年3月3日） https://teikokugikai-i.ndl.go.jp/txt/005111976X00319260303/71
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "hakone": dict(
        title="箱根登山電車は、なぜ途中で3回も向きを変える？",
        sub="神奈川県箱根町 ｜ 箱根登山電車",
        head="なぜ3回も？",
        lines=[
            ("箱根登山電車は、なぜ、途中で3回も、向きを変えるのでしょうか？", "箱根登山電車は|なぜ3回向きを変える？", C_MAP),
            ("急な山の斜面を、ジグザグに登るためです。", "急な山の斜面を|ジグザグに登る", "箱根町観光協会 ／ 模式図"),
            ("はじめは、歯車で、もっと急な坂を登る計画でした。", "はじめの計画は|歯車で登る鉄道", f"{C_HAKONE} ／ 模式図"),
            ("折り返しを3か所入れて、坂を、およそ3分の2にゆるめました。", "折り返しを3か所|坂を約3分の2に", f"{C_HAKONE} ／ 模式図"),
            ("それでも、ふつうの車輪で登る鉄道では、日本一の急な坂です。", "ふつうの車輪では|日本一の急な坂", "箱根町観光協会 ／ 模式図"),
            ("では、日光のいろは坂は、なぜ、上りと下りが別の道でしょう？", "日光のいろは坂は|なぜ別々の道？", C_ROAD),
        ],
        basis=["11. 箱根登山電車"] * 5 + ["14. いろは坂 (iroha が答える)"],
        note="日本一は「歯車やケーブルを使わない鉄道」の中の話。駅伝の話はしない。iroha より先に出す。",
        description=f"""箱根登山電車は、箱根湯本駅と強羅駅の間の8.9kmで、出山信号場、大平台駅、上大平台信号場の3か所で向きを変えます。山の斜面を、ジグザグに登るためです。これをスイッチバックといいます。

はじめの計画は、歯車を使って、1000メートル進む間に125メートル登る鉄道でした。欧米の鉄道を調べたあと、折り返しを入れて、1000メートル進む間に80メートル登る坂にゆるめました。開業は1919年です。80パーミルは、歯車やケーブルを使わない鉄道では、日本でいちばん急な坂です。

坂の絵は、傾きを大きくした模式図です。

出典・素材
箱根町観光協会「箱根サステナブルツーリズム」 https://hakone.or.jp/sustainable-tourism/8367
箱根ナビ「箱根登山電車の歴史」 https://www.hakonenavi.jp/hakone-tozan/history/
建設コンサルタンツ協会誌234号（2007年） https://www.jcca.or.jp/kaishi/234/234_toku8_nakamura.pdf
{S_RAIL}
{S_ROAD}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "gotemba": dict(
        title="昔の東海道本線は、なぜ熱海でなく御殿場を回っていた？",
        sub="神奈川県と静岡県 ｜ 御殿場線",
        head="なぜ御殿場回り？",
        lines=[
            ("昔の東海道線は、なぜ、熱海でなく、御殿場を回っていた？", "昔の東海道線は|なぜ御殿場回り？", C_MAP),
            ("熱海の先の山を抜ける、長いトンネルが、まだ無かったからです。", "熱海の先は山|長いトンネルが無い", f"御殿場線物語 ／ {C_MAP}"),
            ("1889年に開通した線路は、箱根の山の北を回りました。", "1889年に開通|箱根の山の北を回る", f"御殿場線物語 ／ {C_MAP}"),
            ("1934年、たんなトンネルが開通して、12キロ縮みました。", "1934年 丹那トンネル|約12km短く", f"御殿場線物語 ／ {C_RAIL}から計測"),
            ("元の本線は、その日から、御殿場線という名前になりました。", "元の東海道本線は|「御殿場線」に", f"御殿場線物語 ／ {C_MAP}"),
            ("では、福井県の敦賀には、なぜ、1周する線路があるのでしょう？", "敦賀にはなぜ|1周する線路？", C_MAP),
        ],
        basis=["12. 御殿場線"] * 5 + ["15. 敦賀のループ (tsuruga が答える)"],
        note="工事の事故の話はしない。tomei の後、tsuruga の前に出す。",
        description=f"""1889年に開通した東海道線は、国府津駅から御殿場駅を通って沼津駅へ向かっていました。箱根の山を北へ回る道すじです。それでも急な坂が続き、列車を後ろから押す機関車が要りました。

1934年12月1日に、熱海駅と函南駅の間の丹那トンネル（長さ約7.8km）が開通し、東海道本線は熱海を通る線路に変わりました。国府津駅と沼津駅の間は、御殿場回りが約60.6km、熱海回りが約48.6kmです。元の線路は御殿場線になりました。

出典・素材
ごてんばせんネット「御殿場線物語」 https://www.gotembasen.net/%E5%BE%A1%E6%AE%BF%E5%A0%B4%E7%B7%9A%E7%89%A9%E8%AA%9E
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "shutoko": dict(
        title="首都高は、なぜ都心をぐるりと囲む輪になっている？",
        sub="東京都 ｜ 首都高速 都心環状線",
        head="なぜ輪の形？",
        lines=[
            ("東京の首都高速は、なぜ、都心を囲む輪になっているのでしょうか？", "東京の首都高は|なぜ輪の形？", C_CITY),
            ("外へのびる8本の道と、都心を囲む輪を、組み合わせる計画でした。", "1本の輪と|外へのびる8本", f"{C_SHUTO} ／ {C_CITY}"),
            ("都心の交差点が、車であふれると予想されていたからです。", "都心の交差点は|車であふれる予想", f"{C_SHUTO} ／ 模式図"),
            ("最初の開通の5年後、1967年に、輪がつながりました。", "1962年に最初の道|1967年に輪が完成", f"{C_SHUTO} ／ {C_CITY}"),
            ("川や道路の上を使ったので、輪は、きれいな丸ではありません。", "川や道路の上を通り|丸くない輪に", f"GAZOO ／ {C_CITY}"),
            ("では、日本でいちばん長い道路トンネルは、なぜ東京にある？", "最長の道路トンネル|なぜ東京に？", C_CITY),
        ],
        basis=["7. 首都高"] * 5 + ["longest-road-tunnels/longest-in-tokyo が答える"],
        note="8 本を輪でつなぐために輪にした、と書いた当時の文書は見つかっていない。「計画でした」と、形だけを言う。画面の外への道は、いまの 1〜7 号線。oedo の後に出す。",
        description=f"""首都高速道路は、都心を囲む1本の環状線と、外へのびる8本の放射線、合わせて約71kmとして計画されました。都心の車がふえ続け、1965年にはほとんどの主な交差点があふれると予想されていました。そこで、信号の無い立体の道路が計画されました。

最初の開通は1962年12月20日の京橋と芝浦の間、都心環状線がつながったのは1967年7月4日です。土地を買う手間と時間をへらすため、川や大きな道路の上を多く使いました。

動画の外へのびる道は、いまの1号線から7号線の形です。計画のときの8本と、同じではありません。

出典・素材
首都高速道路「首都高速道路の50年」、道路行政セミナー2012年12月号 https://www.hido.or.jp/14gyousei_backnumber/2012data/1212/1212shutoko_50th.pdf
清水草一「首都高速道路誕生秘話（後編）」、GAZOO https://gazoo.com/feature/gazoo-museum/car-history/17/01/13_2
{S_ROAD}
{S_PREF}""",
    ),
    "iida": dict(
        title="長野県の飯田線は、歩けば2キロの所をなぜ6.4キロも走る？",
        sub="長野県飯田市 ｜ 飯田線",
        head="なぜ3倍も走る？",
        lines=[
            ("飯田線は、歩けば2キロの所を、なぜ、6.4キロも走る？", "歩けば2kmの所を|なぜ6.4kmも走る？", C_MAP),
            ("昔の飯田の町が、お金や土地を出して、線路を呼んだと伝わります。", "昔の飯田の町が|線路を呼んだ", f"{C_NAGANO} ／ {C_MAP}"),
            ("はじめは、天竜川にそって、まっすぐ通す予定だったそうです。", "はじめの予定は|川ぞいをまっすぐ", f"{C_NAGANO} ／ {C_MAP}"),
            ("それでは町の中心から外れるので、大きく回る形になりました。", "町の中心を通って|大きく回る形に", f"{C_NAGANO} ／ {C_MAP}"),
            ("県の職員が走ってみると、電車より5分早く、先の駅に着きました。", "人が走ったら|電車より5分早い", f"{C_NAGANO}（2015年） ／ {C_MAP}"),
            ("では、まっすぐの3.2倍も遠回りする、岩手県の線路は？", "3.2倍遠回りする|岩手県の線路は？", C_MAP),
        ],
        basis=["13. 飯田線"] * 5 + ["1. 大船渡線 (ofunato が答える)"],
        note="町が呼んだ話は、県の職員のブログの「そうです」が根拠。「伝わります」「だったそうです」を外さない。走るのをすすめない。tatsuno の後に出す。",
        description=f"""飯田線の下山村駅と伊那上郷駅の間は、線路では約6.4km、歩く道では約2kmです。まっすぐ結ぶと約1.8kmです。

長野県の職員のブログによると、大正時代に線路を造った伊那電気鉄道は、はじめ天竜川にそってまっすぐ通す予定でした。町の中心から外れることを心配した当時の飯田町が、資金や敷地を出して強く要望し、いまの形になったと伝わります。はじめの予定の線は、2つの駅をまっすぐ結んだ模式図です。

同じブログで、職員が下山村駅から伊那上郷駅まで走り、同じ電車より約5分早く着きました。走るときは、車と信号に気をつけてください。

出典・素材
長野県 南信州地域振興局「人と電車のマッチレース 下山村駅」（2015年） https://blog.nagano-ken.jp/shimoina/nature/7334.html/3
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "iroha": dict(
        title="日光のいろは坂は、なぜ上りと下りで別の道になっている？",
        sub="栃木県日光市 ｜ いろは坂",
        head="なぜ別の道？",
        lines=[
            ("日光のいろは坂は、なぜ、上りと下りが、別の道なのでしょうか？", "日光のいろは坂は|なぜ上りと下りが別？", C_ROAD),
            ("車がふえて、1965年に、2本目の坂を造ったからです。", "車がふえて|1965年に2本目", f"{C_TOCHIGI} ／ {C_ROAD}"),
            ("昔は1本の道を、1時間ずつ、上りと下りで、分けました。", "昔は1時間ごとに|上りと下りを交代", f"{C_TOCHIGI} ／ 模式図"),
            ("カーブは、上りに20、下りに28。合わせて48です。", "上り20＋下り28|カーブは48", f"{C_TOCHIGI} ／ {C_ROAD}"),
            ("いろは48文字に合わせて、古い坂のカーブを、2つ削ったそうです。", "いろは48文字に|数を合わせた", C_TOCHIGI),
            ("では、国道なのに、2車線が取れない道は、何キロある？", "2車線が取れない|国道は何キロ？", "模式図"),
        ],
        basis=["14. いろは坂"] * 5 + ["narrow-national-routes/narrow-km が答える"],
        note="カーブを 2 つ削った話は、県のページも「そうである」。「そうです」を外さない。hakone の後に出す。",
        description=f"""栃木県日光市のいろは坂は、上り専用の第二いろは坂と、下り専用の第一いろは坂の、2本の道です。

大正時代に車が通れる幅に広げたあと、車がふえると、坂の両端に信号を置き、1時間ずつ上り専用と下り専用に切りかえていました。1954年に全面的に直して有料道路になり、1965年に2本目の第二いろは坂が開通しました。

カーブは、第二いろは坂に20、第一いろは坂に28あります。栃木県のページは、第一いろは坂に30あったカーブを2つ削り、いろは48文字に合わせたそうだ、と書いています。

出典・素材
栃木県 日光土木事務所「神々に通じる道『いろは坂』」 https://www.pref.tochigi.lg.jp/h53/system/desaki/desaki/1182157078006.html
日光市観光協会「いろは坂」 https://www.nikko-kankou.org/spot/9
{S_ROAD}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "tsuruga": dict(
        title="福井県の敦賀には、なぜぐるりと1周する線路がある？",
        sub="福井県敦賀市 ｜ 北陸本線",
        head="なぜ1周する？",
        lines=[
            ("福井県の敦賀には、なぜ、ぐるりと1周する線路があるのでしょうか？", "福井県の敦賀には|なぜ1周する線路？", C_MAP),
            ("遠回りして、山へ登る坂を、ゆるくするためです。", "遠回りして|坂をゆるくする", "日本テレビ「目がテン！」 ／ 模式図"),
            ("1周するのは、大阪や米原へ向かう、上りの線路だけです。", "1周するのは|上りの線路だけ", C_MAP),
            ("山を下る線路は6.4キロ。登る線路は、9.5キロあります。", "下る線路は6.4km|登る線路は9.5km", f"{C_RAIL}から計測"),
            ("トンネルに入って、輪を描き、さっき通った線路の上をこえます。", "トンネルで輪を描き|前の線路をこえる", f"日本テレビ「目がテン！」 ／ {C_MAP}"),
            ("では、上越線で1周するのは、東京行きと新潟行きの、どちら？", "上越線で1周するのは|どちら行き？", "模式図"),
        ],
        basis=["15. 敦賀のループ"] * 5 + ["joetsu-loop/snow-tunnel が答える"],
        note="開通の年は資料で割れている (1957 年と 1963 年) ので言わない。坂の数字も言わない。gotemba の後に出す。",
        description=f"""北陸本線の敦賀駅と新疋田駅の間には、上りの線路だけがぐるりと1周する、鳩原（はつはら）ループ線があります。大阪や米原へ向かう列車が、山へ登る坂をゆるくするための遠回りです。敦賀へ下る列車は、近いほうの線路を通ります。

2つの駅の間は、上りの線路が約9.5km、下りの線路が約6.4kmです。輪の部分は約4.8kmです。

坂の絵は、傾きを大きくした模式図です。

出典・素材
日本テレビ「所さんの目がテン！」第1637回「鉄道カーブの科学」（2022年） https://www.ntv.co.jp/megaten/oa/20220807.html
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
}

relief("ofunato-wide", 141.12, 38.83, 141.48, 39.09, high=900)
relief("hakodate-eight", 140.38, 41.78, 141.02, 42.24, high=1100)
relief("tomei", 138.84, 35.16, 139.30, 35.50, high=1500)
relief("tatsuno", 137.80, 35.90, 138.24, 36.22, high=1900)
relief("hakone-train", 138.98, 35.19, 139.16, 35.30, high=1200)
relief("gotemba", 138.60, 34.95, 139.42, 35.55, high=1800)
relief("iida", 137.70, 35.42, 137.96, 35.61, high=1300)
relief("iroha", 139.46, 36.70, 139.57, 36.78, high=1900)
relief("tsuruga", 135.95, 35.54, 136.24, 35.72, high=800)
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


# ---- 1 月 1〜3 日の 9 本。線は _ideas/line-shapes/trial/04_january.py


@lru_cache(None)
def shape(name):
    return json.loads((HERE / f"out/data/line-shapes-{name}.json").read_text())


def frame_of(*paths, area=(110, 260, 870, 990)):
    p = np.vstack([np.asarray(x, float) for x in paths])
    return fit(*p.min(0), *p.max(0), area)


def dim(a, q=0.5):
    return np.round(a * (1 - q) + blank() * q).astype(np.uint8)


def top(a, msg, size=150, color=WHITE, q=1.0):
    put(a, 490, 120, msg, size, color, q)


def slope(a, x0, y0, x1, y1, color, w=24):
    line(a, [(x0, y0), (x1, y1)], color, w)


def coach(a, p, q, s=1.0, color=CORAL):
    """線の上の点 p から q の向きに、傾けて置く電車。"""
    d = np.subtract(q, p) / max(1e-6, np.hypot(*np.subtract(q, p)))
    n = np.array([d[1], -d[0]]) if d[0] >= 0 else np.array([-d[1], d[0]])
    at_ = lambda x, y: np.asarray(p) + d * x * s + n * y * s  # noqa: E731
    poly(a, [at_(-85, 14), at_(85, 14), at_(85, 92), at_(-85, 92)], color)
    for k in range(4):
        poly(a, [at_(-70 + 38 * k, 48), at_(-44 + 38 * k, 48), at_(-44 + 38 * k, 76), at_(-70 + 38 * k, 76)], BG)


def beside(p, w):
    """線を進む向きの右へ w px ずらす。細かい曲がりは、なめらかにしてから測る。"""
    q = cut(p, 0, 1)
    t = np.linspace(0, 1, 160)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    q = np.stack([np.interp(t * s[-1], s, q[:, i]) for i in (0, 1)], 1)
    d = np.gradient(np.stack([np.convolve(np.pad(q[:, i], 6, "edge"), np.ones(13) / 13, "valid") for i in (0, 1)], 1), axis=0)
    d /= np.hypot(*d.T)[:, None]
    return q + np.stack([-d[:, 1], d[:, 0]], 1) * w


def tomei(j, u):
    g = shape("tomei")
    cam = drift(frame_of(g["left"], g["up"], area=(100, 330, 890, 850)), u, 0.04)
    if j == 5:
        return gotemba_map(u, ask_=True)
    if j == 3:
        a = blank()
        poly(a, [(0, 1080), (0, 620), (240, 380), (470, 560), (700, 330), (1080, 640), (1080, 1080)], GREEN)
        box(a, 0, 800, 1080, 1080, mix(GREEN, BG, 0.45))
        for x in (270, 690):
            q = seg(u, 0.15, 0.35)
            dot(a, x, 800, 120, GREY)
            dot(a, x, 800, 92, BG)
            box(a, x - 130, 800, x + 130, 930, mix(GREEN, BG, 0.45))
            arrow(a, (x - 125, 700), (x - 125 - 80 * q, 700), CORAL, 14, q)
            arrow(a, (x + 125, 700), (x + 125 + 80 * q, 700), CORAL, 14, q)
        box(a, 0, 800, 1080, 830, GREY)
        for i in range(6):
            car(a, (i * 190 + 260 * u) % 1180 - 50, 806, 0.8, (CORAL, MINT, WHITE)[i % 3])
        top(a, "広げにくい", 170, CORAL, seg(u, 0.3, 0.45))
        note(a, SKETCH, 60, 1030)
        return a
    a = ground("tomei", cam)
    m = {k: xy(cam, v) for k, v in g.items()}
    m["left"], m["right"] = beside(m["left"], -17), beside(m["right"], 17)
    if j == 0:
        line(a, m["left"], CORAL, 18)
        line(a, m["right"], MINT, 18)
        top(a, "なぜ2つ？", 190)
        run(a, m["left"], u, WHITE)
        run(a, m["right"], u, WHITE)
        put(a, 60, 895, "左ルート", 100, CORAL, 1, "l")
        put(a, 930, 895, "右ルート", 100, MINT, 1, "r")
    elif j == 1:
        line(a, m["left"], GREY, 14)
        line(a, m["right"], MINT, 26)
        back = m["right"][::-1]
        q = seg(u, 0.4, 0.5)
        put(a, 490, 130, "昔は上り線", 170, WHITE, 1 - q)
        put(a, 490, 130, "下り線に", 170, MINT, q)
        run(a, back if u < 0.45 else m["right"], (u / 0.45) if u < 0.45 else (u - 0.45) / 0.55, WHITE, w=16)
    elif j == 2:
        line(a, m["left"], CORAL, 18)
        line(a, m["right"], MINT, 18)
        top(a, "約20km", 180, WHITE, seg(u, 0.3, 0.45))
        run(a, m["left"], u, WHITE)
    else:
        line(a, m["left"], GREY, 14)
        line(a, m["right"], MINT, 16, seg(u, 0.6, 0.85))
        line(a, m["up"], CORAL, 26, seg(u, 0.1, 0.5))
        top(a, "新しい上り線", 145, CORAL, seg(u, 0.15, 0.3))
        put(a, 490, 895, "古い上り線は下りに", 100, MINT, seg(u, 0.62, 0.74))
        if u > 0.5:
            run(a, m["up"], (u - 0.5) / 0.5, WHITE)
    note(a, "2つのルートの間は広げて描いた", 60, 1040)
    pin(a, m["left"][0], "大井松田", -20, 100, 96, WHITE, 1, 24)
    pin(a, m["left"][-1], "御殿場", 10, 100, 96, WHITE, 1, 24)
    return a


def oedo_map(u, area=(120, 250, 860, 990)):
    g = shape("oedo")
    cam = drift(frame_of(g["ring"]["path"], g["tail"]["path"], area=area), u, 0.04)
    a = city_map(cam, None)
    return a, cam, xy(cam, g["ring"]["path"]), xy(cam, g["tail"]["path"])


def oedo(j, u):
    if j == 5:
        return shutoko(0, u)
    if j == 3:
        a = blank()
        box(a, 0, 230, 1080, 1080, BROWN)
        box(a, 0, 230, 1080, 246, GREEN)
        for i, x in enumerate((90, 640, 800)):
            building(a, x, 230, 110, (150, 190, 120)[i], GREY)
        for i in range(7):
            y = 260 + 88 * i
            q = seg(u, 0.05 + 0.05 * i, 0.12 + 0.05 * i)
            box(a, 330, y, 620, y + 76, mix(BROWN, MINT if i == 6 else GREY, q))
        put(a, 475, 826, "7階", 84, WHITE, seg(u, 0.4, 0.5))
        q = seg(u, 0.55, 0.7)
        box(a, 330, 900, 620, 985, CORAL, q)
        put(a, 475, 942, "？", 90, WHITE, q)
        put(a, 650, 942, "深く", 110, CORAL, q, "l")
        put(a, 650, 826, "新宿駅", 84, WHITE, seg(u, 0.4, 0.5), "l")
        f = (u * 1.5) % 1
        arrow(a, (270, 300), (270, 330 + 600 * f), WHITE, 14)
        note(a, SKETCH, 60, 1040)
        return a
    a, cam, ring_, tail = oedo_map(u)
    o = ring_[0]
    line(a, ring_, CORAL, 26)
    line(a, tail, MINT if j == 2 else CORAL, 26)
    if j == 0:
        top(a, "なぜ回らない？", 128)
        run(a, ring_, u, WHITE, w=16)
    elif j == 1:
        c = xy(cam, shape("oedo")["ring"]["stations"]["新宿"])
        top(a, "新宿でつなぐ？", 130, WHITE)
        pulse(a, (c + o) / 2, u, WHITE, 74)
        cross(a, *(c + o) / 2, 44, WHITE, seg(u, 0.4, 0.55), 16)
    elif j == 2:
        top(a, "「6」の形", 170, WHITE, seg(u, 0.05, 0.2))
        way = np.vstack([tail[::-1], ring_])
        run(a, way, min(1, u / 0.85), WHITE, w=16)
        if u > 0.85:
            pulse(a, o, u, WHITE, 60)
    else:
        number(a, u, 29, "km", 120, 180, WHITE, pre="約")
        run(a, ring_, u, WHITE, w=16)
    pin(a, o, "都庁前", -36, 60, 96, WHITE, 1, 26)
    pin(a, tail[-1], "光が丘", 40, -10, 96, WHITE, 1, 24)
    return a


def tatsuno(j, u):
    if j == 5:
        return iida_map(u)
    g = shape("tatsuno")
    old, new = g["old"], g["new"]
    if j == 4:
        a = blank()
        top(a, "1926年", 200)
        poly(a, [(120, 880), (490, 330), (860, 880)], GREY)
        for i in range(5):
            box(a, 200 + 130 * i, 640, 260 + 130 * i, 880, HIGH)
        box(a, 80, 880, 900, 940, GREY)
        box(a, 430, 330, 550, 640, HIGH)
        poly(a, [(410, 340), (490, 230), (570, 340)], mix(GREY, WHITE, 0.3))
        c = np.array([-120 + 700 * min(1, u / 0.38), 560 + 40 * math.sin(u * 9)])
        if u < 0.4:
            box(a, c[0] - 130, c[1] - 80, c[0] + 130, c[1] + 80, WHITE)
            put(a, *c, "近道の案", 60, MINT)
        q = seg(u, 0.4, 0.52)
        put(a, 490, 720 + 14 * math.sin(u * 10), "否決", 300, CORAL, q)
        note(a, "国会の絵は模式図", 60, 1020)
        return a
    cam = drift(frame_of(old["path"], new["path"], area=(150, 350, 830, 940)), u, 0.04)
    a = ground("tatsuno", cam)
    o, n = xy(cam, old["path"]), xy(cam, new["path"])
    if j == 0:
        line(a, [o[0], o[-1]], MINT, 14, 1, DASH)
        line(a, o, CORAL, 24)
        run(a, o, u, WHITE)
        top(a, "＋16km？", 185)
    elif j == 1:
        line(a, o, CORAL, 22)
        c = (o[0] + o[-1]) / 2
        mountain(a, c[0], c[1] + 90, 300, 220, mix(GREEN, WHITE, 0.2))
        top(a, "間に山がある", 145, WHITE, seg(u, 0.1, 0.25))
        q = (u * 2) % 1
        line(a, [o[0], o[0] + (c - o[0]) * 0.55 * q], WHITE, 14, halo=False)
        cross(a, c[0], c[1], 60, CORAL, seg(u, 0.35, 0.5), 20)
    elif j == 2:
        line(a, o, CORAL, 26, 0.15 + 0.85 * seg(u, 0, 0.6))
        top(a, "約28km", 190, CORAL)
        d = xy(cam, old["stations"]["辰野"])
        pin(a, d, "辰野", 0, 100, 120, WHITE, seg(u, 0.25, 0.4), 26)
        if u > 0.6:
            run(a, o, (u - 0.6) / 0.4, WHITE)
    else:
        line(a, o, GREY, 14)
        line(a, n, MINT, 30, seg(u, 0.05, 0.4))
        top(a, "約12km", 190, MINT, seg(u, 0.15, 0.3))
        put(a, 900, 1010, "1983年", 120, WHITE, seg(u, 0.3, 0.45))
        if u > 0.4:
            run(a, n, (u - 0.4) / 0.6, WHITE)
    pin(a, o[0], "岡谷", 0, 100 if j == 1 else 90, 110, WHITE, 1, 26)
    pin(a, o[-1], "塩尻", 45, -20, 110, WHITE, 1, 26)
    return a


ZIG = np.array([(110, 930), (830, 800), (170, 660), (830, 520), (170, 370)], float)


def hakone(j, u):
    if j == 5:
        return iroha(0, u)
    if j == 0:
        g = shape("hakone")["path"]
        cam = drift(frame_of(g["path"], area=(150, 330, 860, 900)), u, 0.04)
        a = ground("hakone-train", cam)
        m = xy(cam, g["path"])
        line(a, m, CORAL, 20)
        run(a, m, u, WHITE)
        top(a, "3回も？", 200)
        for i, p in enumerate(turns(g["path"])):
            c = xy(cam, p)
            pulse(a, c, u + 0.1 * i, WHITE, 40)
            put(a, c[0] + (0, 75, -75)[i], c[1] + (-85, -20, -20)[i], str(i + 1), 110, WHITE)
        pin(a, m[0], "箱根湯本", 0, 100, 96, WHITE, 1, 24)
        pin(a, m[-1], "強羅", -30, -50, 100, WHITE, 1, 24)
        return a
    a = blank()
    poly(a, [(0, 1080), (0, 990), (980, 250), (1080, 250), (1080, 1080)], mix(GREEN, BG, 0.35))
    if j in (1, 3):
        line(a, ZIG, GREY, 22)
        k = min(3.999, u * 4)
        i = int(k)
        p = ZIG[i] + (ZIG[i + 1] - ZIG[i]) * (k - i)
        coach(a, p, p + (ZIG[i + 1] - ZIG[i]), 1.0)
        for n in range(3):
            q = seg(u, 0.25 * (n + 1) - 0.04, 0.25 * (n + 1) + 0.04)
            put(a, ZIG[n + 1][0] + (75, -80, 75)[n], ZIG[n + 1][1] - 10, str(n + 1), 130, WHITE, q)
        top(a, "ジグザグ" if j == 1 else "坂は約3分の2", 190 if j == 1 else 140, WHITE if j == 1 else MINT)
    elif j == 2:
        p, q = np.array([90, 960.0]), np.array([930, 326.0])
        slope(a, *p, *q, GREY, 26)
        d = (q - p) / np.hypot(*(q - p))
        for i in range(24):
            c = p + d * (20 + 43 * i)
            dot(a, *(c + np.array([d[1], -d[0]]) * 18), 10, WHITE, 0)
        c = p + (q - p) * (0.15 + 0.6 * u)
        coach(a, c, c + d, 1.3)
        k = c + np.array([d[1], -d[0]]) * 30
        ring(a, *k, 40, MINT, 14)
        for t in range(8):
            w = t * math.pi / 4 + u * 12
            dot(a, k[0] + 48 * math.cos(w), k[1] + 48 * math.sin(w), 9, MINT, 0)
        top(a, "歯車で登る案", 145, MINT)
    else:
        p, q = np.array([60, 900.0]), np.array([960, 560.0])
        slope(a, *p, *q, GREY, 26)
        c = p + (q - p) * (0.12 + 0.7 * u)
        coach(a, c, q + (q - p), 1.6)
        top(a, "日本一の急坂", 145, CORAL, seg(u, 0.1, 0.25))
        put(a, 490, 300, "歯車なしの鉄道で", 92, WHITE, seg(u, 0.3, 0.45))
    note(a, "坂の傾きは大きく描いた", 60, 1036)
    return a


@lru_cache(None)
def _turns(key):
    p = np.array(shape("hakone")["path"]["path"])
    k = np.array([math.cos(math.radians(35.24)), 1.0])
    found = []
    for i in range(6, len(p) - 6):
        v, w = (p[i] - p[i - 3]) * k, (p[i + 3] - p[i]) * k
        c = (v @ w) / max(1e-12, np.hypot(*v) * np.hypot(*w))
        found.append((c, i))
    out = []
    for c, i in sorted(found):
        if all(np.hypot(*((p[i] - p[o]) * k)) > 0.003 for o in out):
            out.append(i)
        if len(out) == 3:
            break
    return tuple(sorted(out))


def turns(path):
    return np.array(path)[list(_turns(0))]


def gotemba_map(u, ask_=False, j=0):
    g, e = shape("gotemba"), shape("gotemba-east")
    old = np.array(g["old"]["path"])
    new = np.vstack([e["new"]["path"], g["new"]["path"]])
    cam = drift(frame_of(old, new, area=(120, 300, 860, 960)), u, 0.04)
    a = ground("gotemba", cam)
    o, n = xy(cam, old), xy(cam, new)
    f = xy(cam, (138.7274, 35.3606))
    if ask_ or j == 0:
        line(a, n, GREY, 12, 1, DASH, False)
        line(a, o, CORAL, 24)
        run(a, o, u, WHITE)
        top(a, "なぜ御殿場回り？", 112)
    elif j == 1:
        line(a, o, CORAL, 18)
        k = len(e["new"]["path"])
        line(a, n[:k], GREY, 18)
        t = n[k - 1]
        cross(a, t[0] - 60, t[1], 60, CORAL, seg(u, 0.35, 0.5), 20)
        q = (u * 2) % 1
        run(a, n[:k], q, WHITE)
        top(a, "山を抜けられない", 112, WHITE, seg(u, 0.1, 0.25))
    elif j == 2:
        line(a, o, CORAL, 28, 0.1 + 0.9 * seg(u, 0.05, 0.6))
        top(a, "1889年", 190, CORAL)
        h = xy(cam, (139.02, 35.225))
        mountain(a, h[0], h[1] + 60, 210, 150, mix(GREEN, WHITE, 0.25))
        put(a, h[0], h[1] + 110, "箱根の山", 84, WHITE)
        if u > 0.6:
            run(a, o, (u - 0.6) / 0.4, WHITE)
    elif j == 3:
        line(a, o, GREY, 16)
        line(a, n, MINT, 28, seg(u, 0.05, 0.5))
        top(a, "約12km短く", 150, MINT, seg(u, 0.4, 0.55))
        if u > 0.5:
            run(a, n, (u - 0.5) / 0.5, WHITE)
    else:
        line(a, n, GREY, 16)
        line(a, o, CORAL, 28)
        top(a, "御殿場線", 200, CORAL, seg(u, 0.2, 0.35))
        run(a, o, u, WHITE)
    st = g["old"]["stations"]
    pin(a, o[0], "国府津", 0, 100, 90, WHITE, 1, 22)
    pin(a, o[-1], "沼津", -10, 100, 90, WHITE, 1, 22)
    pin(a, xy(cam, st["御殿場"]), "御殿場", 34, -30, 90, WHITE, 1, 22)
    if j in (0, 1, 3) and not ask_:
        pin(a, xy(cam, g["new"]["stations"]["熱海"]), "熱海", 34, 30, 90, WHITE, 1, 22)
    if f[0] > 60:
        put(a, f[0], f[1], "富士山", 84, WHITE)
    return a


def gotemba(j, u):
    return tsuruga(0, u) if j == 5 else gotemba_map(u, j=j)


def shutoko(j, u):
    g = shape("shutoko")
    ring_ = np.array(g["ring"])
    wide = j in (1, 5)
    cam = drift(fit(139.655, 35.598, 139.865, 35.765, (90, 230, 900, 1010)) if wide else frame_of(ring_, area=(170, 270, 820, 990)), u, 0.04)
    if j == 2:
        a = blank()
        for k in (300, 700):
            box(a, k - 75, 0, k + 75, 1080, LAND)
            box(a, 0, k + 60, 1080, k + 210, LAND)
        rng = np.random.default_rng(4)
        for i in range(34):
            v = rng.random() < 0.5
            k = (300, 700)[int(rng.random() < 0.5)]
            t = rng.uniform(0, 1080)
            q = seg(u, i / 42, i / 42 + 0.06)
            x, y = (k + rng.choice((-36, 36)), t) if v else (t, k + 135 + rng.choice((-34, 38)))
            if q > 0:
                car(a, x, y + 40, 0.52 * q, (CORAL, MINT, WHITE, HIGH)[i % 4])
        box(a, 0, 40, 1080, 200, BG)
        top(a, "交差点が満員", 145, CORAL, seg(u, 0.3, 0.45))
        note(a, SKETCH, 60, 1036)
        return a
    a = land(cam) if wide else city_map(cam, None)
    m = xy(cam, ring_)
    if wide:
        c = m.mean(0)
        for n, ways in g["out"].items():
            for w in ways:
                p = xy(cam, w)
                near = np.hypot(*(p - c).T).min()
                if near < 620 * (seg(u, 0.05, 0.6) if j == 1 else 1):
                    line(a, p, MINT if j == 1 else GREY, 16, halo=False)
        line(a, m, CORAL, 26)
        if j == 1:
            top(a, "輪1本と8本", 165, WHITE)
        else:
            top(a, "最長はどこ？", 150, WHITE)
            for i in range(3):
                put(a, (230, 760, 300)[i], (420, 520, 820)[i], "？", 180, MINT, 0.5 + 0.5 * math.sin(u * 12 + i * 2) ** 2)
        run(a, m, u, WHITE)
        return a
    line(a, m, CORAL, 30, seg(u, 0.15, 0.8) * 0.96 + 0.04 if j == 3 else 1)
    if j == 0:
        top(a, "なぜ輪？", 200)
        put(a, *m.mean(0), "都心", 150, WHITE)
        run(a, m, u, WHITE, w=16)
    elif j == 3:
        q = seg(u, 0.55, 0.65)
        top(a, "1962年", 180, WHITE, 1 - q)
        top(a, "1967年", 180, CORAL, q)
    else:
        top(a, "丸くない輪", 170, WHITE)
        c, r0 = (m.min(0) + m.max(0)) / 2, (m.max(0) - m.min(0)).max() / 2
        t = np.linspace(0, 2 * math.pi, 120)
        line(a, np.stack([c[0] + r0 * np.cos(t), c[1] + r0 * np.sin(t)], 1), GREY, 10, seg(u, 0.1, 0.5), DASH, False)
        run(a, m, u, WHITE, w=16)
    return a


def iida_map(u, j=0):
    g = shape("iida")
    loop = g["loop"]
    cam = drift(frame_of(loop["path"], area=(150, 330, 850, 930)), u, 0.04)
    a = ground("iida", cam)
    p, w = xy(cam, loop["path"]), xy(cam, g["whole"]["path"])
    line(a, w, HIGH, 14)
    st = {k: xy(cam, v) for k, v in loop["stations"].items()}
    a0, a1 = p[0], p[-1]
    if j == 0:
        line(a, [a0, a1], MINT, 16, 1, DASH)
        line(a, p, CORAL, 26)
        run(a, p, u, WHITE)
        top(a, "なぜ6.4km？", 145)
    elif j in (1, 3):
        line(a, p, CORAL, 26 if j == 3 else 18, 1 if j == 1 else 0.08 + 0.92 * seg(u, 0.1, 0.7))
        c = st["飯田"]
        pulse(a, c, u, WHITE, 60)
        for i in range(7):
            house(a, c[0] - 130 + 44 * i, c[1] + (0, 26, 6, 34, 10, 28, 4)[i] + 75, 0.42)
        top(a, "町が線路を呼ぶ" if j == 1 else "町の中心へ", 130 if j == 1 else 170, WHITE, seg(u, 0.1, 0.25))
        if j == 1:
            run(a, p, u, WHITE)
    elif j == 2:
        line(a, [a0, a1], MINT, 28, seg(u, 0.05, 0.4))
        top(a, "まっすぐの予定", 130, MINT, seg(u, 0.15, 0.3))
        run(a, [a0, a1], u, WHITE)
        note(a, "予定の線は模式図", 60, 1036)
    else:
        line(a, p, CORAL, 22)
        line(a, [a0, a1], MINT, 14, 1, DASH)
        run(a, p, u * 0.8, WHITE, w=16)
        c = a0 + (a1 - a0) * min(1, u / 0.75)
        person(a, c[0], c[1], 0.8, MINT)
        top(a, "人の勝ち", 180, MINT, seg(u, 0.72, 0.82))
        note(a, "走った道は模式図", 60, 1036)
    pin(a, a0, "下山村", 0, 95, 92, WHITE, 1, 24)
    pin(a, a1, "伊那上郷", 0, -70, 92, WHITE, 1, 24)
    return a


def iida(j, u):
    return ofunato_question(u) if j == 5 else iida_map(u, j)


def ofunato_question(u):
    p, _ = data("ofunato")
    cam = drift(OFUNATO, u, 0.04)
    a = ground("ofunato-wide", cam)
    m = xy(cam, p)
    line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
    line(a, m, CORAL, 22)
    run(a, m, u, WHITE)
    put(a, 490, 150, "何線？", 230, WHITE)
    return a


def iroha(j, u):
    if j == 5:
        a = blank()
        poly(a, [(330, 1080), (450, 330), (530, 330), (650, 1080)], GREY)
        poly(a, [(0, 1080), (0, 560), (450, 330), (330, 1080)], GREEN)
        poly(a, [(1080, 1080), (1080, 560), (530, 330), (650, 1080)], GREEN)
        car(a, 490, 620 + 260 * u, 0.9 + 1.0 * u, CORAL)
        put(a, 490, 170, "何キロ？", 220, WHITE)
        note(a, SKETCH, 60, 1036)
        return a
    if j == 2:
        a = blank()
        poly(a, [(0, 1080), (0, 960), (980, 300), (1080, 300), (1080, 1080)], mix(GREEN, BG, 0.35))
        p, q = np.array([90, 930.0]), np.array([930, 362.0])
        slope(a, *p, *q, GREY, 60)
        up = int(u * 3) % 2 == 0
        f = (u * 3) % 1
        for k in range(3):
            t = 0.05 + 0.6 * f + 0.15 * k
            c = p + (q - p) * (t if up else 1 - t)
            car(a, c[0], c[1] + 10, 0.9, CORAL if up else MINT)
        top(a, "上り専用" if up else "下り専用", 180, CORAL if up else MINT)
        put(a, 700, 960, "1時間で交代", 84, WHITE)
        note(a, SKETCH, 60, 1036)
        return a
    if j == 4:
        a = blank()
        kana = "いろはにほへとちりぬるをわかよたれそつねならむうゐのおくやまけふこえてあさきゆめみしゑひもせすん"
        for i, c in enumerate(kana):
            put(a, 100 + 111 * (i % 8), 290 + 122 * (i // 8), c, 92, (CORAL if i < 20 else MINT) if u * 52 > i else GREY)
        top(a, "48文字", 170, WHITE)
        return a
    g = shape("iroha")
    cam = drift(frame_of(g["down"], g["up"], area=(120, 330, 870, 930)), u, 0.04)
    a = ground("iroha", cam)
    d, p, on = (xy(cam, g[k]) for k in ("down", "up", "on"))
    line(a, on, CORAL if j == 0 else HIGH, 10)
    if j == 1:
        line(a, d, HIGH, 11)
        line(a, p, CORAL, 15, seg(u, 0.1, 0.6))
        top(a, "1965年", 190, CORAL, seg(u, 0.15, 0.3))
        if u > 0.6:
            run(a, p, (u - 0.6) / 0.4, WHITE)
    else:
        line(a, d, MINT, 13)
        line(a, p, CORAL, 13)
        run(a, p, u, WHITE)
        run(a, d, u, WHITE)
        if j == 0:
            top(a, "なぜ別の道？", 145)
        else:
            top(a, "20＋28＝48", 155, WHITE, seg(u, 0.5, 0.62))
    put(a, 60, 980, "上り" + ("20" if j == 3 else ""), 120, CORAL, 1, "l")
    put(a, 930, 980, "下り" + ("28" if j == 3 else ""), 120, MINT if j != 1 else HIGH, 1, "r")
    return a


def tsuruga(j, u):
    if j == 5:
        a = blank()
        t = np.linspace(0, 2 * math.pi, 120)
        c = np.stack([490 + 210 * np.sin(t), 640 + 210 * np.cos(t)], 1)
        way = np.vstack([[(60, 850)], c, [(930, 850)]])
        line(a, way, CORAL, 28)
        run(a, way, u, WHITE)
        put(a, 490, 140, "どちら行き？", 150, WHITE)
        put(a, 60, 925, "東京", 96, WHITE, 1, "l")
        put(a, 930, 925, "新潟", 96, WHITE, 1, "r")
        note(a, SKETCH, 60, 1046)
        return a
    if j == 1:
        a = blank()
        top(a, "坂をゆるく", 175, MINT, seg(u, 0.1, 0.25))
        for y, x1, col, name in ((560, 430, CORAL, "近い道"), (980, 900, MINT, "遠回り")):
            poly(a, [(90, y), (x1, y), (x1, y - 230)], mix(col, BG, 0.6))
            line(a, [(90, y), (x1, y - 230)], col, 22)
            f = 0.15 + 0.6 * u
            c = np.array([90 + (x1 - 90) * f, y - 230 * f])
            coach(a, c, c + (x1 - 90, -230), 0.8, WHITE)
            put(a, x1 + 30 if x1 < 600 else 560, y - 110 if x1 < 600 else y - 45, name, 100, col if x1 < 600 else WHITE, 1, "l")
        note(a, "坂の傾きは大きく描いた", 60, 1046)
        return a
    g = shape("tsuruga")
    whole = j == 3
    cam = drift(frame_of(g["up"], g["down"], area=(200, 290, 780, 950)) if whole else frame_of(g["loop"], area=(150, 290, 860, 960)), u, 0.04)
    a = ground("tsuruga", cam)
    p, d = xy(cam, g["up"]), xy(cam, g["down"])
    line(a, d, MINT if whole else HIGH, 22 if whole else 14)
    line(a, p, CORAL, 24)
    if j == 0:
        top(a, "なぜ1周？", 190)
        run(a, p, u, WHITE)
    elif j == 2:
        top(a, "上りだけ1周", 160, CORAL, seg(u, 0.1, 0.25))
        run(a, p, u, WHITE)
    elif j == 3:
        put(a, 60, 120, "6.4km", 125, MINT, 1, "l")
        put(a, 930, 120, "9.5km", 125, CORAL, seg(u, 0.3, 0.45), "r")
        run(a, d, u, WHITE)
        run(a, p, u * 6.4 / 9.5, WHITE)
    else:
        top(a, "ぐるりと1周", 160, WHITE)
        q = xy(cam, g["loop"])
        line(a, q, WHITE, 30, seg(u, 0.05, 0.85))
    if whole:
        pin(a, p[0], "敦賀", -36, 20, 110, WHITE, 1, 24)
        pin(a, p[-1], "新疋田", 30, 40, 100, WHITE, 1, 24)
    else:
        put(a, 930, 300, "敦賀駅へ", 90, WHITE, 1, "r")
        put(a, 60, 960, "大阪や米原へ", 90, WHITE, 1, "l")
    return a
