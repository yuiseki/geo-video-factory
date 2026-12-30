"""説明文を作る。章の時刻は、声の長さから計算する。python3 package.py"""

import render

make = render.make
N, TC = "乗りものニュース trafficnews.jp/post/", "東洋経済オンライン toyokeizai.net/articles/-/"
SENRO = "土木学会誌 49巻10号「東海道新幹線 線路選定」(1964年)"
SOURCES = {
    "maibara": "滋賀県 www.pref.shiga.lg.jp/ca00/531.html",
    "hokuriku": "国土数値情報と地理院の標高から計算",
    "marunouchi": "建設コンサルタンツ協会 東京地下鉄の担当者の講演録",
    "kanmon": "応用地質 12巻1号 (1971年)",
    "ibaraki": N + "576284",
    "hottoyuda": "ニッポン旅マガジン tabi-mag.jp/hottoyuda-signal",
    "omagari": N + "717845、AERA DIGITAL (2020年)",
    "nozoki": "林野庁 東北森林管理局「森林館」(2014年3月)",
    "aomori": "東奥日報「東北新幹線全線開業／証言」(2010年)、青森県の資料",
    "seikan": "陸奥新報、青森県史",
    "iwami": "鳥取県の資料 www.pref.tottori.lg.jp/secure/1355884/9.pdf",
    "goto": "11 と同じ",
    "nagoya9": N + "81758",
    "yatomi": N + "40347",
    "ujiyamada": "伊勢市立図書館の資料",
    "shika-fumikiri": N + "78952、近畿日本鉄道",
    "kame": N + "46158、JR西日本 (2015年11月)",
    "shika-iron": N + "44164",
    "oshimizu": N + "57488/3",
    "nakayama": N + "36489、マイナビニュース「鉄道トリビア」",
    "crossing": "鉄道総合技術研究所 (2015年11月)",
    "birds": "国土交通省の報道発表資料",
    "shinjuku": "ASCII.jp ascii.jp/elem/000/001/089/1089767",
    "seibu": "鉄道コム (2019年)、Merkmal (2025年)",
    "chuo": TC + "336940、乗りものニュース (2023年)",
    "keisei": "ダイヤモンド・オンライン (2024年)、上野文化の杜、毎日新聞 (2022年)",
    "joban": TC + "668720、nippon.com (2024年)",
    "hibiya": "日本経済新聞 (2014年)、デイリー新潮 (2021年)、東洋経済オンライン (2014年)",
    "yurikamome": "読売新聞オンライン (2023年)、withnews (2022年)",
    "umishibaura": "JR東日本 media.jreast.co.jp/articles/5534",
    "yokohama": "横浜都市発展記念館「ハマ発」第7号、有隣堂『有鄰』434号",
    "shinyoko": "神奈川県立公文書館 展示資料の解説",
    "sotetsu": "現代ビジネス、ダイヤモンド・オンライン、東洋経済オンライン (いずれも2019年)",
    "kosugi": N + "129645、547217、まっぷるウェブ (2021年)",
    "shinagawa": SENRO + "、「地質と調査」143号",
    "omiya": "マイナビニュース (2018年8月)、" + N + "126350",
    "nozomi": "東洋経済オンライン toyokeizai.net/articles/-/169745、Wikipedia「のぞみ (列車)」",
    "numazu": SENRO + "、東洋経済オンライン (2016年)",
    "hamamatsu": "38 と同じ",
    "hamanako": SENRO + "、国土交通政策研究所 (2016年)",
    "omori": N + "134699/3",
    "shiteguri": "国土交通省 天竜川上流河川事務所",
    "incline": "文化庁 日本遺産ポータルサイト",
    "sosui": "京阪電気鉄道「京都ツウのススメ」(2019年5月)",
    "sakibashiri": "博物館明治村「京都市電」",
    "keihan": N + "659489、枚方の郷土資料 (2003年)",
    "yamazaki": "阪急電鉄「阪急沿線おしらべ係」第21回",
    "shinosaka": "大阪市立図書館「大阪に関するよくある質問」",
    "ashiya": "鉄道ホビダス、鉄道コム",
    "inu": "国立公文書館 www.archives.go.jp",
}

HEAD = """新幹線は、なぜ遠回りする？地下鉄は、なぜ曲がる？線路と駅の「なぜ」を50個、1話およそ1分20秒でお届けします。
1話ずつで終わるので、どこから聴いても、途中で離れても大丈夫です。画面を見なくても分かるように話しています。運転、家事、作業、寝る前のおともにどうぞ。
"""
MID = """
続きが気になったら、チャンネル登録をお願いします。あなたの町の線路の「なぜ」も、コメント欄で教えてください。

■ お断り
・2つの駅をまっすぐ結んだ距離と、遠回りの倍率は、線路と駅の位置から計算した概算で、営業キロとは違います。
・「〜だそうです」と話す所は、下の資料の説明によります。駅や列車のようすは、変わることがあります。

■ 出典 (数字は話の番号)
"""
TAIL = """
■ 地図
地形：国土地理院 (標高タイル) を加工 ／ 線路と駅：国土数値情報 鉄道データ (国土交通省、CC BY 4.0) を加工 ／ 川と湖：© OpenStreetMap contributors

声：VOICEVOX:四国めたん
"""


def chapters():
    """(秒, 話)。区切りの音が鳴り終わった所を、話の始まりにする。"""
    out, at = [], 0.0
    for slug, line, sec in render.timeline():
        if line is not None and (not out or out[-1][1] != slug):
            out.append((at, slug))
        at += sec
    return out


def clock(sec):
    s = int(sec)
    return f"{s // 3600}:{s // 60 % 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"


def description():
    rows = [f"{clock(t)} {render.STORIES[s][0]}" for t, s in chapters()]
    src = [f"{i + 1} {SOURCES[s]}" for i, s in enumerate(make.ALL)]
    return HEAD + "\n" + "\n".join(rows) + "\n" + MID + "\n".join(src) + "\n" + TAIL


if __name__ == "__main__":
    out = render.REPO / "projects/_release/2027-01/2027-01-02-trivia-radio-rail/description.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(description())
    print(len(description()), "字")
