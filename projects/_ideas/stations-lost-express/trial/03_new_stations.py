"""いま毎日の特急が止まる在来線の駅を数え、1973 年 7 月には止まっていなかった駅を拾う (逆の事実)。

01_judge.py を先に実行し、公式の時刻から拾った now.json、kyu_now.json、hok_now.json を
tmp/.cache/stations-lost-express/ に置く。リポジトリの根で実行する。
JR東海の身延線と飯田線、北陸の七尾線、山口線の公式の表は取っていないので、いまの駅の数は「少なくとも」になる。
"""
import collections
import json
import re
from pathlib import Path

C = Path("tmp/.cache/stations-lost-express")
J = json.load(open(C / "points.json"))
norm = lambda s: re.sub(r"[（(].*", "", s).replace("ケ", "ヶ").replace("ｹ", "ヶ")
daily = lambda d: d in ("", "全日", "平日") or d.startswith("時変") or "除く、土曜・休日" in d
now = set()
for k, v in json.load(open(C / "now.json"))["out"].items():
    if any(daily(d) and p != "W2229" for _, d, p in v):
        now.add(norm(k))
now -= set("会津田島 会津高原尾瀬口 新百合ヶ丘 相模大野 本厚木 秦野 伊豆急下田 伊豆熱川 伊豆稲取 伊豆高原 河津".split())  # 国鉄でも JR でもない会社の駅。1973 年の数からも外した
kyu = {k for k, v in json.load(open(C / "kyu_now.json")).items() if set(v) - {"あそぼーい", "指宿のたまて箱", "かもめ"}}
hok = set(json.load(open(C / "hok_now.json")))
other = {"多治見", "恵那", "沼津", "新山口", "敦賀", "金沢", "静岡", "豊橋"}  # 別の公式の資料で見た駅
tot = {"東日本と西日本と東海と四国": now, "九州": kyu, "北海道": hok, "ほか": other - now}
allnow = set().union(*tot.values())
y73 = {norm(r["now"]) for r in J}
print({k: len(v) for k, v in tot.items()}, "合計 少なくとも", len(allnow), "1973 年", len(J))
new = sorted(allnow - y73)
print("1973 年に無く、いま止まる", len(new))
print(" ".join(new))
fmt = [r["now"] for r in J if r["j"] == 1 and norm(r["now"]) not in allnow]
print("01 では特急だが、ここに無い", fmt)
# 1973 年には無く、1975 年 4 月、1978 年 11 月、1987 年 1 月のどれかで止まり、いまは来ない駅 (参考。時刻の転記が偏るので「少なくとも」)
U = json.load(open(C / "union.json"))
RN = {"金田一": "金田一温泉", "京町": "京町温泉", "西大津": "大津京", "川原湯": "川原湯温泉", "楯岡": "村山", "糠ノ目": "高畠", "沼宮内": "いわて沼宮内"}
sk = set(json.load(open(C / "sk.json"))) | {"新下関", "新倉敷", "新神戸", "三島", "村山", "高畠", "いわて沼宮内"}
unknown = {"大津京", "長浜", "津和野", "徳佐", "山口", "津幡", "羽咋", "七尾", "和倉温泉", "修善寺", "三島", "近江今津"}  # 公式の表で決めていない駅
late = sorted(RN.get(k, k) for k, v in U.items() if "1973/07" not in v and norm(RN.get(k, k)) not in (allnow - {"大久保"}) and norm(RN.get(k, k)) not in sk and RN.get(k, k) not in unknown)
print("1975 から 1987 年にだけ止まり、いまは来ない", len(late), " ".join(late))
