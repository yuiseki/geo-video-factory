# 出典の確認 (2026-12-23、imozuru)

公開の前に、語り、画面、概要欄の事実を一次資料か、それに近い資料で確かめた記録。原文は手元の ~/research/straightest-road-sources/ に保存した (git には入れない)。

## 結論が要る項目

- 5 章「工事を担ったのは、樺戸集治監に収容されていた囚人たちです。」: 言い方を直すべき。月形町、空知総合振興局、砂川市の碑は、樺戸と空知の 2 つの集治監の分担とする。29 km の直線は空知川の南側が大部分で、この 3 つの資料ではそこは空知集治監の持ち場 (画面の「樺戸集治監の囚人たち」も同じ)
- 5 章「29キロの直線は、その道の上に引かれています。」: 言い方を直すべき。29.2 km になったのは平成 2 年 (1990 年) の改修から。明治の道にあたるのは 27.7 km ほどで、滝川側の約 1.5 km は新しい橋とバイパス (画面の「その道の上に引かれた直線」も同じ)
- 1990 年に延びた区間は、わずかに向きが違う (約 16 m のずれとする記事があり、OSM の線でも傾きが出る)。1 位の答えは変わらないが、2 章で東3線のずれを理由に外しているので、概要欄で断るのが安全
- 高畑利宜の読み「たかばたけ としよし」は一致。直しは要らない

## 確かめた項目

### 1. 国道12号の直線 29.2 km (冒頭、1 章、概要欄)
- 動画の言葉: 「まっすぐな区間は、美唄市の光珠内から、滝川市の市街地まで」「公表されている29.2キロ」
- 判定: 一致
- 国土交通省「手づくり郷土賞」令和 2 年度の資料 https://www.mlit.go.jp/sogoseisaku/region/tedukuri/pdf/Part35_R02/R02_ippan_01.pdf (sources/mlit_r02.txt:21-28。段組みをつないで引用): 「平成２年の改修により、滝川市、砂川市、奈井江町、美唄市の３市１町に跨がる日本一長い直線区間（２９．２ｋｍ）を有する国道となりました」
- 区間の端: JAF「KURU KURA」2023-08-10 https://kurukura.jp/article/21353-20230810-50 (kurukura.md:31): 「美唄市光珠内町292から滝川市新町6丁目までの29.2km」。端を書いた公的な資料は見つけていない
- 1990 年に延びた話: 北海道Style https://hokkaido-travel.com/douou-region/straightroad/ (hokkaidostyle.md:18): 「空知大橋手前までの27.7km」「平成2年11月の新空知大橋完成により直線区間が1.5km延長し、29.2km」。国の資料は「平成２年の改修」までで、27.7 と 1.5 は二次資料
- 延びた区間のずれ: 北海道ファンマガジン https://hokkaidofan.com/route12/ (hokkaidofan.md:45): 「曲がっているとのこと。その誤差は約16m」(二次資料)
- 自前の計算: OSM の線 (2026-08-31) で、南端から 27.5 km までに直線を当てはめて横のずれを見ると、27 km までは 2 km ごとの平均で 2 m 以内、28.0〜28.2 km で約 10 m、28.6〜28.8 km で約 17 m、末端の 200 m で約 57 m。延びた区間が傾いているという記事と合う。現地の測量ではない
- 順位への影響: 片側 10 m でも国道12号 28.91 km、天に続く道 28.15 km で 1 位は同じ (findings.md)。ただし 27.7 km だけを数える立場なら、天に続く道 (28.1 km) のほうが長くなる

### 2. 高畑利宜の読み (5 章、body/narration.py)
- 動画の読み: たかばたけ としよし
- 判定: 一致
- 北海道開発局 札幌開発建設部「治水100年」石狩川上流域 https://www.hkd.mlit.go.jp/sp/kasen_keikaku/e9fjd60000001dwl.html (hkd_chisui.md:27): 「高畑利宜（たかばたけとしよし）を上川へ検分させた」
- 同 空知川流域 https://www.hkd.mlit.go.jp/sp/kasen_keikaku/e9fjd600000016z5.html (hkd_sorachi.md:50): 「高畑利宜（たかばたけとしよし）を呼び出した」
- 北海道開発協会「北海道を支えたインフラ事業の150年」(hkk150.txt:1005-1006) の振り仮名も「たか ばたけ とし よし」
- 国会図書館の典拠は見つけていない
- ついでに: 集治監を「しゅうちかん」と読ませている。コトバンクのデジタル大辞泉は「しゅうじかん」を見出しにし、「《「しゅうちかん」とも》」とする https://kotobank.jp/word/%E9%9B%86%E6%B2%BB%E7%9B%A3 。誤りではないが、主な読みは「しゅうじかん」(narration.py の注記は逆)

### 3. 上川道路の復命書 (5 章)
- 動画の言葉: 「1886年、明治19年に、北海道庁が工事を始めました」「測量を担当した高畑利宜は、工事の報告書に、こう書いています」「重要な道なので、なるべく直線の道にする」
- 判定: 趣旨は一致。復命書の原本は確かめきれない (引用した資料どうしの照合にとどまる)
- 命じた人と時: 月形町 https://www.town.tsukigata.hokkaido.jp/site/tsukigatacyounorekishi/1107.html (tsukigata.md:86、2025-02-19 更新): 1886 年「同年4月、北海道庁初代長官岩村通俊は安村に」「約88キロを結ぶ上川仮道路の開削を命じました」。旭川市の年表 (adeac_nenpyo.md:75): 明治 19 年 4 月 4 日「道庁属高畑利宜に出張を命じる」「9.21復命書提出」
- 文言: 北海道開発協会 https://hkk.or.jp/kenkyusho/file/report_202003-3.pdf (hkk150.txt:1000-1003): 「上川道路は重要路線につき、他日不十分なきよう、なるべく直線道路となす」。国土交通省の資料 (mlit_r02.txt:21): 「成可（なるべく）直線路に為すを主とし」
- 資料の食い違い: 復命書の年は、明治 19 年 (旭川市の年表)、明治 21 年 (KURU KURA が開発局の碑の説明として)、明治 22 年 (smartmagazine) がある。動画は年を言っていないので影響しない
- 5 月着工、8 月開通: 一致。hkk150.txt:1023-1025「5 月に仮道路が起工され 8 月20日には完成」。月形町は「わずか4カ月あまりで仮道が全線開通」で少し違う

### 3b. 工事を担った囚人 (5 章の語りと画面)
- 判定: 言い方を直すべき
- 月形町 (tsukigata.md:88): 「上川道路は空知集治監との共同事業となりました」「空知川から市来知までは空知集治監が担当します」
- 北海道 空知総合振興局 https://www.sorachi.pref.hokkaido.lg.jp/fs/4/9/2/6/3/8/1/_/storyreport3.pdf (sorachi_story.txt:15-19): 「市来知〜空知太」「を空知集治監が、空知太〜忠別太を樺戸集治監が担当し」
- 砂川市の碑の文 (個人の石碑サイトの転載 https://www.kitakaido.com/isibumi/jyonnan-02.html kitakaido.md:48): 「樺戸及び空知集治監の囚人を使役して」「昭和44年９月 砂川市長」。慰霊の碑という動画の言葉とも合う
- 反対の資料: 北海道開発協会は樺戸だけを書く。上の石碑サイトの筆者は、仮道路は樺戸だけ、本工事が 2 つの分担とする。どちらでも、工事全体は 2 つの集治監と言えば外れない

### 4. 室蘭本線の直線 28.736 km (4 章、概要欄)
- 判定: 一致
- 苫小牧市「長い直線線路」https://www.city.tomakomai.hokkaido.jp/kankojoho/kankoannai/senro.html (tomakomai.md:47): 「その距離はなんと28.736km（白老駅－沼ノ端駅間）」
- このページは日本一とは書いていない。語りの「いちばん長いとされる」は日本記録認定協会による。JR 北海道の資料は見つけていない

### 5. 天に続く道 28.1 km (6 章、概要欄)
- 判定: 一致
- 北海道観光機構 https://www.visit-hokkaido.jp/spot/detail_10527.html (visit_ten.md:5): 「国道244号から334号へと続く全長約28.1kmもの直線道路」
- 日本経済新聞 2018-08 https://www.nikkei.com/article/DGXMZO34816130R30C18A8000000/ (nikkei.md:32): 「長さ約28キロの直線道路」。斜里町役場のページは見つけていない

### 6. 北見道路の死者 (5 章、概要欄)
- 動画の言葉: 「200人を超える人が亡くなったとされます」
- 判定: 一致
- 北見市 https://www.city.kitami.lg.jp/administration/education/detail.php?content=8046 (kitami_kusari.md:35): 「その犠牲者の数は200人以上といわれています」。工事は明治 24 年、網走〜北見峠の約 160 km (同:13)
- 博物館 網走監獄 http://www.kangoku.jp/kangoku_hiwa3.html (kangoku.md:42): 「看守も含め200人以上の犠牲者が出たとされています」
- 北海道開発協会 (hkk150.txt:1038-1039): 「近年の研究では211人が犠牲になったとされる」。月形町 (tsukigata.md:92) は「180人以上が死亡」。概要欄の「180人から230人以上」の幅のうち、230 の側は Wikipedia だけ

### 7. 世界の直線 (7 章、概要欄)
- Highway 10 の 240 km、世界一: 一致。ギネス世界記録 https://www.guinnessworldrecords.com/world-records/62919-longest-straight-road : 「is 240 km (149 mi) long. It cuts through the desert with no bends left or right」(fetch.py は画像ロックで保存せず、curl で本文を読んだ)。Saudipedia (saudipedia.md:23) は 2020-09-03 の登録と書く
- Trans-Australian Railway の 478 km: 一致。ギネス世界記録 https://www.guinnessworldrecords.com/world-records/62987-longest-railroad-straight (guinness_rail.md): 「For 478 km (297 miles) on the Nullarbor Plain the Trans-Australian line runs dead straight, although not level」
- Eyre Highway の直線: 約 146 km は一致。ABC News 2026-09-28 https://www.abc.net.au/news/2026-09-28/50th-anniversary-of-the-eyre-highway-being-fully-sealed/107192448 (abc50.md:37): 「The highway includes the 146-kilometre "90 Mile Straight", Australia's longest straight stretch of road.」。小数の 146.6 は Wikipedia だけで、州の道路当局の資料は見つけていない
- 付け替えで直線をわざと避けた話: 確かめきれない。Wikipedia「Eyre Highway」(wp_eyre.md:273) だけ

### 8. 殖民区画とタウンシップ制 (6 章、概要欄)
- 判定: 一致
- 300 間四方: 農林水産省 (maff_tokachi.md:471): 「300間(546m)四方の中区画を設け」
- 手本: 柳田良造、国土地理協会 第17回学術研究助成 https://kokudo.or.jp/grant/pdf/h29/yanagida.pdf (yanagida_kokudo.txt:31-35): 殖民区画は「タウンシップ制と共通性が多く、モデルにして計画されたものであると言いうる」。同じ資料は、屯田兵村がタウンシップ制を手本にしたという説は誤認とする。動画は殖民区画の話なので当たらない
- 北海道立林業試験場 (hro_bofurin.txt:288): 「アメリカの公有地分割制度（タウンシップ制）による区画を基本とした」
- 防風林 1,200 間 (2,000 m) ごと: rinya_bofurin.txt:23 と一致

## 確かめきれなかった項目

- 上川道路工事復命書の原本。北海道立文書館の高畑利宜文書に「上川道路建設関係文書」があるが、ネットでは本文を読めない https://www.pref.hokkaido.lg.jp/sm/mnj/d/guide/b/t/takabataketoshiyoshi.html
- Eyre Highway の付け替えで長い直線をわざと避けた話の一次資料と、146.6 km の小数の出所
- 国道12号の直線の端を書いた公的な資料。美唄市の旧ページは今回 www つきの URL で 404
- 室蘭本線の JR 北海道の資料、天に続く道の斜里町役場の資料、高畑利宜の国会図書館の典拠
- 上川道路の仮道路 (1886 年) に空知集治監が加わったか。資料が分かれる
- 砂川市の碑の文は個人サイトの転載で読んだ。碑の写真や市の資料では確かめていない
- 今回見ていない事実: 囚人が開いた道が「多く」(Wikipedia だけ)、北海道の面積が約 2 割
