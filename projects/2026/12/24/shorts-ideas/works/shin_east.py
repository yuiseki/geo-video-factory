"""新幹線の駅と計画のショート。台本と根拠は projects/_ideas/shin-stations/north/。線は projects/_ideas/shin-stations/trial/01_maps.py で取り出す。"""

from kit import *
from line_shapes import C_RAIL, S_RAIL, coach, dim, shape, top

T_NEWS = "読売新聞（2022年）"
T_WIDE = f"{C_RAIL} ／ 市の形：国勢調査の境界データ"
T_NEAR = f"{T_NEWS} ／ 国土数値情報 ／ {OSM}"
F_PREF = "福井県 北陸新幹線レポート"
F_RES = "レスポンス（2015年）"
H_NIK = "日本経済新聞（2014年4月）"
H_DOS = "北海道新聞（2014年6月）"
G_JR = "JR東日本 採用サイト"
G_ATR = "A列車jp"
W_TOYO = "東洋経済オンライン（2024年）"
W_CITY = "本庄市長の月いちメッセージ"

WORKS = {
    "tsubame-sanjo": dict(
        title="新幹線の燕三条駅は、燕市と三条市のどちらにある？",
        sub="新潟県 ｜ 上越新幹線",
        head="燕三条駅は何市？",
        lines=[
            ("ツバメサンジョウ駅は、燕市と三条市のどちらにある？", "燕三条駅は|どちらの市？", T_WIDE),
            ("住所は三条市。でも駅の北側の一部は、燕市に入っています。", "住所は三条市|北の一部は燕市", T_NEAR),
            ("550メートル先の高速道路のインターは、名前が逆の「サンジョウツバメ」。", "550m先のインター|名前は「三条燕」", T_NEAR),
            ("しかも、そのインターの住所は燕市です。", "三条燕インター|住所は燕市", T_NEWS),
            ("先にできたのはインターで、駅は4年後に逆の名前で開業しました。", "インターは1978年|駅は1982年", T_NEWS),
            ("あなたの町の駅名には、どの町の名前が入っていますか？", "あなたの町の駅|どの町の名前？", f"{C_RAIL} ／ {C_PREF}"),
        ],
        basis=[
            "見た人への問い",
            "yomiuri-tsubame.md「燕三条駅の住所は三条市下須頃。上越新幹線新潟―大宮間の開通に伴い、１９８２年１１月に開業。新幹線と弥彦線が乗り入れる。駅舎北側の一部は燕市に」",
            "yomiuri-tsubame.md「北陸道「三条燕インターチェンジ（ＩＣ）」と上越新幹線「燕三条駅」。５５０メートルの至近距離にある」",
            "yomiuri-tsubame.md「三条が名称の頭につくＩＣの所在地は燕市、燕が先にくる新幹線駅の住所は駅長室のある三条市」",
            "yomiuri-tsubame.md「その４年前に供用を開始していたＩＣの名称は「三条燕」で、新幹線駅名は結局、その逆の「燕三条」で落ち着いた。」",
            "見た人への問い",
        ],
        note="「田中角栄が仲裁して駅とインターの名前を入れ替えた」とは言わない。燕市史は「真相はわからない」とし、インターの開通 (1978年) は駅の開業 (1982年) より先。インターの名前と駅の名前が逆になった理由も言い切らない。2つの市の仲が悪いという言い方もしない。インターの住所は燕市だが、出入り口は三条市にある。",
        description=f"""上越新幹線の燕三条駅は、新潟県の三条市と燕市の境目にあります。駅の住所は三条市下須頃で、駅舎の北側の一部は燕市に入っています。

550メートル離れた北陸自動車道のインターチェンジは、名前の順番が逆の「三条燕」です。インターの住所は燕市小高で、出入り口は三条市にあります。インターの開通は1978年9月、駅の開業は1982年11月で、インターのほうが先です。

名前の順番が逆になったいきさつには、いくつもの説があります。燕市史は「真相はわからない」と書いているので、この動画では理由を決めつけていません。

出典・素材
読売新聞 2022年2月28日 https://yomiuri.co.jp/national/20220227-OYT1T50130
{S_RAIL}
{S_PREF}
高速道路と、駅のまわりの市の境　{S_OSM}""",
    ),
    "shin-hakodate-hokuto": dict(
        title="新函館北斗駅の名前には、なぜ2つの市が入っている？",
        sub="北海道 ｜ 北海道新幹線",
        head="なぜ市の名前が2つ",
        lines=[
            ("新函館北斗駅の名前には、なぜ2つの市が入っている？", "新函館北斗駅|なぜ市が2つ？", "市の形：国勢調査の境界データ"),
            ("駅が函館市ではなく、となりの北斗市にあるからです。", "駅があるのは|となりの北斗市", f"{H_DOS} ／ {T_WIDE}"),
            ("函館市の希望は「新函館」、北斗市の希望は「北斗函館」。", "函館市は新函館|北斗市は北斗函館", f"{H_NIK} ／ 市の形：国勢調査の境界データ"),
            ("3回話しても決まらず、2つの市はJR北海道に任せました。", "話し合いは3回|JR北海道に一任", f"{H_NIK} ／ {H_DOS}"),
            ("2014年、駅名は両方を入れた新函館北斗に決まりました。", "2014年に決定|「新函館北斗」", f"{H_DOS} ／ {T_WIDE}"),
            ("となり町と駅を分け合うなら、どんな名前にしますか？", "あなたの町なら|どんな駅名？", SKETCH),
        ],
        basis=[
            "見た人への問い",
            "hokkaido-np-proposal.md「道は函館、北斗両市の意向を踏まえつつ、駅の所在地名と隣接地名を交えた折衷案を採用した形。」",
            "nikkei-hakodate.md「駅名は従来通り函館市が「新函館」、北斗市が「北斗函館」を主張、一本化できなかった。」",
            "nikkei-hakodate.md「市長や市議会の正副議長による3回目の意見交換会を開き「北海道旅客鉄道（JR北海道）が決定する名称を真摯に受け止める」と申し合わせた。」 ／ hokkaido-np-name.md「両市から決定の一任を受けた島田社長が「道の意見を聞いて決めたい」との意向を示していた。」",
            "hokkaido-np-name.md「「仮称の『新函館』と、新駅の地元となる『北斗』という名称を考慮して決めてほしい」（幹部）との意向を伝え、同社は最終的に「新函館北斗」が妥当と」",
            "見た人への問い",
        ],
        note="どちらの市の言い分が正しいかは言わない。なぜ函館駅を通らないかという道すじの話はしない。函館駅への乗り入れは函館市が調査をした段階で、決まったようには言わない。はこだてライナーの最速15分は、公開の前に確かめ直す。北海道新聞の記事はウェブアーカイブの保存版。",
        description=f"""北海道新幹線の新函館北斗駅は、函館市ではなく、となりの北斗市にあります。建設中の仮の名前は「新函館」でした。

駅名は、函館市が「新函館」、北斗市が「北斗函館」を希望しました。2014年4月22日の3回目の意見交換会でも1つにまとまらず、2つの市は、JR北海道が決める名前を受け止めると申し合わせました。JR北海道は北海道庁の意見も聞いて、同じ年の6月11日に「新函館北斗」と発表しました。この名前は、前の年の10月に函館商工会議所の会頭が私案として示していたものと同じです。

新函館北斗駅と函館駅のあいだは、列車「はこだてライナー」が最速15分で結んでいます。

出典・素材
北海道新聞 2014年6月11日（ウェブアーカイブ） https://web.archive.org/web/20140611094400/http:/www.hokkaido-np.co.jp/news/economic/544748.html
北海道新聞 2014年6月4日（ウェブアーカイブ） https://web.archive.org/web/20140606232044/http:/www.hokkaido-np.co.jp/news/economic/543389.html
日本経済新聞 2014年4月 https://www.nikkei.com/article/DGXNZO70242300S4A420C1L41000/
函館市 https://joruri-cms.city.hakodate.hokkaido.jp/docs/2014031800377
{S_RAIL}
{S_PREF}""",
    ),
    "gala-yuzawa": dict(
        title="新幹線でスキー場へ行けるガーラ湯沢駅は、だれが思いついた？",
        sub="新潟県湯沢町 ｜ ガーラ湯沢駅",
        head="この駅を考えた人",
        lines=[
            ("スキー場につながるガーラ湯沢駅は、だれが思いついた？", "スキー場直結の駅|だれが考えた？", f"{G_JR} ／ {SKETCH}"),
            ("線路を守る仕事をしていた、スキー好きの社員7人です。", "線路を守る仕事の|社員7人", f"{G_JR} ／ {G_ATR}"),
            ("越後湯沢駅から保守の基地へ、線路が先にありました。", "保守の基地への|線路が先にあった", f"{G_ATR} ／ {C_RAIL} ／ {C_GSI}"),
            ("7人は国鉄の提案制度に、駅とスキー場の案を出しました。", "国鉄の提案制度に|駅とスキー場の案", f"{G_JR} ／ {G_ATR}"),
            ("開業は1990年。2026年は、26年ぶりに夏の直通列車も来ました。", "1990年に開業|夏の直通は26年ぶり", f"ガーラ湯沢 ／ 2nd-train ／ {SKETCH}"),
            ("あなたの町なら、どこに駅を造りたいですか？", "あなたの町なら|どこに駅を造る？", SKETCH),
        ],
        basis=[
            "見た人への問い",
            "jreast-recruit-gala.md「提案者は、新幹線と在来線の保線区に勤務する7名のスキー愛好者たち。」 ／ gala-company.md「1990年に熱い志を持った地元７名のJR東日本社員の発案により」",
            "atrain-gala.md「越後湯沢駅から保線基地に向かうための引き込み線を利用してガーラ湯沢駅が作られました。」",
            "jreast-recruit-gala.md「当時の国鉄には社員による提案制度があり、それを活用して「新幹線直結のスキー場を作り、会社の収益向上に貢献しよう」というアイデアが提案されたの」 ／ atrain-gala.md「7人のサムライたちが「保線基地に駅を作り、スキー場を作ろう」という提案をしました。」",
            "gala-company.md「GALA湯沢スキー場開業 1990年12月20日」 ／ 2nd-train-gala.md「夏期に東京〜ガーラ湯沢間を直通する新幹線が運転されるのは、2000年以来26年ぶりとなります。」",
            "見た人への問い",
        ],
        note="「冬だけの駅」と言わない。2026年の夏は、東京からの直通列車が日を限って26年ぶりに走った。2027年の夏の運転は、公開の前に確かめ直す。7人のスキーの級は、資料で違う (JR東日本は全員が1級以上、別の記事は5人) ので言わない。運営会社の解散の話、湯沢町のマンションの話はしない。",
        description=f"""上越新幹線の列車が着くガーラ湯沢駅は、スキー場の建物とつながっています。駅とスキー場は1990年12月20日に開業しました。

考えたのは、新幹線と在来線の線路を守る職場で働いていた、スキー好きの7人です。民営化をひかえた国鉄の社員の提案制度に、新幹線の駅から直結のスキー場を造る案を出しました。越後湯沢駅から新幹線の保守基地へ入る線路が先にあり、駅はその線路を使って造られました。

2026年の夏は、東京とガーラ湯沢のあいだの直通列車が、日を限って運転されました。夏の直通は2000年以来26年ぶりです。列車が来る日は季節で変わるので、お出かけの前に時刻表をご確認ください。

出典・素材
JR東日本 新卒採用サイト https://recruit.jreast.co.jp/business/pj_gala_yuzawa
株式会社ガーラ湯沢 https://gala.co.jp/en/winter/company
A列車jp https://atrain.jp/special/column055
2nd-train https://2nd-train.net/topics/article/74569
{S_RAIL}
標高　{S_GSI}
駅とスキー場の並びの絵は模式図です。""",
    ),
    "fukui-first-train": dict(
        title="福井駅の新幹線の高架橋を、最初に走った電車は？",
        sub="福井県 ｜ 北陸新幹線 福井駅",
        head="最初に走った電車",
        lines=[
            ("福井駅の新幹線の高架橋を、最初に走った電車は？", "新幹線の高架橋|最初に走ったのは？", f"{F_PREF} ／ {SKETCH}"),
            ("新幹線ではなく、地元のえちぜん鉄道の電車です。", "新幹線ではなく|えちぜん鉄道", f"{F_RES} ／ {F_PREF} ／ {SKETCH}"),
            ("橋は2009年に完成し、新幹線が来たのは2024年。", "橋の完成は2009年|新幹線は2024年", f"{F_PREF} ／ 鉄道・運輸機構 ／ {SKETCH}"),
            ("えちぜん鉄道は、自分の高架橋を造る間、その橋を借りました。", "自分の橋を造る間|となりの橋を借りる", f"{F_RES} ／ {SKETCH}"),
            ("2015年から約2年9か月、仮の駅も橋の上にありました。", "約2年9か月|仮の駅も橋の上", f"{F_RES} ／ 鉄道・運輸機構 ／ {SKETCH}"),
            ("あなたの町に、出番を待っている橋はありますか？", "あなたの町にも|出番を待つ橋は？", SKETCH),
        ],
        basis=[
            "見た人への問い",
            "response-fukui.md「当面は6年前に完成した北陸新幹線の高架橋に、えちぜん鉄道の電車が乗り入れる。」 ／ pref-report5.txt「えちぜん鉄道は、平成２７年９月、先行整備された北陸新幹線福井駅部（平成２１年２月完成）に仮線を切り替えました。」",
            "pref-report5.txt「福井駅部高架完成（平成２１年２月）」 ／ jrtt-mag81.txt「2024年3月16日、鉄道・運輸機構（ JRTT ）が建設主体として整備を進めてきた、北陸新幹線（金沢・敦賀間）125.2kmが開業しました」",
            "response-fukui.md「えちぜん鉄道用の仮設線路を新幹線の高架橋上に敷き、これによって空いたスペースにえちぜん鉄道の高架橋を建設する。」",
            "response-fukui.md「福井駅のほか途中の新福井駅も新幹線高架橋上の仮設駅に移される。」 ／ jrtt-echizen2.md「平成30年6月24日供用開始」",
            "見た人への問い",
        ],
        note="「新幹線の線路を走った」と言わない。高架橋の上に、えちぜん鉄道の仮の線路を敷いた。「日本でここだけ」とも言わない。1963年に阪急電車が東海道新幹線の高架橋を走った例がある。「最初」は、お客を乗せた電車のこと。福井駅の高架橋を先に造った理由や、ホームが1つの理由は、記事だけが出典なので台詞で言わない。えちぜん鉄道の前の会社の事故にも触れない。",
        description="""北陸新幹線の福井駅の高架橋は、2009年2月に完成しました。金沢と敦賀のあいだの開業は2024年3月16日で、15年後です。

そのあいだに高架橋を使ったのが、地元のえちぜん鉄道です。えちぜん鉄道の線路を高架にする工事のため、2015年9月27日から、新幹線の高架橋の上に敷いた仮の線路を電車が走りました。空いた場所にえちぜん鉄道の高架橋が造られ、2018年6月24日に、そちらへ移りました。

「最初に走った電車」は、お客を乗せた電車のことです。新幹線のレールの上ではなく、仮の線路の上を走りました。新幹線の高架橋をほかの電車が先に走った例には、1963年の阪急電車もあります。

出典・素材
福井県 北陸新幹線レポート 第5号 https://www.pref.fukui.lg.jp/doc/shinkansen/report_d/fil/number5.pdf
鉄道・運輸機構 えちぜん鉄道線 https://www.jrtt.go.jp/construction/achievement/echizen.html
鉄道・運輸機構 広報誌 No.81 https://www.jrtt.go.jp/corporate/public_relations/magazine/asset/No.81.pdf
レスポンス 2015年8月25日 https://response.jp/article/2015/08/25/258609.html
絵はすべて模式図です。橋の形、線路の位置、電車の大きさは実物と違います。""",
    ),
    "honjo-waseda": dict(
        title="本庄早稲田駅は、埼玉県なのになぜ「早稲田」？",
        sub="埼玉県本庄市 ｜ 上越新幹線",
        head="埼玉なのに早稲田",
        lines=[
            ("本庄早稲田駅は、埼玉県なのになぜ「早稲田」？", "埼玉県の駅なのに|なぜ早稲田？", f"{C_RAIL} ／ {C_PREF}"),
            ("駅の南の丘に、早稲田大学の施設があるからです。", "駅の南の丘に|早稲田大学の施設", f"東洋経済 ／ 国土数値情報 ／ {OSM} ／ 地理院タイル"),
            ("大学が本庄市に目をつけたのは1961年。駅ができる43年前です。", "大学は1961年から|駅は2004年", f"{W_TOYO} ／ {W_CITY}"),
            ("地元で駅名を公募しても、この名前は上位でした。", "駅名の公募でも|上位に入った", W_TOYO),
            ("駅を造る時には、早稲田大学も7億円を寄付しました。", "早稲田大学も|7億円を寄付", f"{W_CITY} ／ {SKETCH}"),
            ("あなたの町に、学校の名前が付いた駅はありますか？", "あなたの町にも|学校の名前の駅？", f"{C_RAIL} ／ {C_PREF}"),
        ],
        basis=[
            "見た人への問い",
            "toyokeizai-honjo.md「駅の南側に広がる大久保山丘陵地に早稲田大学の施設があり、「早稲田山」 として地元に親しまれていることを挙げている。」",
            "toyokeizai-honjo.md「早稲田地域のキャンパスが手狭になると感じた早大が、本庄市に目をつけたのは1961年。」 ／ honjo-mayor.md「平成16（2004）年3月の駅開業に至ったのです。」",
            "toyokeizai-honjo.md「地元で駅名を公募した結果が上位で、地元自治体からも要望があったことに加え」",
            "honjo-mayor.md「それ以外を早稲田大学の7億円をはじめ多くの企業、団体そして市民の皆様からご寄付いただき」",
            "見た人への問い",
        ],
        note="駅の建設費の総額には触れない (既にある「新幹線の駅を町に1つ造るには、いくらかかる？」と重なる)。「大学がお金を出したから早稲田の名前になった」とは言わない。JR東日本が挙げた理由は、公募の結果、地元の要望、早稲田山の呼び名。JR東日本の発表の原文は開けず、東洋経済の記事が紹介した内容による。駅のまわりの発展の良し悪しを言わない。",
        description=f"""上越・北陸新幹線の本庄早稲田駅は、埼玉県本庄市にあります。駅の南側の大久保山には早稲田大学の施設があり、地元で「早稲田山」と呼ばれています。JR東日本は、駅名の公募で上位だったこと、地元の自治体の要望があったことと合わせて、これを名前の理由に挙げました。

早稲田大学が本庄市に目をつけたのは1961年で、翌年から土地の取得が始まりました。1982年には付属の高校ができています。駅の開業は2004年3月です。駅の費用は地元が負担し、早稲田大学も7億円を寄付しました。

1963年からは、本庄から早稲田まで歩く「100キロハイク」という学生の行事もあります。

出典・素材
東洋経済オンライン 2024年11月6日 https://toyokeizai.net/articles/-/837582?page=2
本庄市 市長の月いちメッセージ 2024年3月1日 https://www.city.honjo.lg.jp/soshiki/kikakuzaisei/hisyo/shichonotsukiichimesseji/r06/18110.html
{S_RAIL}
{S_PREF}
標高　{S_GSI}
丘の林の形　{S_OSM}
東京の早稲田は、地下鉄の早稲田駅の場所に点を打ちました。""",
    ),
}


# ---- 共通
@lru_cache(None)
def data(name):
    return json.loads((HERE / f"out/data/shin-east-{name}.json").read_text())


def rails(a, cam, place, color=HIGH, w=12, only="", halo=True):
    """場所の線路を描く。only はその字を含む路線だけ。"""
    for k, parts in shape(f"ss-{place}")["lines"].items():
        if only in k:
            for p in parts:
                line(a, xy(cam, p), color, w, halo=halo)


def words(a, x, y, parts, size, q=1.0):
    """色の違う言葉を 1 列に並べる。x は真ん中。"""
    w = [r.font(size).getlength(m) for m, _ in parts]
    left = x - sum(w) / 2 - 3.5 * (len(w) - 1)
    for (m, c), v in zip(parts, w):
        put(a, left + v / 2, y, m, size, c, q)
        left += v + 7


def sign(a, x, y, w, h, color, q=1.0):
    """立て札の板。"""
    if q > 0:
        box(a, x - w / 2 * q - 8, y - h / 2 - 8, x + w / 2 * q + 8, y + h / 2 + 8, WHITE)
        box(a, x - w / 2 * q, y - h / 2, x + w / 2 * q, y + h / 2, color)


# ---- 燕三条。緑 = 燕市、赤 = 三条市、白 = 新幹線と駅、水色 = 高速道路
TSU, SAN = mix(MINT, BG, 0.55), mix(CORAL, BG, 0.5)
SANJO = ("三条", CORAL)
TSUBAME = ("燕", MINT)
STATION = np.array([138.93858, 37.64772])
IC = np.array([138.9404, 37.6527])
WIDE = fit(138.865, 37.585, 139.012, 37.712, (20, 190, 1060, 1070))
NEAR = fit(138.9305, 37.6425, 138.9475, 37.6555, (20, 180, 1000, 1060))


def rgb_hex(c):
    return "#%02x%02x%02x" % tuple(c)


def two_cities(cam, near, tq=0.0, sq=0.0):
    """燕市と三条市を塗った地図。tq と sq は明るくする割合。"""
    t, s = rgb_hex(mix(rgb_hex(TSU), MINT, tq)), rgb_hex(mix(rgb_hex(SAN), CORAL, sq))
    if near:  # 駅のまわりは、市の境を細かい線で描く
        a = blank()
        box(a, 0, 0, 1080, 1080, s)
        e = data("tsubame")["edge"]
        poly(a, xy(cam, [*e, (138.85, 37.62), (138.85, 37.75), (138.99, 37.75), (138.99, 37.69)]), t)
        line(a, xy(cam, e), WHITE, 7, 1, DASH, False)
    else:
        a = land(cam)
        city(a, cam, "新潟県", "三条市", s, 1, s)
        city(a, cam, "新潟県", "燕市", t, 1, t)
    return a


def highway(a, cam, w=16):
    for k, v in (("ramps", w // 2), ("motorway", w)):
        for p in data("tsubame")[k]:
            line(a, xy(cam, p), ICE, v, halo=False)


def platform(a, cam, w=44):
    """新幹線の駅。線路の向きの太い棒。"""
    p = shape("ss-tsubame-sanjo")["stations"]["燕三条"][0]["path"]
    line(a, xy(cam, p), WHITE, w)
    return xy(cam, p)


def tsubame_sanjo(j, u):
    if j == 0:
        k = 0.5 - 0.5 * math.cos(u * 4 * math.pi)
        cam = drift(WIDE, u, 0.05)
        a = two_cities(cam, False, 0.3 * k, 0.3 * (1 - k))
        rails(a, cam, "tsubame-sanjo", WHITE, 14, "新幹線")
        p = xy(cam, STATION)
        put(a, 265, 480, "燕市", 180, MINT)
        put(a, 745, 800, "三条市", 165, CORAL)
        q = p + [34 * math.sin(u * 4 * math.pi), 0]
        pulse(a, q, u, WHITE, 62)
        dot(a, *q, 32, WHITE)
        put(a, 800, 500, "燕三条駅", 112)
        top(a, "どっちの駅？", 150)
        return a
    if j == 1:
        cam = move(fit(138.915, 37.632, 138.962, 37.667, (20, 180, 1000, 1060)), NEAR, seg(u, 0, 0.3))
        cam = drift(cam, u, 0.05)
        b = seg(u, 0.55, 0.7)
        a = two_cities(cam, True, 0.45 * b, 0.25 * (1 - b))
        rails(a, cam, "tsubame-sanjo", HIGH, 12, "弥彦線")
        rails(a, cam, "tsubame-sanjo", WHITE, 16, "新幹線")
        g = platform(a, cam)
        m = xy(cam, STATION)
        north = g[np.argmin(g[:, 1])]
        if b > 0:
            line(a, [m, m + (north - m) * b], rgb_hex(mix(MINT, WHITE, 0.25)), 34, halo=False)
            pulse(a, (m + north) / 2, u, WHITE, 104)
        put(a, 190, 480, "燕市", 150, MINT)
        put(a, 790, 965, "三条市", 150, CORAL)
        put(a, 212, 850, "燕三条駅", 94)
        run(a, xy(cam, [STATION - [0.0052, 0.0121], STATION + [0.0052, 0.0121]]), (u * 1.6) % 1, CORAL if b < 0.5 else MINT, 0.05)
        if b < 0.5:
            top(a, "住所は三条市", 150, CORAL, seg(u, 0.08, 0.18))
        else:
            top(a, "北の一部は燕市", 130, MINT, b)
        return a
    if j == 2:
        cam = drift(NEAR, u, 0.04)
        a = two_cities(cam, True)
        highway(a, cam, 22)
        rails(a, cam, "tsubame-sanjo", WHITE, 12, "新幹線")
        p, i = xy(cam, STATION), xy(cam, IC)
        line(a, [p, i], BG, 30, seg(u, 0.05, 0.3), halo=False)
        line(a, [p, i], WHITE, 16, seg(u, 0.05, 0.3), (26, 16), False)
        dot(a, *p, 34, WHITE)
        dot(a, *i, 34, ICE)
        pulse(a, p if u < 0.45 else i, u, WHITE, 60)
        put(a, 215, 560, "550m", 160, WHITE, seg(u, 0.12, 0.28))
        words(a, 750, p[1] + 130, [TSUBAME, SANJO, ("駅", WHITE)], 100)
        put(a, 310, i[1], "インター", 84, ICE, seg(u, 0.4, 0.5))
        k = seg(u, 0.48, 0.74)  # 「燕」と「三条」が入れ替わりながらインターへ上がる
        if k > 0:
            y0 = p[1] - 5
            y, d, h = y0 + (i[1] - y0) * k, 125 * min(1, 2.4 * math.sin(math.pi * k)), min(1, max(0, k - 0.18) / 0.6)
            put(a, 650 + 250 * h, y - d, "燕", 112, MINT, seg(k, 0, 0.1))
            put(a, 842 - 122 * h, y, "三条", 112, CORAL, seg(k, 0, 0.1))
        return a
    if j == 3:
        a = blank()
        for n, (y, icon, name, where, c) in enumerate((
            (300, "駅", [TSUBAME, SANJO], "三条市", CORAL), (760, "インター", [SANJO, TSUBAME], "燕市", MINT))):  # fmt: skip
            z = seg(u, 0.0, 0.12) if n == 0 else seg(u, 0.38, 0.55)
            box(a, 40, y - 190, 955, y + 190, LAND)
            put(a, 75, y - 115, icon, 88, WHITE if n == 0 else ICE, 1, "l")
            words(a, 270, y + 50, name, 130)
            arrow(a, (490, y + 50), (600, y + 50), WHITE, 16, z)
            sign(a, 775, y + 50, 310, 200, rgb_hex(TSU if c == MINT else SAN), z)
            put(a, 775, y + 50, where, 100, c, seg(z, 0.7, 1))
            put(a, 775, y - 115, "住所", 84, GREY)
        if u < 0.38:
            run(a, [(80, 925), (450, 925)], u / 0.38, ICE, 0.3)
        else:
            f = (u * 2.5) % 1
            for y, c in ((465, CORAL), (925, MINT)):
                run(a, [(80, y), (920, y)], f, c, 0.25)
        return a
    if j == 4:
        a = blank()
        y = 800
        x0, x1 = 250, 745
        line(a, [(40, y), (950, y)], GREY, 12, halo=False)
        q = seg(u, 0.22, 0.52)
        line(a, [(x0, y), (x0 + (x1 - x0) * max(q, 0.01), y)], WHITE, 20, halo=False)
        for x, n, name, year, what, z in ((x0, 0, [SANJO, TSUBAME], "1978年", "インター", 1.0), (x1, 1, [TSUBAME, SANJO], "1982年", "新幹線の駅", seg(u, 0.5, 0.62))):
            if z <= 0:
                continue
            line(a, [(x, y), (x, y - 200)], HIGH, 18, halo=False)
            sign(a, x, y - 285, 420, 190, LAND, z)
            words(a, x, y - 285, name, 130, seg(z, 0.6, 1))
            put(a, x, y - 450, what, 84, WHITE if n else ICE, z)
            dot(a, x, y, 28, WHITE if n else ICE)
            put(a, x, y + 110, year, 120, WHITE, z)
        put(a, 490, 130, "4年後に逆の名前", 112, WHITE, seg(u, 0.62, 0.74))
        if u < 0.55:
            car(a, 90 + 800 * u / 0.55, y - 8, 0.9, ICE)
        else:
            f = (u - 0.55) / 0.45
            coach(a, (80 + 800 * f, y - 8), (90 + 800 * f, y - 8), 1.0, WHITE)
        return a
    s = shape("ss-shinkansen")
    p = np.array(s["routes"]["joetsu"])
    cam = drift(fit(*p.min(0), *p.max(0), (150, 250, 760, 1010)), u, 0.05)
    a = land(cam)
    m = xy(cam, p)
    line(a, m, GREY, 20)
    order = sorted(s["stations"]["joetsu"].values(), key=lambda q: q[1])
    for i, c in enumerate(order):
        x, y = xy(cam, c)
        z = seg(u, 0.06 * i, 0.06 * i + 0.1)
        dot(a, x, y, 14 + 18 * z, WHITE)
        if z > 0 and (int(u * 14) % len(order)) == i:
            ring(a, x, y, 56, MINT, 12)
    run(a, m, (u * 1.3) % 1, MINT, 0.08)
    top(a, "どの町の名前？", 125)
    ask(a, 800, 480, 330, WHITE, 1, u)
    return a


# ---- 新函館北斗。緑 = 函館市、赤 = 北斗市、白 = 新幹線と駅
HAKO, HOKU = ("函館", MINT), ("北斗", CORAL)
BOTH = fit(140.43, 41.70, 141.19, 42.01, (30, 330, 960, 1000))
CLOSE = fit(140.56, 41.745, 140.82, 41.945, (20, 230, 1000, 1070))


def hakodate_map(cam, mq=0.0, hq=0.0):
    a = land(cam)
    m, h = rgb_hex(mix(rgb_hex(TSU), MINT, mq)), rgb_hex(mix(rgb_hex(SAN), CORAL, hq))
    city(a, cam, "北海道", "函館市", m, 1, m)
    city(a, cam, "北海道", "北斗市", h, 1, h)
    return a


def stop_at(name, line_):
    """駅の線の真ん中の点。"""
    p = next(x["path"] for x in shape("ss-hakodate")["stations"][name] if line_ in x["line"])
    return cut(p, 0, 0.5)[-1]


def shin_hakodate_hokuto(j, u):
    if j == 0:
        k = 0.5 - 0.5 * math.cos(u * 4 * math.pi)
        cam = drift(BOTH, u, 0.05)
        a = hakodate_map(cam, 0.45 * k, 0.45 * (1 - k))
        words(a, 490, 130, [("新", WHITE), HAKO, HOKU], 175)
        put(a, 330, 640, "北斗市", 135, CORAL)
        put(a, 730, 800, "函館市", 135, MINT)
        put(a, 490, 330, "なぜ2つの市？", 125)
        x = 400 if k > 0.5 else 745
        line(a, [(x - 165, 232), (x + 165, 232)], MINT if k > 0.5 else CORAL, 16)
        return a
    if j == 1:
        cam = move(BOTH, CLOSE, seg(u, 0, 0.35))
        cam = drift(cam, u, 0.05)
        a = hakodate_map(cam, 0, 0.4 * seg(u, 0.5, 0.7))
        rails(a, cam, "hakodate", HIGH, 9, "函館線")
        rails(a, cam, "hakodate", WHITE, 20, "北海道新幹線")
        q, h = xy(cam, stop_at("新函館北斗", "新幹線")), xy(cam, stop_at("函館", "函館線"))
        z = seg(u, 0.25, 0.45)
        put(a, 235, 560, "北斗市", 140, CORAL, seg(u, 0.3, 0.42))
        put(a, 810, 660, "函館市", 110, MINT, seg(u, 0.3, 0.42))
        dot(a, *h, 24, HIGH)
        put(a, h[0] - 45, h[1] + 5, "函館駅", 88, HIGH, seg(u, 0.3, 0.42), "r")
        if z > 0:  # 駅の点が北斗市の側に落ちる
            dot(a, q[0], q[1] - 420 * (1 - z), 32, WHITE)
        if z >= 1:
            pulse(a, q, u, WHITE, 62)
            put(a, q[0] + 75, q[1], "新函館北斗駅", 88, WHITE, seg(u, 0.45, 0.55), "l")
        top(a, "駅は北斗市", 165, CORAL, seg(u, 0.5, 0.62))
        return a
    if j == 2:
        cam = drift(BOTH, u, 0.04)
        m, h = seg(u, 0.02, 0.14), seg(u, 0.48, 0.6)
        a = hakodate_map(cam, 0.3 * m * (1 - h), 0.3 * h)
        bob = 9 * math.sin(u * 20)
        for (x, y, px, py, w, text, who, c, z, on) in (
            (710, 480, 730, 830, 400, "新函館", "函館市の希望", MINT, m, u < 0.48), (262, 180, 240, 760, 470, "北斗函館", "北斗市の希望", CORAL, h, u >= 0.48)):  # fmt: skip
            if z <= 0:
                continue
            y += bob if on else 0
            line(a, [(px, y), (px, py)], HIGH, 18)
            dot(a, px, py, 24, c)
            sign(a, x, y, w, 160, rgb_hex(TSU if c == MINT else SAN), z)
            put(a, x, y, text, 112, WHITE, seg(z, 0.6, 1))
            put(a, x, y + 140, who, 66, c, seg(z, 0.6, 1))
        return a
    if j == 3:
        a = blank()
        t = min(u / 0.5, 1) * 3
        g = abs(math.sin(math.pi * t)) if t < 3 else 0  # 3 回近づいては離れる
        k = seg(u, 0.58, 0.8)
        n = min(3, int(t) + 1)
        put(a, 490, 140, f"話し合い {n}回", 150, WHITE)
        for d, text, c, w in ((-1, "新函館", MINT, 330), (1, "北斗函館", CORAL, 420)):
            x0 = 200 if d < 0 else 745
            x = x0 - d * 42 * g
            y = 490 + 150 * k
            sign(a, x, y, w, 150, rgb_hex(TSU if c == MINT else SAN))
            put(a, x, y, text, 96, WHITE)
        if t < 3 and g > 0.9:
            cross(a, 430, 670, 60, GREY, 1, 18)
        q = seg(u, 0.5, 0.62)
        sign(a, 490, 850, 920, 210, LAND, q)
        put(a, 490, 850, "JR北海道に任せる", 108, WHITE, seg(q, 0.7, 1))
        if q >= 1:
            run(a, [(40, 1010), (945, 1010)], (u * 3) % 1, CORAL if int(u * 3) % 2 else MINT, 0.15)
        return a
    if j == 4:
        cam = drift(fit(140.56, 41.80, 140.76, 41.955, (20, 470, 1000, 1210)), u, 0.05)
        a = dim(hakodate_map(cam), 0.25)
        rails(a, cam, "hakodate", WHITE, 20, "北海道新幹線")
        q = xy(cam, stop_at("新函館北斗", "新幹線"))
        k = seg(u, 0.12, 0.34)
        y = 380
        line(a, [(q[0], y), q], HIGH, 20)
        pulse(a, q, u, WHITE, 62)
        dot(a, *q, 32, WHITE)
        if k < 1:
            for d, text, c, w in ((-1, "新函館", MINT, 340), (1, "北斗函館", CORAL, 440)):
                x = 490 + d * 262 * (1 - k)
                sign(a, x, y, w, 170, rgb_hex(TSU if c == MINT else SAN))
                if k < 0.35:
                    put(a, x, y, text, 100, WHITE)
        else:
            sign(a, 490, y, 900, 210, LAND)
            words(a, 490, y, [("新", WHITE), HAKO, HOKU], 165, seg(u, 0.33, 0.4))
            run(a, [(40, y + 100), (940, y + 100)], (u * 2.5) % 1, WHITE, 0.12)
        top(a, "2014年", 190)
        put(a, 700, 960, "決定", 150, WHITE, seg(u, 0.55, 0.66))
        return a
    a = blank()
    box(a, 0, 830, 540, 1080, rgb_hex(TSU))
    box(a, 540, 830, 1080, 1080, rgb_hex(SAN))
    for i, x in enumerate((95, 255, 720, 880)):
        house(a, x, 830 - 10 * abs(math.sin(u * 9 + i)), 1.0, HIGH, MINT if x < 500 else CORAL)
    line(a, [(0, 850), (1080, 850)], WHITE, 18, halo=False)
    for x in (380, 600):
        box(a, x - 12, 520, x + 12, 840, HIGH)
    sign(a, 490, 420, 780, 250, LAND)
    ask(a, 490, 415, 230, WHITE, 1, u)
    k = int(u * 8) % 2
    line(a, [(60, 960), (490, 960)] if k else [(930, 960), (490, 960)], MINT if k else CORAL, 20, max(0.05, (u * 8) % 1))
    coach(a, (-60 + 1150 * u, 842), (0 + 1150 * u, 842), 0.9, WHITE)
    top(a, "どんな駅名？", 150)
    return note(a, SKETCH, 60, 1030) or a


# ---- ガーラ湯沢。赤 = 新幹線と駅、緑 = 7 人と、7 人が考えたこと。山すその絵は模式図
relief("shin-east-yuzawa", 138.755, 36.90, 138.865, 36.985)
CABLE = np.array([(455, 640), (1060, 330)], float)


def resort(a, u, snow=1.0, train_x=180, names=True):
    """新幹線の線路の終わりの駅と、そこから上がるゴンドラと斜面。"""
    c = rgb_hex(mix(GREEN, HIGH, snow))
    poly(a, [(360, 905), (620, 760), (800, 590), (960, 480), (1080, 400), (1080, 905)], c)
    box(a, 0, 900, 1080, 1080, c)
    for i, (x, y) in enumerate(((690, 850), (800, 800), (900, 700), (1010, 640), (980, 850))):
        tree(a, x, y, 0.62 + 0.06 * (i % 3), GREEN if snow > 0.5 else rgb_hex(mix(GREEN, BG, 0.35)))
    line(a, [(0, 890), (430, 890)], GREY, 18, halo=False)
    line(a, CABLE, GREY, 8, halo=False)
    for k in range(4):
        x, y = cut(CABLE, 0, (k / 4 + u * 0.5) % 1 or 0.001)[-1]
        line(a, [(x, y), (x, y + 26)], GREY, 6, halo=False)
        box(a, x - 28, y + 24, x + 28, y + 74, MINT)
        box(a, x - 18, y + 32, x + 18, y + 52, BG)
    box(a, 300, 640, 530, 900, GREY)  # 駅とスキー場の建物
    poly(a, [(275, 645), (555, 645), (510, 585), (320, 585)], CORAL)
    for x in (325, 400, 475):
        box(a, x, 675, x + 38, 725, BG)
    box(a, 300, 790, 400, 880, BG)
    b = a.copy()
    bullet(b, train_x, 890, 0.72)
    a[:, :345] = b[:, :345]
    if names:
        put(a, 330, 985, "ガーラ湯沢駅", 100, WHITE)


def flakes(a, u, q=1.0):
    g = np.random.default_rng(7).random((70, 3))
    for x, y, v in g[:int(70 * q)]:
        dot(a, x * 1080, ((y + u * (0.5 + v)) % 1) * 900, 4 + 5 * v, WHITE, 0)


def worker(a, x, y, s=1.0, hop=0.0):
    """作業の帽子をかぶり、スキー板を持つ人。"""
    y -= hop
    for d in (46, 60):
        line(a, [(x + d * s, y), (x + d * s, y - 190 * s)], HIGH, max(4, round(9 * s)), halo=False)
    person(a, x, y, s, WHITE)
    t = np.linspace(math.pi, 2 * math.pi, 30)
    poly(a, np.stack([x + 31 * s * np.cos(t), y - 122 * s + 31 * s * np.sin(t)], 1), MINT)
    box(a, x - 40 * s, y - 126 * s, x + 40 * s, y - 117 * s, MINT)


def gala_yuzawa(j, u):
    a = blank()
    if j == 0:
        flakes(a, u)
        resort(a, u, 1.0, -60 + 240 * seg(u, 0, 0.4))
        put(a, 690, 315, "スキー場", 105, WHITE)
        f = (u * 1.4) % 1
        run(a, [(300, 890), (455, 640), (1060, 330)], f, MINT, 0.2)
        put(a, 490, 120, "だれが考えた？", 130)
        ask(a, 190, 420, 270, WHITE, 1, u)
        return note(a, SKETCH, 700, 1020) or a
    if j == 1:
        box(a, 0, 860, 1080, 1080, rgb_hex(mix(HIGH, BG, 0.35)))
        for x in range(0, 1080, 72):
            box(a, x, 900, x + 30, 985, BROWN)
        for y in (915, 965):
            line(a, [(0, y), (1080, y)], GREY, 14, halo=False)
        n = 0
        for i in range(7):
            z = seg(u, 0.05 * i, 0.05 * i + 0.08) if i else 1
            if z > 0:
                n += 1
                h = 26 * abs(math.sin(u * 15 + i * 0.8)) if u > 0.45 else 0
                worker(a, 70 + 132 * i, 860, 1.25 * z, h)
        number(a, 1, n, "人", 335, 260, MINT)
        put(a, 490, 105, "線路を守る社員", 120)
        put(a, 490, 520, "スキー好き", 105, WHITE, seg(u, 0.45, 0.58))
        return a
    if j == 2:
        cam = drift(fit(138.789, 36.9305, 138.819, 36.9555, (60, 250, 930, 1020)), u, 0.05)
        a = ground("shin-east-yuzawa", cam)
        rails(a, cam, "yuzawa", HIGH, 9, "上越線")
        rails(a, cam, "yuzawa", CORAL, 22, "新幹線")
        st = shape("ss-yuzawa")
        p = next(v for v in st["lines"]["東日本旅客鉄道/上越線"] if len(v) == 20)
        m = xy(cam, [(138.8095, 36.9355), *p, (138.79903, 36.95154)])
        s_, e = m[0], m[-1]
        line(a, m, MINT, 30, seg(u, 0.06, 0.5))
        dot(a, *s_, 34, WHITE)
        put(a, s_[0] - 30, s_[1] + 100, "越後湯沢駅", 100, WHITE)
        k = seg(u, 0.4, 0.52)
        if k > 0:
            box(a, e[0] - 46 * k, e[1] - 46 * k, e[0] + 46 * k, e[1] + 46 * k, WHITE)
            box(a, e[0] - 34 * k, e[1] - 34 * k, e[0] + 34 * k, e[1] + 34 * k, MINT)
            put(a, e[0] + 75, e[1], "保守の基地", 105, MINT, k, "l")
        if u > 0.5:
            run(a, m, ((u - 0.5) * 2.4) % 1, WHITE, 0.15)
        top(a, "線路が先にあった", 115, WHITE, seg(u, 0.5, 0.62))
        return a
    if j == 3:
        for i in range(7):
            worker(a, 62 + 62 * i, 930 - 40 * (i % 2), 0.9, 10 * abs(math.sin(u * 14 + i)))
        box(a, 600, 700, 940, 960, GREY)  # 提案の箱
        box(a, 660, 745, 880, 768, BG)
        put(a, 770, 870, "提案制度", 78)
        k = seg(u, 0.05, 0.36)
        if k < 1:
            x, y = 260 + 510 * k, 640 - 330 * math.sin(math.pi * k) + 70 * k
            poly(a, [(x - 90, y - 110), (x + 90, y - 110), (x + 90, y + 110), (x - 90, y + 110)], WHITE)
            for d in (-60, -20, 20, 60):
                box(a, x - 62, y + d - 6, x + 62, y + d + 6, MINT)
            box(a, 600, 768, 940, 960, GREY)
            put(a, 770, 870, "提案制度", 78)
        z = seg(u, 0.4, 0.62)
        if z > 0:  # 箱から、駅とスキー場の絵が立ち上がる
            y0 = 680
            mountain(a, 690, y0, 520 * z, 400 * z, HIGH)
            line(a, [(470, y0 - 120 * z), (690, y0 - 385 * z)], MINT, 10)
            box(a, 330, y0 - 130 * z, 530, y0, GREY)
            poly(a, [(310, y0 - 126 * z), (550, y0 - 126 * z), (510, y0 - 180 * z), (350, y0 - 180 * z)], CORAL)
            run(a, [(470, y0 - 120 * z), (690, y0 - 385 * z)], (u * 3) % 1, WHITE, 0.2)
        top(a, "駅とスキー場の案", 115, MINT, seg(u, 0.5, 0.64))
        if u < 0.5:
            put(a, 490, 120, "国鉄の提案制度", 125, WHITE, 1 - seg(u, 0.42, 0.5))
        return a
    if j == 4:
        g = seg(u, 0.34, 0.5)
        if g < 1:
            flakes(a, u, 1 - g)
        resort(a, u, 1 - g, 180 if u < 0.45 else -60 + 240 * seg(u, 0.5, 0.7), False)
        if g < 0.5:
            put(a, 490, 130, "1990年", 210, WHITE)
            put(a, 250, 330, "開業", 130, CORAL)
        else:
            put(a, 490, 130, "26年ぶり", 200, MINT, seg(u, 0.44, 0.52))
            put(a, 60, 310, "夏の直通", 120, WHITE, seg(u, 0.52, 0.6), "l")
            q = seg(u, 0.55, 0.85)
            line(a, [(330, 990), (330 + 300 * q, 990)], MINT, 18)
            put(a, 175, 990, "2000年", 92)
            put(a, 800, 990, "2026年", 92, MINT, seg(q, 0.85, 1))
        return note(a, SKETCH, 490, 930, "m") or a
    way = np.stack([np.linspace(-20, 1100, 120), 650 + 90 * np.sin(np.linspace(0, 6.5, 120))], 1)
    box(a, 0, 470, 1080, 1080, rgb_hex(mix(GREEN, BG, 0.55)))
    mountain(a, 200, 560, 420, 260, GREEN, True)
    waves(a, 900, u, WATER, 10, 1080)
    for i in range(4):
        building(a, 640 + 90 * i, 540, 74, 150 + 50 * (i % 2), GREY)
    for i, x in enumerate((330, 470, 760, 900)):
        house(a, x, 860 - 20 * (i % 2), 0.8)
    line(a, way, HIGH, 24)
    spots = (0.17, 0.5, 0.79)
    on = int(u * 6) % 3
    for i, f in enumerate(spots):
        x, y = cut(way, 0, f)[-1]
        c = MINT if i == on else GREY
        for p0, p1 in (((-92, -70), (92, -70)), ((92, -70), (92, 70)), ((92, 70), (-92, 70)), ((-92, 70), (-92, -70))):
            line(a, [(x + p0[0], y + p0[1]), (x + p1[0], y + p1[1])], c, 14, 1, DASH)
        put(a, x, y, "駅？", 84, WHITE if i == on else GREY)
    top(a, "どこに造る？", 150)
    return note(a, SKETCH, 60, 1030) or a


# ---- 福井。緑 = えちぜん鉄道、赤 = 新幹線、明るい灰 = 新幹線の高架橋。どれも模式図
DARK = rgb_hex(mix(GREY, BG, 0.62))


def bridge(a, y, x1=1080, color=HIGH, base=900, w=54, pier=GREY):
    """横から見た高架橋。y は上の面。x1 は左から伸びた先。"""
    for x in range(90, 1080, 225):
        if x < x1 - 30:
            box(a, x - 32, y + w, x + 32, base, pier)
    box(a, 0, y, x1, y + w, color)
    box(a, 0, y - 16, x1, y, rgb_hex(mix(color, BG, 0.45)))


def local(a, x, y, s=1.5, color=MINT, windows=BG):
    """短い編成の普通の電車 (2 両)。x は真ん中、y は車輪の下。"""
    for k in (-1, 1):
        o = x + k * 94 * s
        box(a, o - 90 * s, y - 122 * s, o + 90 * s, y - 18 * s, color)
        for m in (-60, -20, 20, 60):
            box(a, o + (m - 15) * s, y - 104 * s, o + (m + 15) * s, y - 66 * s, windows)
        for m in (-52, 52):
            dot(a, o + m * s, y - 12 * s, 13 * s, GREY if windows == BG else color, 0)


def bullet(a, x, y, s=1.5, color=CORAL):
    """右向きの新幹線。x は真ん中、y は車輪の下。"""
    poly(a, [(x + p * s, y + q * s) for p, q in ((-900, -18), (150, -18), (255, -34), (262, -48), (215, -72), (130, -112), (90, -122), (-900, -122))], WHITE)
    poly(a, [(x + p * s, y + q * s) for p, q in ((-900, -18), (150, -18), (255, -34), (262, -48), (-900, -48))], color)
    poly(a, [(x + p * s, y + q * s) for p, q in ((132, -104), (182, -82), (140, -82), (112, -104))], BG)
    for m in range(-880, 80, 46):
        box(a, x + m * s, y - 100 * s, x + (m + 26) * s, y - 72 * s, BG)


def fukui_first_train(j, u):
    a = blank()
    if j == 0:
        y = 690
        box(a, 0, 905, 1080, 1080, LAND)
        bridge(a, y, base=905)
        x = 300 + 250 * u
        local(a, x, y - 16, 2.2, DARK, rgb_hex(mix(GREY, BG, 0.3)))
        ask(a, x, 500, 290, WHITE, 1, u)
        put(a, 490, 825, "新幹線の高架橋", 112, WHITE)
        top(a, "最初の電車は？", 130)
        put(a, 490, 975, "福井駅", 110)
        return note(a, SKETCH, 60, 1046) or a
    if j == 1:
        y = 690
        box(a, 0, 905, 1080, 1080, LAND)
        bridge(a, y, base=905)
        g = seg(u, 0.24, 0.4)
        if g < 1:
            bullet(a, 380 + 2100 * g, y - 16, 1.9)
            cross(a, 470 + 2100 * g, 560, 130, CORAL, seg(u, 0.04, 0.14), 34)
        q = seg(u, 0.3, 0.55)
        local(a, -450 + 880 * q + 130 * seg(u, 0.5, 1) * u, y - 16, 2.2)
        if u < 0.3:
            top(a, "新幹線ではない", 130, CORAL)
        else:
            top(a, "えちぜん鉄道", 150, MINT, seg(u, 0.3, 0.42))
        put(a, 490, 830, "仮の線路を敷いて走った", 82, WHITE, seg(u, 0.55, 0.68))
        put(a, 490, 975, "福井駅", 110)
        return note(a, SKETCH, 60, 1046) or a
    if j == 2:
        y = 760
        box(a, 0, 935, 1080, 1080, LAND)
        bridge(a, y, 420 + 660 * seg(u, 0, 0.2), base=935)
        year = round(2009 + 15 * seg(u, 0.26, 0.5))
        put(a, 490, 170, f"{year}年", 230, WHITE if year < 2024 else CORAL)
        put(a, 490, 385, "橋が完成" if u < 0.26 else "新幹線は来ない" if year < 2024 else "新幹線が来た", 110, WHITE if year < 2024 else CORAL)
        if u > 0.5:
            bullet(a, -260 + 860 * seg(u, 0.5, 0.78) + 60 * u, y - 16, 1.5)
        else:
            dot(a, 80 + 850 * (u * 4 % 1), y - 60, 22, GREY)  # 空の橋の上を時だけが過ぎる
        put(a, 490, 1000, f"橋ができてから{year - 2009}年", 84, WHITE, seg(u, 0.26, 0.34))
        return note(a, SKETCH, 700, 880) or a
    if j == 3:  # 上から見た図
        y0, y1 = 420, 790
        k = seg(u, 0.2, 0.42)
        box(a, 0, y1 - 105, 1080, y1 + 105, DARK)
        box(a, 0, y0 - 105, 1080, y0 + 105, HIGH)
        n = seg(u, 0.48, 0.9)
        if n > 0:
            box(a, 0, y1 - 88, 1080 * n, y1 + 88, rgb_hex(mix(MINT, BG, 0.45)))
            for x in range(60, int(1080 * n), 120):
                box(a, x, y1 - 88, x + 10, y1 + 88, BG)
        y = y1 + (y0 - y1) * k
        for x in range(0, 1080, 54):
            box(a, x, y - 50, x + 16, y + 50, BROWN)
        for d in (-30, 30):
            line(a, [(0, y + d), (1080, y + d)], BG, 9, halo=False)
        x = (u * 2100) % 1300 - 110
        for o in (-105, 105):
            box(a, x + o - 100, y - 44, x + o + 100, y + 44, MINT)
            box(a, x + o - 84, y - 22, x + o + 84, y + 22, rgb_hex(mix(MINT, BG, 0.25)))
        put(a, 60, 258, "新幹線の橋", 92, HIGH, 1, "l")
        if k >= 1:
            put(a, 60, 610, "自分の橋を造る", 100, MINT, seg(u, 0.44, 0.54), "l")
        elif k <= 0:
            put(a, 60, 610, "いつもの線路", 100, WHITE, 1, "l")
        put(a, 490, 105, "橋を借りる", 140, MINT, seg(u, 0.3, 0.42))
        return note(a, "模式図（上から見た図）", 60, 985) or a
    if j == 4:
        y = 690
        bridge(a, y, base=810)
        k = seg(u, 0.1, 0.5)
        box(a, 520, y - 72, 960, y - 16, GREY)  # 仮のホームと屋根
        for x in (600, 880):
            box(a, x - 10, y - 330, x + 10, y - 72, GREY)
        poly(a, [(500, y - 330), (980, y - 330), (945, y - 375), (535, y - 375)], HIGH)
        put(a, 740, y - 250, "仮の駅", 110)
        for i, x in enumerate((640, 740, 840)):
            person(a, x, y - 72 - 5 * abs(math.sin(u * 20 + i)), 0.72, WHITE)
        local(a, -230 + 470 * seg(u, 0.1, 0.45) + 14 * u, y - 16, 1.3)
        top(a, "約2年9か月", 165, MINT, seg(u, 0.02, 0.12))
        yy, x0, x1 = 900, 190, 780
        line(a, [(60, yy), (930, yy)], GREY, 12, halo=False)
        line(a, [(x0, yy), (x0 + (x1 - x0) * max(k, 0.01), yy)], MINT, 30, halo=False)
        put(a, x0, 985, "2015年", 100)
        put(a, x1, 985, "2018年", 100, WHITE, seg(k, 0.85, 1))
        if u > 0.5:
            run(a, [(x0, yy), (x1, yy)], (u * 3) % 1, WHITE, 0.1)
        return note(a, SKETCH, 412, 1046) or a
    bridge(a, 480, base=980, pier=LAND)
    bullet(a, -60 + 1110 * u, 464, 1.5)
    bridge(a, 800, color=rgb_hex(mix(MINT, BG, 0.45)), base=980)
    local(a, 960 - 800 * u, 784, 1.5)
    box(a, 0, 980, 1080, 1080, LAND)
    top(a, "出番を待つ橋は？", 115)
    return note(a, SKETCH, 60, 1030) or a


# ---- 本庄早稲田。赤 = 新幹線と駅、緑 = 早稲田大学と「早稲田」の名前
relief("shin-east-honjo", 139.13, 36.185, 139.225, 36.245, None, 400, 2.5)
HONJO = np.array([139.17949, 36.21886])
HON = ("本庄", CORAL)
WASE = ("早稲田", MINT)
SAITAMA = rgb_hex(mix(HIGH, LAND, 0.72))


def college(a, x, y, s=1.0):
    """丘の上の大学の建物。時計の付いた塔。"""
    box(a, x - 130 * s, y - 95 * s, x + 130 * s, y, HIGH)
    box(a, x - 32 * s, y - 190 * s, x + 32 * s, y, HIGH)
    poly(a, [(x - 42 * s, y - 188 * s), (x + 42 * s, y - 188 * s), (x, y - 235 * s)], MINT)
    dot(a, x, y - 150 * s, 18 * s, BG, 0)
    for d in (-105, -65, 50, 90):
        box(a, x + d * s, y - 70 * s, x + (d + 20) * s, y - 35 * s, BG)
    box(a, x - 13 * s, y - 45 * s, x + 13 * s, y, BG)


def halt(a, x, y, s=1.0):
    """新幹線の駅の建物。"""
    box(a, x - 140 * s, y - 110 * s, x + 140 * s, y, GREY)
    poly(a, [(x - 165 * s, y - 106 * s), (x + 165 * s, y - 106 * s), (x + 130 * s, y - 155 * s), (x - 130 * s, y - 155 * s)], CORAL)
    for d in (-105, -45, 15, 75):
        box(a, x + d * s, y - 80 * s, x + (d + 32) * s, y - 35 * s, BG)


def honjo_waseda(j, u):
    if j == 0:
        w = np.array(data("honjo")["waseda"])
        cam = drift(fit(139.02, 35.63, 139.92, 36.33, (50, 260, 940, 1060)), u, 0.05)
        a = land(cam, {"埼玉県": SAITAMA})
        m = xy(cam, shape("ss-shinkansen")["routes"]["joetsu"])
        line(a, m, CORAL, 14)
        p, q = xy(cam, HONJO), xy(cam, w)
        line(a, [q, p], MINT, 12, 1, DASH)
        run(a, [q, p], (u * 1.5) % 1, MINT, 0.15)
        dot(a, *p, 32, CORAL)
        dot(a, *q, 30, MINT)
        pulse(a, p, u, WHITE, 58)
        put(a, 300, 690, "埼玉県", 130, HIGH)
        words(a, 560, p[1] - 90, [HON, WASE, ("駅", WHITE)], 112)
        put(a, q[0] - 50, q[1] + 25, "東京の早稲田", 100, MINT, 1, "r")
        top(a, "なぜ早稲田？", 150)
        return a
    if j == 1:
        cam = drift(fit(139.160, 36.2035, 139.1925, 36.2255, (20, 300, 960, 1080)), u, 0.05)
        a = ground("shin-east-honjo", cam)
        k = seg(u, 0.1, 0.35)
        for g in data("honjo")["wood"]:
            m = xy(cam, g)
            poly(a, m, GREEN, 0.35 + 0.55 * k)
            if k > 0:
                line(a, np.vstack([m, m[:1]]), MINT, 12, k, None, False)
        rails(a, cam, "honjo", CORAL, 22, "新幹線")
        p = xy(cam, HONJO)
        dot(a, *p, 32, WHITE)
        words(a, 560, p[1] - 105, [HON, WASE, ("駅", WHITE)], 100)
        c = xy(cam, (139.1732, 36.2128))
        college(a, c[0], c[1] - 20, 0.85 * seg(u, 0.2, 0.36))
        put(a, 490, c[1] + 110, "早稲田山", 185, MINT, seg(u, 0.5, 0.64))
        if u > 0.3:
            arrow(a, p + [0, 45], (p[0], p[1] + 45 + 120 * seg(u, 0.3, 0.45) + 10 * math.sin(u * 25)), WHITE, 16)
        top(a, "駅の南の丘", 150)
        note(a, "建物の絵の位置は目安", 60, 1036)
        return a
    if j == 2:
        a = blank()
        y, x0, x1 = 760, 190, 790
        q = seg(u, 0.05, 0.48)
        number(a, u, 43, "年", 190, 280, WHITE, ",.0f", "", 0.05, 0.48)
        line(a, [(40, y), (945, y)], GREY, 14, halo=False)
        line(a, [(x0, y), (x0 + (x1 - x0) * max(q, 0.01), y)], MINT, 26, halo=False)
        for i in range(44):  # 1 目盛りが 1 年
            x = x0 + (x1 - x0) * i / 43
            box(a, x - 3, y + 20, x + 3, y + 48, MINT if q >= i / 43 else GREY)
        college(a, x0, y - 22, 1.05)
        put(a, x0, 865, "1961年", 115, MINT)
        put(a, x0, 985, "大学が注目", 72)
        z = seg(u, 0.48, 0.6)
        if z > 0:
            halt(a, x1, y - 22, 1.05 * z)
            put(a, x1, 865, "2004年", 115, CORAL, z)
            put(a, x1, 985, "駅ができる", 72, WHITE, z)
        if q < 1:
            person(a, x0 + (x1 - x0) * q, y - 16 - 12 * abs(math.sin(u * 40)), 0.9, WHITE)
        else:
            run(a, [(x0, y), (x1, y)], (u * 2.2) % 1, WHITE, 0.15)
        return a
    if j == 3:
        a = blank()
        g = np.random.default_rng(11).random((26, 3))
        for i, (x, y, v) in enumerate(g):  # 応募の紙が降って積もる
            t = seg(u, 0.02 * i - 0.2, 0.02 * i + 0.04)
            px, py = 60 + 860 * x, -120 + (760 + 280 * y + 120) * t
            d = 20 * (v - 0.5) * 2
            poly(a, [(px - 75, py - 48 + d), (px + 75, py - 48 - d), (px + 75, py + 48 - d), (px - 75, py + 48 + d)], HIGH if i % 2 else GREY)
            for o in (-16, 12):
                line(a, [(px - 48, py + o + d * 0.6), (px + 48, py + o - d * 0.6)], LAND, 8, halo=False)
        k = seg(u, 0.3, 0.52)
        if k > 0:
            y = 860 - 400 * k + 8 * math.sin(u * 22)
            sign(a, 490, y, 880, 260, LAND)
            words(a, 490, y, [HON, WASE], 165)
        if u > 0.55:
            f = (u * 2.5) % 1
            arrow(a, (490, 730), (490, 625 - 12 * math.sin(f * 6.28)), MINT, 20)
        top(a, "駅名の公募", 160) if u < 0.55 else top(a, "上位に入った", 150, MINT, seg(u, 0.55, 0.64))
        return a
    if j == 4:
        a = blank()
        t = np.linspace(0, 1, 50)
        hill = np.stack([t * 620 - 60, 900 - 250 * np.sin(math.pi * t)], 1)
        poly(a, hill, GREEN)
        box(a, 0, 898, 1080, 1080, rgb_hex(mix(GREEN, BG, 0.35)))
        for x, y in ((60, 815), (420, 790), (480, 860)):
            tree(a, x, y, 0.75)
        college(a, 245, 665, 0.95)
        halt(a, 775, 900, 1.05)
        line(a, [(540, 912), (1080, 912)], CORAL, 18, halo=False)
        put(a, 245, 985, "早稲田大学", 92, MINT)
        put(a, 775, 985, "駅", 100, CORAL)
        k = seg(u, 0.2, 0.55)
        x, y = 285 + 420 * k, 450 - 110 * math.sin(math.pi * k) + 140 * k
        q = seg(u, 0.05, 0.18)
        if q > 0:
            y += 8 * math.sin(u * 24)
            sign(a, x, y, 510, 220, LAND, q)
            put(a, x, y, "7億円", 165, MINT, seg(q, 0.7, 1))
        if k >= 1:
            ring(a, 775, 840, 60 + 190 * ((u * 3) % 1), MINT, 10)
        top(a, "大学も寄付", 165, WHITE)
        return note(a, SKETCH, 595, 990, "m") or a
    near = fit(139.02, 35.63, 139.92, 36.33, (50, 260, 940, 1060))
    cam = move(near, fit(130.0, 31.2, 145.5, 45.4, (60, 230, 940, 1040)), seg(u, 0.05, 0.75))
    a = land(cam, {"埼玉県": SAITAMA})
    for m in shape("ss-shinkansen")["routes"].values():
        line(a, xy(cam, m), CORAL, 8 if u > 0.4 else 14)
    p = xy(cam, HONJO)
    dot(a, *p, 30, MINT)
    ring(a, *p, 40 + 110 * ((u * 4) % 1), MINT, 9)
    ask(a, 250, 430, 300, WHITE, seg(u, 0.42, 0.52), u)
    top(a, "学校の名前の駅？", 112)
    return a
