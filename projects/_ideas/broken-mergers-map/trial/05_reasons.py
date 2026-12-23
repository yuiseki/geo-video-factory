"""破談のきっかけを、公的な 3 つの記録で数える。1 つの組にきっかけが 2 つ以上書かれていれば、両方に数える。

出典: 総務省「合併協議における再出発事例」(44 事例)、福岡県の合併の記録 (合併に至らなかった 14 の法定協議会)、
埼玉県の合併の手引き (住民投票により解散に至った 13 の法定協議会)。きっかけは、記録の「解散・再出発理由」と経緯の文を読んで付けた。
再現: python3 projects/_ideas/broken-mergers-map/trial/05_reasons.py
"""
from collections import Counter

NAME = dict(名="新しい市や町の名前", 所="役所の場所", 金="お金と財産 (財政、税、料金、事業費、町有林)", 組="ごみや消防を分担する組み合わせ",
            票="住民投票や意向調査", 議="議会の否決、議員の数", 枠="相手の組み合わせ", 他="進め方の違い、採決など")
SOUMU = """aomori_01 議金 aomori_02 議金 aomori_03 議枠 aomori_04 名他 aomori_05 金 miyagi_01 票 tochigi_01 所 saitama_01 枠 saitama_02 票
chiba_01 名 chiba_02 名 niigata_01 票 niigata_02 他 gifu_01 金 gifu_02 枠 gifu_03 枠所議 gifu_04 金 gifu_05 票 shizuoka_01 票 shizuoka_02 票
aichi_01 名 aichi_02 金他 aichi_03 票 shiga_01 所 mie_01 所 hyogo_01 票 nara_01 票 wakayama_01 票 shimane_01 票 shimane_02 所 okayama_01 票
tokushima_01 所 tokushima_02 組 kagawa_01 名 fukuoka_01 所 fukuoka_02 所金 fukuoka_03 枠 fukuoka_04 他 fukuoka_05 所 kumamoto_01 金
kumamoto_02 金名 ooita_01 名議 miyazaki_01 議他 miyazaki_02 票"""
FUKUOKA = """前原・二丈・志摩 他 甘木・朝倉 所金 遠賀4町 票 北九州・中間 議 京築 枠 豊築 票 築上東部 所 田川・川崎 枠 直鞍1市4町 所 直鞍1市2町 名
嘉飯山 他 小郡・大刀洗 票 大川・大木 所 瀬高・山川・高田 議"""

for title, t in (("総務省の再出発事例", SOUMU), ("福岡県の合併に至らなかった協議会", FUKUOKA)):
    w = t.split(); d = dict(zip(w[::2], w[1::2]))
    print(title, len(d)); [print("  ", NAME[k], v) for k, v in Counter("".join(d.values())).most_common()]
