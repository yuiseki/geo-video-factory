"""説明文を作る。章の計算と組み立ては鉄道の回の package.py を使う。python3 road_package.py"""

import road
import package as P  # noqa: E402  (road が、使う話と声を道路の回に差し替えた後に読む)

make = road.make
SOURCES = {
    "ashigara": "国土交通省横浜国道事務所「古代の東海道と江戸時代の東海道ルートはどう違うのですか？」、裾野市史。歩く時間と距離は標高から計算",
    "eruption": "『日本紀略』、裾野市史",
    "misaka": "国土交通省甲府河川国道事務所「山梨を拓く甲州街道とともに」、社会技術研究論文集8巻 (2011年)",
    "hime": "浜松市「文化財情報 vol.13」、国立国会図書館「東海道の難所をめぐる」",
    "leftfuji": "広報ふじ (1994年、2001年)、富士山かぐや姫ミュージアム、国土交通省静岡国道事務所",
    "hamana": "静岡県「舞阪町の災害史」、湖西市「今切の渡し」展の図録",
    "ukishima": "ブリタニカ国際大百科事典「浮島ヶ原」、藤村翔 (富士市の博物館の紀要、2017年)",
    "utsunoya": "日本建設業連合会中部支部『MUGEN』vol.18、藤枝市の観光協会、静岡市",
    "straight": "乗りものニュース trafficnews.jp/post/127376、KURU KURA (2023年)",
    "narrow": "道路法第5条、国土交通省「道路統計年報」",
    "route58": "国土交通省「道路統計年報 2025」、一般国道の路線を指定する政令",
    "shortest": "国土交通省「道の相談室」「道路統計年報 2025」",
    "kaidan": "青森県観光情報サイト aomori-tourism.com/spot/detail_413.html",
    "onigiri": "国土交通省の検討会の資料 www.mlit.go.jp/road/sign/kentoukai/PDF/1/03_gaiyou.pdf",
    "distance": "国土交通省「道の相談室」 www.mlit.go.jp/road/soudan/soudan_04a_02.html",
    "yabane": "乗りものニュース trafficnews.jp/post/129622",
    "signal": "tenki.jp (2015年1月)",
    "guardrail": "山口県、JAF Mate Online (2024年)、レファレンス協同データベース",
    "meishin": "高速道路の50年の歩み (express-highway.or.jp)、乗りものニュース trafficnews.jp/post/78525/2",
    "tomei": "髙橋真弓、建設コンサルタンツ協会誌294号 (2022年)",
    "chuo": "KURU KURA kurukura.jp/article/59571-20250127-50",
    "exhaust": "1962年3月14日 衆議院建設委員会 会議録",
    "yamate": "国土交通省「道に関する各種データ集」、建設コンサルタンツ協会、土木学会関東支部新潟会",
    "ring": "「首都高速道路の50年」(道路行政セミナー 2012年12月号)、GAZOO",
    "river": "1958年4月10日 衆議院建設委員会 会議録。割合は地図から計測",
    "tokyobay": "国会会議録 (2008年、2019年)、土木研究所資料第3205号、本州四国連絡高速道路",
    "seto": "四国運輸局「四国地方における運輸の動き 30年」、国会会議録 (2010年)",
    "awaji": "国土交通省の離島の一覧 www.mlit.go.jp/kokudoseisaku/chirit/content/001886615.pdf",
    "ajigawa": "日本トンネル技術協会の会誌 (2024年)",
    "daito": "乗りものニュース trafficnews.jp/post/106557",
    "nagare": "上津屋橋の選奨土木遺産 受賞記念講演の資料 (土木学会)",
    "matsue": "岡正太郎ほか、土木学会中国支部 第66回研究発表会 (2014年)",
    "shijo": "太陽の位置はJPL DE421、山の高さは国土地理院の標高から計算",
    "kumano": "三重県御浜町、三重県教育委員会「熊野古道伊勢路のはなし・本宮道」",
    "kobe": "神戸市歴史公文書館「神戸事件」、「ぶらり神戸」第24号 (2021年)",
    "okayama": "岡山市電子町内会 幡多学区「山陽道」、おかやまレキタビ、岡山市",
    "bingo": "尾道市「港町の発展と北前船」、備陽史探訪の会、福山市",
    "hiroshima": "広島市文化財団 広島城「しろうや！広島城」No.43 (2015年)",
    "shiota": "『九州技報』第5号 (1989年)、文化庁の委託調査 (2025年)",
    "saga": "徴古館「佐賀城下あれこれ 第6回」(2020年)",
    "kiso": "土木史研究 第14号 (1994年)、國學院大學「古代東山道と神坂」、妻籠宿公式ウェブサイト",
    "omiya": "日本第四紀学会「自然を楽しむハンドブック」",
    "ichirizuka": "東京都北区の観光サイト kanko.city.kita.lg.jp/spot/457-2",
    "reiheishi": "太田市 www.city.ota.gunma.jp/page/4230.html",
    "iroha": "栃木県日光土木事務所、日光市観光協会",
    "kuriko": "国土交通省山形河川国道事務所「栗子峠の歴史」",
    "kurobe": "国土交通省「黒部川扇状地地区」、朝日新聞 (2024年3月30日)、「北陸街道、黒部の風景と技術者の情念」",
    "oyashirazu": "国土交通省高田河川国道事務所「親不知に道をつくる 道を守る」、平凡社『月刊百科』(1986年8月号)",
    "araikoshi": "withnews (2017年)、CBC MAGAZINE (2023年)",
    "zou": "国立国会図書館 ndl.go.jp/nature/c5",
}
P.SOURCES = SOURCES
P.HEAD = """東海道は、なぜ砂丘の上を通る？首都高は、なぜ都心で輪になっている？道と街道の「なぜ」を50個、1話およそ1分20秒でお届けします。
1話ずつで終わるので、どこから聴いても、途中で離れても大丈夫です。画面を見なくても分かるように話しています。運転、家事、作業、寝る前のおともにどうぞ。
"""
P.MID = """
続きが気になったら、チャンネル登録をお願いします。あなたの町の道の「なぜ」も、コメント欄で教えてください。

■ お断り
・古い街道の線は、宿場や地名をもとにした、おおよその道すじです。最後の話の地図は、主な街道を示したもので、象が歩いた道のとおりとは限りません。
・「〜だそうです」「〜といいます」と話す所は、下の資料の説明によります。道路のようすや決まりは、変わることがあります。

■ 出典 (数字は話の番号)
"""
P.TAIL = """
■ 地図
地形：国土地理院 (標高タイル) を加工 ／ 今の道、川と湖：© OpenStreetMap contributors ／ 初めの地球：NASA Blue Marble (NASA GIBS) ／ 江戸時代の街道：江戸主要街道データセット、江戸宿駅データセット (ROIS-DS人文学オープンデータ共同利用センター) を加工、CC BY 4.0 doi:10.20676/00000452 doi:10.20676/00000477

声：VOICEVOX:四国めたん
"""
chapters, description = P.chapters, P.description

if __name__ == "__main__":
    out = road.REPO / "projects/_release/2027-01/2027-01-03-trivia-radio-road/description.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(description())
    print(len(description()), "字")
