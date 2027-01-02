"""新幹線の駅と計画のショート。台本と根拠は projects/_ideas/shin-stations/kyushu-unbuilt/。線は projects/_ideas/shin-stations/trial/01_maps.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape, top  # noqa: F401

C_TOKYO = f"{OSM} ／ {C_RAIL}"

WORKS = {
    "hakata-minami": dict(
        title="330円で新幹線の車両に乗れる博多南駅は、なぜできた？",
        sub="福岡県 ｜ 博多南線 博多南駅",
        head="330円で新幹線？",
        lines=[
            ("330円で新幹線の車両に乗れる博多南駅は、なぜできた？", "330円で乗れる|博多南駅のなぜ", f"乗りものニュース（2026年） ／ {C_MAP}"),
            ("客を乗せない回送列車に乗せてほしいと、地元が頼みました。", "回送列車に|乗せてほしい", "鉄道コム ／ 模式図"),
            ("駅のとなりは、新幹線の車両基地です。", "駅のとなりは|車両基地", f"鉄道コム ／ 線路と道：{OSM}"),
            ("町にほかの鉄道は無く、福岡の中心部へはバスで約1時間。", "中心部まで|バスで約1時間", "Merkmal ／ 模式図"),
            ("1990年に駅ができ、1日約1万5000人が使っています。", "1990年に開業|1日1万5千人", "那珂川市 ／ 模式図"),
            ("あなたの町を通り過ぎるだけの列車は、ありますか？", "あなたの町を|素通りする列車", f"{C_RAIL} ／ 国勢調査の境界"),
        ],
        basis=[
            "hm-traffic.md「330円」",
            "hm-city.md「地元の強い要望により当時の国鉄、運輸省へ掛け合い平成2年4月車両基地の一角に博多南駅が開業しました。」 ／ hm-tetsudo.md「車両基地への回送列車に乗車できるようにしてほしいと、周辺住民らが国鉄→JRに要望。」",
            "hm-tetsudo.md「博多南駅に隣接する車両基地、博多総合車両所。」",
            "hm-merkmal.md「那珂川町には山陽新幹線博多駅と博多総合車両所を結ぶ回送線以外に鉄道が無く、福岡市中心部までは西鉄バスで約1時間前後もかかるため」",
            "hm-city.md「開業以来利用者数は年々増加し、今では1日あたり約1万5,000人が利用しています。」",
            "見た人への問い",
        ],
        note="公開の前に確かめ直す: 運賃 200 円と特急料金 130 円 (計 330 円)、利用者数。利用者数は市のページの「今では」で、何年の値か書いていない。線路の扱いは在来線なので「新幹線に乗れる」でなく「新幹線の車両に乗れる」と言う。「全国でいちばん安い」とは言わない (ガーラ湯沢は 250 円、冬だけ)。「バスで約1時間」は駅ができる前の話。",
        description=f"""福岡県の博多南駅は、博多駅から1駅、運賃200円と特急料金130円の合わせて330円で、新幹線の車両に乗れる駅です（2026年の時点）。線路は新幹線の車両基地へ向かう回送の線で、法律の上では在来線です。車両基地のある町の人たちが「回送列車に乗せてほしい」と求め、1990年4月に駅が開業しました。1日約1万5000人は那珂川市のページにある人数です。バスで約1時間は、駅ができる前の話です。列車とバスの絵は模式図です。

出典・素材
・那珂川市「JR（新幹線）でお越しの人」 https://www.city.nakagawa.lg.jp/site/ekibiru/access-shinkansen.html
・鉄道コム（博多南線の成り立ち） https://www.tetsudo.com/column/977/
・Merkmal（博多南線の成り立ち） https://merkmal-biz.jp/post/7993
・乗りものニュース（2026年4月） https://trafficnews.jp/post/651071
・{S_RAIL}
・車両基地の線路、道、建物　{S_OSM}
・土地の高さ　{S_GSI}
・{S_PREF}""",
    ),
    "shinjuku-line-dive": dict(
        title="都営新宿線は、なぜ新宿駅の下で急な坂を下る？",
        sub="東京都 ｜ 新宿駅と上越新幹線の計画",
        head="新宿の地下の急な坂",
        lines=[
            ("都営新宿線は、なぜ新宿駅の下で急な坂を下る？", "新宿駅の下|なぜ急な坂？", SKETCH),
            ("新宿に来るはずだった新幹線のために、深く下りたのです。", "来るはずの|新幹線のため", "ドボ博 学芸員の部屋 008 ／ 模式図"),
            ("1000メートルで32メートル下る急さです。", "1000mで|32m下る急さ", "ドボ博 学芸員の部屋 008 ／ 模式図"),
            ("1973年、国鉄は新幹線の駅の第一候補に新宿を挙げました。", "1973年の国会|第一候補は新宿", f"国会会議録（1973年） ／ {C_RAIL} ／ 国勢調査の境界"),
            ("計画は地下3階に線路6本。でも費用が大きすぎて、消えました。", "地下に線路6本|費用で消えた", "ドボ博 学芸員の部屋 008 ／ 模式図"),
            ("あなたが乗る地下鉄で、坂を感じる所はどこですか？", "あなたの地下鉄|坂はどこ？", SKETCH),
        ],
        basis=[
            "見た人への問い",
            "sj-dobohaku.md「上越新幹線のスペースを考慮して、そのさらに下を急勾配でくぐるようにして都営新宿線を建設したことが理解できます。」 ／ sj-kaku2.md「新幹線の新宿乗り入れなどの将来構想を考慮して３２/１，０００の急勾配で下り、貨物線の下に至る」",
            "sj-dobohaku.md「国鉄横断部については、上越新幹線の新宿乗り入れ等の将来構想を考慮に入れて千分の32の急こう配で下り、……」",
            "sj-kokkai.md「やはりその第一候補となるのは新宿でございます。」",
            "sj-dobohaku.md「地下３階に新幹線用として３面６線の島式プラットホームを設ける計画で」 ／ sj-dobohaku.md「この計画は、工事費が巨額となることから現実的ではないと判断されて打切られ」",
            "見た人への問い",
        ],
        note="「地下に新幹線の空間が残っている、確保されている」とは言わない (確かめられていない)。「第一候補」を「決まっていた」と言い換えない。総裁の名前と評価は言わない。大江戸線が深い理由とは別の話で、混ぜない。坂の角度は 1000 分の 32 の急さで、坂の長さが 1000m という意味ではない。公開の前に「トンネルと地下」1978 年 3 月号の原本を見られると強い。",
        description=f"""都営新宿線は、新宿駅でJRの線路の下を、1000分の32という急な坂で下ります。当時の工事の記録に「新幹線の新宿乗り入れなどの将来構想を考慮して」と書かれています。1970年代の国鉄には、上越新幹線や北陸新幹線の駅を新宿に置く構想がありました。工事費が大きすぎるとして打ち切られ、線は東京駅へ入りました。地下の絵と、地図の点線は模式図で、深さや長さの比は実際と違います。新幹線のための空間が残っているという意味ではありません。

出典・素材
・ドボ博 学芸員の部屋 008（鉄道史の専門家、小野田滋氏の解説） https://dobohaku.com/tokyo/en/staffblog_008
・「トンネルと地下」1978年3月号を引いた解説 http://kakuyodo.cocolog-nifty.com/blog/2017/02/post-3b1a.html
・国会会議録 1973年9月4日 https://kokkai.ndl.go.jp/simple/detail?minId=107113830X02719730904&spkNum=22
・{S_RAIL}
・{S_PREF}""",
    ),
    "keiyo-platform": dict(
        title="東京駅の京葉線ホームは、なぜあんなに遠い？",
        sub="東京都 ｜ 東京駅と成田新幹線の計画",
        head="遠すぎる京葉線ホーム",
        lines=[
            ("東京駅の京葉線ホームは、なぜあんなに遠い？", "京葉線ホーム|なぜ遠い？", C_TOKYO),
            ("近くの通りの地下が、もうふさがっていたからです。", "近くの地下は|ふさがっていた", f"「都市と交通」18号 ／ 道：{OSM}"),
            ("永代通りの下には地下鉄、八重洲通りの下には地下街。", "永代通り地下鉄|八重洲は地下街", "「都市と交通」18号 ／ 模式図"),
            ("空いていたのは、南のカジバシ通りの地下でした。", "空いていたのは|鍛冶橋通り", f"「都市と交通」18号 ／ 道とホーム：{OSM}"),
            ("そこは、幻の成田新幹線の駅が計画された場所でもあります。", "幻の成田新幹線|駅の予定地", f"国会会議録（1973年） ／ {OSM} ／ 国勢調査の境界"),
            ("東京駅の北の端から、約600メートルです。", "北の端から|約600m", f"AERA dot.（2025年） ／ 道とホーム：{OSM}"),
            ("いちばん遠い乗り換えは、どの駅ですか？", "いちばん遠い|乗り換えは？", C_TOKYO),
        ],
        basis=[
            "見た人への問い",
            "ky-toshi18.txt「これを避け、」 ／ ky-toshi18.txt「また既設東京駅との連絡を重視しっっ縦断占用され」",
            "ky-toshi18.txt「が、東京駅周辺には東西線が縦断している永代通り、」 ／ ky-toshi18.txt「八重洲地下街がある八重洲通りがあり、これを避け、」",
            "ky-toshi18.txt「ていない鍛冶橋通り（都庁第1庁舎前の都道406号」 ／ ky-toshi18.txt「線）の直下に地下駅として設けることとしました。」",
            "ky-yahoo.md「ここは成田新幹線東京駅の予定地でしたが」 ／ ky-kokkai.md「計画によりますと、東京駅のいわゆる鍛冶橋を出てそれから隅田川を抜けて」",
            "ky-asahi1.md「東京駅の北端から京葉線ホームまで約600メートル。距離だけ見れば、むしろJRの有楽町駅に近い」",
            "見た人への問い",
        ],
        note="「成田新幹線のために買った土地」「造りかけのホームを使った」とは言わない。成田新幹線の予定地だった事を、遠い理由とも言わない (よくある説明だが、工事をした側の文書は、通りの地下が空いていた事を理由に挙げている)。都庁跡の地下の権利は 1985 年に設定され、凍結より後 (登記簿を見た人の記事)。よく知られた話なので、ほかの動画と似やすい。成田新幹線が何 km 造られたかの回 (t1-05) と日を離す。",
        description=f"""東京駅の京葉線のホームは、ほかのホームから離れた鍛冶橋通りの地下にあります。工事を担当したJR東日本の課長代理の文章（1989年ごろ）は、地下鉄東西線が通る永代通りと、地下街がある八重洲通りを避け、東京駅との連絡を重く見て、ふさがっていない鍛冶橋通りの真下に決めたと説明しています。同じ場所には、造られなかった成田新幹線の駅が計画されていました。1973年の国会で、国鉄の常務理事が「東京駅のいわゆる鍛冶橋を出て」と述べています。成田新幹線のために買ってあった土地を使ったという意味ではありません。約600mは東京駅の北の端からの距離です。地下の断面と、成田空港へ結んだ線は模式図です。

出典・素材
・「京葉線東京地下駅建設」（都市と交通 18号、日本交通計画協会） http://www.jtpa.or.jp/contents/pdf/toshi18.pdf
・乗りものニュース（京葉線の東京駅が決まるまで） https://carview.yahoo.co.jp/news/detail/fa534e803607e8827c3d8576dfa345c3edb2a8f6
・AERA dot. 2025年11月29日 https://dot.asahi.com/articles/-/270349?page=1
・国会会議録 1973年6月12日 https://kokkai.ndl.go.jp/simple/detail?minId=107103830X02919730612&spkNum=392
・{S_RAIL}
・道、建物、ホームの形　{S_OSM}
・{S_PREF}""",
    ),
    "takeo-onsen": dict(
        title="武雄温泉駅は、なぜ新幹線と特急が同じホームに並ぶ？",
        sub="佐賀県 ｜ 西九州新幹線 武雄温泉駅",
        head="新幹線の向かいに特急",
        lines=[
            ("武雄温泉駅は、なぜ新幹線と特急が同じホームに並ぶ？", "新幹線と特急が|同じホーム", SKETCH),
            ("本当は、乗り換えなしで走る列車が来るはずでした。", "本当は|乗り換えなし", f"レスポンス（2016年） ／ {C_MAP}"),
            ("線路の幅に合わせて、車輪の幅を変える列車です。", "車輪の幅が|変わる列車", "レスポンス（2016年） ／ 模式図"),
            ("ところが試験で車軸がすり減り、開業に間に合いません。", "試験で車軸が|すり減った", "国土交通省 ／ 模式図"),
            ("そこで2つの列車を向かい合わせ、乗り換えを約3分にしました。", "向かい合わせ|約3分で乗換", "鉄道プレスネット（2022年） ／ 模式図"),
            ("あなたの町の駅にも、向かい側で乗り換えられるホームはありますか？", "向かいで乗換|あなたの駅は？", SKETCH),
        ],
        basis=[
            "見た人への問い",
            "tk-response.md「博多～長崎間の直通列車は開発中のフリーゲージトレインで運行することになった。」",
            "tk-response.md「フリーゲージトレインは車輪の幅を変更することができる鉄道車両で、2本のレール幅（軌間）が異なる新幹線と在来線の直通運行も可能。」",
            "tk-mlit.txt「耐久走行試験において、FGT車両に不具合（車軸の摩耗）を確認」 ／ tk-response.md「武雄温泉～長崎間の完成時にフリーゲージトレインを導入できないことが確実となった。」",
            "tk-mlit.txt「武雄温泉駅での対面乗換方式により暫定開業すること等に関して合意」 ／ tk-pressnet.md「同じホームで乗り換えできる「対面乗換方式」を採用して3分ほどで乗り換えできるようにした。」",
            "見た人への問い",
        ],
        note="新鳥栖と武雄温泉の間をどう整備するかの是非、県や国の立場には触れない。2026 年 7 月に、国と佐賀県が 2027 年度から環境アセスメントを行うと合意した。公開の前に確かめ直す。「日本で唯一」と言わない (2004 年の新八代駅も同じ形、新潟駅と新函館北斗駅にも似た形)。フリーゲージトレインが西九州で断念されたのは 2018 年で、2016 年は開業時に使わないと決めた年。",
        description=f"""西九州新幹線の武雄温泉駅では、博多から来る在来線の特急と、長崎へ向かう新幹線が、同じホームの両側に止まります。はじめは、線路の幅に合わせて車輪の幅を変えるフリーゲージトレインで直通する予定でした。2014年の試験で車軸の摩耗が見つかり、2016年に、向かい合わせの乗り換えで開業することに関係者が合意しました。2022年9月に開業しています。同じ形は、2004年に部分開業したときの新八代駅にもありました。列車と車輪の絵は模式図です。

出典・素材
・レスポンス 2016年3月31日 https://response.jp/article/2016/03/31/272553.html
・国土交通省 これまでの経緯の概要 https://www.mlit.go.jp/tetudo/content/001849452.pdf
・鉄道プレスネット 2022年9月23日 https://news.railway-pressnet.com/archives/44297
・{S_RAIL}
・土地の高さ　{S_GSI}""",
    ),
    "linear-kanagawa": dict(
        title="リニアの途中の4つの駅、なぜ神奈川県だけ地下？",
        sub="神奈川県相模原市 ｜ リニア中央新幹線",
        head="1つだけ地下の駅",
        lines=[
            ("リニアの途中の4つの駅、なぜ神奈川県だけ地下？", "途中の駅は4つ|1つだけ地下", "トラベル Watch ／ 国勢調査の境界 ／ 模式図"),
            ("リニアは都会で、なるべく深い地下を走る計画です。", "都会のリニアは|深い地下を走る", "JR東海 環境影響評価書 ／ 模式図"),
            ("手前の川崎市の約16キロは、全部が深いトンネルです。", "川崎市の16km|全部深い地下", "JR東海 環境影響評価書 ／ 国勢調査の境界"),
            ("駅は橋本駅のとなり、県立高校の跡地の地下約30メートル。", "高校の跡地の|地下約30m", f"トラベル Watch ／ {OSM} ／ {C_RAIL}"),
            ("ところがその先で、リニアは外へ出て、相模川を橋で渡ります。", "駅の先では|相模川を橋で", "JR東海 環境影響評価書 ／ 模式図"),
            ("あなたの町にリニアの駅を造るなら、地上と地下、どちらですか？", "あなたの町なら|地上？地下？", SKETCH),
        ],
        basis=[
            "ln-watch.md「その中間駅のほとんどは地上駅（高架駅）になる予定だが、神奈川県駅だけは地下駅として建設が進んでいる。」",
            "ln-kanah.txt「大深度地下を使用できる地域において、できる限り大深度地下を使用する。」 ／ ln-kanah.txt「大深度地下を使用できる地域を除き、地上駅を基本とする。」",
            "ln-kanah.txt「川崎市の通過延長約 16km は、すべて大深度地下トン\n ネルで計画する。」",
            "ln-watch.md「県立相原高校の跡地を中心に掘削して建設が進むリニア中央新幹線の神奈川県駅。橋本駅（JR東日本、京王電鉄）の南側に位置する」 ／ ln-watch.md「駅部延長約680m、最大幅約50m、深さ約30mと大きなもの」",
            "ln-kanah.txt「県駅（地下駅）を経由し、相模川を橋梁で渡河する。」",
            "見た人への問い",
        ],
        note="「途中の4つの駅」は品川と名古屋の間 (神奈川、山梨、長野、岐阜)。神奈川県の駅そのものは、深さ約 30m で、法律でいう大深度 (40m より深い所など) ではない。「大深度の駅」と言わない。2行目の理由は、JR東海の評価書の 2 つの方針 (都市部は大深度、それ以外は地上駅が基本) を合わせて読んだもの。開業の年は言わない。駅の名前は仮の名。計画の是非、工事の遅れに触れない。公開の前に工事の様子を確かめ直す。",
        description=f"""品川と名古屋の間に造られるリニア中央新幹線の途中の駅は、神奈川、山梨、長野、岐阜の4つです。JR東海の環境影響評価書は、都市部では地下の深い所を使い、そこを除いて地上の駅を基本とする、としています。神奈川県の駅は相模原市の橋本駅の南側で、深さは約30m。駅の前後は、深いトンネルより浅い所を通る計画です。駅の先では相模川を橋で渡ります。断面の絵は模式図です。地図の4つの駅はおよその位置で、リニアの線は実際の道すじではありません。駅名は仮の名前です。

出典・素材
・JR東海 中央新幹線 環境影響評価書（神奈川県、2014年8月） https://company.jr-central.co.jp/chuoshinkansen/assessment/document1408/kanagawa/_pdf/eis2_kanagawah010203.pdf
・トラベル Watch 2026年10月30日 https://travel.watch.impress.co.jp/docs/news/2152420.html
・{S_RAIL}
・道、建物、工事の場所　{S_OSM}
・{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    """trial/shin-plans_osm.py が取り出した形。"""
    d = json.loads((HERE / f"out/data/shin-plans-{name}.json").read_text())
    return {k: np.array(v, float) if k in ("north", "old", "new") else [np.array(q, float) for q in v] for k, v in d.items()}


@lru_cache(8)
def plate(name, cam):
    """道と建物の下絵。1.5 倍で描いておき、コマごとに縮めて使う。"""
    c, d = np.array(cam), data(name)
    c[2:] *= 1.5
    a = np.full((1620, 1620, 3), mix(LAND, BG, 0.55), np.uint8)
    for key, color in (("buildings", mix(LAND, BG, 0.12)), ("water", WATER)):
        for q in d.get(key, []):
            poly(a, xy(c, q), color)
    for key, color, w in (("minor", mix(EDGE, BG, 0.45), 4), ("major", EDGE, 12)):
        for q in d.get(key, []):
            line(a, xy(c, q), color, w, halo=False)
    return a


def streets(name, cam0, cam):
    """下絵を cam に合わせて切り出す。cam0 は下絵を描いたカメラ。"""
    r = 1.5 * cam0[2] / cam[2]
    at = lambda i, s: 1.5 * cam0[3 + i] + s * (cam[i] - cam0[i]) * 1.5 * cam0[2] - cam[3 + i] * r  # noqa: E731
    return cv2.warpAffine(plate(name, tuple(cam0)), np.float32([[r, 0, at(0, 1)], [0, r, at(1, -1)]]), (1080, 1080),
                          flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP, borderValue=rgb(BG))  # fmt: skip


def outline(a, cam, rings, color, w=6):
    for q in rings:
        p = xy(cam, q)
        poly(a, p, color)
        cv2.polylines(a, [np.round(p * 16).astype(np.int32)], True, rgb(color), w, cv2.LINE_AA, 4)


# ---- 東京駅の京葉線
TOKYO = fit(139.7575, 35.6738, 139.7775, 35.6875, (0, 0, 1080, 1080))  # 下絵の範囲
KEIYO = np.array([139.76535, 35.67765])
NORTH = np.array([139.76795, 35.68295])  # 東京駅の北の端
NARITA = np.array([140.386, 35.765])
ROADS = ("永代通り", "八重洲通り", "鍛冶橋通り")


def tokyo(cam, rails=True):
    """東京駅のまわりのホーム。rails なら JR の線路も。"""
    a = streets("tokyo", TOKYO, cam)
    if rails:
        for k, v in shape("ss-tokyo-station")["lines"].items():
            if k.startswith(("東日本", "東海")) and "京葉" not in k and "総武" not in k:
                for q in v:
                    line(a, xy(cam, q), GREY, 4, halo=False)
    outline(a, cam, data("tokyo")["platforms"], WHITE)
    return a


def street(a, cam, name, color, w=26):
    for q in data("tokyo")[name]:
        if name == "鍛冶橋通り" and q[:, 0].max() < 139.7625:  # 皇居の側の、離れた切れ端
            continue
        line(a, xy(cam, q), color, w, halo=False)


def shop(a, x, y, color, s=1.0):
    """地下街の店。"""
    box(a, x - 46 * s, y - 62 * s, x + 46 * s, y, HIGH)
    for i in range(4):
        box(a, x + (26 * i - 52) * s, y - 92 * s, x + (26 * i - 26) * s, y - 58 * s, color if i % 2 == 0 else WHITE)
    box(a, x - 14 * s, y - 40 * s, x + 14 * s, y, BG)


def metro(a, x, y, s=1.0):
    """正面から見た地下鉄とトンネル。"""
    dot(a, x, y, 128 * s, EDGE, 0)
    dot(a, x, y, 112 * s, BG, 0)
    box(a, x - 72 * s, y - 72 * s, x + 72 * s, y + 66 * s, WHITE)
    box(a, x - 58 * s, y - 52 * s, x + 58 * s, y + 4 * s, BG)
    for k in (-1, 1):
        dot(a, x + 46 * k * s, y + 36 * s, 11 * s, CORAL, 0)


def under_streets(u):
    a = blank()
    for x0, x1, name, what, t in ((0, 482, "永代通り", "地下鉄", 0.0), (494, 1080, "八重洲通り", "地下街", 0.45)):
        m = 241 if x0 == 0 else 735
        box(a, x0, 320, x1, 1080, mix(BROWN, BG, 0.55))
        box(a, x0, 320, x1, 350, GREY)
        q = seg(u, t, t + 0.16)
        for k in range(3):
            car(a[:, x0:x1], -200 + (u * 700 + 330 * k) % (x1 - x0 + 400), 322, 0.9, HIGH)
        if x0 == 0:
            metro(a, m, 600 + 4 * math.sin(u * 60), 1.1 + 0.4 * q)
        else:
            box(a, x0 + 24, 450, 962, 760, BG)
            for i in range(3):
                shop(a, 590 + 148 * i, 754, CORAL, 1.35)
            for i in range(3):
                person(a, 560 + (u * 300 + 130 * i) % 360, 758, 0.8, WHITE)
        put(a, m, 130, name, 92, WHITE)
        put(a, m, 890, what, 140, CORAL, 1 if t == 0 else q)
    note(a, SKETCH, 60, 1040)
    return a


def keiyo_platform(j, u):
    d = data("tokyo")
    near = fit(139.7606, 35.6764, 139.7716, 35.6834, (50, 215, 950, 1040))
    wide = fit(139.7598, 35.6758, 139.7742, 35.6862, (40, 190, 960, 1060))
    south = fit(139.7598, 35.6742, 139.7718, 35.6836, (50, 215, 950, 1050))
    if j == 2:
        return under_streets(u)
    if j == 0:
        cam = drift(near, u, 0.06)
        a = tokyo(cam)
        outline(a, cam, d["keiyo"], MINT, 16)
        k, c = xy(cam, KEIYO), xy(cam, [139.7668, 35.6796])
        line(a, [c, k], WHITE, 12, 1, DASH)
        dot(a, *(c + (k - c) * (u * 1.6 % 1)), 22, WHITE)
        pulse(a, k, u, MINT, 88)
        put(a, k[0] - 20, k[1] + 145, "京葉線ホーム", 118, MINT)
        put(a, 60, 560, "ほかの", 92, WHITE, 1, "l")
        put(a, 60, 665, "ホーム", 92, WHITE, 1, "l")
        top(a, "1つだけ遠い", 160)
        return a
    if j in (1, 3):
        cam = drift(wide, u, 0.04)
        a = tokyo(cam, False)
        for i, n in enumerate(ROADS):
            shut = i < 2
            q = seg(u, 0.25 + 0.25 * i, 0.38 + 0.25 * i) if j == 1 else 1
            street(a, cam, n, mix(WHITE, CORAL, q) if shut else MINT if j == 3 else WHITE, 26 if shut or j == 1 else round(26 + 14 * seg(u, 0, 0.15)))
        at = [xy(cam, p) for p in ((139.7677, 35.6844), (139.7702, 35.6799), (139.7686, 35.6766))]
        for i in (0, 1):
            cross(a, *at[i], 58, CORAL, seg(u, 0.25 + 0.25 * i, 0.38 + 0.25 * i) if j == 1 else 1, 22)
        if j == 1:
            put(a, 60, at[0][1] + 20, "永代通り", 92, WHITE, 1, "l")
            put(a, 955, at[1][1] + 105, "八重洲通り", 92, WHITE, 1, "r")
            put(a, 60, at[2][1] + 30, "鍛冶橋通り", 92, WHITE, 1, "l")
            top(a, "空きが無い", 165, CORAL, seg(u, 0.6, 0.75))
            return a
        k = xy(cam, KEIYO)
        q = seg(u, 0.4, 0.62)
        e = [xy(cam, r_) + ((1 - q) * -520, (1 - q) * 110) for r_ in d["keiyo"]]
        for p in e:
            poly(a, p, WHITE)
            cv2.polylines(a, [np.round(p * 16).astype(np.int32)], True, rgb(WHITE), 16, cv2.LINE_AA, 4)
        if q == 1:
            pulse(a, k, u, WHITE, 86)
        top(a, "鍛冶橋通り", 175, MINT)
        put(a, 60, k[1] - 150, "京葉線", 110, WHITE, seg(u, 0.5, 0.65), "l")
        return a
    if j == 4:
        if u < 0.4:
            cam = drift(near, u, 0.1)
            a = tokyo(cam, False)
            outline(a, cam, d["keiyo"], MINT, 16)
            k = xy(cam, KEIYO)
            box_ = k + np.array([(-165, -115), (165, -35), (165, 115), (-165, 35), (-165, -115)])
            line(a, box_, ICE, 12, 1, DASH)
            put(a, 490, k[1] + 175, "ここに計画", 130, ICE)
            top(a, "幻の駅", 185, ICE)
            return a
        t = (u - 0.4) / 0.6
        cam = drift(fit(139.58, 35.40, 140.62, 36.05, (20, 210, 960, 1000)), t, 0.05)
        a = land(cam)
        p = xy(cam, [KEIYO, NARITA])
        line(a, p, ICE, 20, seg(t, 0.0, 0.5), DASH)
        pin(a, p[0], "東京駅", 0, 100, 100, WHITE, 1, 24)
        pin(a, p[1], "成田空港", 0, 110, 100, WHITE, 1, 24)
        plane(a, p[1][0] + 20 + 60 * t, p[1][1] - 120 - 60 * t, 1.1, 20)
        top(a, "成田新幹線", 170, ICE)
        note(a, "線は模式図")
        return a
    if j == 5:
        cam = drift(south, u, 0.03)
        a = tokyo(cam, False)
        outline(a, cam, d["keiyo"], MINT, 16)
        n, k, y = xy(cam, NORTH), xy(cam, KEIYO), xy(cam, [139.7632, 35.6750])
        q = seg(u, 0.08, 0.55)
        line(a, [n, k], CORAL, 22, max(q, 0.02))
        dot(a, *(n + (k - n) * (q if q < 1 else 1)), 26, CORAL)
        dot(a, *n, 24, WHITE)
        pin(a, y, "有楽町駅", 45, 20, 92, WHITE, 1, 22)
        put(a, k[0] - 105, k[1] - 120, "京葉線", 100, MINT, 1, "r")
        number(a, u, 600, "m", 120, 200, CORAL, pre="約")
        if q == 1:
            pulse(a, k, u, CORAL, 60)
        return a
    cam = move(south, fit(139.7585, 35.6738, 139.7765, 35.6872, (0, 0, 1080, 1080)), seg(u, 0, 1))
    a = np.round(tokyo(cam) * (1 - 0.5 * seg(u, 0, 0.3))).astype(np.uint8)
    outline(a, cam, d["keiyo"], MINT, 16)
    k = xy(cam, KEIYO)
    for i in range(3):
        ring(a, *k, 60 + 300 * ((u * 2 + i / 3) % 1), mix(MINT, BG, (u * 2 + i / 3) % 1), 8)
    put(a, 490, 150, "遠い駅", 190, WHITE)
    ask(a, 720, 480, 420, WHITE, 1, u)
    return a


# ---- 博多南駅
relief("shin-plans-hakata", 130.24, 33.44, 130.62, 33.68, high=900)
DEPOT = fit(130.4235, 33.5010, 130.4500, 33.5245, (0, 0, 1080, 1080))  # 下絵の範囲
MINAMI = np.array([130.43690, 33.51796])
HAKATA = np.array([130.42120, 33.58960])


@lru_cache(1)
def minami_line():
    """博多駅から博多南駅まで、1 本につないだ線。"""
    d = shape("ss-hakata")["lines"]["西日本旅客鉄道/博多南線"]
    return np.array(d[0] + d[1][1:] + d[4][1:] + d[3][::-1][1:] + d[2][::-1][1:], float)


def side_train(a, x, y, n=3, lit=0.0, s=1.0, body=WHITE, word=""):
    """横から見た新幹線の車両。右が先頭。lit は明るい窓の割合。x は左の端、y は足もと。"""
    w = 250 * s
    total = n * 5
    for i in range(n):
        x0 = x + i * (w + 8)
        if i == n - 1:
            poly(a, [(x0, y - 130 * s), (x0 + w * 0.72, y - 130 * s), (x0 + w * 1.12, y - 60 * s), (x0 + w * 1.25, y - 24 * s), (x0 + w * 1.2, y), (x0, y)], body)
        else:
            box(a, x0, y - 130 * s, x0 + w, y, body)
        box(a, x0, y - 42 * s, x0 + w * (1.2 if i == n - 1 else 1), y - 28 * s, ICE)
        for m in range(5):
            if i == n - 1 and m == 4:
                continue
            on = (i * 5 + m) < lit * total
            box(a, x0 + (18 + 46 * m) * s, y - 104 * s, x0 + (50 + 46 * m) * s, y - 62 * s, MINT if on else mix(BG, LAND, 0.6))
    if word:
        put(a, x + 1.25 * w, y - 225 * s, word, 110, CORAL)


def bus(a, x, y, s=1.0):
    box(a, x - 110 * s, y - 130 * s, x + 110 * s, y - 20 * s, HIGH)
    for i in range(4):
        box(a, x + (52 * i - 98) * s, y - 112 * s, x + (52 * i - 58) * s, y - 70 * s, BG)
    for k in (-62, 62):
        dot(a, x + k * s, y - 18 * s, 24 * s, WHITE, 6)


def ticket(a, x, y, msg, size, s=1.0):
    """きっぷの形の札。"""
    w, h = 300 * s, 120 * s
    poly(a, [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], WHITE)
    line(a, [(x - w + 24, y - h), (x - w + 24, y + h)], CORAL, 10, 1, (14, 16), False)
    line(a, [(x + w - 24, y - h), (x + w - 24, y + h)], CORAL, 10, 1, (14, 16), False)
    im = r.font(size)
    from PIL import ImageDraw

    t = Image.new("L", (1080, 1080), 0)
    ImageDraw.Draw(t).text((x, y), msg, fill=255, font=im, anchor="mm")
    m = np.asarray(t, float)[..., None] / 255
    a[:] = np.round(a * (1 - m) + np.array(rgb(BG)) * m).astype(np.uint8)


def hakata_minami(j, u):
    if j == 0:
        cam = drift(fit(130.385, 33.505, 130.475, 33.600, (60, 350, 930, 880)), u, 0.05)
        a = ground("shin-plans-hakata", cam)
        p = xy(cam, minami_line())
        line(a, p, ICE, 28)
        run(a, p, (u * 1.3 + 0.1) % 1, WHITE)
        pin(a, p[0], "博多駅", -45, 20, 110, WHITE, 1, 26)
        pin(a, p[-1], "博多南駅", 0, 125, 135, MINT, 1, 30)
        pulse(a, p[-1], u, MINT, 56)
        ticket(a, 490, 150 + 8 * math.sin(u * 12), "330円", 210, 1.15)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 800, 1080, 1080, LAND)
        line(a, [(0, 806), (1080, 806)], GREY, 14, halo=False)
        go = 0.62 * seg(u, 0.35, 1.1) ** 2
        side_train(a, 40 + 1100 * go, 796, 3, 0, 1.12)
        for i in range(5):
            person(a, 290 + 145 * i - 30 * math.sin(u * 9 + i), 985, 0.95, MINT)
        put(a, 490, 130, "回送列車", 200, WHITE)
        put(a, 490, 320, "お客は乗れない", 115, CORAL, seg(u, 0.0, 0.15))
        if u > 0.45:
            put(a, 490, 480, "乗せてほしい！", 120, MINT, seg(u, 0.5, 0.65))
        note(a, SKETCH, 60, 1036)
        return a
    if j == 2:
        cam = drift(fit(130.4285, 33.5045, 130.4470, 33.5215, (130, 120, 1130, 1080)), u, 0.05)
        a, d = streets("hakata-minami", DEPOT, cam), data("hakata-minami")
        for q in d["depot"]:
            poly(a, xy(cam, q), mix(ICE, BG, 0.45))
        for q in d["main"]:
            line(a, xy(cam, q), ICE, 7, halo=False)
        n = len(d["yard"])
        for i, q in enumerate(sorted(d["yard"], key=lambda q: -q[:, 1].max())):
            line(a, xy(cam, q), ICE, 3, seg(u, 0.3 * i / n, 0.3 * i / n + 0.25), halo=False)
        k = xy(cam, MINAMI)
        pulse(a, k, u, MINT, 52)
        pin(a, k, "博多南駅", -75, 0, 108, MINT, 1, 28)
        put(a, 60, 760, "新幹線の", 110, ICE, seg(u, 0.25, 0.4), "l")
        put(a, 60, 890, "車両基地", 140, ICE, seg(u, 0.25, 0.4), "l")
        return a
    if j == 3:
        a = blank()
        for y in (540, 900):
            box(a, 0, y, 1080, y + 16, GREY)
        house(a, 110, 540, 0.9, HIGH, MINT)
        house(a, 110, 900, 0.9, HIGH, MINT)
        for y in (540, 900):
            building(a, 905, y, 100, 210, EDGE)
            building(a, 1000, y, 90, 270, GREY)
        bus(a, 310 + 330 * u, 540, 1.0)
        f = (u * 1.9) % 1
        b = a[:, :].copy()
        side_train(b, -700 + 1900 * f, 896, 2, 0, 0.85)
        a[:] = b
        put(a, 490, 130, "約1時間", 220, CORAL)
        put(a, 60, 312, "バス", 110, WHITE, 1, "l")
        put(a, 60, 672, "回送列車", 92, ICE, 1, "l")
        put(a, 850, 678, "乗れない", 84, CORAL, seg(u, 0.4, 0.55), "r")
        note(a, SKETCH, 60, 1000)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.6)
        box(a, 0, 850, 1080, 1080, LAND)
        line(a, [(0, 856), (1080, 856)], GREY, 14, halo=False)
        side_train(a, 30, 846, 3, q, 1.16)
        for i in range(8):
            g = seg(u, 0.05 + 0.08 * i, 0.2 + 0.08 * i)
            if g > 0:
                person(a, 250 + 96 * i, 1006 + 8 * math.sin(u * 26 + i * 2), 0.9 * g, MINT)
        put(a, 490, 120, "1日約", 130, WHITE)
        put(a, 490, 330, "1万5千人", 215, MINT, 1)
        put(a, 490, 540, "1990年に開業", 110, WHITE, seg(u, 0.0, 0.1))
        note(a, SKETCH, 60, 1046)
        return a
    cam = drift(JAPAN, u, 0.06)
    a = land(cam)
    for k, p in shape("ss-shinkansen")["routes"].items():
        p = xy(cam, p[::6] + p[-1:])
        line(a, p, ICE, 9)
        for b in (0, 0.5):
            dot(a, *cut(p, 0, max(0.002, (u * 1.4 + b) % 1))[-1], 13, WHITE)
    put(a, 60, 150, "素通り", 200, WHITE, 1, "l")
    put(a, 60, 340, "あなたの町は", 84, WHITE, 1, "l")
    ask(a, 760, 830, 300, WHITE, 1, u)
    return a


# ---- 新宿の地下 (模式図。左が坂の上)
DIVE = np.array([(-120, 470), (40, 490), (470, 800), (560, 835), (1200, 850)], float)
BULLET = ICE  # 新幹線の色


def nose(a, x, y, s=1.0, color=WHITE, lamp=CORAL):
    """正面から見た電車。y は足もと。"""
    box(a, x - 46 * s, y - 104 * s, x + 46 * s, y - 8 * s, color)
    box(a, x - 36 * s, y - 92 * s, x + 36 * s, y - 50 * s, BG)
    for k in (-1, 1):
        dot(a, x + 28 * k * s, y - 28 * s, 7 * s, lamp, 0)


def bullet_nose(a, x, y, s=1.0, color=WHITE, stripe=ICE):
    """正面から見た新幹線。y は足もと。"""
    p = [(-46, -10), (-52, -50), (-38, -98), (-16, -116), (16, -116), (38, -98), (52, -50), (46, -10)]
    poly(a, np.array(p, float) * s + [x, y], color)
    poly(a, np.array([(-30, -72), (-20, -100), (20, -100), (30, -72)], float) * s + [x, y], BG)
    box(a, x - 50 * s, y - 42 * s, x + 50 * s, y - 28 * s, stripe)


def under_shinjuku(u, go, w=24):
    """新宿駅を縦に切った図。go は電車の進み 0〜1。"""
    a = blank()
    box(a, 0, 330, 1080, 1080, mix(BROWN, BG, 0.55))
    box(a, 0, 330, 1080, 352, GREY)
    for i in range(5):
        nose(a, 500 + 105 * i, 334 + 2 * math.sin(u * 40 + i), 0.85, HIGH)
    p = cut(DIVE, 0, 1)
    line(a, p, BG, 120, halo=False)
    line(a, p + (0, 46), MINT, w, halo=False)
    for b in (0, 0.13, 0.26):
        f = go - b
        if 0.01 < f < 0.97:
            coach(a, cut(p + (0, 46), 0, f)[-1], cut(p + (0, 46), 0, f + 0.02)[-1], 0.78, WHITE)
    return a


def plan_box(a, q, tracks=0.0, alpha=1.0):
    """計画だけの新幹線の駅。tracks は 6 本の線路の現れた割合。"""
    c = mix(mix(BROWN, BG, 0.55), BULLET, alpha * q)
    x0, y0, x1, y1 = 505, 470, 965, 690
    box(a, x0, y0, x1, y1, mix(mix(BROWN, BG, 0.55), BG, 0.75 * q * alpha))
    line(a, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], c, 12, 1, DASH, False)
    for i in range(3):
        m = x0 + 77 + 153 * i
        g = seg(tracks, i / 3, (i + 1) / 3) * alpha
        if g > 0:
            under = mix(BROWN, BG, 0.89)
            box(a, m - 15, y1 - 34, m + 15, y1 - 8, mix(under, GREY, g))
            for k in (-1, 1):
                bullet_nose(a, m + 44 * k, y1 - 8, 0.52, mix(under, WHITE, g), mix(under, BULLET, g))


def steepness(u):
    a = blank()
    p = np.array([(90, 360), (880, 680)], float)
    poly(a, [p[0], p[1], (p[0][0], p[1][1])], mix(MINT, BG, 0.75))
    poly(a, [p[0], (p[1][0], p[0][1]), p[1]], LAND)
    line(a, p, MINT, 24)
    q = seg(u, 0.05, 0.35)
    line(a, [p[0], (p[1][0], p[0][1])], WHITE, 14, max(q, 0.02), halo=False)
    f = 0.04 + 0.86 * u
    coach(a, cut(p, 0, f)[-1], cut(p, 0, f + 0.02)[-1], 1.1, WHITE)
    put(a, 485, 165, "1000m進むと", 130, WHITE)
    g = seg(u, 0.35, 0.6)
    arrow(a, (925, 372), (925, 690), CORAL, 16, g)
    put(a, 485, 840, "32m下る", 210, CORAL, seg(u, 0.35, 0.5))
    note(a, "坂は実際より急にかいた模式図", 60, 1020)
    return a


def first_choice(u):
    cam = drift(fit(139.20, 35.48, 140.08, 36.28, (20, 180, 960, 1040)), u, 0.04)
    a = land(cam)
    r_ = shape("ss-shinkansen")
    sj, to, om = (xy(cam, p) for p in ([139.7004, 35.6900], [139.7675, 35.6812], r_["stations"]["joetsu"]["大宮"]))
    line(a, xy(cam, r_["routes"]["joetsu"]), BULLET, 20)
    f = u * 2 % 1
    q = seg(u, 0.25, 0.55)
    line(a, [om, sj], BULLET, 18, max(q, 0.02), DASH)
    v = xy(cam, r_["routes"]["joetsu"])
    v = v[(v[:, 1] > -60)][::-1] if v[0][1] > v[-1][1] else v[v[:, 1] > -60]
    run(a, np.vstack([v, [sj]]) if q == 1 else v, f, WHITE)
    pin(a, om, "大宮", 45, 0, 92, WHITE, 1, 20)
    pin(a, to, "東京駅", 45, 20, 100, WHITE, 1, 22)
    pin(a, sj, "新宿", -45, 40, 150, MINT, 1, 30)
    if q > 0.9:
        pulse(a, sj, u, MINT, 58)
    put(a, 420, 330, "上越新幹線", 92, BULLET, 1, "l")
    top(a, "第一候補は新宿", 130, MINT, seg(u, 0.05, 0.2))
    note(a, "点線は模式図", 60, 1020)
    return a


def shinjuku_line_dive(j, u):
    if j == 2:
        return steepness(u)
    if j == 3:
        return first_choice(u)
    if j == 5:  # 坂を下る電車の窓
        a = blank()
        b = blank()
        box(b, 0, 300, 1080, 1080, mix(BROWN, BG, 0.55))
        box(b, 0, 380, 1080, 880, BG)
        for i in range(-1, 9):
            box(b, 150 * i - (u * 900) % 150, 850, 150 * i + 60 - (u * 900) % 150, 872, BROWN)
        box(b, 0, 826, 1080, 850, MINT)
        box(b, 90, 440, 1000, 810, WHITE)
        for i in range(3):
            box(b, 130 + 290 * i, 490, 380 + 290 * i, 700, mix(ICE, BG, 0.7))
            person(b, 255 + 290 * i + 8 * math.sin(u * 30 + i), 700, 1.25, HIGH)
            box(b, 130 + 290 * i, 700, 380 + 290 * i, 706, WHITE)
        for i in range(6):
            dot(b, 180 + 145 * i, 818, 24, GREY)
        t = 12 * seg(u, 0.05, 0.5)
        m = cv2.getRotationMatrix2D((540, 640), -t, 0.92 - 0.12 * u)
        a = cv2.warpAffine(b, m, (1080, 1080), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        top(a, "坂はどこ？", 185, MINT)
        note(a)
        return a
    a = under_shinjuku(u, (0.16 + 0.80 * u) if j == 0 else (0.35 + 0.35 * u) if j == 1 else 0.5 + 0.45 * u)
    if j == 0:
        put(a, 490, 120, "新宿駅", 190, WHITE)
        arrow(a, (60, 690), (330, 880), CORAL, 20, 0.55 + 0.45 * abs(math.sin(u * 9)))
        put(a, 660, 965, "急な下り坂", 110, CORAL)
        ask(a, 720, 610, 260, WHITE, 1, u)
    elif j == 1:
        plan_box(a, seg(u, 0.02, 0.2))
        put(a, 735, 580, "新幹線", 125, BULLET, seg(u, 0.1, 0.25))
        top(a, "よけて下へ", 175, WHITE, seg(u, 0.1, 0.25))
        put(a, 660, 965, "都営新宿線", 100, MINT)
    else:
        gone = seg(u, 0.62, 0.85)
        plan_box(a, 1, seg(u, 0.05, 0.4), 1 - gone)
        if u < 0.6:
            top(a, "線路6本", 200, BULLET)
        else:
            top(a, "費用で消えた", 150, CORAL, seg(u, 0.6, 0.72))
        put(a, 660, 965, "坂だけ残る", 110, MINT, seg(u, 0.75, 0.9))
    note(a, SKETCH, 60, 1030)
    return a


# ---- 武雄温泉駅
relief("shin-plans-takeo-wide", 129.0, 32.3, 131.4, 34.2, high=1500)


def express_nose(a, x, y, s=1.0):
    """正面から見た在来線の特急。y は足もと。"""
    poly(a, np.array([(-50, -8), (-52, -128), (-34, -150), (34, -150), (52, -128), (50, -8)], float) * s + [x, y], MINT)
    box(a, x - 40 * s, y - 128 * s, x + 40 * s, y - 72 * s, BG)
    for k in (-1, 1):
        dot(a, x + 32 * k * s, y - 38 * s, 9 * s, WHITE, 0)


def rails_front(a, x, y, half, color):
    """正面から見た線路。half は左右の線路の間の半分。"""
    box(a, x - half - 45, y + 20, x + half + 45, y + 44, BROWN)
    for k in (-1, 1):
        box(a, x + k * half - 9, y, x + k * half + 9, y + 20, color)


def same_platform(u):
    a = blank()
    rails_front(a, 190, 850, 72, MINT)
    rails_front(a, 810, 850, 98, ICE)
    poly(a, [(330, 740), (650, 740), (650, 920), (330, 920)], GREY)
    box(a, 0, 894, 1080, 1080, LAND)
    box(a, 330, 740, 650, 760, WHITE)
    express_nose(a, 190, 850 + 2 * math.sin(u * 50), 2.35)
    bullet_nose(a, 810, 850 + 2 * math.sin(u * 50 + 1), 2.75)
    for i in range(3):
        person(a, 400 + 90 * i + 24 * math.sin(u * 12 + 2 * i), 738, 0.85, HIGH)
    put(a, 190, 420, "特急", 130, MINT)
    put(a, 790, 420, "新幹線", 120, ICE)
    top(a, "武雄温泉駅", 165)
    ask(a, 490, 330, 190, WHITE, 1, u)
    put(a, 560, 990, "同じホーム", 120, WHITE)
    note(a, SKETCH, 60, 1040)
    return a


def straight_through(u):
    d = data("takeo")
    cam = drift(fit(129.72, 32.66, 130.62, 33.66, (150, 260, 1010, 1010)), u, 0.04)
    a = ground("shin-plans-takeo-wide", cam)
    w = [xy(cam, d[k]) for k in ("north", "old", "new")]
    for p, c in zip(w, (ICE, MINT, ICE)):
        line(a, p, c, 20)
    p = np.vstack(w)
    f = 0.02 + 0.93 * seg(u, 0.03, 0.95)
    coach(a, cut(p, 0, f)[-1], cut(p, 0, f + 0.015)[-1], 1.05, WHITE)
    pin(a, w[0][0], "博多", -45, 0, 110, WHITE, 1, 26)
    pin(a, w[2][-1], "長崎", 45, 20, 110, WHITE, 1, 26)
    pin(a, w[2][0], "武雄温泉", -45, -20, 92, WHITE, 1, 22)
    top(a, "乗り換えなし", 150, WHITE)
    return a


def gauge(y, u):
    """上から見た線路の、左右の間の半分。奥 (上) から広い線路が近づく。"""
    return 105 + 95 * seg(620 + 1050 * (u - 0.3) - y, 0, 420)


def change_width(u):
    a = blank()
    x, move_ = 490, 1050 * u
    for i in range(-1, 16):
        y = (i * 90 + move_) % 1260 - 90
        h = gauge(y, u) + 75
        box(a, x - h, y - 16, x + h, y + 16, BROWN)
    ys = np.linspace(-40, 1120, 90)
    for k in (-1, 1):
        line(a, np.stack([[x + k * gauge(y, u) for y in ys], ys], 1), GREY, 18, halo=False)
    h = gauge(620, u)
    box(a, x - h - 10, 606, x + h + 10, 634, WHITE)
    for k in (-1, 1):
        box(a, x + k * h - 24, 520, x + k * h + 24, 720, MINT)
        for m in range(4):
            y = 520 + (m * 50 + move_) % 200
            box(a, x + k * h - 24, y, x + k * h + 24, min(y + 12, 720), mix(MINT, BG, 0.5))
    q = seg(h, 150, 190)
    top(a, "車輪が動く", 165)
    if q < 1:
        put(a, 490, 870, "せまい線路", 120, MINT, 1 - q)
    put(a, 490, 870, "広い線路", 150, ICE, q)
    if h > 110:
        for k in (-1, 1):
            arrow(a, (x + k * (h + 50), 620), (x + k * (h + 200), 620), CORAL, 16)
    note(a, "上から見た模式図", 60, 1030)
    return a


def worn_axle(u):
    a = blank()
    q = seg(u, 0.1, 0.55)
    y = 560 + 3 * math.sin(u * 90) * (u < 0.65)
    top_, low = y - 48, y + 48
    x = np.linspace(90, 890, 200)
    dip = 26 * q * (np.exp(-(((x - 300) / 46) ** 4)) + np.exp(-(((x - 680) / 46) ** 4)))
    poly(a, np.vstack([np.stack([x, top_ + dip], 1), np.stack([x, low - dip], 1)[::-1]]), GREY)
    for k, c in ((-1, 300), (1, 680)):
        s_ = 46 * math.sin(u * 30) * (u < 0.65)
        box(a, c - 34 + s_, y - 230, c + 34 + s_, y - 50, WHITE)
        box(a, c - 34 + s_, y + 50, c + 34 + s_, y + 230, WHITE)
        for m in range(7):
            t = (u * 7 + m / 7) % 1
            if u < 0.65:
                g = m * 0.9 + k
                dot(a, c + 110 * t * math.cos(g), y + 110 * t * math.sin(g), 9 * (1 - t) + 1, CORAL, 0)
        ring(a, c, y, 92 + 5 * math.sin(u * 22), CORAL, 10)
    top(a, "すり減った", 180, CORAL, seg(u, -0.05, 0.1))
    put(a, 490, 865, "車軸", 120, WHITE, 1 - seg(u, 0.55, 0.62))
    put(a, 490, 880, "間に合わない", 150, CORAL, seg(u, 0.62, 0.75))
    note(a, SKETCH, 60, 1030)
    return a


def from_above(u, k=1.0, cx=490, cy=640, walk=True):
    """ホームを上から見た図。k は倍率。"""
    a = blank()
    at = lambda x, y: (cx + (x - 490) * k, cy + (y - 640) * k)  # noqa: E731

    def bar(x0, y0, x1, y1, c):
        box(a, *at(x0, y0), *at(x1, y1), c)

    for y, h, c in ((400, 46, MINT), (880, 60, ICE)):
        for i in range(-12, 32):
            bar(i * 60, y - h - 24, i * 60 + 22, y + h + 24, mix(BROWN, BG, 0.4))
        for d in (-h, h):
            bar(-700, y + d - 7, 1800, y + d + 7, GREY)
    bar(-700, 510, 1800, 770, LAND)
    bar(-700, 510, 1800, 522, WHITE)
    bar(-700, 758, 1800, 770, WHITE)
    for y, h, c in ((400, 88, MINT), (880, 100, ICE)):
        for i in range(-1, 3):
            bar(-20 + 400 * i, y - h, 365 + 400 * i, y + h, c)
            for m in range(2):
                bar(60 + 400 * i + 190 * m, y + (h - 22 if y < 600 else -h), 110 + 400 * i + 190 * m, y + (h if y < 600 else 22 - h), BG)
    if walk:
        for i in range(9):
            t = (u * 1.15 + 0.13 * i) % 1
            x = 85 + 95 * i
            dot(a, *at(x, 480 + 320 * seg(t, 0, 0.85)), 22 * k, WHITE)
    return a


def takeo_onsen(j, u):
    if j == 0:
        return same_platform(u)
    if j == 1:
        return straight_through(u)
    if j == 2:
        return change_width(u)
    if j == 3:
        return worn_axle(u)
    if j == 4:
        a = from_above(u)
        put(a, 490, 120, "約3分", 230, WHITE)
        put(a, 490, 400, "特急", 130, WHITE)
        put(a, 490, 880, "新幹線", 130, WHITE)
        note(a, "上から見た模式図", 60, 1030)
        return a
    a = from_above(u, 1 - 0.3 * u, 490, 625)
    top(a, "あなたの駅は？", 130)
    note(a, "上から見た模式図", 60, 1030)
    return a


# ---- リニアの駅 (線は国土数値情報に無いので、駅のおよその位置と模式図だけ)
MID = {"神奈川": (139.346, 35.593), "山梨": (138.56, 35.60), "長野": (137.86, 35.53), "岐阜": (137.40, 35.47)}
ENDS2 = {"品川": (139.739, 35.629), "名古屋": (136.882, 35.171)}
SOIL = mix(BROWN, BG, 0.55)


def maglev(a, x, y, s=1.0, color=WHITE, way=-1):
    """横から見たリニア。way が -1 なら左へ進む。y は足もと。"""
    p = [(-210, -4), (-150, -40), (-70, -74), (210, -74), (210, 0), (-205, 0)]
    poly(a, np.array([(-way * q[0], q[1]) for q in p], float) * s + [x, y], color)
    for i in range(5):
        x0 = -way * (-40 + 48 * i)
        box(a, x + min(x0, x0 - way * 26) * s, y - 56 * s, x + max(x0, x0 - way * 26) * s, y - 34 * s, BG)
    box(a, x - 205 * s, y - 18 * s, x + 205 * s, y - 10 * s, ICE)


def four_stations(u):
    cam = drift(fit(136.6, 34.75, 139.95, 36.25, (20, 210, 960, 620)), u, 0.03)
    a = land(cam, {"神奈川県": mix(CORAL, BG, 0.5)})
    box(a, 0, 690, 1080, 1080, SOIL)
    box(a, 0, 690, 1080, 706, GREY)
    q = 0.4 + 0.6 * seg(u, 0.05, 0.4)
    for n, p in MID.items():
        x, y = xy(cam, p)
        deep = n == "神奈川"
        line(a, [(x, y), (x, 690 + (160 * q if deep else -50))], CORAL if deep else MINT, 8, 1, (14, 12), False)
        dot(a, x, y, 20, CORAL if deep else MINT)
        if deep:
            b = 690 + 185 * q
            box(a, x - 92, b - 42, x + 92, b + 42, CORAL)
            box(a, x - 72, b - 24, x + 72, b + 24, BG)
            maglev(a, x, b + 22, 0.3, WHITE)
        else:
            box(a, x - 46, 640, x + 46, 690, MINT)
            box(a, x - 32, 654, x + 32, 676, BG)
    for p in ENDS2.values():
        dot(a, *xy(cam, p), 13, WHITE)
    top(a, "1つだけ地下", 160, CORAL)
    put(a, 930, 992, "神奈川県", 110, CORAL, 1, "r")
    put(a, 60, 785, "3つは地上", 100, MINT, 1, "l")
    note(a, "およその位置と模式図", 60, 878)
    return a


def deep_city(u):
    a = blank()
    box(a, 0, 340, 1080, 1080, SOIL)
    box(a, 0, 340, 1080, 360, GREY)
    rng = np.random.default_rng(3)
    for i in range(10):
        h = 150 + 150 * rng.random()
        building(a, 60 + 108 * i, 342, 88, h, EDGE if i % 2 else GREY)
    box(a, 0, 800, 1080, 940, BG)
    line(a, [(0, 800), (1080, 800)], GREY, 10, halo=False)
    line(a, [(0, 940), (1080, 940)], GREY, 10, halo=False)
    x = 1400 - 1800 * ((u * 1.3 + 0.25) % 1)
    maglev(a, x, 930, 1.35)
    q = seg(u, 0.05, 0.4)
    arrow(a, (880, 385), (880, 785), CORAL, 20, q)
    put(a, 430, 590, "なるべく深く", 130, CORAL)
    note(a, SKETCH, 60, 1020)
    return a


def kawasaki(u):
    cam = drift(fit(139.27, 35.42, 139.83, 35.74, (20, 250, 960, 920)), u, 0.04)
    a = land(cam)
    city(a, cam, "神奈川県", "川崎市", mix(ICE, BG, 0.45), 1)
    p, e = xy(cam, ENDS2["品川"]), xy(cam, MID["神奈川"])
    m = np.zeros((1080, 1080), np.uint8)
    for g in town("神奈川県", "川崎市"):
        cv2.fillPoly(m, [np.round(xy(cam, g)).astype(np.int32)], 255)
    t = np.linspace(0, 1, 300)[:, None]
    way = p + (e - p) * t
    line(a, way, GREY, 12, 1, DASH)
    inside = [k for k, (x, y) in enumerate(way) if 0 <= y < 1080 and 0 <= x < 1080 and m[int(y), int(x)]]
    line(a, way[inside[0] : inside[-1] + 1], CORAL, 34, max(0.03, seg(u, 0.1, 0.5)))
    run(a, way, u, WHITE)
    pin(a, p, "品川", 0, -85, 100, WHITE, 1, 22)
    pin(a, e, "橋本", 0, 90, 100, WHITE, 1, 22)
    put(a, 610, 800, "川崎市", 120, ICE)
    number(a, u, 16, "km", 130, 210, CORAL, pre="約", start=-0.3)
    note(a, "線は模式図、実際の道すじではない", 60, 1020)
    return a


HASHI = fit(139.3325, 35.5845, 139.3575, 35.6045, (0, 0, 1080, 1080))  # 下絵の範囲


def under_school(u):
    if u < 0.5:
        cam = drift(fit(139.3385, 35.5885, 139.3515, 35.5990, (0, 60, 1080, 1060)), u, 0.1)
        a, d = streets("hashimoto", HASHI, cam), data("hashimoto")
        for k, v in shape("ss-kanagawa")["lines"].items():
            if k.split("/")[1] in ("横浜線", "相模線", "相模原線"):
                for q in v:
                    line(a, xy(cam, q), WHITE, 8, halo=False)
        for q in d["site"]:
            if q[:, 0].max() < 139.3485:
                poly(a, xy(cam, q), CORAL, 0.35 + 0.65 * seg(u, 0.08, 0.2))
        pin(a, xy(cam, [139.3451, 35.5949]), "橋本駅", 40, -75, 120, WHITE, 1, 28)
        top(a, "駅のとなり", 170)
        put(a, 490, 930, "高校の跡地", 150, CORAL, seg(u, 0.06, 0.18))
        return a
    t = (u - 0.5) / 0.5
    a = blank()
    box(a, 0, 330, 1080, 1080, SOIL)
    box(a, 0, 330, 1080, 350, GREY)
    building(a, 110, 332, 130, 190, GREY)
    building(a, 250, 332, 110, 130, EDGE)
    box(a, 250, 690, 1000, 880, CORAL)
    box(a, 274, 714, 976, 856, BG)
    maglev(a, 1000 - 360 * seg(t, 0, 0.9), 850, 0.95) if t > 0.15 else None
    a[:, 1000:] = np.where((np.arange(1080) >= 690)[:, None, None] & (np.arange(1080) < 880)[:, None, None], np.array(rgb(SOIL), np.uint8), a[:, 1000:])
    q = seg(t, 0.0, 0.4)
    arrow(a, (160, 372), (160, 868), WHITE, 18, max(q, 0.15))
    put(a, 600, 520, "約30m", 230, CORAL, seg(t, 0.0, 0.2))
    put(a, 650, 160, "地下の駅", 150, WHITE)
    note(a, SKETCH, 60, 1020)
    return a


def over_river(u):
    """右が橋本、左が西。駅から出て、川を橋で渡る。"""
    a = blank()
    g = np.array([(1080, 330), (720, 330), (610, 420), (530, 800), (190, 800), (120, 440), (0, 380)], float)
    poly(a, np.vstack([g, [(0, 1080), (1080, 1080)]]), SOIL)
    waves(a, 812, u, WATER, 8, 1080)
    poly(a, [(530, 800), (545, 1080), (1080, 1080), (1080, 800)], SOIL)
    poly(a, [(190, 800), (175, 1080), (0, 1080), (0, 800)], SOIL)
    line(a, g[:4], GREEN, 18, halo=False)
    line(a, g[4:], GREEN, 18, halo=False)
    way = np.array([(1120, 660), (760, 655), (590, 610), (100, 600), (-120, 600)], float)
    line(a, way[:3], BG, 110, halo=False)
    line(a, way[3:], BG, 110, halo=False)
    box(a, 790, 560, 1080, 690, CORAL)
    box(a, 806, 576, 1080, 674, BG)
    box(a, 790, 692, 1080, 708, CORAL)
    for x in (270, 430):
        box(a, x - 16, 640, x + 16, 900, GREY)
    line(a, way + (0, 24), WHITE, 18, halo=False)
    f = 0.06 + 0.86 * u
    e, h = cut(way + (0, 14), 0, f)[-1], cut(way + (0, 14), 0, min(f + 0.02, 1))[-1]
    maglev(a, e[0], (e[1] + h[1]) / 2, 0.55, WHITE)
    top(a, "橋で渡る", 190, MINT, seg(u, 0.0, 0.12))
    put(a, 360, 985, "相模川", 120, ICE)
    put(a, 950, 470, "駅", 120, CORAL, 1, "r")
    note(a, SKETCH, 690, 1020)
    return a


def up_or_down(u):
    a = blank()
    on = int(u * 6) % 2
    for i, (m, name, c) in enumerate(((250, "地上", MINT), (735, "地下", CORAL))):
        lit = c if on == i else mix(c, BG, 0.45)
        x0, x1 = (0, 484) if i == 0 else (496, 1080)
        box(a, x0, 640, x1, 1080, SOIL)
        box(a, x0, 640, x1, 656, GREY)
        y = 420 if i == 0 else 790
        box(a, m - 200, y, m + 200, y + 130, lit)
        box(a, m - 180, y + 18, m + 180, y + 112, BG)
        maglev(a, m + 10 * math.sin(u * 14), y + 108, 0.78, WHITE)
        if i == 0:
            for k in (-130, 0, 130):
                box(a, m + k - 16, y + 130, m + k + 16, 642, GREY)
        put(a, m, 318 if i == 0 else 480, name, 150, lit)
    house(a, 560, 642, 0.7, HIGH, GREY)
    house(a, 910, 642, 0.7, HIGH, GREY)
    top(a, "どちら？", 175)
    note(a, SKETCH, 60, 1020)
    return a


def linear_kanagawa(j, u):
    return (four_stations, deep_city, kawasaki, under_school, over_river, up_or_down)[j](u)
