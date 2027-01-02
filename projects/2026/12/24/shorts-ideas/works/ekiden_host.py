"""駅伝のショート: 開催地とコースの回。台本と根拠は projects/_ideas/ekiden/{new-year,nationwide}/。"""

from kit import *
from ekiden import runner
from line_shapes import top

relief("ekiden-gunma", 138.70, 36.15, 139.50, 36.65, high=1500)
relief("ekiden-hiro", 132.15, 34.18, 132.60, 34.48, high=700)

WORKS = {
    "why-gunma": dict(
        title="元日の実業団の駅伝は、なぜ群馬県を走る？",
        sub="群馬県 ｜ 全日本実業団対抗駅伝",
        head="元日に群馬を走る訳",
        lines=[
            ("元日の実業団の駅伝は、なぜ群馬県を走る？", "元日の駅伝は|なぜ群馬県？", C_PREF),
            ("群馬県が、走る道と警備を主催者に売りこんだからです。", "群馬県が|売りこんだ", "群馬県の広報（2023年12月） ／ 模式図"),
            ("伊勢で30回続いた大会に、テレビ中継の案が出たのです。", "伊勢で30回|テレビ中継の案", "群馬県の広報（2023年12月） ／ 模式図"),
            ("県は、中継されれば群馬の魅力が上がると考えました。", "中継で群馬の|魅力アップ", f"群馬県の広報（2023年12月） ／ {C_GSI}"),
            ("滋賀で1回開き、1988年に群馬へ。元日の大会になりました。", "滋賀で1回|88年に群馬へ", "日本実業団陸上競技連合 ／ 県の形：国勢調査"),
            ("あなたの県なら、駅伝にどの道を走ってほしいですか？", "あなたの県なら|どの道？", C_PREF),
        ],
        basis=[
            "見た人への問い",
            "gunma-kouhou.md「コースの確保や警備、中継地などを主催者へ積極的に提案。その協力体制が評価され、実業団駅伝大会の開催が実現しました。」",
            "gunma-kouhou.md「昭和60年の第30回大会まで三重県伊勢市で開催されていました。マラソンや箱根駅伝のテレビ放送による影響力から、実業団駅伝もテレビ中継を行う案が浮上。」",
            "gunma-kouhou.md「一方県はテレビ中継が群馬の魅力アップにつながると考え」",
            "jita-list.md「31 1986.12.21 （昭和61） 彦根市」 ／ jita-list.md「32 1988.1.1 （昭和63） 前橋市」 ／ tsulunos-dec.txt「催されていた大会が元日開催になり」",
            "見た人への問い",
        ],
        note="理由は群馬県の広報 (2023年12月) の説明で、県の側から見た話。主催者の側の記録は見つかっていない。赤城山の電波、政治家の誘致、冬の天気は、確かな資料が無いので言わない。「売りこんだ」は「積極的に提案」の言い換え。滋賀で1回だけだった理由と、伊勢を離れた理由は言わない。2027年1月1日の大会では、強風で物が飛び、県庁の付近でけが人が出た (上毛新聞)。当日の様子、強風、けがには触れず、県庁前の会場の画も使わない。公開の時期と言い方は、公開の前に決める。",
        description=f"""元日の全日本実業団対抗駅伝 (ニューイヤー駅伝) が、群馬県で開かれるようになった理由です。群馬県の広報の説明をもとにしました。大会は1957年から三重県の伊勢で30回、1986年に滋賀県の彦根で1回開かれ、1988年から群馬県で開かれています。回数は日本実業団陸上競技連合の一覧によります。地図の線は、大まかな位置を示すものです。

出典・素材
群馬県 tsulunos PLUS 2023年12月号
https://www.pref.gunma.jp/site/gunmakouhou/618157.html
同 PDF版
https://www.pref.gunma.jp/uploaded/attachment/610144.pdf
日本実業団陸上競技連合 優勝チーム一覧
home.m07.itscom.net/jita/man_ekiden/ny_team_list.html
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "avoid-crossing": dict(
        title="群馬の100キロ駅伝は、なぜ踏切をよけて遠回りした？",
        sub="群馬県伊勢崎市 ｜ 東武伊勢崎線",
        head="踏切をよけた駅伝",
        lines=[
            ("群馬の100キロ駅伝は、なぜ踏切をよけて遠回りした？", "駅伝はなぜ|踏切をよけた？", "模式図"),
            ("安全のため、線路をまたぐ高い道へ移ったのです。", "線路をまたぐ|高い道へ", "日本実業団陸上競技連合の発表（2023年） ／ 模式図"),
            ("2022年の大会には、踏切で止められたら、その時間を引く決まりがありました。", "踏切で止まれば|その時間を引く", "第66回大会のプログラム ／ 模式図"),
            ("2024年、よけた道は約500メートル長くなります。", "遠回りで|約500m増", "日本実業団陸上競技連合の発表（2023年） ／ 模式図"),
            ("そこで主催者は別の区間を縮め、100キロを守りました。", "別の区間を短く|100kmのまま", "日本実業団陸上競技連合（2023年、2027年の要項） ／ 模式図"),
            ("あなたの町の大会は、踏切を通りますか？", "あなたの町の|大会は？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "press2023.txt「上の理由により、同踏切道を通らないコースへの変更の要請がありました。」 ／ press2023.txt「踏切道を回避し、近隣の高架道を通るコースに変更いたします。」",
            "program66.txt「走者が踏切遮断により停止した場合「ロスタイム」を該当した区間の所要時間より差し引く。」",
            "press2023.txt「切道通過時との距離と比較し約 500m 増加することとなります。」 ／ press2023.txt「2024 年１月１日に開催予定の」",
            "press2023.txt「のコースを変更（短縮）することで吸収し、コース全体としては従来通り 100km」 ／ youkou71.txt「７区間･････････１００．０Ｋｍ」",
            "見た人への問い",
        ],
        note="「要請」は「大会関係者より」とだけあり、鉄道会社からとは書かれていない。電車で選手が止まった出来事があったかは確かめていないので言わない。よけたのはこの踏切だけの話で、「コースに踏切は1つも無い」とは言わない。500メートルと、6区を縮めた事は2023年8月の発表の予定の値。2027年は6区と7区の長さがまた変わった (合計は100キロのまま)。2027年の県のコース図でも、境木島から東へ回る道で、変更の後の道すじと合う。2027年1月1日の大会では、強風で物が飛び、県庁の付近でけが人が出た (上毛新聞)。当日の様子、強風、けがには触れず、県庁前の会場の画も使わない。公開の時期と言い方は、公開の前に決める。",
        description=f"""元日に群馬県を走る全日本実業団対抗駅伝は、2024年の大会で、伊勢崎市の東武伊勢崎線の踏切を通らないコースに変わりました。2023年8月の主催者の発表をもとにしました。500メートルは、発表の時のおよその値です。踏切で止まった時の決まりは、2022年の大会のプログラムによります。2027年の大会も、全長は100キロです。

出典・素材
日本実業団陸上競技連合 2023年8月7日の発表
http://www.jita-trackfield.jp/jita/wp-content/uploads/2023/08/20230807_JITA_PressRelease_NY-EKIDEN.pdf
第66回大会 (2022年) プログラム
http://jita-trackfield.jp/jita/wp-content/uploads/2021/11/2022_JITA_NewYearEKIDEN_program_all.pdf
第71回大会 (2027年) 要項
http://jita-trackfield.jp/jita/wp-content/uploads/2026/11/%E2%96%A0%E7%AC%AC71%E5%9B%9E%E3%83%8B%E3%83%A5%E3%83%BC%E3%82%A4%E3%83%A4%E3%83%BC%E9%A7%85%E4%BC%9D%E5%A4%A7%E4%BC%9A%E8%A6%81%E9%A0%85.pdf""",
    ),
    "why-kyoto": dict(
        title="駅伝の全国大会は、なぜ京都に集まる？",
        sub="京都市 ｜ 駅伝の全国大会",
        head="なぜ京都に集まる",
        lines=[
            ("駅伝の全国大会は、なぜ京都に集まる？", "駅伝の全国大会|なぜ京都？", C_PREF),
            ("きっかけは、大阪で車が増えたことです。", "きっかけは|大阪の車", "毎日新聞 ／ 模式図"),
            ("1950年に大阪で始まった高校の大会は、代わりの町を探しました。", "1950年|大阪で始まった", "毎日新聞 ／ 県の形：国勢調査の境界データ"),
            ("決め手の1つは宿です。京都は修学旅行で人気でした。", "決め手の1つは|修学旅行の宿", "毎日新聞 ／ 模式図"),
            ("1966年に高校駅伝、1983年に女子の都道府県対抗も京都へ来ました。", "1966年 高校|1983年 女子", "毎日新聞 ／ 県の形：国勢調査の境界データ"),
            ("あなたの町なら、何が決め手になりますか？", "あなたの町の|決め手は？", "模式図"),
        ],
        basis=[
            "見た人への問い",
            "mainichi_kyoto_why.md「戦後復興に伴う交通量の増加で継続が難しくなりました」",
            "mainichi_kyoto_why.md「当時は大阪・堂島にあった毎日新聞大阪本社と堺市の石津川を往復する6区間32キロで実施しました」 ／ mainichi_kyoto_why.md「大阪周辺で代替地を探した結果」",
            "mainichi_kyoto_why.md「交通の便が良く、修学旅行の人気目的地で宿舎確保がしやすいなどの理由で京都に白羽の矢が立ちました」",
            "mainichi_miyako.md「全国高校駅伝は1966年に大阪から京都に舞台が移りました」 ／ mainichi_miyako.md「83年から全国都道府県対抗女子駅伝」 ／ womens_outline.md「2027年1月17日（日）午後0時30分スタート」",
            "見た人への問い",
        ],
        note="1月17日 (日) の女子の大会の前に出すと合う。京都が選ばれた理由は毎日新聞 (高校駅伝の主催者) の解説が根拠で、当時の議事録は見ていない。理由は宿だけではない (交通の便、競技場の環境も挙がる) ので『理由の1つ』と言う。女子の都道府県対抗は高校駅伝が『起爆剤』になったと同じ新聞が書くが、京都を選んだ直接の理由は確かめていない。『駅伝発祥の地だから』とは言わない。",
        description=f"""高校駅伝や都道府県対抗の女子駅伝など、駅伝の全国大会が京都で開かれてきたきっかけを、地図でたどります。

高校の全国大会は1950年に大阪で始まり、第17回の1966年から京都で開かれています。毎日新聞の解説は、交通量の増加で大阪での継続が難しくなったこと、京都は交通の便が良く、修学旅行の人気目的地で宿舎を確保しやすかったこと、競技場の環境が良かったことを理由に挙げています。動画では、そのうち車と宿を取り上げました。2027年の女子の都道府県対抗は1月17日の予定です。

出典・素材
毎日新聞「元々の距離は6区間32km」 https://mainichi.jp/articles/20201214/org/00m/050/020000c
毎日新聞「『駅伝は都大路』なぜ定着？」 https://mainichi.jp/articles/20201214/org/00m/050/016000c
全国女子駅伝 大会要項 https://womens-ekiden.jp/outline
{S_PREF}""",
    ),
    "two-heritages": dict(
        title="世界遺産を2つ結ぶ駅伝、始まった時の世界遺産はいくつ？",
        sub="広島県 ｜ 全国男子駅伝",
        head="世界遺産を結ぶ駅伝",
        lines=[
            ("世界遺産を2つ結ぶ駅伝。始まった時、世界遺産はいくつ？", "世界遺産を2つ|結ぶ駅伝", C_GSI),
            ("答えはゼロ。原爆ドームも厳島神社も、まだでした。", "答えは|ゼロ", f"民放online ／ 広島県観光連盟 ／ {C_GSI}"),
            ("第1回は1996年1月。登録は、同じ年の12月です。", "駅伝は1月|登録は12月", "民放online ／ 広島県観光連盟 ／ 模式図"),
            ("2つを結ぶコースになったのは、2000年からです。", "結んだのは|2000年から", f"大会の公式サイト ／ {C_GSI}"),
            ("ただ、選手は宮島へ渡らず、対岸で折り返します。", "宮島へは|渡らない", f"大会の公式サイト ／ {C_GSI}"),
            ("あなたの町なら、どことどこを結びますか？", "あなたの町は|どこを結ぶ？", C_GSI),
        ],
        basis=[
            "見た人への問い",
            "minpo.md「1996年1月の第1回大会」 ／ dive30.md「1996年12月、メキシコで開催された世界遺産委員会において、原爆ドームの世界遺産登録が決定しました」 ／ dive30.md「そして1996年12月、世界遺産として嚴島神社」",
            "minpo.md「1996年1月の第1回大会」 ／ dive30.md「1996年12月、メキシコで開催された世界遺産委員会」",
            "hiro_info.md「第5回大会（2000年）から、平和記念公園前を発着点にユネスコの世界文化遺産である原爆ドームと廿日市市宮島の厳島神社を結ぶ、現在の7区間48.0kmのコースになりました」",
            "hiro_course.md「平和記念公園前（広島市）から宮島の対岸（廿日市市）を 折り返し」",
            "見た人への問い",
        ],
        note="1月24日 (日) の大会の前に出すと合う。2つの世界遺産を結ぶコースは2000年の第5回からで、第1回 (47.0km) は別のコース。『世界遺産だから広島で始まった』とも『世界遺産になったからコースを変えた』とも言わない (理由の資料は無い)。原爆ドームは明るい効果音や軽い言い方で扱わない。『島へ渡らない』は公式のコース紹介の『宮島の対岸を折り返し』から。",
        description=f"""毎年1月に広島で開かれる全国男子駅伝のコースと、2つの世界遺産の年を、地図で並べます。

第1回大会は1996年1月。原爆ドームと厳島神社が世界遺産に登録されたのは、同じ1996年の12月です。平和記念公園前を発着し、2つの世界遺産を結ぶ今のコースは、2000年の第5回大会からです。選手は宮島へは渡らず、対岸の廿日市市で折り返します。2027年の大会は1月24日の予定です。

出典・素材
大会公式「大会について」 http://data.hiroshima-ekiden.com/information
大会公式「コース紹介」 http://data.hiroshima-ekiden.com/course
民放online (第1回の月) https://minpo.online/article/-30.html
世界遺産登録30周年特設サイト https://dive-hiroshima.com/special/world-heritage-30th/
土地の高さ　{S_GSI}""",
    ),
    "kagoshima-lap": dict(
        title="鹿児島県の中だけを走る駅伝は、全部で何キロ？",
        sub="鹿児島県 ｜ 県下一周駅伝",
        head="県内だけで超長い",
        lines=[
            ("鹿児島県の中だけを走る駅伝は、全部で何キロ？", "鹿児島県だけで|どれだけ走る？", C_PREF),
            ("567.5キロ。東京から新大阪の新幹線より長いです。", "567.5km|新幹線より長い", "南日本新聞 ／ コトバンク ／ 模式図"),
            ("2026年は、県の本土を5日かけて回りました。", "本土をぐるり|5日間", "南日本新聞 ／ 県の形：国勢調査の境界データ"),
            ("始まりは1954年。奄美の島々が日本に戻った記念などでした。", "1954年|奄美の復帰記念", "南日本新聞 ／ 県の形：国勢調査の境界データ"),
            ("コースは島を通りませんが、奄美の島々のチームも参加します。", "島のチームも|本土を走る", "南日本新聞 ／ 県の形：国勢調査の境界データ"),
            ("あなたの県を1周したら、何キロになりますか？", "あなたの県は|1周何キロ？", C_PREF),
        ],
        basis=[
            "見た人への問い",
            "373_start.md「５２区間５６７．５キロをたすきをつなぐ」 ／ kotobank_shin.md「東京～新大阪間552.6km（実距離515.4km）の新幹線鉄道」",
            "373_start.md「5日かけて県本土をぐるり52区間567.5キロ」",
            "373_start.md「県下一周駅伝は奄美群島の日本復帰などを記念し、１９５４（昭和２９）年に県内１０地区の参加で始まった」",
            "373_oshima.md「与論や沖永良部、喜界島から集まった計１０人」 ／ 373_start.md「県本土をぐるり」",
            "見た人への問い",
        ],
        note="次の大会は2027年2月20日から24日。2027年の距離は観光連盟の頁の検索結果に567.7kmとあったが、頁を保存できず未確認。公開の前に確かめる。2026年は1区間を取りやめた距離 (理由は大雨の被害なので動画では触れない)。『現存する世界最長』は主催の南日本新聞社などの自社調べで、使うなら『主催者の調べでは』を付ける。コースの細かい図は会員限定で見ていないので、画の線は『およその道すじ』と断る。long-lost の九州一周 (739.9km) と題材が近いので続けて出さない。",
        description=f"""鹿児島県の本土を5日間かけて回る「県下一周駅伝」の長さを、東海道新幹線と並べます。

2026年の第73回大会は52区間567.5km。東京と新大阪の間の東海道新幹線は、実際の線路の距離が515.4km、運賃の計算に使う営業キロが552.6kmで、どちらよりも長い距離です。大会は奄美群島の日本復帰などを記念して1954年に始まりました。走るのは県の本土ですが、奄美の島々の選手による大島チームも参加しています。地図の線はおよその道すじです。

出典・素材
南日本新聞 (2026年2月21日) http://373news.com/news/local/detail/229476
南日本新聞 (大島チーム) https://373news.com/sports/ekiden/news/detail/229124
コトバンク「東海道新幹線」 https://kotobank.jp/word/%E6%9D%B1%E6%B5%B7%E9%81%93%E6%96%B0%E5%B9%B9%E7%B7%9A-103195
{S_PREF}""",
    ),
}

ISE, HIKONE, MAEBASHI = (136.703, 34.487), (136.252, 35.276), (139.061, 36.391)
OSAKA, KYOTO = (135.502, 34.694), (135.768, 35.012)
LOOP = [(139.061, 36.391), (139.003, 36.322), (139.197, 36.311), (139.375, 36.291), (139.331, 36.405), (139.061, 36.391)]


def ride(p, f):
    return cut(p, 0, min(1, max(0.001, f)))[-1]


def bar_gate(a, x, y, q, s=1.0):
    """踏切の遮断機。q が 1 で下りた形。"""
    t = math.radians(82 * (1 - q))
    e = (x + 330 * s * math.cos(t), y - 120 * s - 330 * s * math.sin(t))
    box(a, x - 16 * s, y - 200 * s, x + 16 * s, y, GREY)
    line(a, [(x, y - 120 * s), e], WHITE, int(24 * s), halo=False)
    for k in (0.25, 0.5, 0.75):
        b = [(x + (e[0] - x) * g, y - 120 * s + (e[1] - y + 120 * s) * g) for g in (k, k + 0.1)]
        line(a, b, CORAL, int(24 * s), halo=False)
    line(a, [(x - 45 * s, y - 285 * s), (x + 45 * s, y - 205 * s)], HIGH, int(18 * s), halo=False)
    line(a, [(x + 45 * s, y - 285 * s), (x - 45 * s, y - 205 * s)], HIGH, int(18 * s), halo=False)


def cars3(a, x, y, s=1.0, color=MINT):
    """横から見た電車 2 両。"""
    for k in range(2):
        box(a, x + 330 * s * k, y - 150 * s, x + (312 + 330 * k) * s, y, color)
        for i in range(4):
            box(a, x + (22 + 330 * k + 72 * i) * s, y - 122 * s, x + (70 + 330 * k + 72 * i) * s, y - 68 * s, BG)


def why_gunma(j, u):
    if j == 0:
        cam = drift(fit(137.9, 35.35, 140.3, 37.2, (20, 330, 960, 1030)), u, 0.05)
        a = land(cam)
        pref(a, cam, "群馬県", mix(MINT, BG, 0.25))
        p = xy(cam, LOOP)
        line(a, p, CORAL, 16, max(0.03, seg(u, 0, 0.7)))
        dot(a, *ride(p, seg(u, 0, 0.7)), 24, WHITE)
        put(a, 60, 120, "1月1日", 170, WHITE, 1, "l")
        put(a, 60, 300, "群馬を100キロ", 110, CORAL, seg(u, 0.1, 0.2), "l")
        ask(a, 810, 860, 270, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        cam = fit(138.35, 35.95, 139.75, 37.1, (30, 330, 470, 800))
        pref(a, cam, "群馬県", MINT)
        put(a, 255, 880, "群馬県", 120, WHITE)
        for dx in (-85, 0, 85):
            person(a, 790 + dx, 780 - 16 * abs(math.sin(u * 16 + dx)) * (u > 0.4), 1.25, HIGH)
        put(a, 790, 880, "主催者", 120, WHITE)
        for i, n in enumerate(("走る道", "警備")):
            q = seg(u, 0.1 + 0.3 * i, 0.4 + 0.3 * i)
            if q > 0:
                x, y = 300 + 420 * q, 560 - 250 * math.sin(math.pi * q * 0.72) - 170 * i * q + 30
                box(a, x - 180, y - 70, x + 180, y + 70, CORAL)
                put(a, x, y, n, 104, WHITE)
        arrow(a, (420, 690), (640, 690), WHITE, 14, seg(u, 0.05, 0.3))
        note(a)
        return a
    if j == 2:
        a = blank()
        n = int(30 * seg(u, 0, 0.5) + 0.01)
        for i in range(30):
            x, y = 110 + 84 * (i % 10), 330 + 84 * (i // 10)
            dot(a, x, y, 32, CORAL if i < n else LAND)
        put(a, 60, 130, "伊勢で", 130, WHITE, 1, "l")
        put(a, 930, 135, f"{max(1, n)}回", 190, CORAL, 1, "r")
        q = seg(u, 0.5, 0.65)
        if q > 0:
            y = 800
            box(a, 170, y - 165, 810, y + 175, HIGH)
            box(a, 195, y - 140, 785, y + 150, BG)
            line(a, [(195, y + 110), (785, y + 110)], GREEN, 16, halo=False)
            runner(a, 250 + 440 * ((u * 1.6) % 1), y + 105, 1.0, u)
            put(a, 490, y - 85, "テレビ中継の案", 80, MINT, q)
        note(a)
        return a
    if j == 3:
        cam = drift(fit(138.90, 36.18, 139.48, 36.55, (45, 190, 945, 990)), u, 0.12)
        a = ground("ekiden-gunma", cam)
        p = xy(cam, LOOP)
        line(a, p, CORAL, 15)
        run(a, p, u, WHITE)
        for b in ((0, 0, 1080, 190), (0, 990, 1080, 1080), (0, 0, 45, 1080), (945, 0, 1080, 1080)):
            box(a, *b, BG)
        for b in ((45, 190, 945, 215), (45, 965, 945, 990), (45, 190, 70, 990), (920, 190, 945, 990)):
            box(a, *b, HIGH)
        put(a, 490, 100, "テレビに映る群馬", 110, MINT)
        note(a, "線は目安", 110, 920)
        return a
    if j == 4:
        cam = drift(fit(135.0, 33.9, 140.6, 37.3, (10, 200, 960, 1000)), u, 0.04)
        a = land(cam)
        pts = [xy(cam, q) for q in (ISE, HIKONE, MAEBASHI)]
        t = 2 * seg(u, 0.08, 0.62)
        line(a, [pts[0], pts[0] + (pts[1] - pts[0]) * min(1, t)], ICE, 14)
        if t > 1:
            line(a, [pts[1], pts[1] + (pts[2] - pts[1]) * (t - 1)], CORAL, 16)
        pin(a, pts[0], "伊勢", 40, 40, 100, WHITE)
        pin(a, pts[1], "彦根 1回", -30, -60, 96, ICE, seg(u, 0.25, 0.35))
        pin(a, pts[2], "群馬", 0, -90, 130, CORAL, seg(u, 0.55, 0.65), 28)
        if u > 0.62:
            pulse(a, pts[2], u)
        put(a, 490, 110, "12月の大会" if u < 0.62 else "1988年 元日へ", 130, GREY if u < 0.62 else WHITE)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    names = ["北海道", "新潟県", "長野県", "高知県", "鹿児島県", "岩手県", "島根県", "群馬県"]
    for i, n in enumerate(names):
        if int(u * 12) % len(names) == i or i == 7:
            pref(a, cam, n, CORAL if i == 7 else MINT)
    put(a, 60, 150, "あなたの県は？", 124, WHITE, 1, "l")
    return a


def over(x):
    """線路をまたぐ道の高さ。"""
    return 840 - 300 * np.exp(-(((np.asarray(x, float) - 540) / 210) ** 4))


def avoid_crossing(j, u):
    if j == 0:
        a = blank()
        line(a, [(-20, 640), (1100, 520)], GREY, 44, halo=False)
        for k in range(24):
            x = -20 + 48 * k
            line(a, [(x, 612 - x * 0.107 - 8), (x + 5, 672 - x * 0.107 - 8)], HIGH, 8, halo=False)
        old = np.array([(330, 1080), (330, 250)])
        new = arc((330, 1000), (620, 830), (330, 300), 40) if False else np.array([(330, 1080), (330, 930), (400, 850), (600, 810), (690, 720), (690, 430), (600, 340), (400, 320), (330, 250)], float)
        line(a, old, GREY, 30)
        line(a, new, MINT, 30, max(0.03, seg(u, 0.05, 0.6)))
        cross(a, 330, 603, 85, CORAL, seg(u, 0.0, 0.15), 28)
        x = -700 + 1500 * ((u * 1.3) % 1)
        line(a, [(x, 640 - x * 0.107), (x + 380, 640 - (x + 380) * 0.107)], ICE, 52, halo=False)
        if u > 0.05:
            e = ride(new, seg(u, 0.05, 0.95))
            dot(a, *e, 34, CORAL)
        put(a, 490, 120, "踏切をよけた", 150, WHITE)
        put(a, 830, 900, "遠回り", 92, MINT, seg(u, 0.25, 0.4), "m")
        note(a)
        return a
    if j == 1:
        a = blank()
        x = np.linspace(0, 1080, 200)
        line(a, [(0, 900), (1080, 900)], GREY, 16, halo=False)
        cars3(a, -720 + 1900 * ((u * 1.1) % 1), 885, 0.85, ICE)
        box(a, 395, 575, 425, 890, GREY)
        box(a, 655, 575, 685, 890, GREY)
        line(a, np.stack([x, over(x)], 1), HIGH, 34, halo=False)
        i = -40 + 1080 * seg(u, 0.02, 0.98)
        runner(a, i, float(over(i)) - 14, 1.15, u)
        put(a, 490, 130, "線路の上を越える", 112, WHITE)
        put(a, 490, 290, "安全のため", 140, MINT, seg(u, 0.1, 0.25))
        note(a)
        return a
    if j == 2:
        a = blank()
        line(a, [(0, 880), (1080, 880)], GREY, 16, halo=False)
        down = seg(u, 0.08, 0.2) - seg(u, 0.72, 0.82)
        cars3(a, 1100 - 2300 * seg(u, 0.18, 0.75), 868, 0.9, ICE)
        bar_gate(a, 430, 980, down, 1.1)
        stop = 290
        x = stop * seg(u, 0, 0.14) + (620 * (u - 0.84) / 0.16 if u > 0.84 else 0)
        runner(a, 20 + x, 985, 1.1, u, CORAL, u < 0.14 or u > 0.84)
        cx, cy, t = 720, 390, seg(u, 0.18, 0.75)
        for k in range(48):
            g = 2 * math.pi * k / 48 - math.pi / 2
            stopped = k < 15
            on = stopped and k < 15 * t
            r_ = 190 + (34 if stopped and u > 0.78 else 0)
            dot(a, cx + r_ * math.cos(g), cy + r_ * math.sin(g), 12, CORAL if on else GREY, 0)
        put(a, cx, cy, "引く" if u > 0.72 else "待つ", 140, CORAL if u > 0.72 else WHITE)
        put(a, 60, 120, "2022年", 130, WHITE, 1, "l")
        note(a, x=60, y=300)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.5)
        put(a, 60, 300, "踏切の道", 90, GREY, 1, "l")
        line(a, [(70, 400), (640, 400)], GREY, 40, halo=False)
        put(a, 60, 500, "よけた道", 90, MINT, 1, "l")
        line(a, [(70, 665), (70 + 570 * min(1, q * 1.4), 665)], MINT, 40, halo=False)
        if q > 0.7:
            line(a, [(640, 665), (640 + 280 * (q - 0.7) / 0.3, 665)], CORAL, 40, halo=False)
        line(a, [(640, 360), (640, 715)], WHITE, 6, halo=False)
        number(a, u, 500, "m", 840, 260, CORAL, pre="+約", start=0.35, end=0.6)
        put(a, 60, 120, "2024年から", 130, WHITE, 1, "l")
        runner(a, 80 + 840 * u, 638, 0.48, u, WHITE)
        note(a)
        return a
    if j == 4:
        a = blank()
        t = np.linspace(0, 2 * math.pi, 181)
        k = 1 - 0.16 * seg(u, 0.3, 0.6) * np.exp(-(((t - 5.5) / 0.55) ** 2))
        p = np.stack([490 + 370 * k * np.cos(t), 590 + 330 * k * np.sin(t)], 1)
        old = np.stack([490 + 370 * np.cos(t), 590 + 330 * np.sin(t)], 1)
        line(a, old[130:181], GREY, 10, 1, DASH)
        line(a, p, MINT, 24)
        line(a, p[20:50], CORAL, 26)
        put(a, 700, 1000, "+約500m", 88, CORAL, 1, "m")
        put(a, 640, 215, "その分、短く", 88, WHITE, seg(u, 0.3, 0.45), "l")
        dot(a, *ride(p, u), 30, WHITE)
        put(a, 490, 590, "100km", 210, WHITE)
        put(a, 60, 105, "合計は", 120, WHITE, 1, "l")
        note(a)
        return a
    a = blank()
    line(a, [(0, 900), (1080, 900)], GREY, 16, halo=False)
    cars3(a, -720 + 1900 * ((u * 0.9 + 0.1) % 1), 885, 1.0, MINT)
    bar_gate(a, 250, 1010, 1 - seg(u, 0.75, 0.95), 1.25)
    runner(a, 120, 1012, 1.0, 0, CORAL, False)
    top(a, "踏切、通る？", 150)
    ask(a, 650, 450, 320, WHITE, 1, u)
    return a


def bus_road(a, u, n):
    line(a, [(0, 800), (1080, 800)], GREY, 190, halo=False)
    for k in range(-1, 9):
        x = k * 150 - (u * 450) % 150
        line(a, [(x, 800), (x + 70, 800)], WHITE, 10, halo=False)
    for i in range(n):
        x = (i * 211 + u * (560 + 60 * (i % 3))) % 1300 - 130
        car(a, x, 785 if i % 2 else 890, 0.95, (ICE, HIGH, MINT, GREEN)[i % 4])


def why_kyoto(j, u):
    if j == 0:
        cam = drift(fit(132.6, 33.1, 139.0, 37.4, (0, 200, 1000, 1040)), u, 0.05)
        a = land(cam)
        pref(a, cam, "京都府", MINT)
        k = xy(cam, KYOTO)
        for i, g in enumerate((200, 250, 305, 20, 75, 130)):
            d = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
            q = (u * 1.5 + i / 6) % 1
            dot(a, *(k + d * (430 * (1 - q) + 40)), 20, WHITE)
        pulse(a, k, u, CORAL, 52)
        put(a, 490, 120, "駅伝の全国大会", 122, WHITE)
        put(a, 490, 900, "なぜ京都？", 160, MINT)
        return a
    if j == 1:
        a = blank()
        bus_road(a, u, 2 + int(9 * seg(u, 0, 0.7)))
        for i, h in enumerate((300, 380, 260, 340)):
            building(a, 130 + 240 * i, 690, 170, h, mix(GREY, BG, 0.3))
        runner(a, 90 + 120 * u, 1020, 1.0, u)
        put(a, 60, 130, "大阪", 190, WHITE, 1, "l")
        put(a, 930, 130, "車が増えた", 88, CORAL, seg(u, 0.1, 0.25), "r")
        note(a, x=700)
        return a
    if j == 2:
        cam = drift(fit(134.4, 33.8, 136.9, 35.6, (20, 260, 960, 1030)), u, 0.04)
        a = land(cam)
        pref(a, cam, "大阪府", CORAL)
        o = xy(cam, OSAKA)
        for i, g in enumerate((-20, 30, 75, 160)):
            q = seg(u, 0.45 + 0.07 * i, 0.6 + 0.07 * i)
            d = np.array([math.cos(math.radians(g)), math.sin(math.radians(g))])
            arrow(a, o + d * 60, o + d * 300, WHITE, 13, q)
            put(a, *(o + d * 345), "？", 120, WHITE, seg(u, 0.55 + 0.07 * i, 0.65 + 0.07 * i))
        dot(a, *o, 26, WHITE)
        pulse(a, o, u, WHITE)
        put(a, 60, 110, "1950年 大阪", 140, WHITE, 1, "l")
        put(a, 60, 250, "代わりの町は？", 96, MINT, seg(u, 0.45, 0.55), "l")
        return a
    if j == 3:
        a = blank()
        line(a, [(0, 900), (1080, 900)], GREY, 16, halo=False)
        for i in range(3):
            x = 190 + 300 * i
            q = seg(u, 0.05 + 0.1 * i, 0.2 + 0.1 * i)
            h = 330 * q
            if q > 0.05:
                box(a, x - 115, 892 - h, x + 115, 892, BROWN)
                poly(a, [(x - 145, 892 - h), (x + 145, 892 - h), (x + 95, 812 - h), (x - 95, 812 - h)], HIGH)
            if q > 0.95:
                put(a, x, 640, "宿", 140, WHITE)
                for d in (-60, 60):
                    box(a, x + d - 32, 750, x + d + 32, 810, MINT if (int(u * 9) + i + (d > 0)) % 3 else LAND)
        for i in range(7):
            person(a, -260 + 90 * i + 900 * seg(u, 0.1, 0.95), 1010, 0.85, (WHITE, CORAL)[i % 2])
        put(a, 490, 130, "京都は宿が多い" if False else "修学旅行の町", 140, WHITE)
        put(a, 490, 300, "京都", 170, MINT)
        note(a, x=930, y=1040, anchor="r")
        return a
    if j == 4:
        cam = drift(fit(135.0, 34.3, 136.3, 35.5, (20, 330, 960, 1030)), u, 0.04)
        a = land(cam)
        pref(a, cam, "大阪府", mix(CORAL, BG, 0.3))
        pref(a, cam, "京都府", mix(MINT, BG, 0.3))
        o, k = xy(cam, OSAKA), xy(cam, KYOTO)
        arrow(a, o, k, WHITE, 20, max(0.02, seg(u, 0.05, 0.35)))
        pin(a, o, "大阪", -40, 40, 110, WHITE)
        pin(a, k, "京都", 45, -30, 130, WHITE, 1, 28)
        if u > 0.35:
            pulse(a, k, u)
        put(a, 60, 110, "1966年 高校", 130, MINT, 1, "l")
        put(a, 60, 260, "1983年 女子", 130, CORAL, seg(u, 0.5, 0.62), "l")
        return a
    a = blank()
    for i, (n, x, y) in enumerate((("道", 210, 400), ("宿", 490, 400), ("駅", 770, 400))):
        q = 1 if int(u * 7) % 3 == i else 0
        box(a, x - 120, y - 120, x + 120, y + 120, MINT if q else LAND)
        put(a, x, y, n, 170, WHITE)
    line(a, [(0, 950), (1080, 950)], GREY, 16, halo=False)
    runner(a, 60 + 860 * u, 940, 1.6, u)
    top(a, "決め手は？", 170)
    return a


DOME, TURN = (132.4527, 34.3927), (132.300, 34.305)
COAST = [DOME, (132.432, 34.394), (132.411, 34.391), (132.397, 34.377), (132.383, 34.367), (132.363, 34.366), (132.345, 34.358), (132.331, 34.350), (132.322, 34.338), (132.312, 34.325), (132.305, 34.314), TURN]
SHRINE = (132.3196, 34.2960)


def heritage_map(u, near=False):
    b = (132.262, 34.262, 132.362, 34.335) if near else (132.255, 34.255, 132.485, 34.425)
    cam = drift(fit(*b, (20, 250, 960, 1040)), u, 0.04)
    return cam, ground("ekiden-hiro", cam), xy(cam, COAST)


def two_heritages(j, u):
    if j in (0, 1, 3, 5):
        cam, a, p = heritage_map(u)
        d, s = xy(cam, DOME), xy(cam, SHRINE)
        if j == 1:
            a = np.round(a * 0.5 + blank() * 0.5).astype(np.uint8)
        else:
            f = {0: seg(u, 0, 0.8), 3: seg(u, 0.25, 0.9), 5: 1}[j]
            line(a, p, CORAL, 20, max(0.02, f))
            dot(a, *ride(p, f if j != 5 else abs(1 - (2 * u) % 2)), 30, WHITE)
        pin(a, d, "", r_=24)
        pin(a, s, "", r_=24)
        if j == 0:
            put(a, 490, 120, "世界遺産はいくつ？", 100, WHITE)
            put(a, d[0], d[1] - 90, "原爆ドーム", 88, WHITE)
            put(a, s[0] + 50, s[1] + 15, "厳島神社", 88, WHITE, 1, "l")
        elif j == 1:
            put(a, 490, 230, "0", 400, MINT)
            put(a, d[0], d[1] + 80, "まだ", 120, WHITE, seg(u, 0.3, 0.45))
            put(a, s[0] + 50, s[1] + 15, "まだ", 120, WHITE, seg(u, 0.5, 0.65), "l")
        elif j == 3:
            put(a, 490, 130, f"{int(1996 + 4 * seg(u, 0, 0.3) + 0.01)}年", 190, WHITE)
        else:
            top(a, "どこを結ぶ？", 150)
        if j != 1:
            note(a, "道すじは目安", 950, 1020, "r")
        return a
    if j == 2:
        a = blank()
        put(a, 490, 120, "1996年", 180, WHITE)
        n = 1 + int(11.99 * seg(u, 0.1, 0.65))
        for i in range(12):
            x, y = 130 + 145 * (i % 6), 430 + 190 * (i // 6)
            c = CORAL if i == 0 else MINT if i == 11 and n == 12 else LAND
            box(a, x - 62, y - 75, x + 62, y + 75, c)
            put(a, x, y, i + 1, 92, WHITE if i < n else GREY)
            if i == n - 1:
                ring(a, x, y, 92 + 7 * math.sin(u * 30), WHITE, 8)
        put(a, 60, 280, "1月 駅伝", 104, CORAL, 1, "l")
        put(a, 930, 830, "12月 世界遺産", 112, MINT, seg(u, 0.62, 0.72), "r")
        return a
    cam, a, p = heritage_map(u, True)
    line(a, p, CORAL, 24)
    f = 1 - abs(1 - 2 * seg(u, 0.0, 1.0))
    v = p[(p[:, 1] > 60)]
    dot(a, *ride(v, 0.2 + 0.8 * f), 34, WHITE)
    s, t = xy(cam, SHRINE), xy(cam, TURN)
    pin(a, s, "宮島", 50, 90, 150, WHITE, 1, 26)
    line(a, [t, t + (s - t) * 0.85], ICE, 12, max(0.02, seg(u, 0.2, 0.4)), DASH)
    cross(a, *((t + s) / 2), 60, CORAL, seg(u, 0.4, 0.55), 20)
    top(a, "島へは渡らない", 130, WHITE, seg(u, 0.1, 0.2) or 0.02)
    note(a, "道すじは目安", 950, 1020, "r")
    return a


LAP = [(130.557, 31.596), (130.60, 31.40), (130.62, 31.25), (130.45, 31.24), (130.31, 31.29), (130.36, 31.48), (130.33, 31.66), (130.31, 31.82), (130.24, 32.01), (130.36, 32.07), (130.60, 32.03), (130.72, 31.86), (130.80, 31.73), (130.98, 31.62), (131.07, 31.49), (130.96, 31.36), (130.85, 31.38), (130.73, 31.50), (130.74, 31.69), (130.66, 31.72), (130.557, 31.596)]
AMAMI = {"奄美大島": (129.42, 28.32), "喜界島": (129.96, 28.32), "沖永良部島": (128.60, 27.37), "与論島": (128.43, 27.04)}
DAYS5 = (MINT, ICE, CORAL, WHITE, mix(GREEN, WHITE, 0.35))


def kagoshima_lap(j, u):
    if j in (0, 2):
        cam = drift(fit(130.12, 31.0, 131.2, 32.3, (60, 230, 930, 1040)), u, 0.04)
        a = land(cam, {"鹿児島県": mix(LAND, WHITE, 0.16)})
        p = cut(xy(cam, LAP), 0, 1)
        f = seg(u, 0.0, 0.85)
        if j == 0:
            line(a, p, CORAL, 22, max(0.03, f))
            dot(a, *ride(p, f), 32, WHITE)
            put(a, 490, 120, "鹿児島県だけで", 130, WHITE)
            ask(a, 165, 850, 260, WHITE, 1, u)
        else:
            for d in range(5):
                q = min(1, max(0, f * 5 - d))
                if q > 0.02:
                    line(a, cut(p, d / 5, (d + q) / 5), DAYS5[d], 24)
            dot(a, *ride(p, f), 32, WHITE)
            put(a, 490, 120, f"{min(5, 1 + int(f * 5))}日目", 180, DAYS5[min(4, int(f * 5))])
        note(a, "道すじは模式図", 950, 1035, "r")
        return a
    if j == 1:
        a = blank()
        k = 860 / 567.5
        put(a, 60, 395, "東京〜新大阪の線路", 84, ICE, 1, "l")
        e = 60 + 515.4 * k
        line(a, [(60, 490), (60 + (e - 60) * seg(u, 0.05, 0.45), 490)], ICE, 44, halo=False)
        put(a, 60, 600, "鹿児島の駅伝", 84, CORAL, 1, "l")
        w = 860 * seg(u, 0.05, 0.6)
        line(a, [(60, 780), (60 + w, 780)], CORAL, 44, halo=False)
        runner(a, 60 + 860 * (u / 0.6 if u < 0.6 else (u - 0.6) / 0.4), 755, 0.55, u, WHITE)
        line(a, [(e, 450), (e, 820)], WHITE, 6, halo=False)
        number(a, u, 567.5, "km", 200, 290, CORAL, form=".1f", end=0.45)
        put(a, 60, 905, "新幹線は515.4km", 92, WHITE, seg(u, 0.5, 0.6), "l")
        note(a)
        return a
    if j in (3, 4):
        cam = drift(fit(128.1, 26.9, 131.3, 32.3, (40, 130, 940, 1040)), u, 0.04)
        a = land(cam, {"鹿児島県": mix(LAND, WHITE, 0.16)})
        p = cut(xy(cam, LAP), 0, 1)
        line(a, p, CORAL, 14)
        c = xy(cam, LAP[0])
        for i, (n, q) in enumerate(AMAMI.items()):
            q = xy(cam, q)
            on = seg(u, 0.1 + 0.1 * i, 0.2 + 0.1 * i)
            ring(a, *q, 34, MINT if on else GREY, 8)
            if j == 4:
                line(a, [q, q + (c - q) * max(0.02, seg(u, 0.1 + 0.1 * i, 0.5 + 0.1 * i))], MINT, 9, 1, DASH)
                dot(a, *(q + (c - q) * ((u * 1.4 + i * 0.2) % 1)), 18, WHITE)
        if j == 3:
            put(a, 60, 110, "1954年", 180, WHITE, 1, "l")
            put(a, 60, 560, "奄美の島々", 110, MINT, seg(u, 0.25, 0.35), "l")
            put(a, 60, 690, "日本に戻る", 92, WHITE, seg(u, 0.4, 0.5), "l")
        else:
            put(a, 60, 110, "島のチームも", 130, WHITE, 1, "l")
            put(a, 60, 255, "本土を走る", 110, CORAL, seg(u, 0.35, 0.45), "l")
            run(a, p, u, WHITE)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    names = ["北海道", "岩手県", "長野県", "千葉県", "兵庫県", "高知県", "鹿児島県"]
    pref(a, cam, names[int(u * 9) % len(names)], MINT)
    put(a, 60, 140, "あなたの県は", 120, WHITE, 1, "l")
    put(a, 60, 290, "何キロ？", 150, CORAL, 1, "l")
    return a
